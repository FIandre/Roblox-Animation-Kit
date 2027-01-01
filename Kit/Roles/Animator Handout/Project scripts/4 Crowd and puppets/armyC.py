# armyC.py : the Demon King's army of the introduction, pictures 1034-1352 - brainless slimes that hop about at random (wander.py), cicin mages that roam, the house, the mages kneel before the queen
#   python armyC.py [check]      rig: rigC.py -> Work/IN2-army-rig.*      writes Work/IN2-army.json/.bin (format: army.mjs)
# Blender axes, studs: x east, y = -Studio z, z up. Heading 0 looks to +y, fwd(h)=(-sin h,cos h), east = -90. Body measures inside a mage are metres of the model.
# Every bone is held as D = the matrix that moves the corners from the rest pose to the picture, so D(child)=D(parent) @ turn about the child's joint.
import json,sys,numpy as np
from pathlib import Path
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter1d as gauss
W=Path(__file__).resolve().parent.parent/'Work';RIG=json.loads((W/'IN2-army-rig.json').read_text());RB=(W/'IN2-army-rig.bin').read_bytes()
F0,F1=1034,1352;PRE=40;SUB=4;D2=np.pi/180
rad=np.radians;fwd=lambda h:np.array([-np.sin(rad(h)),np.cos(rad(h))]);side=lambda h:np.array([np.cos(rad(h)),np.sin(rad(h))]);head=lambda x,y,a,b:np.degrees(np.arctan2(-(a-x),b-y))
gz=lambda x,y:-1.45 if 298.9<=y<=317.1 else -1.61                       # road and grass (measured with groundB.py)
def R(ax,a):
 c,s=np.cos(rad(a)),np.sin(rad(a));return np.array([[1,0,0],[0,c,-s],[0,s,c]] if ax=='x' else [[c,0,s],[0,1,0],[-s,0,c]] if ax=='y' else [[c,-s,0],[s,c,0],[0,0,1]],float)
def M(r,t):m=np.eye(4);m[:3,:3]=r;m[:3,3]=t;return m
def about(p,r):return M(r,p-r@p)                                         # turn about a point
at=lambda m,p:m[:3,:3]@p+m[:3,3]
unit=lambda v:v/max(np.linalg.norm(v),1e-9)
def arc(a,b):                                                            # shortest turn that takes direction a to b
 a,b=unit(a),unit(b);v=np.cross(a,b);c=a@b
 if c<-.9999:return -np.eye(3)
 k=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+k+k@k/(1+c)
def basis(a,p):a=unit(a);p=unit(p-a*(a@p));return np.stack([a,p,np.cross(a,p)],1)
def curve(keys):                                                         # smooth curve without overshoot; a key is (picture, value or tuple)
 t=np.array([k[0] for k in keys],float);v=np.array([k[1] for k in keys],float)
 if len(t)==1:return lambda f:v[0]
 assert (np.diff(t)>0).all(),keys;q=PC(t,v);return lambda f:q(np.clip(f,t[0],t[-1]))
s01=lambda u:(lambda u:u*u*u*(u*(6*u-15)+10))(np.clip(u,0,1))
def rest(kind):K=RIG['kinds'][kind];n=len(K['bones']);return [b['name'].replace('Bip001 ','') for b in K['bones']],[b['parent'] for b in K['bones']],np.frombuffer(RB,'<f4',n*12,K['rest']).reshape(n,3,4)[:,:,3].astype(float)

