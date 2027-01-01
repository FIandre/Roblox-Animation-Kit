# EN1.py : the ending after the spell battle (starts on SP4's last picture). Motion of femme (B), Nixon's double (C) and the real Nixon (F).
# python Build/EN1.py        writes Work/EN1.json/.bin, EN1-time.json, EN1-tall.json and prints the checks
from enbase import *
import sys
N=994;HF,HN=728,5                                   # picture of the last blow, held pictures
M=N-HN;mo=lambda f:np.where(f<=HF,f,np.maximum(HF,f-HN)).astype(int)   # picture -> motion picture
G=45.2;up=lambda x,y,z=0:pu([x,y,G+z])
B0,C0,R0,H0=np.array([-46,17.]),np.array([-58.3,6.7]),np.array([-37.6,24.2]),np.array([-18,35.4])
W=np.array([-.763,-.646])                           # the line of both beams on the ground
yw=lambda a,b:float(np.degrees(np.arctan2(b[0]-a[0],-(b[1]-a[1]))))
YB=yw(B0,C0);YC=yw(C0,B0);YR=yw(R0,B0)
def pose(**k):
 d=dict.fromkeys('RX RY RZ SX SY SZ LX LY LZ bend twist side crouch slide hp grip pitch roll'.split(),0.);d['SY']=1.;d.update(k);return d
IDLE=pose(RX=.32,RY=-.62,RZ=.42,SX=-.05,SZ=.08,LX=.16,LY=-.93,LZ=.10)
HOVER=pose(RX=.42,RY=-.55,RZ=.38,SX=.10,SZ=.30,LX=.50,LY=-.72,LZ=.22,bend=3,hp=4)
FLY=pose(RX=.50,RY=-.50,RZ=-.30,SX=.25,SY=.62,SZ=-.75,LX=.40,LY=-.62,LZ=-.45,bend=6,hp=-14)
COIL=pose(RX=.55,RY=.05,RZ=-.45,SX=.25,SY=.75,SZ=-.60,LX=.25,LY=.05,LZ=.85,bend=-4,twist=-34,side=4,crouch=.35)
THRUST=pose(RX=.34,RY=.10,RZ=.86,SX=.02,SY=.34,SZ=1,LX=.62,LY=-.25,LZ=-.55,bend=12,twist=30,crouch=.45,slide=-1.25,hp=-4)
OVER=pose(RX=.30,RY=.86,RZ=.20,SX=.12,SZ=-.12,LX=.55,LY=.55,LZ=.35,bend=-9,crouch=.05,hp=-14)
GUARD=pose(RX=.34,RY=-.05,RZ=.72,SX=-.85,SY=.75,SZ=.15,LX=.30,LY=-.05,LZ=.75,bend=6,crouch=.3,hp=2)
DRAW=pose(RX=.55,RY=-.25,RZ=.35,SX=.45,SY=.85,SZ=.25,LX=.35,LY=-.10,LZ=.80,bend=5,twist=-22,crouch=.5)
mx=lambda p,**k:{**p,**k}
def foot(p,yaw,w=.62,l=.45):
 y=yaw*D;fw=np.array([np.sin(y),0,np.cos(y)]);lf=np.array([np.cos(y),0,-np.sin(y)]);p=np.array(p,float);return p+lf*w+fw*l,p-lf*w-fw*l
def stand(s,f0,f1,p,yaw,w=.62,l=.45,ramp=4):a,b=foot(p,yaw,w,l);s.plant(f0,f1,a,b,yaw,ramp);return s
sm=lambda a,b,f:ss(a,b,np.asarray(f,float))
F=np.arange(M)
def wave(s,k,amp,per,ph=0,f0=0,f1=M,r=20):          # breathing and floating
 w=sm(f0-r,f0+r,F)*(1-sm(f1-r,f1+r,F)) if f0>0 else 1-sm(f1-r,f1+r,F);s.add[k]=s.add.get(k,0)+amp*np.sin(2*np.pi*F/per+ph)*w
kw=dict(f0=0,f1=M,world='castle')
m=lambda f:int(mo(np.array(f)))                     # keys below are written in film pictures

