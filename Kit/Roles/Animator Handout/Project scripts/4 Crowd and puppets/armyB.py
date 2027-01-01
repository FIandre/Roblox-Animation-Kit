# The six golems in the castle world: they march out of the east gate road (1040-1205), the last one leaves the column and strikes the house
# (1200, 1226), the others turn round, and from 1262 all bow on one knee before the Demon Queen. python armyB.py -> Work/IN2-golem.bin/.json
# Seven stone parts each (the fight's golem). Blender axes (x, -z, y), front of a golem = +y. Per picture x golem x part: pos xyz + quat xyzw (float32).
import numpy as np, json
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work';S=.62;F0,F1=1034,1352
J=np.array([(4.5,.5,13),(-4.5,.5,13),(0,0,16),(0,0,21),(0,2,31),(11,0,31),(-11,0,31)])*S;L=13*S;rad=np.radians
PARTS='legR legL waist body head armR armL'.split();FC=[(x,y) for x in (-1.86,1.86) for y in (-1.55,1.55)]
def gz(x,y):return -1.45 if -317.1<=-y<=-298.9 else -1.61             # road and grass (measured with groundB.py)
def qx(a):a=rad(a)/2;return np.array([np.sin(a),0,0,np.cos(a)])
def qy(a):a=rad(a)/2;return np.array([0,np.sin(a),0,np.cos(a)])
def qz(a):a=rad(a)/2;return np.array([0,0,np.sin(a),np.cos(a)])
def mul(a,b):
 x,y,z,w=a;X,Y,Z,W=b;return np.array([w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z])
def rot(q,v):
 u=q[:3];v=np.asarray(v,float);t=2*np.cross(u,v);return v+q[3]*t+np.cross(u,t)
def E(p,r=0,y=0):return mul(mul(qz(y),qy(r)),qx(p))                 # pitch (+ = lift an arm forward / lean back), roll, yaw
ss=lambda u:(lambda u:u*u*(3-2*u))(np.clip(u,0,1))
fwd=lambda h:np.array([-np.sin(rad(h)),np.cos(rad(h))]);side=lambda h:np.array([np.cos(rad(h)),np.sin(rad(h))])
# acts: rows (picture, armR p r, armL p r, body p r y, head p r y, sink, knee); a row may carry an ease: 'in' (slow start, hits hard) as last item
def ip(rows,t):
 if t<=rows[0][0]:return np.array(rows[0][1:13],float)
 if t>=rows[-1][0]:return np.array(rows[-1][1:13],float)
 i=max(k for k in range(len(rows)) if rows[k][0]<=t);a,b=np.array(rows[i][1:13],float),np.array(rows[i+1][1:13],float);u=(t-rows[i][0])/(rows[i+1][0]-rows[i][0])
 return a+(b-a)*(u**2.2 if len(rows[i+1])>13 else ss(u))