# ---------------------------------------------------------------- slimes
class Slime:
 # hop(t0,t1,to,H,h1,...) : leaves the ground at t0, lands at t1; squash, stretch, tilt and the wobble of the jelly follow from it
 def __init__(s,id,kind,x,y,h,S,t=F0-PRE):s.id,s.kind,s.S=id,kind,S;s.names,s.par,s.P=rest(kind);s.p=np.array([x,y,gz(x,y)],float);s.h=h;s.hops=[];s.s=[(t,1.)];s.tilt=[(t-1,0.)];s.eyes=[[F0,0,1]];s.lands=[];s.start=(s.p.copy(),h)
 def key(s,t,v):
  while s.s and s.s[-1][0]>=t-.4:s.s.pop()
  s.s.append((t,v))
 def hop(s,t0,t1,to,H,h1=None,crouch=.76,flat=.68,z=None,zf=None,wait=5.,st=1.18,raw=False):
  h1=s.h if h1 is None else h1;q=np.array([*to,gz(*to) if z is None else z],float)
  if not raw:
   if s.s[-1][0]<t0-wait-4:s.key(t0-wait-4,1.)
   s.key(t0-wait*.45,crouch);s.key(t0,1.08);s.key(t0+min(2.,(t1-t0)*.2),st);s.key((t0+t1)/2,1.02);s.key(t1-.6,1.+(st-1)*.8);s.key(t1+2.4,flat);s.key(t1+6.,1.05);s.key(t1+9.,.97);s.key(t1+12.5,1.)
  s.hops.append((t0,t1,s.p.copy(),q,H,s.h,h1,zf));s.p=q;s.h=h1;s.lands.append((t1,*q))
 def pose(s,f):
  p,h=s.start;vz=0.;g=1.;last=None
  for t0,t1,a,b,H,h0,h1,zf in s.hops:
   vel=(lambda u:(zf(t0+u*(t1-t0)+.3)-zf(t0+u*(t1-t0)-.3))/.6) if zf else (lambda u:(b[2]-a[2]+4*H*(1-2*u))/(t1-t0))
   if f>=t1:p,h=b,h1;last=(t1,vel(.985));continue
   if f<=t0:
    if t0-f<2.5 and not(last and f-last[0]<4):g=s01((t0-f)/2.5);vz=vel(.015)*(1-g);last=None
    break
   g=0.;last=None
   u=(f-t0)/(t1-t0);p=a+(b-a)*u
   if zf:p[2]=zf(f);vz=(zf(f+.3)-zf(f-.3))/.6
   else:p[2]=a[2]+(b[2]-a[2])*u+4*H*u*(1-u);vz=(b[2]-a[2]+4*H*(1-2*u))/(t1-t0)
   h=h0+(h1-h0)*s01(u*1.05);break
  if last and f-last[0]<4:g=s01((f-last[0])/4);vz=last[1]*(1-g)
  return p,h,vz,g
 def run(s):
  sq=curve(s.s);tl=curve(s.tilt);n=len(s.names);out=[];x=None;vv=None;dt=1/SUB;zc=s.P[:,2]
  soft=np.clip((zc-.05)/.2,0,1);k=(2*np.pi*(6.5-3.4*soft)/30)**2;c=2*.27*np.sqrt(k)             # rings: the foot of the slime is stiff, the top is soft
  for i in range((F1-F0+PRE)*SUB+1):
   f=F0-PRE+i*dt;p,h,vz,g=s.pose(f);g*=not any(a<=f<=b for a,b in getattr(s,'cling',()));sz=sq(f)*(1+.018*np.sin(f*.16+s.start[0][0])*g);sx=sz**(-.5 if sz>1 else -.36);tilt=tl(f)+np.clip(vz*9,-15,13);ro,sh=tilt*(1-g),tilt*g;p=p+np.array([0,0,.215*s.S*sx*abs(np.sin(rad(ro)))*np.clip((45-abs(ro))/20,0,1)])
   base=M(R('z',h)@R('x',ro)@np.array([[1,0,0],[0,1,-np.tan(rad(sh))],[0,0,1.]])@np.diag([sx,sx,sz])*s.S,p);C=np.array([at(base,np.array([0,0,z])) for z in zc])
   if x is None:x=C.copy();vv=np.zeros_like(C);C0=C
   Cv=(C-C0)/dt;C0=C;vv+=((C-x)*k[:,None]+(Cv-vv)*c[:,None])*dt;x=x+vv*dt;o=x-C;L=np.linalg.norm(o,axis=1,keepdims=True);lim=.075*s.S;o=o*np.minimum(1,lim/np.maximum(L,1e-9))*soft[:,None]
   if i%SUB==0 and f>=F0:
    B=np.repeat(base[None,:3],n,0);B[1:,:,3]+=o[1:]*.8;out.append(B)
  return np.array(out)

