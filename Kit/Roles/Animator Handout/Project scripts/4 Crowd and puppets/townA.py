# townA.py : everything that happens in Mondstadt (shots A-D, F-H). python townA.py -> Work/townA.pkl (people, things, camera) ; join.py packs IN2
import sys,pickle;sys.path.insert(0,'.')
from puppet import *
from landA import under
un1=lambda v:np.array(v,float)/np.linalg.norm(v)
yawto=lambda a,b:np.degrees(np.arctan2(b[0]-a[0],b[2]-a[2]))
T=71.43;L=60.71
# ---------------------------------------------------------------- poses (right hand carries the staff)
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
# ---------------------------------------------------------------- the two mages, 0-405
n=Puppet('navy','navy','tidebell',0,405,seed=1);c=Puppet('copper','copper','cinderlamp',0,405,seed=4)
def helix(f,o):
 u=f/56;a=-.55+f*.108+o;r=44-27*u;return (r*np.sin(a),196-26*u+(9*np.sin(f*.21+o)),-6+16*u+r*np.cos(a))
for f in range(0,57,4):
 n.at(f,helix(f,0));c.at(f,helix(f,np.pi))
n.key(0,P['fly'],fly=1);c.key(0,P['fly'],fly=1)
for s,fs in ((n,(8,30)),(c,(19,42))):
 for f in fs:s.key(f-5,P['coil'],e='io');s.key(f,P['thrust'],e='hit');s.key(f+5,P['thrust']);s.key(f+11,P['fly'],e='io')
