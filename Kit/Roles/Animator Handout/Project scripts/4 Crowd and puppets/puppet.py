# puppet.py : keyed poses -> one matrix per joint and picture, for the rigid avatars of Work/cast.json (feet y=0, facing +Z, own left +X, up +Y).
# Angles in degrees. yaw + = to own left, pitch/bend + = forward, roll/side + = to own left, twist + = to own left, head hp + = down.
# Hands: RX outward, RY up, RZ forward from the shoulder in chest axes, in arm lengths. Shaft S* in the body's yaw axes. Legs A*,B* (left, right) the same from the hip.
import json,numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d as gauss,maximum_filter1d
W=Path(__file__).resolve().parents[1]/'Work';CAST=json.loads((W/'cast.json').read_text());BIN=(W/'cast.bin').read_bytes()
D=np.pi/180;un=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9);mv=lambda R,v:np.einsum('...ij,...j->...i',R,v);dot=lambda a,b:(a*b).sum(-1,keepdims=True)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def rot(ax,a):
 a=np.asarray(a,float)*D;c,s,o,i=np.cos(a),np.sin(a),np.zeros_like(a),np.ones_like(a)
 return np.stack({'x':[i,o,o,o,c,-s,o,s,c],'y':[c,o,s,o,i,o,-s,o,c],'z':[c,-s,o,s,c,o,o,o,i]}[ax],-1).reshape(*a.shape,3,3)
def frame(ax,pole):
 a=un(ax);p=un(pole-a*dot(pole,a));return np.stack([a,p,np.cross(a,p)],-1)
EASE={'lin':lambda u:u,'out':lambda u:1-(1-u)**2.6,'in':lambda u:u**2.6,'io':lambda u:u*u*(3-2*u),'hit':lambda u:1-(1-u)**4,'step':lambda u:(u>=1)*1.}
def spline(keys,F,smooth=False):
 """keys [(frame,value,ease|None)]; None: a curve through the keys without overshoot (smooth: Catmull-Rom)"""
 keys=sorted(keys,key=lambda k:k[0]);f=np.array([k[0] for k in keys],float);v=np.array([k[1] for k in keys],float)
 if len(f)==1:return np.full(len(F),v[0])
 h=np.diff(f);assert (h>0).all(),('two keys on one picture',f[1:][h<=0]);d=np.diff(v)/h;m=np.zeros(len(f))
 for i in range(1,len(f)-1):
  if smooth and d[i-1]*d[i]>0:m[i]=np.clip((d[i-1]*h[i]+d[i]*h[i-1])/(h[i-1]+h[i]),-2.6*min(abs(d[i-1]),abs(d[i])),2.6*min(abs(d[i-1]),abs(d[i])))
  elif d[i-1]*d[i]>0:w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1];m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
 x=np.clip(F,f[0],f[-1]);i=np.clip(np.searchsorted(f,x,'right')-1,0,len(h)-1);u=(x-f[i])/h[i];u2,u3=u*u,u**3
 y=(2*u3-3*u2+1)*v[i]+(u3-2*u2+u)*h[i]*m[i]+(-2*u3+3*u2)*v[i+1]+(u3-u2)*h[i]*m[i+1]
 for j,k in enumerate(keys[1:]):
  if k[2]:q=i==j;y[q]=v[j]+(v[j+1]-v[j])*EASE[k[2]](u[q])
 return y
def spring(x,w,z=.7,dt=1/30.,sub=4):
 """follow-through: the value trails its goal and settles"""
 y=np.array(x,float);p=y[0].copy() if y.ndim>1 else y[0];v=p*0;h=dt/sub
 for i in range(1,len(y)):
  for k in range(sub):g=x[i-1]+(x[i]-x[i-1])*((k+1)/sub);v=v+h*(w*w*(g-p)-2*z*w*v);p=p+h*v
  y[i]=p
 return y