# ---------------------------------------------------------------- mages
class Mage:
 # way: (picture,x,y,heading) keys of the body; pose channels: keys (picture,value). hand targets are metres in the rest pose of the chest (x right, y front, z up)
 # pictures per step and the foot that starts (1 = right): every mage has a rhythm of her own, nobody marches in time
 STEP=dict(E1=(13.4,0),C1=(11.2,1),E2=(11.9,1),C2=(14.,0),E3=(12.6,1),C3=(10.9,0),E4=(13.1,1),C4=(11.5,0),E5=(10.6,1))
 def __init__(s,id,kind,S,way,phase=0.,**ch):
  s.id,s.kind,s.S=id,kind,S;s.names,s.par,s.P=rest(kind);s.i={n:k for k,n in enumerate(s.names)};s.way=way;s.phase=phase;s.T,s.k0=s.STEP[id];s.lands=[]
  d=dict(lean=[(0,0.)],twist=[(0,0.)],side=[(0,0.)],hy=[(0,0.)],hp=[(0,0.)],rh=[(0,(.235,.235,1.13))],lh=[(0,(-.30,.02,1.0))],swing=[(0,1.)],kneel=[(0,0.)],arm=[(0,0.)]);d.update(ch);s.ch={k:curve(v) for k,v in d.items()};s.kn=d['kneel'];s.eyes=None
 def paths(s):
  t=np.arange(F0-PRE-20,F1+40.);w=np.array(s.way,float);g=lambda k:gauss(np.interp(t,w[:,0],w[:,k]),4.,mode='nearest');s.t=t;s.X=np.stack([g(1),g(2)],1);s.H=g(3)
  s.B=lambda f:np.array([np.interp(f,t,s.X[:,0]),np.interp(f,t,s.X[:,1])]);s.hd=lambda f:float(np.interp(f,t,s.H))
  # feet: every T pictures one foot lands under the place the body reaches half a step later; it only moves when there is a way to go
  s.st={0:[],1:[]};S=s.S;ks=[k for k in s.kn if k[1]>.5];tk0=[k for k in s.kn if k[1]<=.5][-1][0] if ks else 1e9;f=t[0]+s.phase;k=s.k0
  pl=lambda f,ft:(lambda h:np.r_[s.B(f)+side(h)*(.075 if ft else -.075)*S+fwd(h)*(.03 if ft else .07)*S,h])(s.hd(f))
  for ft in (0,1):s.st[ft].append((t[0]-9,t[0]-8,pl(t[0],ft)))
  while f<t[-1]-10:
   ft=k%2;q=pl(f+s.T*.5,ft);l=s.st[ft][-1][2]
   if f<tk0+2 and (np.hypot(*(q-l)[:2])>.10*S or abs(q[2]-l[2])>12):s.st[ft].append((f-s.T*.86,f,q))
   f+=s.T;k+=1
  if ks:                                                                 # take a knee: the right foot goes back, stands on its ball
   h=s.hd(tk0);l=s.st[1][-1][2];q=np.r_[s.B(tk0+16)+side(h)*.10*S-fwd(h)*(.555+.11)*S,h];s.st[1].append((tk0+.5,tk0+8.,q))
  for ft in (0,1):s.lands+=[(b,q[0],q[1],gz(q[0],q[1]),ft) for a,b,q in s.st[ft][1:]]
  s.lands.sort()
 def foot(s,ft,f,kn):
  L=s.st[ft];i=max(k for k in range(len(L)) if L[k][0]<=f or k==0);a,b,q=L[i];nx=L[i+1][0] if i+1<len(L) else 1e9;back=ft==1 and kn>0
  far=lambda q0,q1:np.hypot(*(q1-q0)[:2])/s.S
  if f<b and i:                                                          # in the air
   o=L[i-1][2];u=(f-a)/(b-a);e=s01(u)*.55+u*.45 if not back else s01(u);d=far(o,q);p=o+(q-o)*e;up=np.sin(np.pi*min(u*1.02,1))**1.1*(.07+.11*min(d,.8));w=min(1,d/.5)
   pit=float(np.interp(u,(0,.3,.72,1),(-34*w,-46*w,6*w,14*w if not back else -30)));return p[:2],p[2],gz(*q[:2])+up*s.S,pit
  u=f-b;w=min(1,far(L[i-1][2],q)/.5) if i else 0;pit=14*w*max(0,1-u/2.4) if not back else -30.
  if i+1<len(L):w2=min(1,far(q,L[i+1][2])/.5);pit+=-34*w2*s01((f-(nx-5.5))/5.5)
  if back:pit=-30-50*s01((f-b)/8.)
  return q[:2],q[2],gz(*q[:2]),pit
 def limb(s,Dp,n0,n1,n2,tgt,pole,ref):                                    # two bones that reach a place in the world
  p0,p1,p2=(s.P[s.i[n]] for n in (n0,n1,n2));S=s.S;H=at(Dp,p0);l1,l2=np.linalg.norm(p1-p0)*S,np.linalg.norm(p2-p1)*S;v=tgt-H;d=np.linalg.norm(v);r=(l1+l2)*.9985;s.reach=max(s.reach,d/r);d=min(max(d,abs(l1-l2)*1.02+.01),r);v=unit(v);q=unit(pole-v*(pole@v));ca=(l1*l1+d*d-l2*l2)/(2*l1*d);K=H+v*l1*ca+q*l1*np.sqrt(max(0,1-ca*ca));E=H+v*d
  A=basis(K-H,q)@basis(p1-p0,ref).T;B=basis(E-K,q if abs(unit(E-K)@q)<.97 else -v)@basis(p2-p1,ref).T;return M(A*S,H-A@p0*S),M(B*S,K-B@p1*S),E
 def run(s):
  s.paths();I=s.i;P=s.P;S=s.S;n=len(s.names);out=[];dt=1/SUB;c=s.ch;sim={};lan=None;s.reach=0;s.over=0;N=(F1-F0+PRE)*SUB+1;ff=F0-PRE+np.arange(N)*dt
  tip={}
  for a,b in (('Bone_maozi_01','Bone_maozi_02'),('Bone_maozi_03','Bone_maozi_04'),('Bone_qunzi_01','Bone_qunzi_02'),('Bone_qunzi_03','Bone_qunzi_04'),('Bone_qunzi_05','Bone_qunzi_06'),('Bone_qunzi_07','Bone_qunzi_08')):
   tip[a]=P[I[b]];tip[b]=P[I[b]]+(P[I[b]]-P[I[a]])*1.05
  for a,sg in (('Bone_xiuzi_01',1),('Bone_xiuzi_02',-1)):tip[a]=P[I[a]]+np.array([.42*sg,-.01,-.91])*.27
  spring={'m':(3.4,.34),'q':(1.9,.42),'x':(2.6,.40)}
  # height of the hips: as high as both legs allow, then smoothed
  hz=np.zeros(N);ft=[[s.foot(k,f,c['kneel'](f)) for k in (0,1)] for f in ff];ank=np.zeros((N,2,3));rot=[[None]*2 for _ in range(N)]
  for i,f in enumerate(ff):
   for k in (0,1):
    p,h,z,pit=ft[i][k];r=R('z',h)@R('x',pit);J=P[I[('L' if k==0 else 'R')+' Foot']];ball=P[I[('L' if k==0 else 'R')+' Toe0']]*np.array([1,1,0])+np.array([0,.02,0]) if pit<0 else np.array([J[0],-.05,0]);piv=np.r_[p,z]+R('z',h)@(ball-J*np.array([1,1,0]))*S;ank[i,k]=piv+r@(J-ball)*S;rot[i][k]=(r,pit)
  for i,f in enumerate(ff):
   kn=c['kneel'](f);B=s.B(f);h=s.hd(f);zz=[]
   for k in (0,1):
    J=P[I[('L' if k==0 else 'R')+' Thigh']];d=np.hypot(*(ank[i,k,:2]-(B+(R('z',h)@J)[:2]*S)))/S;zz.append(ank[i,k,2]/S+np.sqrt(max(.05,.868**2-d*d)))
   g=gz(*B)/S;hz[i]=min(min(zz)-g,.985)
  hz=np.minimum(hz,gauss(hz,1.3*SUB,mode='nearest'));hz=gauss(hz,1.1*SUB,mode='nearest')
  for i,f in enumerate(ff):
   kn=float(c['kneel'](f));B=s.B(f);h=s.hd(f);sp=np.hypot(*(s.B(f+1)-s.B(f-1)))/2/S;wk=min(1,sp/.05)*float(c['swing'](f));ph=np.pi*((f-(ff[0]-20+s.phase))/s.T+s.k0)          # 0: left foot lands, pi: right foot lands
   z=hz[i]*(1-kn)+(.505*kn);b=gz(*B)+z*S;off=np.array([0,0,0.])
   ps=np.cos(ph)*wk                                                      # +1 left foot in front
   J0=P[I['Pelvis']];pel=np.r_[B,b]+np.r_[side(h)*(-np.sin(ph)*.022*wk*S)*-1,0]
   lean=float(c['lean'](f))-3.5*wk;tw=float(c['twist'](f))
   Dp=M(R('z',h-7*ps)@R('x',-2*wk)@R('y',np.sin(ph)*3.2*wk)*S,np.zeros(3));Dp[:3,3]=pel-Dp[:3,:3]@J0
   D=[None]*n
   for k,nm in enumerate(s.names):D[k]=Dp
   sd=float(c['side'](f))
   for k,(nm,part) in enumerate((('Spine',.3),('Spine1',.35),('Spine2',.35))):
    q=R('z',(tw+14*ps)*part)@R('x',lean*part+(.8*np.sin(2*ph)*wk+.5*np.sin(f*.085+s.phase))*part)@R('y',(sd-np.sin(ph)*3.2*wk)*part);D[I[nm]]=D[s.par[I[nm]]]@about(P[I[nm]],q)
   ch=D[I['Spine2']];hy,hp=float(c['hy'](f)),float(c['hp'](f));loc=lambda q:at(ch,np.array(q,float))
   D[I['Neck']]=ch@about(P[I['Neck']],R('z',hy*.4-3.5*ps)@R('x',hp*.4-lean*.35));D[I['Head']]=D[I['Neck']]@about(P[I['Head']],R('z',hy*.6-3.5*ps)@R('x',hp*.6-lean*.35))
   for sg,l in ((1,'R'),(-1,'L')):
    cl=I[l+' Clavicle'];D[cl]=ch@about(P[cl],R('y',sg*2*np.sin(f*.085+1)));q=c['rh' if sg>0 else 'lh'](f).copy()
    if sg<0:q=q+np.array([0,.20*-ps,.035*ps*ps+.02*max(0,-ps)])*(1-float(c['arm'](f)))
    else:q=q+np.array([0,.03*ps,.012*np.cos(2*ph)*wk])
    pole=ch[:3,:3]@np.array([sg*.55,-.75,-.45])/S;a,b_,E=s.limb(D[cl],l+' UpperArm',l+' Forearm',l+' Hand',loc(q),pole,np.array([0,-1.,0]))
    D[I[l+' UpperArm']],D[I[l+' Forearm']]=a,b_;D[I[l+' Hand']]=b_@about(P[I[l+' Hand']],R('y',sg*8))
    cu=58 if sg>0 else 16+10*float(c['arm'](f))
    for fn,m in (('Finger1',1),('Finger11',1.1),('Finger2',1.1),('Finger21',1.2),('Finger0',.35),('Finger01',.6)):
     k=I[f'{l} {fn}'];D[k]=D[s.par[k]]@about(P[k],R('y',sg*cu*m))
   for k,l in ((0,'L'),(1,'R')):
    r,pit=rot[i][k];hf=ft[i][k][1];pole=np.r_[fwd(hf*.6+h*.4),0]+np.array([0,0,.35])*(kn if k==0 else -kn*.3);a,b_,E=s.limb(Dp,l+' Thigh',l+' Calf',l+' Foot',ank[i,k],pole,np.array([0,1.,0]));D[I[l+' Thigh']],D[I[l+' Calf']]=a,b_;J=P[I[l+' Foot']];D[I[l+' Foot']]=M(r*S,E-r@J*S);s.over=max(s.over,np.linalg.norm(E-ank[i,k]))
    t=I[l+' Toe0'];D[t]=D[I[l+' Foot']]@about(P[t],R('x',-min(pit,0)))
   # cloth: every tip follows its place with a spring and the drag of the air; nothing goes into the ground
   thigh={sg:np.degrees(np.arctan2(*(lambda v:(v@np.r_[fwd(h),0],-v[2]))(at(D[I[l+' Calf']],P[I[l+' Calf']])-at(D[I[l+' Thigh']],P[I[l+' Thigh']])))) for sg,l in ((1,'R'),(-1,'L'))}
   for nm,tp in tip.items():
    k=I[nm];par=D[s.par[k]] if nm[-1] in '1357' or 'xiuzi' in nm else D[s.par[k]];q=np.eye(3)
    if nm in('Bone_qunzi_01','Bone_qunzi_03'):q=R('x',np.clip(thigh[1 if nm[-1]=='1' else -1],0,80)*.45)
    if nm in('Bone_qunzi_05','Bone_qunzi_07'):q=R('x',np.clip(thigh[1 if nm[-1]=='5' else -1],-60,0)*.35)
    par=par@about(P[k],q);H,T=at(par,P[k]),at(par,tp);w,z_=spring['m' if 'mao' in nm else 'q' if 'qun' in nm else 'x'];kk=(2*np.pi*w/30)**2;cc=2*z_*np.sqrt(kk)
    if nm not in sim:sim[nm]=[T.copy(),np.zeros(3),T.copy()]
    x,v,T0=sim[nm];Tv=(T-T0)/dt;v=v+((T-x)*kk+(Tv*.55-v)*cc)*dt;x=x+v*dt;L=np.linalg.norm(T-H);d=unit(x-H);a=np.arccos(np.clip(d@unit(T-H),-1,1));mx=rad(38 if 'qun' in nm else 26)
    if a>mx:d=unit(unit(T-H)*np.sin(a-mx)+d*np.sin(mx)) if a<3 else unit(T-H)
    x=H+d*L;g=gz(*x[:2])+(.10+.125*kn)*S
    if x[2]<g:
     hv=x-H;up=g-H[2];r=np.sqrt(max(L*L-up*up,.0));o=hv[:2]/max(np.hypot(*hv[:2]),1e-6);x=np.array([H[0]+o[0]*r,H[1]+o[1]*r,g]) if abs(up)<L else x
    sim[nm]=[x,v,T];D[k]=about(H,arc(T-H,x-H))@par
   # the lantern hangs from the right hand
   G=at(D[I['R Hand']],np.array([.425,.0,.915]));zz=[P[I['Bone_deng_01']][2],P[I['Bone_deng_02']][2],P[I['Bone_deng_03']][2],-.83];Ls=[(zz[j]-zz[j+1])*S for j in range(3)]
   if lan is None:lan=np.array([G-np.array([0,0,sum(Ls[:j+1])]) for j in range(3)]);old=lan.copy()
   nw=lan+(lan-old)*(1-.035*dt)+np.array([0,0,-.055*S/4])*dt*dt;old=lan;lan=nw
   for _ in range(12):
    pr=G
    for j in range(3):
     d=lan[j]-pr;l=np.linalg.norm(d);d=d/max(l,1e-9)*(Ls[j]-l)
     if j==0:lan[0]=lan[0]+d
     else:lan[j-1]=lan[j-1]-d*.35;lan[j]=lan[j]+d*.65
     pr=lan[j]
    lan[:,2]=np.maximum(lan[:,2],np.array([gz(*q[:2]) for q in lan])+.012*S)
   pr=G
   for j,nm in enumerate(('Bone_deng_01','Bone_deng_02','Bone_deng_03')):
    r=arc(np.array([0,0,-1.]),lan[j]-pr)@R('z',h);D[I[nm]]=M(r*S,pr-r@np.array([0,0,zz[j]])*S);pr=lan[j]
   if i%SUB==0 and f>=F0:out.append(np.array([d[:3] for d in D]))
  return np.array(out)