n.face(0,60,c,ramp=0);c.face(0,60,n,ramp=0)
# B water: down to the fountain, draw it, let it go, ride it
g1=(-3,T,114.5)
path(n,[(64,(-14,138,84)),(72,(-6,96,108)),(78,(-3.4,T+.6,113.4)),(81,(-3,T,114)),(86,g1),(127,g1),(131,(-3,T+1.2,113.6)),(138,(-16,104,84),'io'),(148,(-52,131,44)),(158,(-98,168,8)),(168,(-138,212,16)),(175,(-126,212,70)),(181,(-72,192,100)),(186,(-38,166,93),'out'),(194,(-20,130,99),'io'),(204,(-6,100,102),'io'),(262,(-4,95,104))])
n.key(60,P['fly']);n.key(76,P['fly'],fly=1);n.key(79,P['land'],fly=0,e='out');n.key(83,P['land']);n.key(92,P['draw'],e='io')
n.key(99,P['draw'],LX=.60,LY=-.45,LZ=.45,twist=-38,side=6);n.key(106,P['coil'],e='io');n.key(114,P['over'],e='io',SX=.55,SY=.9,SZ=.2);n.key(121,P['over'],crouch=.25,bend=-14);n.key(124,P['over'],crouch=.4,bend=-16,SZ=-.4)
n.key(127,P['thrust'],e='hit');n.key(131,P['thrust'],fly=0);n.key(136,P['fly'],fly=1,e='io');n.key(172,P['fly']);n.key(180,P['over'],e='io',crouch=0);n.key(182,P['over'],SZ=-.6,bend=-18);n.key(186,P['slam'],e='hit',crouch=0);n.key(192,P['slam'],crouch=0);n.key(204,P['hover'],e='io');n.key(256,P['hover']);n.key(262,P['guard'],e='out',crouch=0)
stand(n,81,128,g1,180,w=.75,l=.55);n.face(66,130,(-6,99,34),ramp=5);n.face(131,178,lambda f:n.path()[min(int(f)+4,404)],ramp=5);n.face(179,404,c,ramp=5);n.look(84,104,(-3,76,142),w=.55);n.look(112,190,c);n.look(204,300,c)
n.aim(126,130,(-6,102,34),ramp=1.5);n.aim(185,190,c,ramp=1.5)
g2=(3,L,32)
path(c,[(66,(22,140,34)),(78,(4,104,32)),(100,(-6,98,34)),(128,(-6,99,34)),(131,(-7,100,33)),(138,(-42,124,-2),'out'),(148,(-92,142,-22)),(156,(-140,150,-10)),(163,(-188,158,6)),(171,(-196,168,60)),(178,(-146,168,104)),(185,(-41,152,89)),(188,(-34,147,84)),(195,(-1,L+.6,38),'lin'),(209,g2,'out'),(262,g2),(266,(2.6,L+1,33)),(276,(-3,116,86),'io'),(286,(-6,182,184)),(296,(-7,232,304)),(301,(-7,237,336)),(306,(-6,238,338)),(316,(-14,241,343),'out'),(326,(-12,228,330)),(340,(-8,152,222)),(352,(-5,78,128)),(357,(-4.5,T,117.4)),(404,(-4.5,T,117.4))])
c.key(58,P['fly']);c.key(74,P['hover'],e='io');c.key(124,P['hover']);c.key(128,P['guard'],crouch=0,RX=.75,RZ=.55,SX=.9,SY=.42,SZ=.1,e='out');c.key(133,P['fly'],e='out');c.key(182,P['fly']);c.key(185,P['guard'],crouch=0,e='out');c.key(188,P['thrown'],e='out');c.key(194,P['thrown'],pitch=-24,roll=0);c.key(197,P['land'],pitch=0,crouch=1.3,RY=-.75,RZ=.62,SZ=-.5,e='out',fly=1);c.key(198,fly=0,e='step');c.key(209,P['land'],crouch=1.15,RY=-.75,RZ=.55,SZ=-.3)
c.key(218,P['idle'],e='io',crouch=.3,hp=8);c.key(226,P['draw'],e='io',RZ=.62,RY=-.05,SX=.05,SY=1,SZ=.35,twist=-8,LY=.12,LX=.15);c.key(236,P['draw'],RZ=.62,RY=.0,SX=.05,SY=1,SZ=.35,twist=-10,LY=.16,LX=.12);c.key(241,P['coil'],e='out');c.key(249,P['over'],e='io');c.key(256,P['over'],crouch=.35,bend=-15,SZ=-.35);c.key(259,P['coil'],e='io',crouch=.7,twist=-42);c.key(262,P['thrust'],e='hit');c.key(266,P['thrust'],fly=0);c.key(272,P['fly'],fly=1,e='io');c.key(290,P['fly']);c.key(299,P['coil'],e='io',crouch=0);c.key(302,P['coil'],crouch=0,twist=-40);c.key(305,P['thrust'],e='hit',crouch=0);c.key(309,P['thrust'],crouch=0);c.key(313,P['thrown'],e='out');c.key(328,P['fly'],e='io');c.key(350,P['hover'],fly=1);c.key(355,P['land'],fly=0,e='out');c.key(364,P['idle'],e='io')
c.face(61,130,n,ramp=5);c.face(131,181,lambda f:c.path()[min(int(f)+4,404)],ramp=5);c.face(183,262,n,ramp=3);c.face(266,290,lambda f:c.path()[min(int(f)+4,404)],ramp=5);c.face(292,404,n,ramp=6);c.look(70,130,n);c.look(140,180,n,w=.8);c.look(212,236,lambda f:c.path()[int(f)]+np.array([0,6.5,1.6]),w=.7);c.look(244,310,n)
sl=c.path()
def ft(sg):
 def q(f):
  i=int(np.clip(f,0,404));y=yawto(sl[i],n.path()[i])*D;fw=np.array([np.sin(y),0,np.cos(y)]);lf=np.array([np.cos(y),0,-np.sin(y)]);w=.75+.25*(f<212);return np.array([sl[i][0],L,sl[i][2]])+sg*(lf*w+fw*(.62+.3*(f<212)))
 return q
