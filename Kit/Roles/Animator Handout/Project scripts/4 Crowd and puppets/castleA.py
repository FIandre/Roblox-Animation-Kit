# castleA.py : the people of the Moonrise shots (J), pictures 1250-1590. python castleA.py -> Work/castleA.pkl (packed by camB.py)
#   femme  1250-1346 comes down over her kneeling army   femme2 1428-1590 breaks the west gate tower, meets Nixon, flies to the start of the fight
#   nixon2 1330-1590 walks the west road, sees the flash, flies up to her and after her to the start of the fight (SP3, picture 0)
import sys,pickle,time;sys.path.insert(0,'.')
from puppet import *
yawto=lambda a,b:np.degrees(np.arctan2(b[0]-a[0],b[2]-a[2]))
P=dict(
 idle=dict(RX=.32,RY=-.62,RZ=.42,SX=-.05,SY=1,SZ=.08,LX=.16,LY=-.93,LZ=.10,bend=0,twist=0,side=0,crouch=0,slide=0,hp=0),
 hover=dict(RX=.42,RY=-.55,RZ=.38,SX=.10,SY=1,SZ=.30,LX=.50,LY=-.72,LZ=.22,bend=3,twist=0,side=0,crouch=0,slide=0,hp=4),
 fly=dict(RX=.50,RY=-.50,RZ=-.30,SX=.25,SY=.62,SZ=-.75,LX=.40,LY=-.62,LZ=-.45,bend=6,twist=0,side=0,crouch=0,slide=0,hp=-14),
 coil=dict(RX=.55,RY=.05,RZ=-.45,SX=.25,SY=.75,SZ=-.60,LX=.25,LY=.05,LZ=.85,bend=-4,twist=-34,side=4,crouch=.35,slide=0,hp=0),
 thrust=dict(RX=.34,RY=.10,RZ=.86,SX=.02,SY=.34,SZ=1,LX=.62,LY=-.25,LZ=-.55,bend=12,twist=30,side=0,crouch=.45,slide=-1.25,hp=-4),
 over=dict(RX=.30,RY=.86,RZ=.20,SX=.12,SY=1,SZ=-.12,LX=.55,LY=.55,LZ=.35,bend=-9,twist=0,side=0,crouch=.05,slide=0,hp=-14),
 slam=dict(RX=.34,RY=-.20,RZ=.80,SX=0,SY=.55,SZ=1,LX=.45,LY=-.35,LZ=.60,bend=26,twist=12,side=0,crouch=.55,slide=-1.1,hp=-6),
 guard=dict(RX=.34,RY=-.05,RZ=.72,SX=-.85,SY=.75,SZ=.15,LX=.30,LY=-.05,LZ=.75,bend=6,twist=0,side=0,crouch=.3,slide=0,hp=2),
 thrown=dict(RX=.75,RY=.25,RZ=.45,SX=.5,SY=.7,SZ=.4,LX=.80,LY=.30,LZ=.50,bend=22,twist=-14,side=0,crouch=0,slide=0,hp=18),
 land=dict(RX=.50,RY=-.55,RZ=.40,SX=.12,SY=1,SZ=.20,LX=.75,LY=-.30,LZ=-.10,bend=22,twist=0,side=0,crouch=1.05,slide=0,hp=-8),
 draw=dict(RX=.55,RY=-.25,RZ=.35,SX=.45,SY=.85,SZ=.25,LX=.35,LY=-.10,LZ=.80,bend=5,twist=-22,side=0,crouch=.5,slide=0,hp=0),
)
def foot(p,yaw,w=.62,l=.45):
 """a stance round p (feet base): left foot forward, right foot back"""
 y=yaw*D;fw=np.array([np.sin(y),0,np.cos(y)]);lf=np.array([np.cos(y),0,-np.sin(y)]);p=np.array(p,float);return p+lf*w+fw*l,p-lf*w-fw*l
def stand(s,f0,f1,p,yaw,w=.62,l=.45,ramp=4):a,b=foot(p,yaw,w,l);s.plant(f0,f1,a,b,yaw,ramp);return s
def path(s,rows,e=None):
 for r in rows:s.at(r[0],r[1],e=r[2] if len(r)>2 else e)