def skin(kind,D,part=None):                                              # corners of an actor in one picture
 o=[]
 for m in RIG['kinds'][kind]['meshes']:
  if part and part not in m['name']:continue
  n=m['n'];v=np.frombuffer(RB,'<f4',n*3,m['v']).reshape(-1,3);j=np.frombuffer(RB,'<u4',n*4,m['j']).reshape(-1,4);w=np.frombuffer(RB,'<f4',n*4,m['w']).reshape(-1,4)
  E=np.einsum('vk,vkab->vab',w,D[j]);o.append(np.einsum('vab,vb->va',E[:,:,:3],v)+E[:,:,3])
 return np.concatenate(o)
# ---------------------------------------------------------------- who is where
CRASH,BLOW2,QUEEN,COMMAND=1200,1226,1250,1327
rng=np.random.default_rng(7)
# ---- slimes: no lane, no order, no bow. wander.py throws the dice; here every hop becomes a body
SEED=33
# ---- mages: no column either. roam.py holds a way of her own for each of them and what she destroys on it
import roam
def mages():                                                              # the mages alone: their ways do not depend on the slimes
 A=[]
 for id,kind,ts,tk,cmd,carry in (('E1','electro',1204,1273,1341,(.20,.30,1.20)),('C1','cryo',1202,1281,1338,(.24,.24,1.10)),('E2','electro',1206,1268,1340,(.30,.12,1.04)),('C2','cryo',1203,1262,1343,(.27,.18,1.08)),
  ('E3','electro',1201,1266,1339,(.22,.26,1.15)),('C3','cryo',1201,1277,1342,(.30,.12,1.04)),('E4','electro',1207,1284,1339,(.25,.20,1.12)),('C4','cryo',1202,1264,1341,(.21,.28,1.17))):
  A.append(Mage(id,kind,roam.ROUTE[id][0],roam.way(id),roam.ROUTE[id][1],**roam.acts(id,kind,ts,tk,cmd,carry)))
 # ---- E5 points at the house with the lantern; the flash frightens the two slimes beside it, and they jump blindly: P4 onto the roof (1200), H4 against the wall (1226)
 A.append(Mage('E5','electro',3.8,roam.way('E5'),6.,
  rh=[(1158,(.235,.235,1.13)),(1170,(.25,.09,1.75)),(1175,(.25,.06,1.76)),(1181,(.17,.42,1.38)),(1197,(.17,.42,1.41)),(1203,(.18,.36,1.33)),(1208,(.25,.10,1.74)),(1214,(.12,.42,1.38)),(1234,(.13,.41,1.36)),(1248,(.235,.235,1.13)),(1268,(.235,.235,1.13)),(1284,(.185,.285,1.37)),(COMMAND+1,(.185,.285,1.37)),(COMMAND+13,(.17,.27,1.50))],
  lh=[(1150,(-.30,.02,1.0)),(1176,(-.33,-.06,1.06)),(1236,(-.33,-.06,1.06)),(1250,(-.30,.02,1.0)),(1268,(-.30,.02,1.0)),(1284,(-.20,.27,1.02)),(COMMAND+1,(-.20,.27,1.02)),(COMMAND+13,(-.06,.31,1.12))],
  twist=[(1158,0.),(1172,-14.),(1181,17.),(1200,14.),(1208,-10.),(1214,17.),(1234,14.),(1248,0.)],lean=[(1158,0.),(1173,5.),(1181,-9.),(1200,-7.),(1208,4.),(1214,-9.),(1236,-3.),(1248,0.),(1267,0.),(1283,-7.),(COMMAND,-7.),(COMMAND+13,-21.)],
  hy=[(1040,10.),(1062,-30.),(1080,8.),(1101,34.),(1118,-6.),(1132,-26.),(1146,0.),(1155,-35.),(1168,0.),(1181,-14.),(1214,-14.),(1240,-20.),(1252,0.)],hp=[(1160,0.),(1182,9.),(1204,8.),(1214,4.),(1240,4.),(QUEEN+4,25.),(1266,22.),(1284,-17.),(COMMAND,-15.),(COMMAND+12,-31.)],kneel=[(1267,0.),(1284,1.)]))
 return A