c.plant(196,264,ft(1),ft(-1),None,ramp=2.5);c.aim(261,266,n,ramp=1.5);c.aim(304,309,n,ramp=1.5)
stand(c,357,404,(-4.5,T,117.4),92,ramp=6)
path(n,[(266,(-3,98,106)),(276,(7,131,110),'out'),(286,(10,192,204)),(296,(11,234,296)),(301,(10,233,312)),(306,(9,233,313)),(316,(15,240,302),'out'),(326,(13,227,306)),(340,(8,152,222)),(350,(5,79,127)),(355,(4.5,T,117)),(404,(4.5,T,117))])
n.key(266,P['fly'],e='io');n.key(280,P['fly'],RX=.78,RY=-.30,RZ=.0,SX=.6);n.key(290,P['fly'],RX=.78,RY=-.30,RZ=.0,SX=.6);n.key(299,P['coil'],e='io',crouch=0);n.key(302,P['coil'],crouch=0,twist=-40);n.key(305,P['thrust'],e='hit',crouch=0);n.key(309,P['thrust'],crouch=0);n.key(313,P['thrown'],e='out');n.key(328,P['fly'],e='io',RX=.72,RY=-.32,RZ=.0,SX=.5);n.key(338,P['fly'],RX=.90,RY=-.15,RZ=.2,SX=.8,SZ=-.2);n.key(344,P['hover'],fly=1,RX=.90,RY=-.2,RZ=.35,SX=.35);n.key(348,P['hover'],fly=1);n.key(353,P['land'],fly=0,e='out');n.key(362,P['idle'],e='io');n.aim(304,309,c,ramp=1.5);stand(n,355,404,(4.5,T,117),-88,ramp=5)
# a bow between friends
for s in (n,c):s.key(370,P['idle']);s.key(378,P['idle'],e='io',bend=32,hp=16,LX=-.05,LY=-.55,LZ=.55);s.key(383,P['idle'],bend=32,hp=16,LX=-.05,LY=-.55,LZ=.55);s.key(393,P['idle'],e='io')
# ---------------------------------------------------------------- people of the town
TX=json.load(open('../Work/tint.json'));HUE=dict(teal='t1',green='t2',wine='t3',olive='t4',blue='t5',rust='t6',red='gold')
def person(id,av,hue,rows,f0,f1,weapon=None,seed=0,ground=T):
 s=Puppet(id,av,weapon,f0,f1,seed=seed,tex=TX.get(HUE.get(hue)));F=s.F;xs=spline([(r[0],r[1],None) for r in rows],F,True);zs=spline([(r[0],r[2],None) for r in rows],F,True)
 g={}
 def G(x,z):
  k=(round(x*4),round(z*4))
  if k not in g:g[k]=T if ground==T and z>110.5 else float(under(k[0]/4+.013,k[1]/4+.017,top=T+1.5))
  return g[k]
 ys=np.array([G(x,z) for x,z in zip(xs,zs)]);ys=gauss(ys,4,mode='nearest');Q=np.stack([xs,ys,zs],-1);l,r,h,yw=walk(Q,G,stride=1.75,phase=seed*.37)
 v=gauss(np.linalg.norm(np.gradient(Q,axis=0),axis=-1),3);go=np.clip(v/.10,0,1);y=yw*D;d=((l-r)*np.stack([np.sin(y),0*y,np.cos(y)],-1)).sum(-1);sw=np.clip(d/1.5,-1,1)
 s.add.update(x=xs,y=ys-.05*go-.04,z=zs,heelL=h[0],heelR=h[1]);s.walkyaw=yw;s.sw=sw*go;s.go=go;s.plant(f0,f1,l,r,yw,ramp=0);s.add['yaw']=yw
 s.arms=lambda k=1.:s.add.update(**({'RZ':.10-.42*sw*go*k} if not weapon else {}),LZ=.10+.42*sw*go*k,twist=7*sw*go,bend=2.5*go)
 return s
folk=[]
def walker(*a,**k):s=person(*a,**k);s.arms();folk.append(s);return s
# before and during the duel they stand and stare; when it is over they go about their day
w1=walker('t1','gold','teal',[(0,9.6,124),(284,9.6,124),(298,9.4,122.6),(356,6.0,112.4),(404,2.5,102.2)],0,405,seed=1,ground=None)
w2=walker('t2','copper','green',[(0,12.2,122.6),(286,12.2,122.6),(300,12,121.4),(356,8.6,112.2),(404,5.2,102.6)],0,405,seed=2,ground=None)
w3=walker('t3','navy','wine',[(0,-20,122),(280,-20,122),(294,-19,122.2),(404,0,123.6)],0,405,seed=3)
w4=walker('t4','navy','olive',[(0,-14,111),(296,-14,111),(310,-13.4,110),(404,-6.4,95.4)],0,405,seed=5,ground=None)
w5=walker('t5','copper','blue',[(0,1.7,80),(292,1.7,80),(306,1.6,81),(404,0,99.4)],0,405,seed=6,ground=None)
w6=walker('t6','gold','rust',[(0,15,112),(300,15,112),(314,14,112.2),(404,1,113)],0,405,seed=7)
for s in (w1,w2,w3,w4,w5,w6):
 s.look(0,190,n,ramp=0);s.look(205,262,c);s.look(270,322,n);s.add['yaw']=s.walkyaw