# ---------- femme ----------
b=Puppet('B','femme','nightthorn',seed=2,**kw);K=lambda f,*a,**k:b.key(m(f),*a,**k);X=lambda f,q,z=0,**k:b.at(m(f),up(q[0],q[1],z),**k)
TIRED=mx(IDLE,bend=13,crouch=.18,hp=16,SZ=.22,SX=.06,RZ=.50,LX=.30,LY=-.80,LZ=.30)
X(0,B0,yaw=YB);K(0,mx(IDLE,bend=5,crouch=.08,hp=8))
K(46,TIRED,e='io');K(104,mx(TIRED,bend=17,hp=22),e='io');K(140,mx(TIRED,bend=12,hp=12),e='io')
K(164,mx(IDLE,bend=-3,hp=-6,RY=-.30),e='io')                                                  # she straightens up
K(182,mx(IDLE,bend=-7,hp=-8,RY=.30,RZ=.46,LX=.42,LY=-.50,LZ=.45,slide=.5),e='out')             # lifts the staff
K(192,mx(IDLE,bend=12,hp=0,RY=-.62,RZ=.55,crouch=.42,LX=.70,LY=-.35,LZ=.10,slide=.1),e='in')   # and strikes the floor with it
K(206,mx(IDLE,bend=8,hp=0,RY=-.50,RZ=.55,crouch=.34,LX=.74,LY=-.20,LZ=.05,slide=.1),e='io')
K(238,mx(OVER,crouch=.26,LX=.72,LY=.30,LZ=.20),e='io');K(262,mx(OVER,crouch=.22,LX=.74,LY=.42,LZ=.16,bend=-12),e='io')
K(300,mx(DRAW,crouch=.45,twist=-28,RY=.02,RZ=.10,SZ=.10,SX=.50,LZ=.86,LY=.10),e='io')          # first load: the open hand on the enemy
K(336,mx(COIL,crouch=.62,twist=-40,bend=6),e='io')
K(352,mx(OVER,bend=-12,RY=.92),e='out');K(392,mx(OVER,bend=-15,LX=.80,LY=.62,LZ=.10,RY=.96),e='io')   # second stage: off the floor, the staff to the sky
K(424,mx(OVER,bend=-10,LX=.70,LY=.66,LZ=.30,twist=-8),e='io')
K(438,mx(COIL,grip=0,twist=-46,bend=-10,crouch=0,SZ=-.75),e='io');K(444,mx(COIL,twist=-50,bend=-12,crouch=0,SZ=-.8),e='out')
TH=mx(THRUST,RX=.66,twist=20,crouch=0,slide=-1.0);K(449,TH,e='hit');K(500,mx(TH,bend=8,twist=16),e='io');K(530,mx(TH,bend=5,twist=12,RZ=.80),e='io')
K(566,mx(HOVER,bend=8,hp=10,RZ=.5),e='io');K(596,mx(IDLE,bend=11,hp=8,crouch=.20),e='io')
K(622,mx(IDLE,bend=-5,hp=-9,LX=.42,LY=-.80,LZ=-.06,RX=.40),e='io');K(664,mx(IDLE,bend=-3,hp=-5,LX=.40,LY=-.84,LZ=-.02,RX=.38),e='io')   # she is sure of it
K(696,mx(IDLE,bend=1,hp=0,LX=.36,LY=-.80,LZ=.12),e='io');K(714,mx(IDLE,bend=3,hp=2,twist=16,crouch=.12,LX=.46,LY=-.66,LZ=.22),e='io')
K(727,mx(IDLE,bend=2,hp=0,twist=34,crouch=.20,LX=.55,LY=-.50,LZ=.25,RY=-.5),e='io')            # too late
X(346,B0,.0,yaw=YB);X(352,B0,.5,e='out');X(392,B0,3.1,e='io');X(436,B0+W*-.5,2.7,e='io');X(444,B0+W*-1.1,2.3,e='out');X(449,B0+W*.7,2.3,e='hit');X(500,B0+W*-.5,2.3,e='io');X(530,B0+W*-.8,2.2,e='io');b.aim(m(449),m(530),up(C0[0],C0[1],2.6),3,.9)
X(590,B0,0,e='io');b.key(m(690),yaw=YB);b.key(m(727),yaw=YB+26,e='io')
fl=lambda d,s=0:B0+W*d+np.array([.646,-.763])*s
X(728,B0,0);X(733,fl(.8),.3,e='in');X(738,fl(5.6),1.8,e='lin');X(746,fl(11.8),3.2,e='lin');X(760,fl(16.6),4.3,e='out');X(800,fl(18.6),5.0,e='out');X(870,fl(20.0),6.2,e='io')
BUR=mx(HOVER,RX=.80,RY=.05,RZ=-.62,LX=.85,LY=.10,LZ=-.60,bend=-24,twist=6,hp=-26)
b.key(m(728),yaw=YB+26);K(735,BUR,e='hit',pitch=14);b.key(m(742),yaw=YB+6,e='out')
K(762,mx(BUR,RY=.25,LY=.35,RZ=-.40,LZ=-.35,bend=-20,hp=-22),e='io',pitch=-4);K(810,mx(BUR,RY=.42,LY=.50,RZ=-.18,LZ=-.12,bend=-15,hp=-20),e='io',pitch=-20);K(880,mx(BUR,RY=.36,LY=.44,RZ=-.1,LZ=0,bend=-13,hp=-18),e='io',pitch=-26)
b.key(0,fly=0);b.key(m(346),fly=0);b.key(m(366),fly=.7,e='io');b.key(m(560),fly=.6);b.key(m(592),fly=0,e='io');b.key(m(728),fly=0);b.key(m(738),fly=.35,e='io')
hang=dict(AX=.06,AZ=.18,AY=-1,BX=.04,BZ=-.12,BY=-1);b.key(0,**{k:0 if k[1]!='Y' else -1 for k in hang});b.key(m(346),**{k:0 if k[1]!='Y' else -1 for k in hang});b.key(m(366),e='io',**hang);b.key(m(560),**hang)
b.key(m(728),**hang);b.key(m(740),AX=.10,AZ=-.42,AY=-.9,BX=.08,BZ=-.72,BY=-.7,e='hit');b.key(m(800),AX=.12,AZ=.10,AY=-1,BX=.10,BZ=-.22,BY=-.96,e='io')
stand(b,0,m(186),up(*B0),YB,.52,.34);stand(b,m(192),m(347),up(*B0),YB,.80,.62,5);stand(b,m(584),m(729),up(*B0),YB,.50,.30,6)
wave(b,'bend',1.6,64,0,0,m(180));wave(b,'bend',.8,17,0,m(395),m(440),6);wave(b,'twist',1.1,5.3,0,m(452),m(528),3);wave(b,'bend',1.3,58,1,m(600),m(690))