def wave(p):u=np.clip((np.hypot(p[0]-630,p[1]-308)-4)/110,0,.98);return float(np.clip(1327+25*(1-(1-u)**(1/2.4)),1328,1342))   # picture in which the queen's ring over the ground reaches a place (spellsB.mjs)
def slimes():
 O,B,_,_=WALK;out=[];hit={}
 for f,a,b in B:hit.setdefault(a,[]).append((f,b));hit.setdefault(b,[]).append((f,a))
 for id,kind,S in(('P1','pyro',18.6),('H1','hydro',19.2),('P2','pyro',19.4),('H2','hydro',18.4),('P3','pyro',18.8),('H3','hydro',19.3),('P4','pyro',19.6),('H4','hydro',19.4)):
  rg=np.random.default_rng([SEED,ord(id[0]),int(id[1])]);o=O[id];s=Slime(id,kind,*o['start'][0],o['start'][1],S);L=list(o['hops']);end=dict(P4=1170,H4=1194).get(id)
  for h in [h for h in L if not end or h['t1']<=end]:put(s,h)
  if id=='P4':roof(s)
  if id=='H4':wall(s)
  if end:
   for h in [h for h in L if h['t1']>end]:put(s,h)
  f=wave(s.p);last=[q for q in s.hops if q[0]<=f][-1]                      # the wave presses it flat, then it wobbles up again; it never bows
  air=[q for q in s.hops if q[0]<f<q[1]];f=air[0][1]+.5 if air else max(f,last[1]+5.)
  K=[k for k in s.s if not f-1<k[0]<f+21];s.s=sorted(K+[(f,1.),(f+3.2,.44),(f+7.5,.52),(f+11.5,1.16),(f+15.5,.88),(f+19.5,1.04)]);s.hops=[q for q in s.hops if not f-5<q[0]<f+26];s.lands=[l for l in s.lands if any(abs(l[0]-q[1])<1e-6 for q in s.hops)]
  # eyes: blinks at odd moments, wide open after a bump, squeezed under the wave
  E=[[F0,0,1]];t=F0+rg.uniform(4,40)
  while t<F1:E+=[[int(t),1,0],[int(t)+int(rg.integers(3,7)),*((0,1) if rg.random()<.7 else (0,0))]];t+=rg.uniform(22,75)
  for b,_ in hit.get(id,[]):E=[e for e in E if not b-1<=e[0]<b+14]+[[int(b),2,1],[int(b)+7,0,0],[int(b)+14,0,1]]
  X=dict(P4=[[1176,2,2],[1198,2,1],[1212,0,1],[1220,2,1],[1229,0,1]],H4=[[1190,0,0],[1207,2,2],[1224,2,1],[1238,0,1]]).get(id,[])
  if X:E=[e for e in E if not X[0][0]-8<=e[0]<=X[-1][0]+4]+X
  f=int(f);E=[e for e in E if not f-3<=e[0]<=f+24]+[[f,2,1],[f+13,0,0]];s.eyes=sorted(e for e in E if e[0]>=F0)
  # it leans about while it stands, and a bump tips it
  T=[(F0-PRE-30,0.)];house=(1168,1248) if end else (0,0)
  for q,n in zip(s.hops,s.hops[1:]+[(F1+60,)]):
   if n[0]-q[1]>20 and not(house[0]-6<q[1]<house[1]):
    a=q[1]+8;b=n[0]-6
    while a+7<b:T.append((a,rg.uniform(-7,7)));a+=rg.uniform(8,15)
    T.append((b+3,0.))
  for b,_ in hit.get(id,[]):T=[k for k in T if not b-3<k[0]<b+17]+[(b-1,0.),(b+2.5,-11.),(b+7,7.),(b+11.5,-3.),(b+15,0.)]
  T=[k for k in T if not(house[0]<=k[0]<=house[1])]+[k for k in s.tilt if k[0]>=house[0] and end];T.sort();s.tilt=[k for i,k in enumerate(T) if i==0 or k[0]-T[i-1][0]>.6];out.append(s)
 return out
