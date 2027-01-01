# check.py : weapons through bodies, sliding of planted feet, both figures in the picture
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from fight import *
import pickle
fr=pickle.load(open(work/'fight.pkl','rb'));box={}
with bpy.data.libraries.load(str(root.parent/'characters/Trio/Trio.blend')) as (s,d):d.objects=list(s.objects)
for o in d.objects:
 if o and o.type=='MESH':b=[V(v) for v in o.bound_box];box[o.name]=(V([min(v[i] for v in b) for i in range(3)]),V([max(v[i] for v in b) for i in range(3)]))
def inside(m,n,p,s=.12):
 q=m.inverted()@p;a,b=box[n];return min(min(q[i]-a[i],b[i]-q[i]) for i in range(3))-s
parts=dict(A=['Furina | Torso','Furina | Head','Furina | LeftArm','Furina | RightLeg','Furina | LeftLeg'],B=['LowerTorso','UpperTorso','Head','LeftUpperArm','RightUpperArm','RightUpperLeg','LeftUpperLeg','RightLowerLeg','LeftLowerLeg','LeftFoot','RightFoot'])
hit={}
for f,(o,p,t) in enumerate(fr):
 o={k:M(v) for k,v in o.items()};p={k:V(v) for k,v in p.items()}
 for w,a,b in (('sword',p['A_grip'].lerp(p['A_tip'],.15),p['A_tip']),('staff',p['B_butt'],p['B_tip'])):
  for who in 'AB':
   for n in parts[who]:
    x=max(inside(o[n],n,a.lerp(b,i/24)) for i in range(25))
    if x>0:hit.setdefault((w,n),[]).append((f,round(x,2)))
for k,v in hit.items():print(k,v)
for n in ('Furina | RightLeg','Furina | LeftLeg','RightFoot','LeftFoot'):
 z=V((0,0,-2.2 if 'Leg' in n else -.2));pt=[M(o[n])@z for o,_,_ in fr];print('FOOT',n,'low %.2f'%min(p.z for p in pt),'slide on floor >.25/picture:',[(i,round((pt[i]-pt[i-1]).xy.length,1)) for i in range(1,len(pt)) if pt[i].z<.25 and pt[i-1].z<.25 and (pt[i]-pt[i-1]).xy.length>.25])