SW=2.79
class Golem:
 def __init__(s,x,y,h,ph):
  s.ph=ph;s.h=h;s.p=np.array([x,y],float);s.f=[[(-1e9,-1e9,s.p+side(h)*SW*k,h)] for k in (1,-1)];s.path=[(-1e9,x,y,h)];s.go=[];s.mem={};s.cross=0;s.acts=[(0,)+(0,)*12];s.k=0
 def step(s,t0,t1,p,h,foot=None,at=None,w=SW):
  # one step: the body arrives at p with heading h, the moving foot lands beside it (or at `at`)
  k=s.k if foot is None else foot;q=np.array(p)+side(h)*w*(1 if k==0 else -1) if at is None else np.array(at,float)
  s.mem={};s.f[k].append((t0+(t1-t0)*.10,t1,q,h));s.path+=[(t0,*s.p,s.h),(t1,*p,h)];s.p=np.array(p,float);s.h=h;s.k=1-k;s.go.append((t0,t1));return t1
 def walk(s,t,n,st,T,h=None,last=True,bend=None):                    # bend = degrees to the left of the start heading, step by step
  h0=s.h;h=h0 if h is None else h
  for i in range(n):
   hh=h0+(h-h0)*ss((i+1)/n)+(bend[i] if bend else 0);q=s.p+fwd(hh)*st;t=s.step(t,t+T,q,hh,at=q+side(hh)*SW*(1-2*s.k)+fwd(hh)*st/2)   # the foot lands half a step ahead of the body
  return s.step(t,t+T*.9,s.p+fwd(s.h)*st/2,s.h) if last else t             # close the stance
 def foot(s,k,t):
  c=s.f[k][0]
  for a in s.f[k][1:]:
   if t>=a[1]:c=a
   elif t>a[0]:
    u=(t-a[0])/(a[1]-a[0]);e=ss(u)*.5+u*u*.5;D=np.hypot(*(a[2]-c[2]));lift=(1.2+.13*min(D,7))*np.sin(np.pi*u**.85)
    g0,g1=gz(*c[2]),gz(*a[2]);return c[2]+(a[2]-c[2])*e,max(g0,g1)*(1-abs(2*u-1))+(g0 if u<.5 else g1)*abs(2*u-1)+lift,c[3]+(a[3]-c[3])*e,lift
   else:break
  return c[2],s.gf(c),c[3],0.
 def gf(s,c):
  a=c[3];return max(gz(*(c[2]+side(a)*x+fwd(a)*y)) for x,y in FC)
 def centre(s,t):
  # the body moves in heaves: fast while a foot swings, slow when it lands
  u=np.arange(t-9,t+9.5);w=np.exp(-.5*((u-t)/3.2)**2);w/=w.sum();o=np.zeros(3)
  for q,g in zip(u,w):
   a=s.path[0];r=np.array(a[1:])
   for b in s.path[1:]:
    if q>=b[0]:r=np.array(b[1:]);a=b
    else:
     if b[0]>a[0]>-1e8:v=(q-a[0])/(b[0]-a[0]);r=np.array(a[1:])+(np.array(b[1:])-np.array(a[1:]))*(.5*ss(v)+.5*v)
     break
   o+=g*r
  return o
 def moving(s,t):return max([ss((t-a+7)/10)*(1-ss((t-b)/12)) for a,b in s.go] or [0.])
 def base(s,t):
  # how high the stiff legs let the body ride at this moment: over the standing foot like over a stilt, low when both feet are apart
  if t in s.mem:return s.mem[t]
  c=s.centre(t);h=c[2];go=s.moving(t);fr=[s.foot(k,t) for k in (0,1)];lf=(fr[1][3]-fr[0][3])/2.1
  xy=c[:2]+side(h)*1.05*lf*go;zz=[]
  for k in (0,1):
   p,g,_,l=fr[k];v=p-(xy+rot(qz(h),J[k]-J[2])[:2]);zz.append(g+np.sqrt(max(L*L-min(v@v,L*L*.8),0))+1.86+l*.9)
  s.mem[t]=(xy,min(zz));return s.mem[t]
 def at(s,t):
  c=s.centre(t);h=c[2];go=s.moving(t);fr=[s.foot(k,t) for k in (0,1)];late=[s.foot(k,t-5) for k in (0,1)]
  a=ip(s.acts,t);R,Lf,B,Hd,sk,kn=a[0:2],a[2:4],a[4:7],a[7:10],a[10],a[11]
  lf=(fr[1][3]-fr[0][3])/2.1;ll=(late[1][3]-late[0][3])/2.1          # > 0: the left foot is in the air, weight on the right
  d=(fr[0][0]-fr[1][0])@fwd(h);dl=(late[0][0]-late[1][0])@fwd(h);d=np.clip(d,-7,7);dl=np.clip(dl,-7,7);w_=1-kn
  land=0.
  for k in (0,1):
   for x in s.f[k][1:]:
    if 0<=t-x[1]<20:land+=np.exp(-(t-x[1])/5.)*np.sin(min(1,(t-x[1]+1)/3.5)*np.pi/2)
  land*=go;br=np.sin(t/17.+s.ph);nod=np.sin(t/41.+s.ph*2.3)
  qh=qz(h);qw=mul(qh,E(-2.5*go-2.2*land,2.4*lf*go,-2.3*d*go*w_));xy=s.base(t)[0]
  W_=[np.exp(-.5*(i/2.4)**2) for i in range(-6,7)];z=sum(q*s.base(t+i)[1] for q,i in zip(W_,range(-6,7)))/sum(W_)
  top=16*S-1.53;z=top-2.1*np.tanh((top-z)/2.1);z=z*(1-kn)+(top-3.95)*kn-.42*land-sk+.05*br*(1-go)-.05
  w=np.array([*xy,z]);out=np.zeros((7,7));hp=lambda j,par,Jp,q:rot(q,J[j]-J[Jp])+par
  out[2]=[*w,*qw]
  qb=mul(qw,E(-B[0]-2.*go-2.4*land+.9*br*(1-.4*go),B[1]-2.2*ll*go,B[2]+4.0*dl*go*w_));pb=hp(3,w,2,qw);out[3]=[*pb,*qb]
  qd=mul(qb,E(-Hd[0]+2.5*go+3.6*land-.6*br,Hd[1]+1.2*ll*go,Hd[2]-1.5*dl*go*w_+5.5*nod*go));out[4]=[*hp(4,pb,3,qb),*qd]
  sw=4.6*dl*go*w_
  out[5]=[*hp(5,pb,3,qb),*mul(qb,E(R[0]-sw+1.6*br-3*land,-R[1]-2.5,50*kn*(s.cross==0)))];out[6]=[*hp(6,pb,3,qb),*mul(qb,E(Lf[0]+sw-1.6*br-3*land,Lf[1]+2.5,-50*kn*(s.cross==1)))]
  for k in (0,1):
   p,g,yw,_=fr[k];h_=hp(k,w,2,qw);v=np.array([p[0],p[1],g])-h_;v/=np.linalg.norm(v);m=rot(qz(-yw),v)
   pt=np.degrees(np.arctan2(m[1],-m[2]));rl=np.degrees(np.arcsin(np.clip(m[0],-1,1)));q=mul(qz(yw),mul(qx(pt),qy(-rl)))
   cor=min(rot(q,(x,y,-L))[2] for x,y in FC);bot=rot(q,(0,0,-L));out[k]=[p[0]-bot[0],p[1]-bot[1],g-cor,*q]
  return out