def put(s,h):s.hop(h['t0'],h['t1'],h['to'],h['H'],h['h1'],crouch=h['crouch'],flat=h['flat'],wait=h['wait'])
def near(h,to):return h+(to-h+180)%360-180
def roof(s):                                                              # P4, 1181-1262
 h=near(s.h,head(*s.p[:2],592,279));s.key(1173,1.);s.key(1179,.50);s.key(1181,1.12);s.key(1184,1.27);s.key(1192,1.03);s.key(1199,1.17);s.key(1200,1.05);s.key(1202.6,.50);s.key(1207,.86);s.key(1212,1.12);s.key(1219,1.1);s.key(1222.4,.58);s.key(1227,1.07);s.key(1231,.96);s.key(1236,1.);s.key(1243,.60);s.key(1246,1.1);s.key(1248,1.2);s.key(1254,1.02);s.key(1261,1.12);s.key(1264.4,.66);s.key(1268,1.05);s.key(1272,.98)
 s.hop(1181,1200,(592,279.6),15.,h,z=24.7,raw=True);a=s.p.copy();s.hop(1203,1220,(592.,273.6),0,h-8,z=-1.6,zf=lambda f:24.7-26.3*np.clip((f-1203)/17,0,1)**2,raw=True)
 s.hop(1245,1262,(593.5,302.6),9.,near(s.h,-10.),raw=True);
 s.tilt+=[(1172,0.),(1180,-13.),(1186,-4.),(1192,8.),(1199.5,30.),(1203,26.),(1212,8.),(1220,0.),(1244,0.)]
