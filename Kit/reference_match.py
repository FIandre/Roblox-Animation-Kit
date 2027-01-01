"""A small supervised ranker for locating reference comparisons from a shot description.

Inputs are authored language and timestamped visual observations. No source pixels,
sound or generative model weights. Fitting is explicit, offline and reproducible.
"""
from collections import Counter
from functools import lru_cache
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import study

BASE = Path(__file__).resolve().parent / 'Studies'
FIELDS = ('problem','comparison','observed frames','craft note','subject')
STOP = frozenset('a an the in near to off of is are at on should are cannot what where between another that with ' 
                 'and he its she when have has which still can it too into through for my his her very from i after '
                 'does using as makes make much like there their without this effect but also just than your move '
                 'out visual here during every see how only need or to over an about be so close underneath look really keep appears into'.split())
# Small vocabulary bridge for the owner's expressions and alternate spellings.
ALIASES = dict(colour='color', armour='armor', grey='gray', disk='disc', sfx='sound', glow='bloom',
               captions='subtitle', caption='subtitle', flicker='shimmer', lettering='text', flare='glare',
               slash='cut', slashes='cut', trails='trail', trailsheet='trail', sword='blade',
               feet='foot', eyes='eye', electricity='lightning', electrical='lightning', fingers='finger',
               silhouettes='silhouette', disappearing='hide', obscures='hide', obscured='hide',
               hidden='hide', lost='hide', obscuring='hide', blocks='hide', covers='hide', hides='hide',
               gaps='gap', blind='hide', rush='whoosh', echo='reflection', tiny='small', hazy='haze',
               feel='look', darken='dark', further='far', distant='far', frost='ice',
               colourless='gray', grayscale='gray', greyish='gray', jitter='shimmer', noise='sound')


# Handle common descriptions of a shot and common verb forms.
ALIASES.update({v:k for k,group in {
    'bloom':'glow glowing haloing', 'light':'lit lights lighting', 'hide':'vanish disappears disappear mask masks masked erase erases lost obscure conceal conceals obscuring cover covers',
    'merge':'merges blend blends blending blended merging', 'weapon':'weapons', 'bright':'brighter brightest',
    'warning':'danger hazard warning', 'floor':'ground', 'small':'tiny smaller', 'close':'nearby',
    'contact':'hit impact collision strike', 'motion':'move moves moving motion travelling moving',
    'trail':'wake', 'glare':'flare glare', 'armor':'armored armoured armour', 'caption':'subtitle subtitles lettering caption text font',
    'fall':'falling', 'far':'distant distance', 'sharp':'sharper', 'reflection':'reflects reflective reflected',
    'brighten':'brightens brightened', 'grip':'handle hilt', 'eye':'iris eyes irises', 'grey':'grayscale gray grey',
    'face':'faces facial', 'material':'materials', 'cloth':'fabric', 'air':'airborne aerial',
    'team':'faction factions teams opponents', 'color':'hue colour colors colours',
    'control':'check inspect compare','fire':'flame flames furnace fire', 'violet':'purple',
    'blade':'sword weaponry', 'wet':'polished wet puddle puddles'
}.items() for v in group.split()})


@lru_cache(maxsize=2048)
def tokens(text):
    result=set()
    for w in re.findall('[a-z0-9]+',text.lower()):
        if w in STOP or len(w)<3:
            continue
        w=ALIASES.get(w,w)
        if len(w)>4 and w.endswith('s') and not w.endswith(('ss','is','ous')):
            w=w[:-1]
        w=ALIASES.get(w,w)
        if w not in STOP:
            result.add(w)
    return frozenset(result)


@lru_cache(maxsize=2048)
def grams(words):
    return {word[i:i+3] for word in words for i in range(len(word)-2)}


@dataclass
class Example:
    source: dict
    role: str
    case: dict
    fields: tuple

    @property
    def id(self):
        return (self.source['key'],self.role,self.case['at'][0])


def examples(rows):
    for r in rows:
        notes=dict(r['frames'])
        for craft,cases in r.get('comparisons',{}).items():
            if craft not in r['try']:
                continue
            for c in cases:
                description=' '.join(notes[t] for t in c['at'])
                parts=(c['issue'],c['check'],description,r['try'][craft],r['title']+' '+r['focus'])
                yield Example(r,craft,c,tuple(map(tokens,parts)))


def vectors(entries,words):
    count=Counter(w for e in entries for w in set().union(*e.fields))
    idf={w: 1+math.log((len(entries)+1)/(count[w]+1)) for w in sorted(words)}
    total=sum(idf.values()) or 1
    trigrams=grams(words)
    for e in entries:
        scores=[]
        for terms in e.fields:
            scores.append(sum(val for w,val in idf.items() if w in terms)/total)
        for field in e.fields[:3]:
            other=grams(field)
            scores.append(2*len(other & trigrams)/max(1,len(other)+len(trigrams)))
        # A good match can mention the material in the actual frames and its failure
        # in the advice. Count distinct concepts before rewarding repetition.
        combined=set().union(*e.fields)
        unique=sum(val for w,val in idf.items() if w in combined)/total
        combined_grams=grams(frozenset(combined))
        close=sum(val*len(grams(frozenset((w,))) & combined_grams)/max(1,len(grams(frozenset((w,))))) for w,val in idf.items())/total
        scores.extend((unique,close))
        yield tuple(scores)


def score(weights, vector):
    return sum(a*b for a,b in zip(weights,vector))