w1.look(338,366,w2);w1.look(376,404,w2);w2.look(344,404,w1);w4.look(340,372,c);w5.look(352,404,c);w6.look(356,392,n)
w3.add['LZ']=w3.add['LZ']+.75*ss(120,132,w3.F)*(1-ss(146,160,w3.F));w3.add['LY']=-.94+1.5*ss(120,132,w3.F)*(1-ss(146,160,w3.F))
# F : everybody can do it now
g=person('gold','gold','red',[(589,.6,113.6),(700,.6,113.6)],580,760,'birch',seed=2);gy=180.
g.add['yaw']=np.full(g.n,gy);a,b=foot((.6,T,113.6),gy,.6,.4);g.plants=[(580,760,a,b,gy,0)]
gp=dict(LX=.42,LY=-.55,LZ=.45,RX=.35,RY=-.15,RZ=.75,SX=0,SY=.8,SZ=.8)
g.key(580,gp);g.key(596,gp);g.key(604,gp,e='io',RX=.75,RY=.25,RZ=.45,twist=-14);g.key(611,gp,RX=.1,RY=.75,RZ=.5,twist=6,bend=-6,hp=-10);g.key(618,gp,RX=-.15,RY=.1,RZ=.8,twist=18);g.key(625,gp,RX=.55,RY=-.25,RZ=.6,twist=-6,crouch=.35);g.key(632,gp,e='io',RX=.6,RY=.05,RZ=.2,twist=-26,crouch=.4,LY=-.1,LZ=.8);g.key(638,P['over'],e='hit',LY=.8,LX=.5,LZ=.3,RX=.45,crouch=0);g.key(664,P['over'],LY=.8,LX=.5,LZ=.3,RX=.45,crouch=0,bend=-12);g.key(684,gp,e='io')
g.look(590,636,lambda f:g.tip(f) if hasattr(g,'M') else (.6,78,108),w=.6);g.look(640,760,(0,96,96),w=.8)
def still(id,av,hue,p,yaw,seed,weapon=None,f0=580,f1=760):
 s=Puppet(id,av,weapon,f0,f1,seed=seed,tex=TX.get(HUE.get(hue)));s.at(f0,p,yaw=yaw);a,b=foot(p,yaw,.52,.3);s.plant(f0,f1,a,b,yaw,0);folk.append(s);return s
up=dict(LX=.45,LY=.05,LZ=.75,RX=.45,RY=.05,RZ=.75);dn=dict(LX=.3,LY=-.7,LZ=.45,RX=.3,RY=-.7,RZ=.45)
# goods float onto the stall
k1=still('t2b','copper','green',(10.5,T,120.5),46,2);k1.key(580,dn);k1.key(598,dn);k1.key(616,up,e='io',bend=-4);k1.key(640,up,LY=.3,RY=.3,bend=-7,twist=14);k1.key(664,up,LY=.0,RY=.0,twist=34,bend=4);k1.key(684,dn,twist=20,e='io')
# a flame over an open hand, a friend who has never seen it
k2=still('t3b','navy','wine',(-7.6,T,119.4),112,3);k2.key(580,LX=.1,LY=-.3,LZ=.75);k2.key(606,LX=.1,LY=-.25,LZ=.8,hp=12);k2.key(640,LX=.05,LY=.05,LZ=.9,hp=-4,e='io');k2.key(664,LX=.1,LY=.5,LZ=.75,hp=-18,bend=-5)
k3=still('t1b','gold','teal',(-3.2,T,117.6),-62,1);k3.key(580,dn);k3.key(604,dn);k3.key(612,LX=.2,LY=-.1,LZ=.55,RX=.2,RY=-.1,RZ=.55,bend=9,hp=8,e='out');k3.key(638,LX=.2,LY=-.1,LZ=.55,RX=.2,RY=-.1,RZ=.55,bend=9);k3.key(646,LX=.5,LY=.8,LZ=.2,RX=.5,RY=.8,RZ=.2,bend=-8,hp=-16,e='out');k3.key(668,LX=.5,LY=.75,LZ=.25,RX=.5,RY=.75,RZ=.25,bend=-8,hp=-14)
k2.look(600,640,lambda f:(-4.7,77.3,118.2));k3.look(600,640,lambda f:(-4.7,77.3,118.2))
k4=walker('t5b','copper','blue',[(580,17,111.6),(690,3,107.4),(760,-5,102)],580,760,seed=6,ground=None);k5=walker('t6b','gold','rust',[(580,-22,113.5),(690,-7.5,111.4),(760,1,110.8)],580,760,seed=7);k4.look(620,690,g);k5.look(616,680,g)
# ---------------------------------------------------------------- Nixon, 690-1059
x=Puppet('nixon','nixon','wayfarer',690,1059,seed=3);r0=(0,254.03,491.5)
path(x,[(690,r0),(851,r0),(858,(0,262,480)),(866,(2,258,460)),(874,(7,226,442)),(884,(17,172,416)),(892,(33,140,388)),(900,(55,130,352)),(908,(68,128,312)),(916,(66,127,272)),(924,(44,125,238)),(931,(8,117.9,228),'lin'),(936,(3,117.86,228),'out'),(946,(3,117.86,228))])
S=[(953,(0,124,206)),(962,(10,136,186)),(971,(-4,149,164)),(980,(6,163,140))]
prev=(946,np.array([3,117.86,228.]))
for i,(f,p) in enumerate(S):
 p=np.array(p,float);m=(prev[1]+p)/2;m[1]=max(prev[1][1],p[1])+2.4;x.at((prev[0]+f)/2+1,m);x.at(f,p);t0=f+3 if i<3 else f+5;x.at(t0,p+[0,-.25,0]);prev=(t0,p+[0,-.25,0])
