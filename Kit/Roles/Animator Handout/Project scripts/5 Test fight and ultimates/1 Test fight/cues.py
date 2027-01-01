# cues.py : prints the cue table from the bake
import pickle,sys;from pathlib import Path
from mathutils import Vector as V
here=Path(__file__).resolve().parent;fr=pickle.load(open(here.parent/'Work/fight.pkl','rb'))
def near(a,b,c,d):
 best=None
 for i in range(81):
  for j in range(81):
   p,q=a.lerp(b,i/80),c.lerp(d,j/80);x=(p-q).length
   if best is None or x<best[0]:best=(x,(p+q)/2)
 return best
for f in (22,48,64,80,93,194,245,261):
 p={k:V(v) for k,v in fr[f][1].items()};q={k:V(v) for k,v in fr[max(0,f-1)][1].items()}
 x,m=near(p['A_grip'],p['A_tip'],p['B_butt'],p['B_tip'])
 if f==80:m=p['B_tip'];x=m.z
 print(f,'%.2f s'%(f/30),[round(v,1) for v in m],'gap',round(x,2),'A tip speed',round((p['A_tip']-q['A_tip']).length*30),'B tip speed',round((p['B_tip']-q['B_tip']).length*30))
for n,f in (('A',0),('B',0),('A',330),('B',330)):
 k='Furina | Torso' if n=='A' else 'LowerTorso';print(n,f,[round(r[3],1) for r in fr[f][0][k][:3]])
o=[r[0] for r in fr];prev=None
for who,ks in (('A',('Furina | RightLeg','Furina | LeftLeg')),('B',('RightFoot','LeftFoot'))):
 st=[]
 for w in o:
  st.append(min(w[k][2][3]-(2.2 if who=='A' else .2)*abs(w[k][2][2]) for k in ks)>.45)
 run=[];a=None
 for i,s in enumerate(st+[False]):
  if s and a is None:a=i
  if not s and a is not None:run.append((a,i));a=None
 print(who,'in the air (first, landing)',run)