def head(x,y,X,Y):return np.degrees(np.arctan2(-(X-x),Y-y))
near_=lambda a,b:a+(b-a+180)%360-180                                 # the turn from a to b the short way
QUEEN=(603.,302.)                                                    # her place, seen from above (Blender x, y)
N=(0.,)*12;E_=-90.
def fist(g,t,arm):
 # arm pitch that puts the fist on the ground in front of the kneeling golem
 lo,hi=8.,80.
 for _ in range(30):
  m=(lo+hi)/2;row=list(ip(g.acts,t));row[0 if arm==0 else 2]=m;keep=g.acts;g.acts=[(t,)+tuple(row)];o=g.at(t);g.acts=keep;q=o[5+arm];low=min((q[:3]+rot(q[3:],(x,y,-17.05)))[2] for x in (-1.24,1.24) for y in (-1.86,1.86))
  p=q[:3]+rot(q[3:],(0,0,-17.05));lo,hi=(m,hi) if low<s_ground(p)+.02 else (lo,m)
 return hi
def s_ground(p):return gz(p[0],p[1])
def s_cross(g,k):g.cross=k                                          # this arm lies across the raised knee
def kneel(g,t,dur,front,arm,look,bow):
 # from standing: a long slow step forward with `front`, the other foot stays behind and the body sinks onto that knee; one fist on the ground
 h=g.h;p=g.p+fwd(h)*3.0;g.step(t,t+dur,p,h,foot=front,at=g.p+side(h)*SW*(1 if front==0 else -1)+fwd(h)*4.6)
 b=ip(g.acts,g.acts[-1][0]);a=[0]*12;a[2-2*arm]=82;a[3-2*arm]=0;s_cross(g,1-arm);a[2*arm+1]=4;a[4]=27;a[5]=-3 if arm else 3;a[6]=5 if arm else -5;a[7]=bow;a[9]=look;a[11]=1.
 end=t+dur+9;g.acts+=[(t,)+tuple(b),(end,)+tuple(a)];a[2*arm]=fist(g,end+40,arm);g.acts[-1]=(end,)+tuple(a)
 a2=list(a);a2[7]=bow+5;g.acts+=[(end+22,)+tuple(a2)];g.knee=(t,end)