G=-1.45;TOWER=np.array([-549.,42,-176]);ARMY=(690,14,-307);TH=dict(P['thrust'],RX=.66,twist=20)
E0,E1=(-221.75,97.75,-14.1),(-176.1,81.65,-6.2) # feet of both at picture 0 of the fight
# ---------------------------------------------------------------- the Demon Queen over her army
q=Puppet('femme','femme','nightthorn',1250,1346,world='castle',seed=2)
path(q,[(1250,(603,103,-302)),(1258,(603,97,-302)),(1270,(603,84,-302)),(1284,(603,69,-302)),(1296,(603,60.5,-302)),(1304,(603,58.2,-302)),(1318,(603,58.6,-302)),(1323,(603,59.6,-302)),(1327,(603,58.4,-302),'out'),(1346,(603,58.4,-302))])
Q0=dict(P['hover'],RX=.62,RY=-.55,RZ=-.10,SX=.55,SY=.62,SZ=-.55,LX=.62,LY=-.52,LZ=.10,bend=-3,hp=14)
q.key(1250,Q0,fly=.6,AX=.05,AZ=.16,AY=-1,BZ=-.10,BY=-1);q.key(1290,Q0,LX=.75,LY=-.30,bend=-6,hp=18);q.key(1300,Q0,bend=5,hp=12,e='io');q.key(1307,Q0,bend=0,hp=16)
q.key(1313,P['coil'],crouch=0,hp=4,e='io');q.key(1321,P['over'],crouch=0,LX=.62,LY=.40,bend=-12,hp=-12,e='io');q.key(1323,P['over'],crouch=0,LX=.62,LY=.40,bend=-14,hp=-12);q.key(1327,TH,crouch=0,SY=.5,bend=9,hp=10,e='hit');q.key(1346,TH,crouch=0,SY=.55,bend=6,hp=12)
q.key(1250,yaw=90);q.key(1346,yaw=90)
# ---------------------------------------------------------------- the Demon Queen at the west gate
d=Puppet('femme2','femme','nightthorn',1428,1590,world='castle',seed=5)
D0=np.array([-604,58.,-206])
path(d,[(1428,D0),(1437,D0+[-.8,.6,-.6]),(1440,D0+[.6,0,.4],'out'),(1452,D0),(1470,D0+[-1,1,-.6]),(1474,D0+[.8,.2,.5],'out'),(1482,D0),(1495,D0+[-2.2,4.4,-1.4]),(1498,D0+[-2.4,4.6,-1.5]),(1500,D0+[2.4,.6,1.6],'hit'),(1512,D0+[1.6,.8,1.0]),(1530,D0+[-1,2,-.4]),(1545,D0+[-2,3.6,-1]),(1559,D0+[-2.2,3.8,-1]),
 (1562,(-598,68,-204),'in'),(1567,(-545,116,-174)),(1572,(-455,146,-130)),(1577,(-350,130,-76)),(1581,(-268,108,-34)),(1585,E0,'out'),(1590,E0)])
d.key(1428,P['hover'],fly=1);d.key(1436,P['coil'],crouch=0,e='io');d.key(1438,P['coil'],crouch=0,twist=-42);d.key(1440,TH,crouch=0,e='hit');d.key(1446,TH,crouch=0);d.key(1456,P['hover'],e='io');d.key(1468,P['coil'],crouch=0,e='io');d.key(1472,P['coil'],crouch=0,twist=-44,bend=-9);d.key(1474,TH,crouch=0,e='hit');d.key(1478,TH,crouch=0)
d.key(1488,P['over'],crouch=0,e='io');d.key(1497,P['over'],crouch=0,bend=-16,LX=.70,LY=.62,hp=-10);d.key(1500,P['slam'],crouch=0,slide=0,e='hit');d.key(1512,P['slam'],crouch=0,slide=0,bend=20);d.key(1526,P['hover'],e='io');d.key(1536,P['hover'],twist=-12);d.key(1546,P['hover'],RX=.62,RZ=.2,SX=.6,SY=.7,LX=.62,LY=-.45,e='io');d.key(1556,P['coil'],crouch=0,e='io');d.key(1560,P['coil'],crouch=0);d.key(1563,P['fly'],e='out');d.key(1579,P['fly']);d.key(1584,P['draw'],crouch=0,e='io');d.key(1590,P['draw'],crouch=0)
# ---------------------------------------------------------------- Nixon alone on the road
x=Puppet('nixon2','nixon','wayfarer',1330,1590,world='castle',seed=3);F=x.F;S0,S1=-746.,-711.5
X=spline([(1330,S0,None),(1336,S0+1.7,None),(1430,S1-4.6,None),(1440,S1-1.6,None),(1450,S1,None),(1590,S1,None)],F,True);Z=-195+.35*np.sin((X-S0)*.11);Qw=np.stack([X,0*X+G,Z],-1)
l,r,h,yw=walk(Qw,lambda a,b:G,stride=1.70,phase=.2);v=gauss(np.linalg.norm(np.gradient(Qw,axis=0),axis=-1),3);go=np.clip(v/.14,0,1)*(F<1455);y=yw*D;sw=np.clip(((l-r)*np.stack([np.sin(y),0*y,np.cos(y)],-1)).sum(-1)/1.5,-1,1)*go
W1=np.array([S1,G,float(Z[-1])]);W2=W1+[-1.5,0,0]
path(x,[(1450,W1),(1476,W1),(1482,W1+[-.5,0,0]),(1500,W1+[-.5,0,0]),(1507,W2,'out'),(1524,W2,'lin'),(1529,(-705,9,-196),'in'),(1536,(-678,43,-202)),(1542,(-648,61.5,-207)),(1546,(-640,62.5,-208),'out'),(1560,(-641,62.5,-208)),
 (1563,(-637,65,-207),'in'),(1568,(-583,99,-188)),(1572,(-492,133,-146)),(1576,(-380,116,-86)),(1580,(-280,92,-38)),(1583,(-215,84,-17)),(1588,E1,'out'),(1590,E1)])
