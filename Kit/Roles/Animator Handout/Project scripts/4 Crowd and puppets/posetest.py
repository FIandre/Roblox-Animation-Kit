# posetest.py : a few poses for looking at the solver
import sys;sys.path.insert(0,'.')
from puppet import *
G=40.;Z0=-2000
A=[]
def mk(i,av,w,x):
 s=Puppet(i,av,w,0,120,seed=i.__hash__()%7);s.at(0,(2000+x*3,G,Z0));return s
cast_=[('a','navy','tidebell',-14),('b','copper','cinderlamp',-7),('c','nixon','wayfarer',0),('d','femme','nightthorn',7),('e','gold','birch',14)]
for i,av,w,x in cast_:
 s=mk(i,av,w,x);wd=.55
 s.key(0,RX=.25,RY=-.6,RZ=.45,SX=-.1,SY=1,SZ=.1)
 s.key(20,RX=.25,RY=-.6,RZ=.45,SX=-.1,SY=1,SZ=.1)
 # 40: staff thrust forward, left hand open to the side
 s.key(40,RX=.05,RY=.1,RZ=.9,SX=0,SY=.35,SZ=1,LX=.6,LY=-.2,LZ=-.5,twist=30,bend=8,crouch=.5,hy=-20)
 s.key(55,RX=.05,RY=.1,RZ=.9,SX=0,SY=.35,SZ=1,LX=.6,LY=-.2,LZ=-.5,twist=30,bend=8,crouch=.5,hy=-20)
 # 75: staff over the head, back bent
 s.key(75,RX=.15,RY=.85,RZ=.25,SX=.3,SY=.9,SZ=-.35,LX=.5,LY=.6,LZ=.4,twist=0,bend=-14,crouch=0,hy=0,hp=-20)
 # flight from 90
 s.key(90,fly=0,y=G);s.key(100,fly=1,y=G+4,z=Z0);s.key(119,z=Z0-24,y=G+7,RX=.3,RY=-.5,RZ=-.5,SX=.1,SY=.5,SZ=-.9,LX=.5,LY=-.5,LZ=-.5,bend=4,hp=-25)
 s.plant(0,88,(2000+x*3+.6,G,Z0+.5),(2000+x*3-.6,G,Z0-.4),0)
 s.solve();A.append(s);print(i,av,'cuts',cuts(s),'spins',spins(s),'sink',round(float(s.sink.max()),2),'shaft/hand angle',int(s.ang.min()) )
cam=[[[10,G+7,Z0+34],[0,G+3,Z0],40,0]]*120
save('../Work/test/IN2',A,cam,120,blur=[])
V=[]
for f in (10,48,75,96,112):
 for i,s in enumerate(A):
  p=s.path()[f]+[0,3,0];V.append(dict(id=f'{f:03d}{s.id}1',f=f,eye=list(p+[-5,2,15]),aim=list(p),fov=38,roll=0));V.append(dict(id=f'{f:03d}{s.id}2',f=f,eye=list(p+[-15,1,3]),aim=list(p),fov=38,roll=0))
json.dump(V,open('../Work/test/views.json','w'))