BASE=dict(x=0,y=0,z=0,yaw=0,pitch=0,roll=0,crouch=0,bend=0,twist=0,side=0,hy=0,hp=0,hr=0,RX=.12,RY=-.94,RZ=.10,LX=.12,LY=-.94,LZ=.10,RE=0,LE=0,SX=-.05,SY=1,SZ=.1,grip=0,gd=.9,LW=0,
 AX=.02,AY=-.97,AZ=.05,BX=.02,BY=-.93,BZ=-.12,toe=35,fly=0,slide=0)
class Puppet:
 def __init__(s,id,avatar,weapon=None,f0=0,f1=1590,world='town',seed=0,tex=None):
  s.id,s.avatar,s.weapon,s.f0,s.n,s.world,s.seed,s.tex=id,avatar,weapon,f0,f1-f0,world,seed,tex;s.F=np.arange(f0,f1,dtype=float);s.K={k:[] for k in BASE};s.J={k:np.array(v['p'],float) for k,v in CAST['avatars'][avatar]['joints'].items()}
  s.r6='foreR' not in s.J;s.faces,s.looks,s.aims,s.plants=[],[],[],[];s.off=[];s.done=False;s.add={}
 def key(s,f,*poses,e=None,**kw):
  d={}
  for p in poses:d.update(p)
  d.update(kw)
  for k,v in d.items():s.K[k].append((f,v,e))
  return s
 def at(s,f,p,**kw):return s.key(f,x=p[0],y=p[1],z=p[2],**kw)
 def tr(s,k):
  if k in s.add:return s.add[k]
  a=s.K[k];
  if not a:return np.full(s.n,float(BASE[k]))
  last={q[0]:q for q in a};return spline(list(last.values()),s.F,k in 'xyz')
 def path(s):
  """feet position of every picture, hovering bodies always drift a little"""
  if s.done is False:
   p=np.stack([s.tr(k) for k in 'xyz'],-1);t=s.F/30;fl=s.tr('fly');sp=np.linalg.norm(np.gradient(p,axis=0),axis=-1)*30;w=(fl*np.exp(-(gauss(sp,3)/14)**2))[:,None]
   s.P=p+w*np.stack([.16*np.sin(t*1.1+s.seed*2.1),.34*np.sin(t*1.9+s.seed),.14*np.cos(t*.9+s.seed*1.3)],-1);s.done=True
  return s.P
 def when(s,f0,f1,src,ramp=5,w=1.):s.looks.append((f0,f1,src,ramp,w));return s
 look=when
 def face(s,f0,f1,src,ramp=6,off=0.):s.faces.append((f0,f1,src,ramp,off));return s
 def aim(s,f0,f1,src,ramp=4,w=1.,part='shaft'):s.aims.append((f0,f1,src,ramp,w,part));return s
 def plant(s,f0,f1,L,R,yaw=None,ramp=4):
  """feet stay on world points (3,) or (n,3) arrays from f0 to f1"""
  s.plants.append((f0,f1,L,R,yaw,ramp));return s
 def _src(s,q):
  if isinstance(q,Puppet):
   p=q.path();i=np.clip((s.F-q.f0).astype(int),0,q.n-1);return p[i]+[0,q.J['head'][1]*.9,0]
  if callable(q):return np.array([q(f) for f in s.F],float)
  return np.broadcast_to(np.array(q,float),(s.n,3))
 def _w(s,f0,f1,r):return ss(f0-r,f0+r*.4,s.F)*(1-ss(f1-r*.4,f1+r,s.F)) if r else ((s.F>=f0)&(s.F<=f1))*1.
 def solve(s):
  n,J,P,t=s.n,s.J,s.path(),s.F/30;g={k:s.tr(k) for k in BASE if k not in 'xyz'};br=np.sin(t*2*np.pi/3.3+s.seed)
  yaw=g['yaw'].copy()
  if s.faces and not s.K['yaw'] and 'yaw' not in s.add:
   W=np.zeros(n);S=np.zeros(n);last=None
   for f0,f1,src,r,off in s.faces:
    d=s._src(src)-P;a=np.unwrap(np.arctan2(d[:,0],d[:,2]))/D+off;w=s._w(f0,f1,r)
    if last is not None:
     i=int(np.clip(np.argmax(w>0),0,n-1));k=W>1e-3;ref=np.interp(i,np.arange(n)[k],(S/np.maximum(W,1e-9))[k]);a=a-360*np.round((a[i]-ref)/360)
    W+=w;S+=w*a;last=a
   k=W>1e-3;yaw=np.interp(np.arange(n),np.arange(n)[k],(S/np.maximum(W,1e-9))[k])
  else:
   for f0,f1,src,r,off in s.faces:
    d=s._src(src)-P;a=np.unwrap(np.arctan2(d[:,0],d[:,2]))/D+off;w=s._w(f0,f1,r);i=int(np.argmax(w>0));a=a-360*np.round((a[i]-yaw[i])/360);yaw=yaw+(a-yaw)*w
  yaw=spring(yaw,20,.85);Y=rot('y',yaw);vel=np.gradient(gauss(P,1.5,axis=0,mode='nearest'),axis=0)*30;acc=np.gradient(gauss(vel,2,axis=0,mode='nearest'),axis=0)*30;lv=mv(np.swapaxes(Y,-1,-2),vel);la=mv(np.swapaxes(Y,-1,-2),acc);fl=g['fly']
  pitch=g['pitch']+fl*np.clip(lv[:,2]*.42,-28,46);roll=g['roll']+fl*np.clip(lv[:,0]*.30+la[:,0]*.03,-32,32)
  pitch,roll=spring(pitch,16,.75),spring(roll,14,.7)
  L={k:spring(g[k],w,z) for k,w,z in [('crouch',20,.8),('bend',18,.7),('twist',19,.7),('side',15,.7),('hy',15,.8),('hp',15,.8),('hr',13,.8)]}
  L['bend']=L['bend']+.9*br
  B=Y@rot('x',pitch)@rot('z',-roll);hip=np.array([0,J['legL'][1],0]);H=P+hip-np.stack([0*t,L['crouch'],0*t],-1)
  # planted feet: ankles in the world, the hips sink when a leg would be too short
  wf={'L':np.zeros(n),'R':np.zeros(n)};yf={'L':yaw.copy(),'R':yaw.copy()};ends={c:('foot'+c if not s.r6 else None) for c in 'LR'}
  leg={c:(np.linalg.norm(J['shin'+c]-J['leg'+c])+np.linalg.norm(J['foot'+c]-J['shin'+c]) if not s.r6 else 2.) for c in 'LR'};hf=0. if s.r6 else J['footL'][1]
  tgt={c:np.zeros((n,3)) for c in 'LR'}
  for f0,f1,Lp,Rp,yw,r in s.plants:
   w=s._w(f0,f1,r)
   for c,q in (('L',Lp),('R',Rp)):
    if q is None:continue
    q=np.broadcast_to(np.array(q,float),(n,3)) if not callable(q) else np.array([q(f) for f in s.F]);u=w>=wf[c];tgt[c]=np.where(u[:,None],q+[0,hf,0],tgt[c])
    if yw is not None:yf[c]=np.where(u,np.broadcast_to((yw['LR'.index(c)] if isinstance(yw,(tuple,list)) else yw),(n,)),yf[c])
    wf[c]=np.maximum(wf[c],w)
  # R6 people have the outer face of the leg at the joint, so aim at the middle of the leg
  mid={c:np.array([(-.5 if c=='L' else .5) if s.r6 else 0.,0,0]) for c in 'LR'}
  drop=np.zeros(n);low=np.zeros((2,n))
  for c in 'LR':
   wt=wf[c]
   if wt.max()<=0:continue
   h=H+mv(B,J['leg'+c]+mid[c]-hip);d=h-tgt[c];hz=np.linalg.norm(d[:,[0,2]],axis=-1);ok=np.sqrt(np.maximum((leg[c]*.995)**2-hz**2,.2));drop=np.maximum(drop,(d[:,1]-ok)*(wt>.5));low['LR'.index(c)]=np.where(wt>.5,d[:,1]-ok,np.nan)
  wt=np.maximum(wf['L'],wf['R'])
  if s.r6 and wt.max()>0:
   # stiff legs: a crouch may only go as deep as the stance is wide, so the soles stay on the ground
   with np.errstate(all='ignore'):
    import warnings;warnings.simplefilter('ignore');k=np.nan_to_num(np.nanmax(low,axis=0));up=np.minimum(k,0);H=H-np.stack([0*t,gauss(up,.8)*wt,0*t],-1);drop=np.where(k<0,0,drop)
  if wt.max()>0:drop=np.where(wt>.5,np.maximum(gauss(maximum_filter1d(drop,3),.8),drop if s.r6 else 0),0)*wt;H=H-np.stack([0*t,drop,0*t],-1)
  s.sink=drop;R,p={},{};R['lower']=B;p['lower']=H+mv(B,J['lower']-hip)
  C=B@rot('y',L['twist'])@rot('x',L['bend'])@rot('z',-L['side']);R['chest']=C;p['chest']=p['lower']+mv(B,J['chest']-J['lower'])
  hd=p['chest']+mv(C,J['head']-J['chest']);hy,hp=L['hy'],L['hp']
  for f0,f1,src,r,w0 in s.looks:
   d=mv(np.swapaxes(C,-1,-2),s._src(src)-hd);w=s._w(f0,f1,r)*w0;a=np.clip(np.arctan2(d[:,0],np.maximum(d[:,2],.05*np.linalg.norm(d,axis=-1)))/D,-68,68);b=np.clip(-np.arctan2(d[:,1],np.hypot(d[:,0],d[:,2]))/D,-42,38);hy=hy+(a-hy)*w;hp=hp+(b-hp)*w
  hy,hp=spring(hy,17,.85),spring(hp,17,.85);R['head']=C@rot('y',hy)@rot('x',hp)@rot('z',-L['hr']);p['head']=hd
  # arms
  sh=un(np.stack([g['SX'],g['SY'],g['SZ']],-1));sh=mv(Y,sh);T={}
  for c,sg in (('R',-1.),('L',1.)):T[c]=spring(np.stack([sg*g[c+'X'],g[c+'Y']+.012*br,g[c+'Z']],-1),23,.68)
  for f0,f1,src,r,w0,part in s.aims:
   w=(s._w(f0,f1,r)*w0)[:,None];q=s._src(src)
   if part=='shaft':d=un(q-(p['chest']+mv(C,J['armR']-J['chest'])));sh=un(sh+(d-sh)*w)
   else:d=un(mv(np.swapaxes(C,-1,-2),q-(p['chest']+mv(C,J['arm'+part]-J['chest']))));T[part]=T[part]+(d*.96-T[part])*w
  sh=un(spring(sh,22,.72));s.shaft=sh
  if s.r6:
   for c,sg in (('R',-1.),('L',1.)):
    a=J['arm'+c];o=p['chest']+mv(C,a-J['chest']);ax=mv(C,un(T[c]));fr=sh if c=='R' and s.weapon else mv(C,np.broadcast_to([0,0,1.],(n,3)));u=dot(fr,ax);fr=track(ax,fr,34,True) if c=='R' and s.weapon else np.where(np.abs(u)>.985,mv(C,np.broadcast_to([0,.6,.8],(n,3))),fr);G=frame(ax,fr);R['arm'+c]=G@frame(np.array([0,-1.,0]),np.array([0,0,1.])).T;p['arm'+c]=o
    if c=='R':hand=o+mv(R['armR'],np.array([-.5,-1.42,0]));haxis=ax
  else:
   def two(o,q,j0,j1,j2,pole,pr,lo=.42):
    a1,a2=J[j1]-J[j0],J[j2]-J[j1];l1,l2=np.linalg.norm(a1),np.linalg.norm(a2);d=q-o;r=np.linalg.norm(d,axis=-1,keepdims=True);d=d/np.maximum(r,1e-6);m=(l1+l2);r=np.clip(r,lo*m,.992*m);pl=un(pole-d*dot(pole,d));x=(l1*l1-l2*l2+r*r)/(2*r);y=np.sqrt(np.maximum(l1*l1-x*x,0));k=o+d*x+pl*y;e=o+d*r
    nn=np.cross(d,pl);R[j0]=frame(k-o,np.cross(nn,un(k-o)))@frame(a1,np.array(pr,float)).T;R[j1]=frame(e-k,np.cross(nn,un(e-k)))@frame(a2,np.array(pr,float)).T;p[j0],p[j1],p[j2]=o,k,e;return un(e-k),un(a2)
   def arm(c,q):
    sg=-1. if c=='R' else 1.;sw=g[c+'E']*D;o=p['chest']+mv(C,J['arm'+c]-J['chest']);pole=mv(C,np.stack([sg*(.45+np.sin(sw)),-.35*np.cos(sw)-.25,-.9*np.cos(sw)],-1));return two(o,q,'arm'+c,'fore'+c,'hand'+c,pole,[0,0,-1.])
   al={c:np.linalg.norm(J['fore'+c]-J['arm'+c])+np.linalg.norm(J['hand'+c]-J['fore'+c]) for c in 'LR'}
   d2,a2=arm('R',p['chest']+mv(C,J['armR']-J['chest']+T['R']*al['R']))
   fr=sh if s.weapon else mv(R['foreR'],np.array([0,0,1.]));u=dot(fr,d2);fr=track(d2,fr,34,True) if s.weapon else np.where(np.abs(u)>.97,mv(R['foreR'],np.array([0,0,1.])),fr);R['handR']=frame(d2,fr)@frame(a2,np.array([0,0,1.])).T;hand=p['handR']+mv(R['handR'],a2*.28);haxis=d2
  if s.weapon:
   z=track(sh,haxis,24);R['weapon']=np.stack([np.cross(sh,z),sh,z],-1);p['weapon']=hand-sh*g['slide'][:,None];s.ang=np.arccos(np.clip(np.abs(dot(sh,haxis))[:,0],0,1))/D
  if not s.r6:
   q=p['chest']+mv(C,J['armL']-J['chest']+T['L']*al['L'])
   if s.weapon and g['grip'].max()>0:
    o=p['chest']+mv(C,J['armL']-J['chest']);gp=hand+sh*g['gd'][:,None];q=q+(gp-un(gp-o)*.26-q)*g['grip'][:,None]
   d2,a2=arm('L',q);R['handL']=R['foreL']@rot('x',g['LW'])
   if s.weapon and g['grip'].max()>0:
    G=frame(d2,sh)@frame(a2,np.array([0,0,1.])).T;w=g['grip'];R['handL']=blend(R['handL'],G,w)
  # legs: in the air they trail behind the movement
  tr=np.clip(lv*.011,-.42,.42)*fl[:,None]
  for c,k,sg in (('L','A',1.),('R','B',-1.)):
   wt=wf[c];o=p['lower']+mv(B,J['leg'+c]-J['lower']);q=spring(np.stack([sg*g[k+'X'],g[k+'Y'],g[k+'Z']],-1)-tr*[1,.4,.8],13,.62)
   if s.r6:
    ax=mv(B,un(q));fr=mv(B,np.broadcast_to([0,0,1.],(n,3)))
    if wt.max()>0:h=o+mv(B,mid[c]);ax=un(ax+(un(tgt[c]-h)-ax)*wt[:,None])
    R['leg'+c]=frame(ax,fr)@frame(np.array([0,-1.,0]),np.array([0,0,1.])).T;p['leg'+c]=o+mv(B,mid[c])-mv(R['leg'+c],mid[c])
   else:
    q=o+mv(B,q*leg[c]);fw=mv(B,np.broadcast_to([.12*sg,0,1.],(n,3)))
    if wt.max()>0:q=q+(tgt[c]-q)*wt[:,None];fw=un(fw+wt[:,None]*mv(rot('y',yf[c]),np.broadcast_to([.1*sg,0,1.],(n,3))))
    two(o,q,'leg'+c,'shin'+c,'foot'+c,fw,[0,0,1.],.3);A=R['shin'+c]@rot('x',spring(g['toe'],12,.7))
    if wt.max()>0:A=blend(A,rot('y',yf[c])@rot('x',s.add.get('heel'+c,np.zeros(n))),wt)
    R['foot'+c]=A
  names=list(J)+(['weapon'] if s.weapon else []);s.names=names;s.R,s.p=R,p;M=np.zeros((n,len(names),12))
  for i,j in enumerate(names):M[:,i,:9]=np.swapaxes(np.broadcast_to(R[j],(n,3,3)),-1,-2).reshape(n,9);M[:,i,9:]=p[j]
  assert np.isfinite(M).all(),(s.id,[j for i,j in enumerate(names) if not np.isfinite(M[:,i]).all()]);s.M=M;return s
 def pt(s,f,j,l=(0,0,0)):
  i=int(np.clip(round(f)-s.f0,0,s.n-1));return s.p[j][i]+s.R[j][i]@np.array(l,float)
 def tip(s,f):return s.pt(f,'weapon',(0,CAST['weapons'][s.weapon]['top'],0))