def wall(s):                                                              # H4, 1212-1244
 h=near(s.h,head(*s.p[:2],606,283));s.key(1203,1.);s.key(1210.4,.50);s.key(1212,1.12);s.key(1215,1.26);s.key(1220,1.04);s.key(1225,1.18);s.key(1226,1.05);s.key(1228.4,.47);s.key(1232.5,.90);s.key(1238,1.08);s.key(1244,1.1);s.key(1246.6,.68);s.key(1250,1.06);s.key(1254,1.)
 s.hop(1212,1226,(606,283.1),5.5,h,z=7.6,raw=True);s.hop(1232,1244,(607.5,293.6),1.6,h-10,z=-1.6,raw=True)
 s.tilt+=[(1203,0.),(1211,-13.),(1217,2.),(1221,28.),(1225.6,88.),(1232,74.),(1240,16.),(1246,0.)];s.cling=[(1226,1232)]
ORDER='E1 P1 C1 H1 E2 P2 C2 H2 E3 P3 C3 H3 E4 C4 E5 P4 H4'.split()
import wander
WAYS={m.id:m.way for m in mages()}
def dice():
 global SEED
 for SEED in range(SEED,SEED+400):
  try:return wander.plan(WAYS,SEED)
  except ValueError as e:err=e
 raise err