# ---------- the double ----------
c=Puppet('C','nixon','wayfarer',seed=1,**kw);K=lambda f,*a,**k:c.key(m(f),*a,**k);X=lambda f,q,z=0,**k:c.at(m(f),up(q[0],q[1],z),**k)
X(0,C0,yaw=YC);K(0,mx(IDLE,bend=6,hp=4));K(52,mx(IDLE,bend=10,hp=10,LY=-.86,LZ=.2),e='io');K(96,mx(IDLE,bend=-2,hp=-3),e='io')
A1=C0+np.array([-1.4,-1.1]);c.key(m(108),yaw=YC);c.key(m(150),yaw=YC+66,e='io');K(150,mx(IDLE,bend=2,hp=5),e='io');K(188,mx(IDLE,bend=2,hp=6),e='io')   # he lowers the staff and half turns away
c.key(m(192),yaw=YC+66);c.key(m(208),yaw=YC,e='out');K(196,mx(IDLE,bend=8,twist=-18,crouch=.4,hp=0),e='out');K(212,mx(GUARD,crouch=.55,bend=10),e='out')     # and whips round
K(258,mx(GUARD,crouch=.45,bend=8),e='io');K(300,mx(GUARD,crouch=.60,bend=11,LY=.10,LZ=.80),e='io');K(346,mx(GUARD,crouch=.55,bend=10),e='io');K(360,mx(GUARD,crouch=.80,bend=18,hp=10),e='out')
K(420,mx(GUARD,crouch=.72,bend=14,RZ=.80,LZ=.82,LY=.12),e='io');K(446,mx(GUARD,crouch=.80,bend=17,RZ=.86,LZ=.86,LY=.15),e='io');K(451,mx(GUARD,crouch=.95,bend=24,RZ=.74,LZ=.74),e='hit');K(494,mx(GUARD,crouch=1.0,bend=27,RZ=.66,LZ=.70),e='io')
A2=C0+W*3.4;A3=C0+W*4.6
X(447,C0);X(494,A2,e='in');K(500,mx(GUARD,crouch=.70,bend=-8,RX=.62,LX=.70,LZ=.30,RZ=.35,hp=-12),e='hit');X(504,A3,e='out');K(534,mx(GUARD,crouch=.50,bend=-3,RX=.55,LX=.60,LZ=.35,RZ=.40,hp=-4),e='io');K(560,mx(GUARD,crouch=.50,bend=-3,RX=.55,LX=.60,LZ=.35,RZ=.40,hp=-4),e='io');X(560,A3)
stand(c,0,m(112),up(*C0),YC,.95,.35);stand(c,m(150),m(193),up(*C0),YC+66,.95,.30,7)
def slide(f):f=float(f);u=np.interp(f,[m(447),m(470),m(494),m(504),M],[0,1.2,3.4,4.6,4.6]);return C0+W*u
for side,q in (('L',1),('R',-1)):pass
fa=np.arange(M);pl=np.array([foot(up(*slide(f)),YC,1.35,.95) for f in fa]);sl=lambda k:(lambda f:np.stack([np.interp(np.asarray(f,float),fa,pl[:,k,i]) for i in range(3)],-1))
c.plant(m(210),M-1,sl(0),sl(1),YC,6)
wave(c,'bend',1.4,70,1,0,m(190));wave(c,'bend',.9,46,0,m(230),m(440));wave(c,'twist',1.2,4.7,0,m(452),m(496),3)