#            start x at 1040, lane z, x where he stops, foot first, turn at, kneel at, dir of the turn
COL=[(658.5,-311.6,714.6,0, 9.,1218,1277,-1),(642.4,-304.4,699.4,1,3.,1214,1273,1),(626.6,-311.8,683.6,0,14.,1211,1270,-1),(611.4,-304.2,668.8,1,7.,1208,1266,1),(595.6,-311.4,624.5,0,17.,1205,1262,-1)]
BEND=(0,0,6,18,30,36,36,33,26)                                       # the fifth one falls behind and steps off the road to the north, so the house stays in sight
G=[]
for i,(x,z,X_,first,off,tt,tk,sg) in enumerate(COL):
 t0=1040-off-20;n=9;T=(tt-t0)/(n+.9);st=(X_-x)/(n+.5-(1040-t0)/T);v=st/T;g=Golem(x-v*(1040-t0),-z,E_,ph=1.3*i+.4);g.k=first;t=g.walk(t0,n,st*(1.09 if i==4 else 1),T,bend=BEND if i==4 else None)
 look=[N]                                                            # the crash of the house: the heads go round first, then the whole body
 X,Y=g.p;to=head(X,Y,*QUEEN);to=E_+(((to-E_)*sg)%360)*sg;a=max(t,tt)-3
 g.acts=[(t0,)+N,(1201+i%3,)+N,(1210+2*i,)+(6,0,6,0,-2,0,9*sg,2,0,26*sg,0,0),(a+6,)+(8,-2,8,-2,2,0,12*sg,0,0,22*sg,.1,0),(a+44,)+(6,-2,6,-2,1,0,4*sg,-4,0,3*sg,0,0)]
 n=3;Tt=14.2;b=a+3;h0=g.h
 for q in range(n):b=g.step(b,b+Tt,g.p,h0+(to-h0)*(q+1)/n,foot=(0 if sg<0 else 1) if q%2==0 else (1 if sg<0 else 0))
 b=g.step(b,b+Tt*.9,g.p,to,foot=(1 if sg<0 else 0) if n%2 else (0 if sg<0 else 1));g.turned=b
 up=min(34,np.degrees(np.arctan2(58-18,np.hypot(X-QUEEN[0],Y-QUEEN[1]))));g.acts+=[(max(b,a+50),)+(4,4,4,4,-4,0,0,-up*.8,0,0,0,0)]
 kneel(g,max(b+2,tk),19,1-i%2,i%2,0,24);G.append(g)
# the last one: out of the column, to the house, blow at 1200 (right arm from high above, whole body behind it), sweep at 1226 (left arm)
g=Golem(570.4,305.6,E_,5.1);g.k=0;t=1006.
for dx,dz,h,T in ((2.6,0,-90,20),(5.0,0,-90,20),(5.2,.2,-93,20.5),(5.0,1.0,-110,21),(3.4,2.6,-140,21),(1.2,3.2,-168,21.5),(0,1.6,-180,21)):
 q=np.array([g.p[0]+dx,g.p[1]-dz]);t=g.step(t,t+T,q,h,at=q+side(h)*SW*(1-2*g.k)+np.array([dx,-dz])*.45)
t=g.step(t,t+16,g.p,-180.,w=3.3);print('breaker stands',round(t),'at',np.round([g.p[0],-g.p[1]],1))
P=g.p.copy();R_=P+side(-180)*3.3;L_=P-side(-180)*3.3;f=fwd(-180)
g.step(1168,1184,P-f*1.5,-180.,foot=0,at=R_-f*4.4)                    # right foot back, the weight goes onto it
g.step(1192.5,1200,P+f*1.9,-180.,foot=0,at=R_+f*3.4)                  # and forward into the blow
g.step(1211,1225,P+f*2.2,-180.,foot=1,at=L_+f*4.2)                    # second step into the sweep
g.acts=[(1026,)+N,(1118,)+N,(1150,)+(8,5,8,5,-2,0,0,-7,0,0,0,0),(1165,)+(10,6,10,6,-3,0,0,-9,0,0,0,0),
 (1184,)+(112,10,26,16,-9,0,-15,-6,0,10,.15,0),(1191,)+(156,9,38,20,-17,0,-23,-13,0,15,.35,0),(1194.5,)+(163,9,40,21,-19,0,-25,-14,0,16,.45,0),
 (1200,)+(112,2,8,14,17,0,13,9,0,-8,.55,0,'in'),(1204,)+(74,0,-6,16,28,0,20,12,0,-10,1.0,0),(1210,)+(64,2,6,24,26,0,17,8,0,-8,.9,0),
 (1217,)+(38,8,52,56,8,0,-16,0,0,6,.3,0),(1221.5,)+(30,10,72,68,1,0,-29,-3,0,14,.25,0),(1226,)+(10,14,92,4,14,0,16,5,0,-8,.7,0,'in'),(1231,)+(2,16,84,-26,17,0,35,6,0,-18,.8,0),(1238,)+(4,14,54,-22,13,0,31,4,0,-16,.6,0)]