def track(ax,want,lim=30,sym=False):
 """direction square to ax that follows want, at most lim degrees round ax per picture (sym: the opposite direction is as good)"""
 ax,want=np.asarray(ax,float),np.broadcast_to(want,np.shape(ax));o=np.zeros_like(ax);pr=None
 for i in range(len(ax)):
  a=ax[i];v=want[i]-a*(want[i]@a);m=np.linalg.norm(v)
  if pr is None:
   if m<.05:v=np.cross(a,[1.,.2,.1]);m=np.linalg.norm(v)
   pr=v/m;o[i]=pr;continue
  q=pr-a*(pr@a);q=q/max(np.linalg.norm(q),1e-6)
  if m>1e-4:
   v=v/m;v=-v if sym and v@q<0 else v;t=np.arctan2(np.cross(q,v)@a,q@v);t=np.clip(t*min(1.,m/.25),-lim*D,lim*D);q=q*np.cos(t)+np.cross(a,q)*np.sin(t)
  pr=q/np.linalg.norm(q);o[i]=pr
 return o
def blend(A,B,w):
 """mix two rotations"""
 w=np.asarray(w,float)[:,None,None];M=A*(1-w)+B*w;u,_,v=np.linalg.svd(M);d=np.sign(np.linalg.det(u@v));u[:,:,2]*=d[:,None];return u@v
