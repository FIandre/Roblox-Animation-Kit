import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from ult import *
C=M(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));Ci=C.inverted();fr=[];err=[]
for f in range(NF):
 t=tau(f);oa,pa=fighterA(t);ob,pb,er=fighterB(t);oa.update(ob);pa.update(pb);fr.append((oa,pa,f));err.append(er)
names=list(fr[0][0]);R=lambda l:[round(x,4) for x in l]
def g(m):m=C@m@Ci;t=m.translation;q=m.to_quaternion();return R((*t,q.x,q.y,q.z,q.w))
def c(p,q):m=C@mt(p,q);t=m.translation;r=m.to_quaternion();return R((*t,r.x,r.y,r.z,r.w))
def pr(x):p,q,s=x;return g(mt(p,q))+R((s.x,s.z,s.y))
json.dump(dict(names=names,fps=30,frames=[[g(o[k]) for k in names] for o,_,_ in fr],cam=[c(p,q)+[round(l,3)] for p,q,l,_ in CAMO],props={k:dict(kind=v[0],f=[pr(x) for x in v[1]]) for k,v in PROPS.items()},env=[env(f) for f in range(NF)]),open(work/'fight.json','w'))
pickle.dump(dict(frames=[({k:[list(r) for r in m] for k,m in o.items()},{k:list(v) for k,v in p.items()}) for o,p,_ in fr],cam=[(list(p),list(q),l,list(t)) for p,q,l,t in CAMO],props={k:(v[0],[(list(p),list(q),list(s)) for p,q,s in v[1]]) for k,v in PROPS.items()}),open(work/'ult.pkl','wb'))
print('REACH',[(f,round(e_,2)) for f,e_ in enumerate(err) if e_>.15])
f0=pickle.load(open(root.parent/'Test Fight/Work/fight.pkl','rb'))[-1][0]
print('JOIN worst',max(((M(f0[k])@V(p)-fr[0][0][k]@V(p)).length,k) for k in names for p in((0,0,0),(0,0,2))))
LEN={'Furina | Torso':3}
def pts(o,p,who):
 if who=='A':T=o['Furina | Torso'];return [T@V((x,0,z)) for x in(-1.2,1.2) for z in(-3,3.9)]+[p['A_tip']]
 T=o['LowerTorso'];return [T@V((x,0,z)) for x in(-1.2,1.2) for z in(-1.9,3.9)]+[p['B_tip'],p['B_butt']]
for who in 'AB':
 out=[];sh=[]
 for f,(o,p,_) in enumerate(fr):
  P,q,l,_=CAMO[f];th=math.tan(rad(l)/2);v=[q.inverted()@(x-P) for x in pts(o,p,who)];ok=all(x.z<-.3 and abs(x.x)/-x.z/th/.5625<1 and abs(x.y)/-x.z/th<1 for x in v);out.append(ok)
  if f%12==0 and v[0].z<-.3:sh.append((f,round(6.9/(2*-v[0].z*th),2)))
 runs=[];s=None
 for f,k in enumerate(out+[True]):
  if not k and s is None:s=f
  if k and s is not None:runs.append((s,f-1));s=None
 print('NOT WHOLE',who,runs,'share',sh)
low=[(round(min((o[k]@V(x)).z for k,z in(('Furina | RightLeg',-2.25),('Furina | LeftLeg',-2.25)) for x in((-.49,-.3,z),(.49,.5,z))),2),f) for f,(o,_,_) in enumerate(fr)];print('LOW legs A',min(low),'sword',min((round(p['A_tip'].z,2),f) for f,(_,p,_) in enumerate(fr)),'staff',min((round(min(p['B_tip'].z,p['B_butt'].z),2),f) for f,(_,p,_) in enumerate(fr)),'B head',min((round(o['Head'].translation.z,2),f) for f,(o,_,_) in enumerate(fr)))
st=sum(((CAMO[i][0]-CAMO[i-1][0]).length/(CAMO[i][3]-CAMO[i][0]).length+CAMO[i-1][1].rotation_difference(CAMO[i][1]).angle)/rad(CAMO[i][2])*30<.05 for i in range(1,NF));print('camera still pictures',st)
