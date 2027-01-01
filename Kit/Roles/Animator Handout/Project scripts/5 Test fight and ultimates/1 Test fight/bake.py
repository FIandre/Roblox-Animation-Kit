import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from camera import *
import json
fr=[]
for f in range(NF):o,p,_=final(story(f));fr.append((o,p,story(f)))
cam,auth,dist=camera(fr);C=M(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));Ci=C.inverted()
names=list(fr[0][0])
def g(m):m=C@m@Ci;t=m.translation;q=m.to_quaternion();return [round(x,5) for x in (*t,q.x,q.y,q.z,q.w)]
def c(p,q):m=C@mt(p,q);t=m.translation;r=m.to_quaternion();return [round(x,5) for x in (*t,r.x,r.y,r.z,r.w)]
json.dump(dict(names=names,fps=30,frames=[[g(o[k]) for k in names] for o,_,_ in fr],cam=[c(p,q)+[l] for p,q,l,_ in cam]),open(work/'fight.json','w'))
import pickle;pickle.dump([({k:[list(r) for r in m] for k,m in o.items()},{k:list(v) for k,v in p.items()},t) for o,p,t in fr],open(work/'fight.pkl','wb'));pickle.dump([(list(p),list(q),l,list(t)) for p,q,l,t in cam],open(work/'cam.pkl','wb'))
# ---- checks ----
def far(a,b):return max(range(len(a)),key=lambda i:0)
w=[(f,round(x[0]/1,2)) for f,x in enumerate([(pose(story(f),fix(story(f)))[2],) for f in range(NF)]) if x[0]>.15];print('REACH',w)
for nm in ('Furina | Torso','LowerTorso'):
 p=[o[nm].translation for o,_,_ in fr];ac=sorted(((round((p[i+1]-2*p[i]+p[i-1]).length,2),i) for i in range(1,NF-1)),reverse=True)[:8];print('ACC',nm,ac)
print('LOW',[(k,round(min(p[k].z for _,p,_ in fr),2),min(range(NF),key=lambda i:fr[i][1][k].z)) for k in ('A_tip','B_tip','B_butt')])
still=0;sh=[]
for i in range(1,NF):
 (p0,q0,l0,t0),(p1,q1,l1,t1)=cam[i-1],cam[i];d=(t1-p1).length;ang=q0.rotation_difference(q1).angle;mv=((p1-p0).length/d+ang)/(rad(l1))*30;still+=mv<.05
 sh.append(H_/(2*d*math.tan(rad(l1)/2)))
print('STILL %.1f%%'%(100*still/NF),'share',[round(x,3) for x in sh[::12]]);print('widened',[(f,round(dist[f]/auth[f],2)) for f in range(0,NF,8)])

# landmarks: only boxes that never stand before the lens or in the way of the fighters
import random
rnd=random.Random(7);B_=[]
path=[o[k].translation for o,_,_ in fr for k in ('Furina | Torso','LowerTorso')]
def clear(x,y,r,h):
 if min((p.xy-V((x,y))).length for p in path)<r+6:return False
 for (cp,_,_,_),(o,_,_) in zip(cam,fr):
  c2=cp.xy;q=V((x,y))
  if (c2-q).length<r+9:return False
  for k in ('Furina | Torso','LowerTorso'):
   e=o[k].translation;d=e.xy-c2;u=max(0,min(1,(q-c2).dot(d)/d.dot(d)))
   if (c2+d*u-q).length<r+1.6 and cp.z+(e.z-3-cp.z)*u<h+1:return False
 return True
for i in range(900):
 x,y=rnd.uniform(-75,75),rnd.uniform(-60,140);a,b=rnd.uniform(4,8),rnd.uniform(4,8);h=rnd.choice((4,5,7,9,12,16,22));r=math.hypot(a,b)/2
 if all(math.hypot(x-q[0],y-q[1])>15 for q in B_) and clear(x,y,r,h):B_.append([round(v,1) for v in (x,y,a,b,h)])
 if len(B_)>=34:break
json.dump(B_,open(here/'boxes.json','w'));print('boxes',len(B_),'nearest to path',round(min(min((p.xy-V(q[:2])).length for p in path) for q in B_),1))