def boxes(av):
 """box around every body part in its joint's axes, slightly smaller than the part"""
 o={}
 for m in CAST['avatars'][av]['parts']:
  if m['joint'] in ('head',) or 'Handle' in (m['tex'] or ''):continue
  v=np.frombuffer(BIN,'f4',m['n']*3,m['v']).reshape(-1,3);a,b=o.get(m['joint'],(np.full(3,9e9),np.full(3,-9e9)));o[m['joint']]=(np.minimum(a,v.min(0)),np.maximum(b,v.max(0)))
 return o
def cuts(s,skip=('handR','foreR','armR')):
 """pictures in which the shaft goes through the own body, with the deepest place"""
 if not s.weapon:return {}
 w=CAST['weapons'][s.weapon];Y=np.linspace(w['low'],w['top'],60);X=s.p['weapon'][:,None]+s.R['weapon'][:,None,:,1]*Y[None,:,None];out={}
 for j,(a,b) in boxes(s.avatar).items():
  if j in skip or(j=='handL' and s.tr('grip').max()>0):continue
  q=np.einsum('nji,nkj->nki',np.broadcast_to(s.R[j],(s.n,3,3)),X-s.p[j][:,None]);d=np.minimum(q-(a+.12),(b-.12)-q).min(-1).max(-1);i=d>0
  if i.any():out[j]=(int(i.sum()),int(s.f0+np.argmax(d)),round(float(d.max()),2),[int(x) for x in s.F[i][[0,-1]]])
 return out