to=-180+(head(*(P+f*2.2),QUEEN[0]+9,QUEEN[1]+2)+180)%360                # he turns left, toward the open side of her place
q=P+f*2.2;b=1234.
g.acts+=[(1246,)+(10,10,20,6,2,0,22,-12,0,26,.1,0)]
for i,u in enumerate((.36,.7,1.)):
 q=q-f*1.6;b=g.step(b,b+11.5,q,-180+(to+180)*u,foot=1-i%2)
b=g.step(b,b+9.5,q,to,foot=0);g.acts+=[(1259,)+(6,8,8,8,-7,0,8,-30,0,8,0,0),(1269,)+(4,6,4,6,-10,0,2,-36,0,2,0,0),(1278,)+(4,6,4,6,-10,0,2,-36,0,2,0,0)]
kneel(g,1280,20,1,0,0,24);G.append(g);print('breaker turned',round(b),'heading',round(to,1),'at',np.round([q[0],-q[1]],1))
if __name__=='__main__':
 A=np.array([[g.at(f) for g in G] for f in range(F0,F1+1)])
 # no hand goes into the ground: the arm is lifted by the few degrees it needs (forward or back, the way it already hangs), smoothly
 HC=np.array([(x,y,-17.05) for x in (-1.24,1.24) for y in (-1.86,1.86)]);low=lambda q:min(p[2]-gz(p[0],p[1]) for p in (q[:3]+rot(q[3:],c) for c in HC))
 for gi in range(6):
  for k in (5,6):
   need=np.zeros(len(A))
   for i in range(len(A)):
    q=A[i,gi,k]
    if low(q)>=-.02:continue
    sg=1 if rot(q[3:],(0,0,-1))@np.array([*fwd(np.degrees(2*np.arctan2(A[i,gi,2,5],A[i,gi,2,6]))),0])>=0 else -1
    for a in np.arange(.5,40,.5):
     if low(np.concatenate([q[:3],mul(q[3:],qx(a*sg))]))>=-.02:break
    need[i]=a*sg
   w=np.exp(-.5*(np.arange(-8,9)/3.)**2);pos=np.array([max(need[max(0,i-3):i+4].max(),0) for i in range(len(A))]);neg=np.array([min(need[max(0,i-3):i+4].min(),0) for i in range(len(A))]);d=np.convolve(np.pad(pos+neg,8,mode='edge'),w/w.sum(),'valid')
   if abs(need).max()>0:print('hand',gi,PARTS[k],'pictures in the ground',int((need!=0).sum()),'first',int(np.nonzero(need)[0][0])+F0,'lift max %.1f deg'%abs(need).max(),'both ways' if pos.max()>0 and neg.min()<0 else '')
   for i in range(len(A)):A[i,gi,k,3:]=mul(A[i,gi,k,3:],qx(d[i]))
 for g in range(6):
  for j in range(7):
   for i in range(1,len(A)):
    if A[i,g,j,3:]@A[i-1,g,j,3:]<0:A[i,g,j,3:]*=-1
 A.astype('<f4').tofile(W/'IN2-golem.bin');st=lambda p:[round(float(p[0]),2),round(float(p[2]),2),round(float(-p[1]),2)]
 falls=sorted([round(x[1],1),gi,*[round(float(v),2) for v in (x[2][0],s_ground(x[2]),-x[2][1])]] for gi,g in enumerate(G) for k in (0,1) for x in g.f[k][1:] if x[1]<=F1)
 hand=lambda f,gi,k:st(A[f-F0,gi,5+k,:3]+rot(A[f-F0,gi,5+k,3:],(0,0,-17)))
 key={str(f):[{'waist':st(A[f-F0,gi,2,:3]),'heading_east0_north90':round(float(np.degrees(np.arctan2(*(rot(A[f-F0,gi,2,3:],(0,1,0))[[1,0]])))),0),'handR':hand(f,gi,0),'handL':hand(f,gi,1)} for gi in range(6)] for f in (1040,1064,1090,1120,1160,1190,1200,1206,1226,1240,1262,1300,1345)}
 json.dump({'f0':F0,'n':len(A),'golems':6,'parts':PARTS,'breaker':5,'axes':'Blender (x, -z, y); pos xyz + quat xyzw','steps':falls,'key':key},open(W/'IN2-golem.json','w'))
 # ---- checks
 for gi,g in enumerate(G):
  slide=pen=air=0.
  for k in (0,1):
   pr=None
   for f in range(F0,F1+1):
    p,l,y,lift=g.foot(k,f);o=A[f-F0,gi,k];bt=o[:3]+rot(o[3:],(0,0,-L));cz=[(o[:3]+rot(o[3:],(x,yy,-L))) for x,yy in FC];lo=min(cz,key=lambda c:c[2]);e=lo[2]-gz(lo[0],lo[1])
    if lift==0:
     if pr is not None:slide=max(slide,np.hypot(*(bt[:2]-pr)))
     pr=bt[:2];air=max(air,e);pen=min(pen,min(c[2]-gz(c[0],c[1]) for c in cz))
    else:pr=None;pen=min(pen,e)
  sh=max(abs(np.linalg.norm(A[i,gi,k,:3]-(A[i,gi,2,:3]+rot(A[i,gi,2,3:],J[k]-J[2])))) for i in range(len(A)) for k in (0,1));sp=np.linalg.norm(np.diff(A[:,gi,2,:3],axis=0),axis=1).max()
  arm=min((A[i,gi,k,:3]+rot(A[i,gi,k,3:],(x,y,-17.05)))[2]+1.45 for i in range(len(A)) for k in (5,6) for x in (-1.24,1.24) for y in (-1.86,1.86))
  hd=np.linalg.norm(np.diff(A[:,gi,5:7,3:],axis=0),axis=2).max();print(gi,'slide %.3f air %.3f pen %.3f legshift %.2f waistspeed %.2f lowest hand %.2f'%(slide,air,pen,sh,sp,arm),'kneels',g.knee,'pos',st(A[0,gi,2,:3]),st(A[1205-F0,gi,2,:3]),st(A[-1,gi,2,:3]))
 # neighbours: smallest gap between the boxes of two golems (body, arms), seen from above
 def pts(f,gi):
  P=[]
  for j,(lo,hi) in {3:((-5.58,-3.1,0),(5.58,3.72,7.4)),5:((-1.24,-1.86,-17),(1.24,1.86,1.5)),6:((-1.24,-1.86,-17),(1.24,1.86,1.5)),0:((-1.8,-1.5,-8),(1.8,1.5,0)),1:((-1.8,-1.5,-8),(1.8,1.5,0))}.items():
   u=np.array([(x,y,z) for x in np.linspace(lo[0],hi[0],4) for y in np.linspace(lo[1],hi[1],3) for z in np.linspace(lo[2],hi[2],8)]);q=A[f-F0,gi,j];t=2*np.cross(q[3:6],u);P.append(q[:3]+u+q[6]*t+np.cross(q[3:6],t))
  return np.concatenate(P)
 best={}
 for f in range(1040,1346,4):
  P=[pts(f,i) for i in range(6)]
  for a in range(6):
   for b in range(a+1,6):
    d=np.sqrt(((P[a][:,None]-P[b][None])**2).sum(2).min());best[a,b]=min(best.get((a,b),(9e9,0)),(round(float(d),1),f))
 print('gaps',{k:v for k,v in best.items() if v[0]<6});print({f:key[f][5] for f in ('1190','1200','1206','1226','1300')})