# Windows re-imports the module in each worker. Plan once, then use the identical routes in each process.
WALK=dice() if __name__!='__mp_main__' else None
def init_worker(plan,seed):
 global WALK,SEED
 WALK,SEED=plan,seed
def build():return sorted(mages()+slimes(),key=lambda a:ORDER.index(a.id))
def work(i):a=build()[i];d=a.run();return dict(id=a.id,kind=a.kind,scale=a.S,eyes=a.eyes,lands=a.lands,d=d,reach=getattr(a,'reach',0),over=getattr(a,'over',0))
def pack(L,name='IN2-army'):
 off=0;J=[]
 for a in L:J.append(dict(id=a['id'],kind=a['kind'],bones=a['d'].shape[1],at=off,scale=a['scale'],**({'eyes':a['eyes']} if a['eyes'] else {})));off+=a['d'].shape[1]*12
 np.concatenate([a['d'].reshape(len(a['d']),-1) for a in L],1).astype('<f4').tofile(W/(name+'.bin'))
 (W/(name+'.json')).write_text(json.dumps(dict(f0=F0,n=F1-F0+1,leave=F1+1,stride=off,actors=J,lands=sorted([[round(float(t[0]),2),k,*[round(float(v),3) for v in t[1:4]]] for k,a in enumerate(L) for t in a['lands'] if F0<=t[0]<=F1]),bumps=[[int(t),i,o] for t,i,o in sorted(WALK[1]) if F0<=t<=F1])))
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 print('seed',SEED,'bumps',WALK[1],flush=True)
 with ProcessPoolExecutor(6,initializer=init_worker,initargs=(WALK,SEED)) as ex:L=list(ex.map(work,range(len(ORDER))))
 pack(L);print(len(L),'actors',sum(a['d'].shape[1] for a in L),'bones; peak reach requested (ratio), max ankle error (studs)',{a['id']:(round(a['reach'],3),round(a['over'],2)) for a in L if a['reach']})
