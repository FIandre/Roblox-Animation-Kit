# blockmap.py ID : blockset.py for the whole map: break.npz + all parts of the fall (fallmap.py) -> ID-blocks.json/.bin for the film
from pathlib import Path
import sys,json,numpy as np
work=Path(__file__).resolve().parents[1]/'Work';id=sys.argv[1]
d=np.load(work/(id+'-break.npz'))
n_=len(d['bl']);tr=[];pos_=0;f=dict(K0=np.ceil(d['bt']*30-1e-3).astype(int),off=np.zeros(n_,int),len=np.zeros(n_,int));seen=np.zeros(n_,bool)
for j_ in ['early-yard','early-east','early-nw','early-ne']+['last-%d'%i for i in range(6)]:
 q=np.load(work/(id+'-fall-'+j_+'.npz'));o_=q['own'];assert not seen[o_].any();seen[o_]=True;f['off'][o_]=q['off']+pos_;f['len'][o_]=q['len']
 if len(q['goff']):f.update(goff=q['goff']+pos_,glen=q['glen'],gk0=q['gk0'])
 tr.append(q['track']);pos_+=len(q['track'])
assert seen.all(),(~seen).sum()
f['track']=np.concatenate(tr)
T=d['T'].copy();b=T<1e8;T[b]=np.ceil(T[b]*30-1e-3)/30;NC=d['NC'];O=d['O'];C=d['C'];solid=d['solid'];full=((d['Lo']==0).all(3)&(d['Hi']==3).all(3))&solid
# inner blocks: not over the old skin of the wall, darker with depth
ll,lh=d['ll'].copy(),d['lh'].copy();mid=(ll+lh)/2;n=len(ll);show=np.full(n,1e9);dep=np.zeros(n);keep=np.ones(n,bool)
air=~(solid|b);dist=np.zeros(NC,np.int16);cur=air.copy()
for k in range(1,9):
 g=cur.copy()
 for a in range(3):
  for s in(-1,1):g|=np.roll(cur,s,axis=a)
 dist[g&~cur]=k;cur=g
for j in range(n):
 i0=np.floor((ll[j]-O)/C+.05).astype(int);i1=np.ceil((lh[j]-O)/C-.05).astype(int);i1=np.minimum(np.maximum(i1,i0+1),NC);i0=np.maximum(i0,0)
 sl=tuple(slice(i0[k],i1[k]) for k in range(3));keep[j]=full[sl].mean()>.6
 for a in range(3):
  for s in(0,1):
   e=[slice(i0[k],i1[k]) for k in range(3)];q=i0[a]-1 if s==0 else i1[a]
   if q<0 or q>=NC[a]:continue
   e[a]=slice(q,q+1);t=T[tuple(e)];show[j]=min(show[j],t.min())
   if not (full[tuple(e)]|(t<1e8)).all():
    if s==0:ll[j][a]+=.27
    else:lh[j][a]-=.27
 dep[j]=dist[sl].mean()
keep&=(show<1e8)&((lh-ll).min(1)>.3)
tex=d['tex'];names=sorted(set(tex[d['bp']])|set(tex[d['lp']]));ti={t:i for i,t in enumerate(names)};kd=d['kd'];rng=np.random.default_rng(3)
def rec(lo,hi,p,shade):
 h=(hi-lo)/2-.02;return np.concatenate([(lo+hi)/2,h,kd[p]*(shade*(.88+.24*rng.random(len(p))))[:,None],np.array([ti[t] for t in tex[p]])[:,None]],1).astype('f4')
A=rec(d['bl'],d['bh'],d['bp'],np.ones(len(d['bp'])));L=rec(ll[keep],lh[keep],d['lp'][keep],np.where(ll[keep][:,2]>np.where((ll[keep][:,0]>-113)&(ll[keep][:,0]<1)&(ll[keep][:,1]>0)&(ll[keep][:,1]<72),48,3),np.clip(.66-.14*dep[keep],.2,.66),np.clip(.98-.13*dep[keep],.42,1)))
buf=[];pos=0
def put(x):
 global pos
 x=np.ascontiguousarray(x);p=pos;buf.append(x.tobytes());pos+=x.nbytes;return p
j={'O':O.tolist(),'C':C.tolist(),'N':NC.tolist(),'tex':names,'blocks':len(A),'lining':len(L),
 'grid':put(T.astype('f4').transpose(2,1,0)),'a':put(A),'l':put(L),'ls':put(show[keep].astype('f4')),'k0':put(f['K0'].astype('f4')),'len':put(f['len'].astype('f4')),'off':put(f['off'].astype('f4')),'track':put(f['track'].astype('f4')),'samples':len(f['track'])}
j['g']={'track':j['track'],'samples':j['samples'],'off':put(f['goff'].astype('f4')),'len':put(f['glen'].astype('f4')),'k0':put(f['gk0'].astype('f4'))}
(work/(id+'-blocks.bin')).write_bytes(b''.join(buf));(work/(id+'-blocks.json')).write_text(json.dumps(j));print(id,'blocks',len(A),'inner',len(L),'MB',round(pos/1e6,1),names)