path(x,[(993,(3,204,116),'out'),(1002,(0,213,104)),(1015,(0,213.4,104)),(1019,(0,214.4,107.5),'out'),(1034,(0,213,105)),(1040,(-3,216,96)),(1048,(-26,236,44),'in'),(1058,(-90,268,-60),'lin')])
I=P['idle'];x.key(690,I,yaw=180);x.key(786,I);x.key(797,I,LX=.05,LY=-.10,LZ=.85,e='io',hp=6);x.key(812,I,LX=.05,LY=.0,LZ=.9,hp=2,twist=-5);x.key(824,I,LX=.0,LY=.06,LZ=.9,hp=0,twist=-5,bend=4);x.key(831,I,LX=.05,LY=.02,LZ=.85,bend=6)
x.key(835,I,LX=.45,LY=.05,LZ=.6,bend=-13,hp=-6,e='out');x.key(840,I,LX=.18,LY=-.88,LZ=.25,bend=9,hp=26,e='io');x.key(846,I,bend=4,hp=4,crouch=.2);x.key(850,I,bend=24,crouch=.9,LZ=-.5,e='io',fly=0);x.key(855,P['fly'],fly=1,e='out');x.key(862,P['over'],crouch=0,bend=-10);x.key(870,P['fly'],bend=10);x.key(898,P['fly'],SX=.7,SY=.3,RX=.8,RY=-.2,RZ=.0,LX=.7)
x.key(924,P['fly'],SX=.7,SY=.3,RX=.8,RY=-.2,RZ=.0,LX=.7,fly=1);x.key(929,P['guard'],RX=.95,RZ=.35,RY=-.05,SX=1,SY=.3,SZ=0,fly=0,e='out');x.key(933,P['land'],RX=.85,RY=-.1,RZ=.1,SX=1,SY=.25,SZ=0,e='out');x.key(938,P['over'],e='io');x.key(941,P['over'],crouch=0,bend=-12);x.key(944,P['idle'],crouch=.8,bend=20,RX=.3,RY=-.95,RZ=.5,SX=0,SZ=.15,e='hit');x.key(946,P['idle'],crouch=.8,bend=18,RY=-.95,RZ=.5)
RUN=dict(RX=.55,RY=-.35,RZ=-.1,SX=.4,SY=.75,SZ=-.35,LX=.35,LY=-.45,LZ=.45,bend=12,crouch=0,slide=0,twist=8,hp=-6)
for i,(f,p) in enumerate(S):
 sg=1 if i%2 else -1;q=(S[i-1][0]+f)/2 if i else 950
 lead=dict(AY=-.62,AZ=.72,BY=-.75,BZ=-.6);tr_=dict(BY=-.62,BZ=.72,AY=-.75,AZ=-.6);x.key(q,RUN,lead if sg>0 else tr_,twist=8*sg,LX=.6,LY=.0 if i%2 else -.4,fly=0);x.key(f,RUN,crouch=.45,bend=20);x.key(f+2,RUN,crouch=.55,bend=20)