# ---------- the real Nixon ----------
r=Puppet('F','nixon','wayfarer',seed=6,**kw);K=lambda f,*a,**k:r.key(m(f),*a,**k);X=lambda f,q,z=0,**k:r.at(m(f),up(q[0],q[1],z),**k)
YH=yw(H0,B0);LOW=mx(DRAW,crouch=1.05,bend=26,hp=-14,twist=-10,SX=.55,SY=.45,SZ=-.55,RY=-.35,RZ=.10,LY=-.55,LZ=.45)
X(0,H0,yaw=YH);K(0,LOW);K(150,mx(LOW,bend=29),e='io');K(330,mx(LOW,bend=25),e='io');K(524,mx(LOW,bend=30),e='io')
X(528,H0);X(541,[-23.4,35.0],1.9,e='in');X(556,[-31.0,29.6],1.2,e='lin',yaw=YR);X(574,R0,.0,e='out')          # low and quiet to her back
K(540,mx(FLY,bend=16),e='io');K(556,mx(FLY,bend=14),e='io');K(576,mx(DRAW,crouch=.95,bend=14),e='out')
r.key(0,fly=0);r.key(m(528),fly=0);r.key(m(540),fly=.5,e='io');r.key(m(562),fly=.5);r.key(m(574),fly=0,e='io')
K(604,mx(DRAW,crouch=.80,bend=9,twist=-26),e='io');K(646,mx(COIL,crouch=.72,bend=2),e='io');K(700,mx(COIL,crouch=.80,bend=1,twist=-38),e='io');K(719,mx(COIL,crouch=.92,twist=-46,bend=-4,SZ=-.72),e='io')
X(719,R0);X(728,R0+W*.9,e='in');K(724,mx(THRUST,crouch=.70,bend=8,twist=2,SY=.8,SZ=.35,RZ=.35,RX=.5,LZ=.2,slide=-.4),e='in');K(728,mx(THRUST,crouch=.62,bend=15),e='hit');K(752,mx(THRUST,crouch=.55,bend=10,twist=24),e='io');X(752,R0+W*.55,e='io');X(780,R0+W*.55)
K(776,mx(THRUST,crouch=.45,bend=8,twist=18,RY=-.05),e='io');K(818,mx(IDLE,bend=5,hp=4),e='io');K(868,mx(IDLE,bend=1,hp=-4),e='io');K(930,mx(IDLE,bend=-1,hp=-10),e='io');K(993,mx(IDLE,bend=0,hp=-13),e='io')
stand(r,0,m(527),up(*H0),YH,1.45,.9);stand(r,m(576),m(721),up(*R0),YR,1.35,.95,5);stand(r,m(728),m(790),up(*(R0+W*.7)),YR,1.30,1.15,4);stand(r,m(806),M-1,up(*(R0+W*.7)),YR,.98,.35,8)
r.key(m(790),x=up(*(R0+W*.7))[0],z=up(*(R0+W*.7))[2],e='io')
wave(r,'bend',1.2,66,2,0,m(520));wave(r,'bend',.7,40,0,m(650),m(700));wave(r,'bend',1.0,74,0,m(830),M+40)
for s in (b,c,r):s.solve()

# ---------- to the bodies of the spell battle ----------
BD=binding();MS=SP['meshes'];iX=np.linalg.inv(X4)
def world(s,j):
 q=np.zeros((M,4,4));q[:,:3,:3]=s.R[j];q[:,:3,3]=s.p[j];q[:,3,3]=1;return X4@q
rows=[(b,i,x) for i,x in enumerate(BD) if x[0]=='B']
order=[];mats=[]
wc={}
for i,x in enumerate(BD):
 for s in ((r,) if x[0]=='F' else (b,)):
  k=(s.id,x[1]);wc.setdefault(k,world(s,x[1]));order.append((s.id,i));mats.append(wc[k]@x[2])
for i,x in enumerate(BD):
 if x[0]=='F':k=('C',x[1]);wc.setdefault(k,world(c,x[1]));order.append(('C',i));mats.append(wc[k]@x[2])
mats=np.array(mats)                                  # mesh, motion picture, 4, 4
def quat(R):
 w=np.sqrt(max(0,1+R[0,0]+R[1,1]+R[2,2]))/2
 if w>.1:return np.array([w,(R[2,1]-R[1,2])/(4*w),(R[0,2]-R[2,0])/(4*w),(R[1,0]-R[0,1])/(4*w)])
 v,U=np.linalg.eigh(R+R.T);a=U[:,-1];return np.array([0,*a])
def rotm(q):
 w,x,y,z=q/np.linalg.norm(q);return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mid(A,B,w,piv=None):
 """between two poses of a mesh; piv = point of the mesh that moves on a straight line"""
 a,c_=quat(A[:3,:3]),quat(B[:3,:3]);c_=c_ if a@c_>=0 else -c_;q=np.eye(4);q[:3,:3]=rotm(a*(1-w)+c_*w)
 v=np.zeros(3) if piv is None else piv;q[:3,3]=(A[:3,:3]@v+A[:3,3])*(1-w)+(B[:3,:3]@v+B[:3,3])*w-q[:3,:3]@v;return q