I=P['idle'];x.key(1330,I,fly=0,yaw=90);x.key(1438,I,hp=0);x.key(1445,I,hp=-12,e='io');x.key(1452,I,hp=-14,bend=-4,crouch=.05);x.key(1472,I,hp=-14,bend=-2);x.key(1476,I,hp=-8,bend=9,crouch=.25,e='out');x.key(1486,P['guard'],crouch=.35,hp=-12,e='io');x.key(1499,P['guard'],crouch=.4,hp=-14)
x.key(1502,P['guard'],crouch=.75,bend=16,hp=6,e='out');x.key(1509,P['guard'],crouch=.6,bend=10,hp=-6);x.key(1515,I,hp=-16,bend=0,crouch=.05,e='io');x.key(1521,I,bend=28,crouch=1.0,LZ=-.55,LY=-.6,RZ=-.1,SZ=-.3,hp=-20,e='io');x.key(1524,I,bend=26,crouch=1.0,LZ=-.55,LY=-.6,RZ=-.1,SZ=-.3,hp=-20)
x.key(1527,P['fly'],fly=1,crouch=0,e='out');x.key(1538,P['fly']);x.key(1544,P['guard'],RX=.8,RZ=.4,crouch=0,e='io');x.key(1549,P['hover'],e='io');x.key(1556,P['draw'],crouch=0,e='io');x.key(1561,P['draw'],crouch=0);x.key(1564,P['fly'],e='out');x.key(1580,P['fly']);x.key(1586,P['draw'],crouch=0,e='io');x.key(1590,P['draw'],crouch=0)
x.key(1574,yaw=66);x.key(1580,yaw=66);x.key(1586,yaw=-94,e='io');x.key(1590,yaw=-94);x.key(1524,yaw=90);x.key(1562,yaw=88)
for i,k in enumerate('xyz'):a=x.tr(k);x.add[k]=np.where(F<=1450,Qw[:,i]-(.06*go if i==1 else 0),a)
m=(F<1452)*1.;x.add['LZ']=x.tr('LZ')+.40*sw*m;x.add['LX']=x.tr('LX');x.add['twist']=x.tr('twist')+7*sw*m;x.add['bend']=x.tr('bend')+3*go;x.add['RZ']=x.tr('RZ')-.16*np.roll(sw,2)*m;x.add['SZ']=x.tr('SZ')-.10*np.roll(sw,2)*m
for a in ('heelL','heelR'):x.add[a]=h['LR'.index(a[-1])]*(F<1455)
x.plant(1330,1477,l,r,90,ramp=0);a,b=foot(W1+[-.5,0,0],90,.45,.75)
sl=lambda f:np.array([-1.,0,0])*(1-(1-np.clip((f-1500)/7,0,1))**3)
x.plant(1482,1523.5,lambda f:a+sl(f),lambda f:b+sl(f),90,ramp=4)
x.look(1443,1523,D0+[0,3,0],ramp=6);x.look(1528,1562,d,ramp=5);x.look(1584,1590,d,ramp=4);d.look(1428,1434,TOWER);d.look(1530,1558,x,ramp=7);d.look(1580,1590,x,ramp=4);d.look(1440,1512,TOWER,ramp=5)
d.face(1428,1524,TOWER,ramp=0);d.face(1536,1558,x,ramp=8);d.face(1565,1590,lambda f:(400,0,60),ramp=4)
d.aim(1439,1445,TOWER,ramp=1.5);d.aim(1473.5,1478,TOWER+[0,8,-10],ramp=1.5)
q.look(1296,1346,ARMY,ramp=8)
if __name__=='__main__':
 t0=time.time();A=[q,d,x]
 for s in A:s.solve();print(s.id,'cuts',cuts(s),'spins',spins(s))
 # the soles during the walk: how far they slide while they carry
 k=slice(0,110);pt=np.array([[x.pt(f,'leg'+c,(0,-2.,0)) for f in range(1336,1446)] for c in 'LR']);low=pt[...,1]<pt[...,1].min()+.08;sl=np.linalg.norm(np.diff(pt[...,[0,2]],axis=1),axis=-1)*(low[:,1:]&low[:,:-1]);print('sole slide max',sl.max().round(3),'lowest',pt[...,1].min().round(3))
 for s in A:p=s.path();sp=np.linalg.norm(np.diff(p,axis=0),axis=-1);print(s.id,'fastest',sp.max().round(1),'at',s.f0+int(sp.argmax()))
 pickle.dump(dict(actors=[{k:getattr(s,k) for k in ('id','avatar','weapon','names','f0','n','off','world','tex','M')}|dict(path=s.path()) for s in A]),open('../Work/castleA.pkl','wb'));print(round(time.time()-t0,1),'s')