def retrieve(entries,words,weights,labels=None,limit=3):
    values=list(vectors(entries,words))
    scored=[]
    for i,(entry,v) in enumerate(zip(entries,values)):
        label=(labels or {}).get(entry.id, frozenset())
        similarity=len(label & words)/max(1,len(label | words))
        if v[8] or similarity:
            scored.append((score(weights,v) + sum(weights)*similarity/len(FIELDS),i))
    return [entries[i] for _,i in sorted(scored,key=lambda x:(-x[0],x[1]))[:limit]]


def best(rows,query,limit=3):
    words=tokens(query)
    if not words:
        return []
    model=json.loads((BASE/'match.json').read_text(encoding='utf-8'))
    labels=model.get('examples',[])
    lookup={(k,r,t):frozenset(words) for k,r,t,words in labels}
    return retrieve(list(examples(rows)),words,model['weights'],lookup,limit)


def fit(pairs,iterations=20):
    # Each training question has one target. Other comparisons from the
    # same department are alternatives in the softmax denominator.
    weights=[1.]*len(pairs[0][2][0])
    for step in range(iterations):
        grad=[0.]*len(weights)
        for _,target,features in pairs:
            logits=[score(weights,x) for x in features]
            high=max(logits)
            p=[math.exp(x-high) for x in logits]
            total=sum(p)
            for j,f in enumerate(features):
                residual=float(j==target)-p[j]/total
                for i,val in enumerate(f):
                    grad[i]+=val*residual
        rate=8/(1+.02*step)
        for i,g in enumerate(grad):
            weights[i]+=rate*(g/len(pairs)-.002*(weights[i]-1.))
    return [round(x,6) for x in weights]


def train():
    entries=list(examples(study.records()))
    labelled=json.loads((BASE/'queries.json').read_text(encoding='utf8'))
    ids=[e.id for e in entries]
    if len(ids)!=len(set(ids)) or sorted(ids)!=sorted(tuple(q[:3]) for q in labelled):
        raise ValueError('A prompt must address each unique clip, department and first timestamp once.')
    pairs=[]
    for key,role,t,query in labelled:
        group=[e for e in entries if e.role==role]
        target=[e.id for e in group].index((key,role,t))
        pairs.append((key,target,list(vectors(group,tokens(query)))))
    benchmark=Counter()
    by_role={}
    # Exclude all questions from the assessed source during weight fitting.
    # The searchable catalogue still contains the target comparison.
    keys=sorted({p[0] for p in pairs})
    for key in keys:
        weights=fit([p for p in pairs if p[0]!=key])
        for (source,target,features),(_,role,_,_) in zip(pairs,labelled):
            if source!=key:
                continue
            result=by_role.setdefault(role,Counter())
            for counter in (benchmark,result):
                counter['queries']+=1
                ranked=sorted(range(len(features)),key=lambda i:-score(weights,features[i]))
                ranked=[i for i in ranked if features[i][8]>0]
                counter['first']+=int(target in ranked[:1])
                counter['first_three']+=int(target in ranked[:3])
                baseline=sorted(range(len(features)),key=lambda i:-sum(features[i]))
                counter['equal_weight_first']+=int(target in baseline[:1] and features[target][8]>0)
                counter['equal_weight_first_three']+=int(target in baseline[:3] and features[target][8]>0)
    learned=(benchmark['first_three'],benchmark['first'])
    equal=(benchmark['equal_weight_first_three'],benchmark['equal_weight_first'])
    fitted=fit(pairs)
    report={'purpose':'Rank annotated comparisons for a short text description within one department.',
            'inputs':'Manual shot notes and authored search examples. No source media or audio.',
            'fields':[*FIELDS,'problem character trigrams','comparison character trigrams','observation character trigrams','unique coverage','character coverage'],
            'weights':fitted if learned>equal else [1.]*len(fitted),
            'fitted_weights':fitted,'selected':'fitted' if learned>equal else 'equal',
            'selection':'Prefer higher first-three count, then more first-place results, then equal weighting on a tie.',
            'questions':len(pairs),'sources':len(keys),
            'evaluation':'Questions for one video held out at a time. The catalogue includes that video. Author-created labels assess retrieval only.',
            'results':benchmark,'by_department':by_role}
    # Nearest labeled questions are also usable after fitting. Compare with and
    # without that signal on a separate set of development paraphrases.
    weights=report['weights']
    labels={(k,r,t):tokens(q) for k,r,t,q in labelled}
    checks=json.loads((BASE/'probes.json').read_text(encoding='utf8'))
    totals={}
    for mode,lookup in [('catalogue',{}),('with_examples',labels)]:
        metrics=Counter()
        for name,key,phrase in checks:
            group=[e for e in entries if e.role==name]
            hits=[e.id[0] for e in retrieve(group,tokens(phrase),weights,lookup)]
            metrics['questions']+=1
            metrics['first']+=int(key in hits[:1])
            metrics['first_three']+=int(key in hits)
        totals[mode]=metrics
    report['development_probes']=totals
    report['probe_note']='The 30 additional development prompts check source retrieval. Vocabulary was refined using misses. These are internal checks, not independent quality ratings.'
    def order(name):
        return totals[name]['first_three'],totals[name]['first']
    if order('with_examples')>=order('catalogue'):
        report['examples']=[[*key,sorted(value)] for key,value in labels.items()]
    (BASE/'match.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    return report


if __name__=='__main__':
    print(json.dumps(train(),indent=2))