BL=26                                                # the last pose of the battle flows into the first of the ending
for n,(w,i) in enumerate(order):
 if w=='F':continue
 A0=mat(1638,i);v=np.linalg.inv(BD[i][2])[:3,3]     # joint = pivot
 for f in range(BL):mats[n,f]=mid(A0,mats[n,f],float(sm(0,BL,f+1)),v)
# her staff leaves her hand at the blow and comes down standing in the yard
sn=[n for n,(w,i) in enumerate(order) if w=='B' and MS[i]['key']=='B.staff'][0];Lb=BD[order[sn][1]][2]
REL,LAND=HF+2,HF+44                                  # motion pictures
A0=mats[sn,REL]@np.linalg.inv(Lb);low=3.5
tilt=rot('x',np.array(7*D))@rot('z',np.array(-6*D));E0=np.eye(4);E0[:3,:3]=X4[:3,:3]@tilt@rot('y',np.array(40*D));E0[:3,3]=np.array([-47.6,11.9,G-1.15])+E0[:3,:3]@np.array([0,low,0])
ax=np.array([.45,.89,0]);ax/=np.linalg.norm(ax)
def about(a,t):a=a/np.linalg.norm(a);k=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*k+(1-np.cos(t))*k@k
for f in range(REL,M):
 u=min(1,(f-REL)/(LAND-REL));q=mid(A0,E0,u);q[:3,:3]=about(ax,-2*np.pi*2*(1-u))@q[:3,:3];q[2,3]+=4*9.5*u*(1-u)
 if f>LAND:t=(f-LAND)/30;q[:3,:3]=about(ax,.11*np.exp(-5*t)*np.sin(26*t))@q[:3,:3];q[:3,3]=E0[:3,3]+q[:3,:3]@np.array([0,-low,0])-E0[:3,:3]@np.array([0,-low,0])
 mats[sn,f]=q@Lb
# points the effects need
ix={(w,MS[i]['key']):n for n,(w,i) in enumerate(order)};last=SP['frames'][1638]
def carry(who,key,p,src=None):
 L=np.linalg.inv(mat(1638,[i for i,x in enumerate(MS) if x['key']==(src or key)][0]))@np.append(p,1.);return (mats[ix[(who,key)]]@L)[:,:3]
fk=lambda j:[x['key'] for x,y in zip(MS,BD) if y[0]=='F' and y[1]==j][0]
eyes={w:carry(w,fk('head'),last['eyes'][0]) for w in 'FC'};eyes['B']=carry('B','B.Head',last['eyes'][1])
hand={w:carry(w,fk('armR'),last['hands'][0]) for w in 'FC'};hand['B']=carry('B','B.RightHand',last['hands'][1])
top={w:carry(w,'F.staff',last['top']) for w in 'FC'};tipB,castB=carry('B','B.staff',last['tipB']),carry('B','B.staff',last['castB'])
feet={w:[carry(w,fk('legL'),last['feet'][0]),carry(w,fk('legR'),last['feet'][1])] for w in 'FC'};feet['B']=[carry('B','B.LeftFoot',last['feet'][2]),carry('B','B.RightFoot',last['feet'][3])]
chest={w:np.array([X4[:3,:3]@p for p in s.p['chest']]) for w,s in zip('BCF',(b,c,r))}

# ---------- camera (fight axes: x, y, height) ----------
def ray(cam):c_=np.array(cam).reshape(4,4);return c_[3,:3],-c_[2,:3]
e0,d0=ray(SP['frames'][1638]['cam']);e1,d1=ray(SP['frames'][1630]['cam']);aim=lambda e,d:e+d*((e[2]-47)/-d[2])
a0=aim(e0,d0);v0=np.concatenate([(e0-e1)/8,(a0-aim(e1,d1))/8,[(SP['frames'][1638]['angle']-SP['frames'][1630]['angle'])/8]])
def shot(f0,f1,rows,start=None,end=None):
 """smooth path through (picture, eye, aim, angle); start/end = speed per picture there"""
 t=np.array([q[0] for q in rows],float);y=np.array([[*q[1],*q[2],q[3]] for q in rows],float);n=len(t);d=np.zeros_like(y);h=np.diff(t);s_=np.diff(y,axis=0)/h[:,None]
 for i in range(1,n-1):d[i]=(s_[i-1]*h[i]+s_[i]*h[i-1])/(h[i-1]+h[i])
 d[0]=s_[0]*.6 if start is None else start;d[-1]=s_[-1]*.55 if end is None else end
 f=np.arange(f0,f1);i=np.clip(np.searchsorted(t,f,'right')-1,0,n-2);u=((f-t[i])/h[i])[:,None];H=h[i][:,None]
 return y[i]*(2*u**3-3*u**2+1)+d[i]*H*(u**3-2*u**2+u)+y[i+1]*(3*u**2-2*u**3)+d[i+1]*H*(u**3-u**2)