def spins(s,lim=38):
 """largest turn of a joint between two pictures, in degrees"""
 o={}
 for j in s.names:
  R=np.broadcast_to(s.R[j],(s.n,3,3));q=np.einsum('nij,nij->n',R[1:],R[:-1]);a=np.arccos(np.clip((q-1)/2,-1,1))/D;b=[(int(s.F[i+1]),int(a[i])) for i in np.argsort(-a)[:3] if a[i]>lim]
  if b:o[j]=b
 return o
def walk(P,ground,stride=1.55,width=.42,lift=.5,phase=0.):
 """feet for a walk along the points P(n,3): planted while the body passes over them. -> left, right (n,3), heel angles"""
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,[0,2]],axis=0),axis=-1))]+phase*2*stride;n=len(P);T=np.gradient(gauss(P,3,axis=0,mode='nearest'),axis=0);m=np.hypot(T[:,0],T[:,2]);k=m>=min(m.max(),max(.012,.05*m.max()));yaw=np.unwrap(np.arctan2(T[k,0],T[k,2]));yaw=gauss(np.interp(np.arange(n),np.arange(n)[k],yaw),4,mode='nearest');L2=2*stride;out=[];heel=[]
 def on(q):
  a=np.interp(q,s,np.arange(n));i=lambda c:np.interp(a,np.arange(n),c);ex=np.where(q<s[0],q-s[0],np.where(q>s[-1],q-s[-1],0));y=i(yaw);return i(P[:,0])+ex*np.sin(y),i(P[:,2])+ex*np.cos(y),y
 for sg,o in ((1.,0.),(-1.,.5)):
  ph=s/L2+o;k=np.floor(ph);u=ph-k;st=.60;a=(k+st/2-o)*L2;b=a+L2;v=np.clip((u-st)/(1-st),0,1);q=a+(b-a)*(v*v*(3-2*v));x,z,y=on(q);up=np.sin(np.pi*v)
  X=x+sg*width*np.cos(y);Z=z-sg*width*np.sin(y);ya=on(a);yb=on(b);G=lambda e:np.array([ground(e[0][i]+sg*width*np.cos(e[2][i]),e[1][i]-sg*width*np.sin(e[2][i])) for i in range(n)])
  g0,g1=G(ya),G(yb);out.append(np.stack([X,g0+(g1-g0)*(v*v*(3-2*v))+lift*up*(1+.6*np.abs(g1-g0)),Z],-1));heel.append(gauss(28*np.clip((u-.42)/.18,0,1)*(1-v)-16*np.sin(np.pi*np.clip((v-.55)/.45,0,1)),.6))
 return out[0],out[1],heel,yaw/D
def save(path,actors,cam,n=1590,**extra):
 A,b=[],bytearray()
 for s in actors:
  d=dict(id=s.id,avatar=s.avatar,weapon=s.weapon,joints=s.names,f0=s.f0,n=s.n,at=len(b),off=s.off,world=s.world)
  if s.tex:d['tex']=s.tex
  A.append(d);b+=s.M.astype('f4').tobytes()
 Path(str(path)+'.bin').write_bytes(b);Path(str(path)+'.json').write_text(json.dumps(dict(n=n,actors=A,cam=cam,**extra)))