x.key(985,P['land'],crouch=.9,bend=24,AY=-.97,AZ=.05,BY=-.93,BZ=-.12);x.key(990,P['over'],fly=1,e='out',crouch=0);x.key(1000,P['draw'],e='io',crouch=0,twist=-20);x.key(1009,P['coil'],crouch=0,e='io');x.key(1013,P['coil'],crouch=0,twist=-44,bend=-10);x.key(1016,P['thrust'],e='hit',crouch=0);x.key(1030,P['thrust'],crouch=0);x.key(1038,P['hover'],e='io');x.key(1046,P['fly'],e='io')
stand(x,690,850,r0,180,w=.30,l=.5,ramp=2.5);stand(x,931,946,(3,117.86,228),180,w=.8,l=.5,ramp=2)
for i,(f,p) in enumerate(S):
 # one foot carries each step, the last slab takes both
 p=np.array(p,float);dy=np.array([0,-.12,0]);a,b=foot(p+dy,180,.35,.05) if i<3 else foot(p+dy,180,.7,.4)
 x.plant(f,(f+2.4 if i<3 else f+4.5),a if i%2==0 or i==3 else None,b if i%2==1 or i==3 else None,180,ramp=1.6)
x.face(690,853,(0,254,0),ramp=0);x.face(856,925,lambda f:x.path()[min(int(f)-690+4,368)],ramp=6);x.face(938,1036,(-40,214,-800),ramp=5);x.face(1040,1059,(-300,300,-400),ramp=5)
x.add['yaw']=np.full(x.n,180.);x.look(798,846,lambda f:x.path()[int(f)-690]+np.array([-.6,5.2,-2.6]),w=.75);x.look(1000,1034,(-40,0,-760));LK=(-40,0,-760);x.aim(1015,1031,LK,ramp=1.5)
# ---------------------------------------------------------------- slabs and floating goods
things=[]
for i,(f,p) in enumerate(S):
 F=np.arange(930,1059);base=float(under(p[0]+.01,p[2]+.01));r=f-10;u=np.clip((F-r)/8,0,1);y=base-3+(p[1]-.12-.8-base+3)*(1-(1-u)**3)+.6*np.sin(np.clip((F-r-8)/14,0,1)*np.pi*3)*np.exp(-np.maximum(F-r-8,0)/8)*0
 k=F-f;y=y-np.where(k>=0,.35*np.exp(-k/7.)*np.sin(np.minimum(k,40)*.55),0);d=F-1010-4*i;y=np.where(d>0,y-.5*.09*d**2,y)
 things.append(dict(id=f'slab{i+1}',kind='slab',size=[7.5,1.6,6.5],f0=930,p=np.stack([np.full(len(F),p[0]),y,np.full(len(F),p[2]),np.full(len(F),[8,-11,14,-6][i])+np.clip(d,0,99)*.4,np.clip(d,0,99)*[.9,-.7,.8,-1][i],0*F+np.clip(d,0,99)*[.5,.8,-.6,.7][i]],-1),show=[r,1058]))
F=np.arange(580,760);t=F/30
for i in range(5):
 a,b=np.array([12.8+1.7*(i%3),T+.68+(i//3)*1.4,123.5+.6*(i%2)]),np.array([[18,19.6,21.2,18.8,20.4][i],T+.68+1.38*(i//3),127.4]);u=ss(606+4*i,664+3*i,F.astype(float))[:,None];h=np.sin(np.pi*u)*5.5;pt=a*(1-u)+b*u;pt[:,1]+=h[:,0]+.18*np.sin(t*4+i)*np.sin(np.pi*u[:,0])
 things.append(dict(id=f'crate{i+1}',kind='crate',size=[1.35,1.35,1.35],f0=580,p=np.c_[pt,8*i+60*u[:,0],10*np.sin(t*3+i)*np.sin(np.pi*u[:,0]),8*np.sin(t*2.6+2*i)*np.sin(np.pi*u[:,0])],show=[580,760]))
if __name__=='__main__':
 import time;q=time.time();A=[n,c,*folk,g,x]
 # shirt, hair and scarf of the people in other colours (own copies in Work, the skin stays)
 for s in A:s.solve()
 for s in (n,c,g,x):print(s.id,'cuts',cuts(s),'spins',spins(s))
 print('folk',{s.id:(len(cuts(s)) if s.weapon else 0,spins(s)) for s in folk})
 pickle.dump(dict(actors=[{k:getattr(s,k) for k in ('id','avatar','weapon','names','f0','n','off','world','tex','M')}|dict(path=s.path()) for s in A],things=things),open('../Work/townA.pkl','wb'));print(round(time.time()-q,1),'s')