S=[]
S.append((0,447,shot(0,447,[(-1,e0,a0,SP['frames'][1638]['angle']),(32,(52,14,141),(-48,12,47),63),(68,(12,-14,106),(-50,12,47),56),(98,(-22,-28,79),(-51.5,12,47.5),50),(126,(-46,-28,64.5),(-52,12,48),48),(160,(-59,-22.5,60),(-52,12,48.2),47),(190,(-64,-18.5,58.4),(-52,12.2,48.4),46),
 (202,(-67.5,-21,60),(-51.8,12.4,49),53),(240,(-68.5,-14.5,55.6),(-50.8,13.2,49),48),(300,(-68.2,-10.4,53),(-50.2,13.8,48.8),45),(340,(-67.2,-9,52.4),(-50,14,49),43),
 (358,(-70,-15,58),(-49,14,53),55),(392,(-73,-19,60),(-49,14,56),61),(420,(-69.5,-14,56.4),(-49.5,13.6,52.4),55),(446,(-66.4,-9.8,53.4),(-50,13.4,49.8),46)],start=v0)))
S.append((447,497,shot(447,497,[(447,(-66.6,-10.2,53.6),(-50.5,13,49.6),47),(455,(-73,-19,59),(-51.8,11.3,49.2),58),(474,(-76.5,-23,62),(-53.5,9.5,49),60),(497,(-73.5,-24,60.5),(-54.5,8.5,48.6),55)])))
S.append((497,536,shot(497,536,[(497,(-27.5,23.5,67),(-57,7,48.5),52),(507,(-23.5,23.0,73),(-62,3,49.5),60),(536,(-21.5,24.5,76),(-65,1,49),58)])))
S.append((536,578,shot(536,578,[(536,(-42.6,8.8,50.2),(-61.6,3.8,48.6),50),(547,(-44.6,7.8,49.8),(-61.6,3.8,48.6),46),(556,(-41.6,9.6,51.4),(-61.4,3.9,49.6),52),(578,(-40.2,9.0,52.4),(-61.2,4.1,50.4),53)])))
S.append((578,728,shot(578,728,[(578,(-62.5,3.4,49.4),(-46.2,17,48.6),45),(604,(-60.2,2.6,50.6),(-46,17,48.6),44),(619,(-58.2,-0.6,52.6),(-45,18,48.6),44),(634,(-54.0,-5.0,52.6),(-43.0,19.8,48.6),48),(660,(-41.5,-9.5,54.2),(-41.0,21.4,48.2),56),(682,(-24.0,-3.0,56.0),(-40.7,21.8,47.8),64),(700,(-18.6,16.8,55.4),(-41.0,22.8,47.8),64),(713,(-19.8,26.4,54.0),(-42.6,21.4,48.0),58),(727,(-26.0,31.2,52.4),(-44,18.6,48.4),48)])))
S.append((728,748,shot(728,748,[(728,(-26.0,31.4,52.6),(-44,18.6,48.4),49),(738,(-18.5,38.5,59),(-49.5,14,49),60),(748,(-17,40.5,61),(-53,11,49.6),60)])))
S.append((748,N,shot(748,N,[(748,(-46.0,-12.0,57.0),(-55.8,8.8,51.0),52),(772,(-50.0,-15.5,57.2),(-59.4,5.6,51.8),48),(806,(-55.0,-16.8,57.0),(-59.6,5.2,52.6),46),(840,(-55.6,-16.4,56.4),(-56.8,6.6,54.0),49),(884,(-49.6,-13.6,55.6),(-47.4,13.0,54.6),56),(936,(-42.5,-8.6,54.0),(-43.0,18.0,56.4),60),(1050,(-38.2,-13.6,52.4),(-42.2,22.0,60.6),64)])))
CAM=np.zeros((N,7))
for a,z,q in S:CAM[a:z]=q
hold=np.zeros(N,int);hold[HF+1:HF+HN+1]=1
CAM[HF:HF+HN+1]=CAM[HF]                              # the held pictures stand still
CAM[HF+HN:748]=shot(HF+HN,748,[(HF+HN,CAM[HF][:3],CAM[HF][3:6],CAM[HF][6]),(740,(-18.5,38.5,59),(-49.5,14,49),60),(748,(-17,40.5,61),(-53,11,49.6),60)])
rj=np.random.default_rng(4)
def jolt(*hits):
 """short shake after a hit, dies out"""
 for f,k,life in hits:
  for i,t in enumerate(range(f,min(N,f+life))):
   a=k*(1-i/life)**2;CAM[t,3:6]+=a*np.array([np.sin(i*2.1+f),np.cos(i*2.7+f*.3),np.sin(i*3.3+1)])*.55;CAM[t,:3]+=a*np.array([np.cos(i*1.7),np.sin(i*2.3+f),np.cos(i*2.9)])*.16
jolt((193,.7,12),(348,.8,14),(447,1.3,16),(497,1.8,22),(520,.7,16),(547,.7,12),(HF+HN,1.8,16),(748,.5,10))
for i in range(452,496):CAM[i,3:6]+=.12*np.array([np.sin(i*2.3),np.cos(i*1.9),np.sin(i*2.9)])
def look(e,a):
 k=e-a;k=k/np.linalg.norm(k);x=np.cross([0,0,1],k);x/=np.linalg.norm(x);y=np.cross(k,x);q=np.eye(4);q[:3,0],q[:3,1],q[:3,2],q[:3,3]=x,y,k,e;return q
VW=np.array([look(q[:3],q[3:6]) for q in CAM])
pf=mo(np.arange(N))
def seen(f,p):
 q=np.linalg.inv(VW[f])@np.append(p,1.);t=np.tan(np.radians(CAM[f,6])/2);return np.array([q[0]/(-q[2]*t*9/16),q[1]/(-q[2]*t),-q[2]])
VIS={'B':np.zeros(N),'C':np.zeros(N),'F':np.zeros(N)}   # 0 = whole, 1 = gone
f_=np.arange(N);VIS['C']=np.clip((f_-544)/8,0,1);VIS['B']=np.clip((f_-742)/112,0,1);VIS['F']=np.where(f_<500,1.,0.)   # the real one is not shown before the trick
def write():
 bin0=np.fromfile(A/'Work'/'SP4.bin','u1',SP['frames'][0]['p']).tobytes();meshes=[{**MS[i],'key':(w+MS[i]['key'][1:])} for w,i in order]
 R=lambda p:np.round(np.asarray(p,float),4).tolist();out=[];base=len(bin0);blob=mats[:,pf].transpose(1,0,3,2).astype('<f4')     # picture, mesh, columns
 for f in range(N):
  q=pf[f];w='C' if f<560 else 'F'                      # the Nixon the effects follow: first the double, then the real one
  d=(tipB[q]-castB[q]);d/=np.linalg.norm(d)
  out.append(dict(cam=np.round(VW[f].T.ravel(),6).tolist(),angle=round(float(CAM[f,6]),4),fr=f,p=base+f*64*len(order),hands=[R(hand[w][q]),R(hand['B'][q])],eyes=[R(eyes[w][q]),R(eyes['B'][q])],feet=[R(p[q]) for p in feet[w]+feet['B']],top=R(top[w][q]),castB=R(castB[q]),tipB=R(tipB[q]),staffB=R(d),gripB=1. if q<REL else 0.,
   real=dict(eye=R(eyes['F'][q]),hand=R(hand['F'][q]),top=R(top['F'][q]),chest=R(chest['F'][q])),double=dict(eye=R(eyes['C'][q]),hand=R(hand['C'][q]),top=R(top['C'][q]),chest=R(chest['C'][q])),chestB=R(chest['B'][q]),gone=[round(float(VIS[k][f]),4) for k in 'FCB']))
 (A/'Work'/'EN1.bin').write_bytes(bin0+blob.tobytes())
 (A/'Work'/'EN1.json').write_text(json.dumps({**{k:v for k,v in SP.items() if k not in('meshes','frames')},'end':N-1,'id':'EN1','from':'SP4 v04','meshes':meshes,'frames':out}))
 rootq=lambda w:[R(chest[w][q]+[0,0,.45]) for q in pf]
 json.dump(dict(music=113.05,clock0=52.9,marks=[[round(f/30/(60/145),3),f] for f in (0,193,348,447,497,547,646,728,993)],T=[round(i/30,5) for i in range(N)],hold=hold.tolist()),open(A/'Work'/'EN1-time.json','w'))
 tall=json.loads((A/'Work'/'SP4-tall.json').read_text());C2=rootq('C');F2=rootq('F')
 json.dump(dict(topple={**tall['topple'],'frame':tall['topple']['frame']-1639},T=[round(i/30,5) for i in range(N)],frames=[dict(haze=514.8,cam=o['cam'],angle=o['angle']) for o in out],F=[C2[i] if i<560 else F2[i] for i in range(N)],B=rootq('B'),real=F2),open(A/'Work'/'EN1-tall.json','w'))
def dust(n=1900):
 """points of femme's body with the picture in which the shader lets each of them go (same pattern as in endfilm.mjs)"""
 rg=np.random.default_rng(7);raw=np.fromfile(A/'Work'/'SP4.bin','u1',SP['frames'][0]['p']);V=[]
 for k,(w,i) in enumerate(order):
  if w!='B' or 'staff' in MS[i]['key']:continue
  v=np.frombuffer(raw,'<f4',MS[i]['count']*3,MS[i]['p']).reshape(-1,3);t=v[rg.integers(0,len(v),90)];u=v[rg.integers(0,len(v),90)];V.append((k,t))
 out=[];per=n//len(V)+1
 for k,v in V:
  pt=v[rg.integers(0,len(v),per)]+rg.normal(0,.10,(per,3));left=np.ones(per,bool)
  for f in range(743,856):
   q=pf[f];w=(mats[k,q]@np.c_[pt,np.ones(per)].T).T[:,:3];d=w-chest['B'][q];sn=.5+.25*(np.sin(d[:,0]*3.7+1.3*np.sin(d[:,1]*4.1))+np.sin(d[:,2]*4.3+1.7*np.sin(d[:,0]*2.9+d[:,1]*3.1)))
   go=left&(.62*np.minimum(1,np.linalg.norm(d,axis=1)/4.2)+.38*sn-VIS['B'][f]*1.06<0)
   for j in np.where(go)[0]:out.append([f,*[round(float(x),3) for x in w[j]],*[round(float(x),2) for x in d[j]]])
   left&=~go
 json.dump(out,open(A/'Work'/'EN1-dust.json','w'));print('dust',len(out),'first',min(o[0] for o in out),'last',max(o[0] for o in out))
if __name__=='__main__':
 for w,s in zip('BCF',(b,c,r)):print(w,'jumps',str(cuts(s))[:120],'| spins',str(spins(s))[:160])
 g=np.load(A/'Work'/'EN1-ground.npz');occ,Og,Cg=g['occ'],g['O'],float(g['C'])
 def solid(p):
  k=np.floor((np.asarray(p)-Og)/Cg).astype(int);ok=((k>=0)&(k<occ.shape)).all(-1);k=np.clip(k,0,np.array(occ.shape)-1);return occ[k[...,0],k[...,1],k[...,2]]&ok
 def blocked(e,p):n=int(np.linalg.norm(p-e)/.4);u=np.linspace(0,.96,n)[:,None];return bool(solid(e+(p-e)*u).any())
 near=[f for f in range(N) if solid(CAM[f,:3]+np.array([[x,y,z] for x in(-1.5,0,1.5) for y in(-1.5,0,1.5) for z in(-1.2,0,1.2)])).any()]
 print('camera in stone',near[:3],near[-3:],len(near))
 A_={'B':lambda q:[eyes['B'][q]+[0,0,.9],feet['B'][0][q],feet['B'][1][q],chest['B'][q]],'C':lambda q:[eyes['C'][q]+[0,0,.9],feet['C'][0][q],feet['C'][1][q],chest['C'][q]],'F':lambda q:[eyes['F'][q]+[0,0,.9],feet['F'][0][q],feet['F'][1][q],chest['F'][q]]}
 bad={};tab=[]
 for f in range(N):
  q=pf[f];row=[f]
  for w in 'BCF':
   if VIS[w][f]>=1:row.append('-');continue
   P=np.array(A_[w](q));sc=np.array([seen(f,p) for p in P]);inn=(np.abs(sc[:,:2])<.97).all() and (sc[:,2]>0).all();sh=float(sc[0,1]-min(sc[1,1],sc[2,1]))/2;bl=sum(blocked(CAM[f,:3],p) for p in P)
   row.append((round(float(sc[3,0]),2),round(float(sc[3,1]),2),round(sh,2),'in' if inn else 'OUT',bl))
   if (inn and sh>.45) or (w!='F' and not inn):bad.setdefault((w,'big' if inn else 'out'),[]).append(f)
   if bl>=2 and inn:bad.setdefault((w,'hidden'),[]).append(f)
  tab.append(row)
 rg=lambda v:[(a[0],a[-1]) for a in np.split(np.array(v),np.where(np.diff(v)>3)[0]+1)]
 print({str(k):[(int(a),int(z)) for a,z in rg(v)] for k,v in bad.items()})
 mv=np.linalg.norm(np.diff(CAM[:,:3],axis=0),axis=1);an=[np.degrees(np.arccos(np.clip(VW[i][:3,2]@VW[i+1][:3,2],-1,1))) for i in range(N-1)];cutf=[447,497,536,578,748]
 st=[i for i in range(N-1) if mv[i]<.035 and an[i]<.05 and not hold[i+1]];print('nearly still',len(st),[ (int(a),int(z)) for a,z in rg(st)] if st else '','fastest turn',sorted([(round(a,1),i) for i,a in enumerate(an) if i+1 not in cutf])[-3:],'fastest',sorted([(round(float(a),1),i) for i,a in enumerate(mv) if i+1 not in cutf])[-3:])
 if 'tab' in sys.argv:
  for t in tab[::int(sys.argv[2])]:print(t)
 if 'write' in sys.argv:write();dust();print('written')
