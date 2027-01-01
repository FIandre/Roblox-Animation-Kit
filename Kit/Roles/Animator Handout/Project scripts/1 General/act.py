# act.py : acting layer on top of fly.py. Bodies overshoot and settle, lean into their flight, aim exactly, recoil from every shot and roll through dodges.
# Angles as in fly.py: (pitch, turn, side). Root: minus = leaning forward. Turn plus = right shoulder forward. Arm side: right plus, left minus = outward. Knees minus = bent.
P.update(
 hover=dict(root=(-8,10,4),waist=(5,-8,-3),neck=(4,-2,-2),ra=(-2,0,44),re=28,la=(16,0,-42),le=40,rl=(42,0,5),rk=-74,rf=-24,ll=(-12,0,-7),lk=-22,lf=-36),
 hoverB=dict(root=(-6,-20,-5),waist=(2,10,4),neck=(3,12,2),ra=(-20,0,30),re=34,la=(30,0,-36),le=64,rl=(-16,0,8),rk=-28,rf=-32,ll=(46,0,-5),lk=-78,lf=-26),
 open=dict(root=(12,0,0),waist=(10,0,0),neck=(10,0,0),ra=(14,0,78),re=10,la=(14,0,-78),le=10,rl=(12,0,9),rk=-38,rf=-36,ll=(-16,0,-8),lk=-18,lf=-38),
 still=dict(root=(-2,-6,0),waist=(2,0,0),neck=(-6,6,0),ra=(6,0,16),re=22,la=(6,0,-16),le=22,rl=(10,0,3),rk=-22,rf=-32,ll=(-6,0,-4),lk=-14,lf=-34),
 aim=dict(root=(-12,34,-7),waist=(-6,18,0),neck=(8,-46,3),ra=(88,0,30),re=2,la=(-34,0,-44),le=54,rl=(46,0,7),rk=-74,rf=-18,ll=(-28,0,-9),lk=-20,lf=-38),
 aimL=dict(root=(-12,-34,7),waist=(-6,-18,0),neck=(8,46,-3),ra=(-34,0,44),re=54,la=(88,0,-30),le=2,rl=(-28,0,9),rk=-20,rf=-38,ll=(46,0,-7),lk=-74,lf=-18),
 palms=dict(root=(-18,0,0),waist=(-12,0,0),neck=(20,0,0),ra=(84,0,8),re=8,la=(84,0,-8),le=8,rl=(54,0,6),rk=-88,rf=-20,ll=(-18,0,-7),lk=-26,lf=-36),
 gather=dict(root=(8,0,0),waist=(-14,0,0),neck=(2,0,0),ra=(46,0,-18),re=76,la=(46,0,18),le=76,rl=(30,0,7),rk=-64,rf=-30,ll=(14,0,-7),lk=-48,lf=-34),
 aim2=dict(root=(-8,-30,10),waist=(-10,-12,0),neck=(8,40,-4),ra=(88,0,-30),re=2,la=(-20,0,-58),le=40,rl=(-24,0,9),rk=-26,rf=-38,ll=(56,0,-7),lk=-84,lf=-18),
 snipe=dict(root=(-6,30,-3),waist=(-4,14,0),neck=(6,-40,2),ra=(88,0,30),re=2,la=(76,0,44),le=52,rl=(66,0,6),rk=-102,rf=-18,ll=(-30,0,-9),lk=-22,lf=-38),
 orb=dict(root=(-6,-42,2),waist=(-4,-14,0),neck=(4,52,-2),ra=(64,0,-34),re=84,la=(90,0,-40),le=2,rl=(-26,0,9),rk=-24,rf=-38,ll=(62,0,-5),lk=-98,lf=-18),
 cast=dict(root=(-16,34,-5),waist=(-8,20,0),neck=(10,-48,2),ra=(86,0,30),re=2,la=(-44,0,-50),le=22,rl=(50,0,7),rk=-76,rf=-16,ll=(-32,0,-8),lk=-18,lf=-38),
 wind=dict(root=(8,-38,7),waist=(6,-32,0),neck=(4,64,-4),ra=(-54,0,46),re=44,la=(84,0,-30),le=4,rl=(-22,0,7),rk=-44,rf=-34,ll=(50,0,-5),lk=-82,lf=-20),
 charge=dict(root=(12,-8,0),waist=(14,0,0),neck=(14,6,0),ra=(166,0,12),re=6,la=(92,0,-76),le=10,rl=(30,0,7),rk=-66,rf=-30,ll=(-20,0,-7),lk=-24,lf=-38),
 brace=dict(root=(12,-34,4),waist=(-14,-12,0),neck=(4,42,-2),ra=(8,0,58),re=16,la=(84,0,2),le=4,rl=(54,0,6),rk=-70,rf=-14,ll=(-14,0,-8),lk=-36,lf=-34),
 guard=dict(root=(12,22,5),waist=(-20,0,0),neck=(8,-22,-2),ra=(88,0,16),re=6,la=(62,0,24),le=78,rl=(66,0,5),rk=-92,rf=-20,ll=(28,0,-6),lk=-72,lf=-30),
 flung=dict(root=(34,0,8),waist=(-34,0,0),neck=(-24,0,-6),ra=(98,0,36),re=12,la=(80,0,-50),le=30,rl=(78,0,12),rk=-26,rf=-30,ll=(46,0,-14),lk=-56,lf=-30),
 tuck=dict(root=(-14,0,0),waist=(-40,0,0),neck=(-22,0,0),ra=(66,0,8),re=70,la=(66,0,-8),le=70,rl=(112,0,6),rk=-116,rf=-20,ll=(98,0,-6),lk=-106,lf=-20),
 brake=dict(root=(24,-14,6),waist=(-22,0,0),neck=(2,12,-3),ra=(38,0,84),re=14,la=(30,0,-88),le=10,rl=(70,0,16),rk=-46,rf=-10,ll=(30,0,-18),lk=-72,lf=-24),
 fly=dict(root=(-66,0,0),waist=(-8,6,0),neck=(50,-4,0),ra=(-42,0,26),re=8,la=(-34,0,-30),le=16,rl=(-10,0,3),rk=-10,rf=-40,ll=(34,0,-3),lk=-70,lf=-40),
 ram=dict(root=(-68,0,0),waist=(-4,18,0),neck=(48,-14,0),ra=(170,0,6),re=2,la=(-40,0,-34),le=26,rl=(-10,0,3),rk=-8,rf=-40,ll=(38,0,-3),lk=-78,lf=-40),
 dive=dict(root=(-26,0,0),waist=(-16,-20,0),neck=(18,12,0),ra=(-62,0,50),re=40,la=(58,0,-44),le=34,rl=(92,0,4),rk=-86,rf=-20,ll=(20,0,-6),lk=-100,lf=-30),
 lift=dict(root=(4,-10,0),waist=(10,-8,0),neck=(8,14,0),ra=(148,0,16),re=6,la=(20,0,-46),le=26,rl=(12,0,9),rk=-14,rf=4,ll=(-14,0,-9),lk=-12,lf=16),
 plant=dict(root=(-4,12,0),waist=(-12,8,0),neck=(14,-16,0),ra=(52,0,10),re=18,la=(-20,0,-40),le=26,rl=(28,0,10),rk=-34,rf=8,ll=(-20,0,-10),lk=-18,lf=24),
 order=dict(root=(-4,-22,0),waist=(-6,-20,0),neck=(6,38,0),ra=(24,0,20),re=24,la=(92,0,-30),le=2,rl=(-14,0,11),rk=-12,rf=16,ll=(26,0,-9),lk=-34,lf=8),
 raise_=dict(root=(6,-10,0),waist=(12,-10,0),neck=(12,16,0),ra=(26,0,24),re=20,la=(158,0,-14),le=6,rl=(-10,0,10),rk=-10,rf=12,ll=(16,0,-9),lk=-22,lf=6),
 smash=dict(root=(-14,-18,0),waist=(-26,-18,0),neck=(30,28,0),ra=(-30,0,40),re=24,la=(44,0,10),le=4,rl=(-26,0,11),rk=-26,rf=26,ll=(44,0,-9),lk=-60,lf=16),
 look=dict(root=(-2,0,0),waist=(2,0,0),neck=(8,0,0),ra=(62,0,34),re=20,la=(4,0,-34),le=40,rl=(34,0,5),rk=-64,rf=-26,ll=(-10,0,-7),lk=-20,lf=-36),
 breathe=dict(root=(-8,0,0),waist=(-16,4,0),neck=(-6,-2,0),ra=(30,0,14),re=22,la=(12,0,-12),le=30,rl=(22,0,8),rk=-30,rf=8,ll=(-10,0,-8),lk=-14,lf=20),
)
STAFF.update(hoverB=(38,14,8),palms=(30,20,0),gather=(20,10,0),order=(6,10,0),raise_=(8,12,0),smash=(26,20,0),lift=(4,-6,0),plant=(3,4,0),look=(30,-24,0),breathe=(4,6,0),
 guard=(14,-78,0),brace=(12,16,0),tuck=(46,30,0),brake=(40,34,0),flung=(40,30,0),wind=(-58,14,0),charge=(6,6,0),dive=(64,24,0),still=(20,12,0),aim=(70,0,0),aimL=(40,14,0),orb=(20,34,0))
# which arm points at the target, and how far to its side (degrees)
AIM=dict(aim=dict(ra=0),aim2=dict(ra=0),snipe=dict(ra=0),aimL=dict(la=0),cast=dict(ra=0),orb=dict(la=0),palms=dict(ra=5,la=-5),guard=dict(ra=0),brace=dict(la=0),order=dict(la=0),wind=dict(la=0))
TRAVEL=('fly','ram');BACK=('flung','skid')
def rotv(q):
 # shortest rotation as a vector (radians)
 if q.w<0:q=-q
 v=V((q.x,q.y,q.z));s=v.length
 return v*(2*math.atan2(s,q.w)/s) if s>1e-9 else v*2
def expq(v):
 a=v.length
 return Q(v/a,a) if a>1e-9 else Q((1,0,0,0))
STIFF={'root':(1.05,.80),'waist':(1.0,.66),'neck':(.85,.70),'ra':(.95,.56),'la':(.90,.56),'re':(.80,.55),'le':(.80,.55),'rl':(.74,.58),'ll':(.70,.58),'rk':(.66,.56),'lk':(.62,.56),'rf':(.60,.6),'lf':(.60,.6)}
CAST=(60,30,20)      # arm outward, arm down, staff turned back inward (degrees)
class Actor(Body):
 def __init__(s,fr,way,act,soft,shots=(),spins=(),target=None):
  super().__init__(fr,way,act,soft);s.w={};s.shots=shots;s.spins=spins;s.target=target;s.point={'ra':0.,'la':0.};s.side={'ra':0.,'la':0.};s.lean=[0.,0.];s.u=V((0,0,1));s.kick=0;s.pose=None;s.drag=[0.,0.]
 def step(s,t,dt,other,rate=.045):
  e=pick(s.act,t);name=e[1];rate=(e[2] if len(e)>2 else rate);s.pose=name
  goal=s.goal(name)
  if not s.now:s.now=goal;s.w={k:V((0,0,0)) for k in goal}
  elif dt:
   for k,q in goal.items():
    f_,z=STIFF.get(k,(.8,.6));om=1.25/rate*f_;m=max(1,int(math.ceil(dt*om/.3)));h=dt/m;c=s.now[k];w=s.w[k]
    for _ in range(m):w=w+(rotv(q@c.inverted())*om*om-w*(2*z*om))*h;c=(expq(w*h)@c).normalized()
    s.now[k]=c;s.w[k]=w
  k=1-math.exp(-dt/rate) if dt else (1 if s.staff is None else 0)
  if s.fr:
   g=STAFF.get(name,STAFF['hover']);s.staff=list(g) if s.staff is None else [a+(b-a)*k for a,b in zip(s.staff,g)]
  for arm in ('ra','la'):
   on=AIM.get(name,{}).get(arm);first=s.look is None;s.point[arm]+=((1. if on is not None else 0.)-s.point[arm])*(1 if first else 1-math.exp(-dt/max(.03,rate*.8)))
   if on is not None:s.side[arm]=on
  p,_=where(s.way,t);p1,_=where(s.way,t+.02);p0,_=where(s.way,max(0,t-.02));v=(p1-p0)/.04
  tg=s.target(t) if s.target else None;tg=other if tg is None else V(tg);d=tg-p;s.u=d.normalized() if d.length>.1 else s.u;travel=v.length>8
  if name in TRAVEL and travel:d=v
  elif name in BACK and travel:d=-v
  flat=V((d.x,0,d.z));want=math.atan2(-d.x,-d.z) if flat.length>.05 else (s.look[0] if s.look else 0)
  el=atan2(d.y,flat.length)
  climb=max(-1.3,min(1.3,el)) if name in TRAVEL else max(-.6,min(.6,el*.8)) if name in ('cast','aim','aim2','snipe','aimL','orb','palms','wind','guard','brace','hover','hoverB') else 0
  if s.look is None:s.look=[want,climb]
  kk=1-math.exp(-dt*(22 if name in TRAVEL+BACK else 13));s.look[0]+=((want-s.look[0]+pi)%(2*pi)-pi)*kk;s.look[1]+=(climb-s.look[1])*kk
  # flight: bank in the bow, lean into every start and stop, legs trail behind
  h=.05;ac=(where(s.way,t+h)[0]-2*p+where(s.way,max(0,t-h))[0])/(h*h);fw=V((-sin(s.look[0]),0,-cos(s.look[0])));rt=V((cos(s.look[0]),0,-sin(s.look[0])))
  tb=max(-34,min(34,-ac.dot(rt)*.06)) if name in TRAVEL else 0
  s.bank+=(tb-s.bank)*(1-math.exp(-dt/.08));air=0 if name in TRAVEL+BACK+('skid','kneel','plant','lift','order','raise_','smash','rest','bloom','breathe','crouch','calm','wonder') else 1
  g=(max(-26,min(26,(v.dot(fw)*.42+ac.dot(fw)*.030)))*air,max(-30,min(30,(v.dot(rt)*.50+ac.dot(rt)*.036)))*air)
  for j in (0,1):s.lean[j]+=(g[j]-s.lean[j])*(1-math.exp(-dt/.09));s.drag[j]+=((v.dot(fw if j==0 else rt) if air else 0)-s.drag[j])*(1-math.exp(-dt/.16))
  s.vel+=(v-s.vel)*(1-math.exp(-dt/.06))
  R=rz(deg(s.look[0]))@ee(deg(s.look[1]))@jq((-s.lean[0],0,s.bank-s.lean[1]))
  for a_,b_,axis,turns in s.spins:
   if a_<t<b_:
    u=(t-a_)/(b_-a_);u=1-(1-u)**1.9 if abs(turns)>=1.5 else u*u*(3-2*u)*.55+(1-(1-u)**1.8)*.45;x=[0,0,0];x[axis]=360*turns*u;R=R@jq(x)
  s.kick=0.;s.arm='ra'
  for q,z,arm in s.shots:
   g_=t-q
   if g_<0:break
   if g_<.5:s.kick+=z*min(1,g_/.03)*math.exp(-g_/.085);s.arm=arm or ('la' if s.point['la']>s.point['ra'] else 'ra')
  s.kick=min(1.7,s.kick);return p,R,v,name
 def play(s,t,w,ph,R,air):
  # everything on top of the pose for this one frame; gives back the pose itself
  keep={k:q.copy() for k,q in s.now.items()};N_=s.now
  for k,x,z,f in (('ra',7,6,2.1),('la',7,-6,2.3),('rl',9,2.5,1.7),('ll',-9,-2.5,1.9),('rk',8,0,2.2),('lk',-8,0,2.0),('waist',2.6,1.2,1.5),('neck',-2.6,0,1.3),('root',3,2.6,1.1)):
   N_[k]=N_[k]@jq((x*w*sin(f*t+ph),0 if k!='root' else 3*w*sin(.8*t+ph),z*w*sin(f*.8*t+ph+1)))
  if air:                                         # legs stay behind the flight
   a=max(-30,min(30,-s.drag[0]*.55));c=max(-26,min(26,s.drag[1]*.55))
   for k in ('rl','ll'):N_[k]=jq((a,0,-c))@N_[k]
  r=s.kick
  if r>.01:
   right=s.arm=='ra';N_['root']=N_['root']@jq((9*r,(-9 if right else 9)*r,0));N_['waist']=N_['waist']@jq((5*r,(-11 if right else 11)*r,0));N_['neck']=N_['neck']@jq((-9*r,(12 if right else -12)*r,0))
   for k in ('rl','ll'):N_[k]=jq((13*r,0,0))@N_[k]
   for k in ('rk','lk'):N_[k]=N_[k]@jq((-14*r,0,0))
  rot=R@N_['root'];ch=rot@N_['waist'];up=V((0,0,1));u=xyz(s.u);sd=u.cross(up);sd=sd.normalized() if sd.length>.05 else V((1,0,0))
  for arm in ('ra','la'):
   g=s.point[arm]
   if g<.01:continue
   d=Q(up,rad(-s.side[arm]))@u
   if s.fr and arm=='ra':d=Q(up,rad(-CAST[0]))@Q(sd,rad(-CAST[1]))@d      # her arm goes out to the side, so the staff passes beside the body
   if s.arm==arm or s.pose=='palms':d=Q(sd,rad(20*r))@d
   L=(ch.inverted()@d).normalized();q=V((0,0,-1)).rotation_difference(L);N_[arm]=N_[arm].slerp(q if N_[arm].dot(q)>=0 else -q,g)
   if not s.fr:N_[arm[0]+'e']=N_[arm[0]+'e'].slerp(jq((3,0,0)),g)
  return keep
 def aimstaff(s,sq,rot):
  # the staff continues the arm while she casts
  if s.pose!='cast' and s.point['ra']<.02:return sq
  u=(rot.inverted()@(Q(V((0,0,1)),rad(CAST[2]))@Q(xyz(s.u).cross(V((0,0,1))).normalized(),rad(16*s.kick))@xyz(s.u))).normalized();z=sq@V((0,0,1));return z.rotation_difference(z.lerp(u,s.point['ra']).normalized())@sq

class Walls:
 # castle and town of world.py plus the repaired surroundings (Build/outer.py)
 def __init__(s,*t):s.t=t
 def find_nearest(s,p):return min((x.find_nearest(p) for x in s.t),key=lambda h:h[3] if h[3] is not None else 1e9)
 def ray_cast(s,o,d,l=1e9):
  h=[x for x in (t.ray_cast(o,d,l) for t in s.t) if x[0]];return min(h,key=lambda x:x[3]) if h else (None,None,None,None)
def keep_in(views,VIEW,T,HF,HB,HG,safe=(.70,.76),wide=(.86,.84)):
 """turns the camera just far enough that no picture is empty: the leading fighter (or both, where a shot asks for both) stays inside the safe part"""
 n_=len(views);add=[[0.,0.] for _ in range(n_)];look=[]
 for cam,aim,c in views:look.append((aim-cam).normalized())
 def ang(d):return math.atan2(-d.x,-d.z),math.atan2(d.y,math.hypot(d.x,d.z))
 def need(i,a):
  cam,_,c=views[i];g=pick(VIEW,T[i])[1];y0,p0=ang(look[i]);y0+=a[0];p0+=a[1];f=V((-sin(y0)*cos(p0),sin(p0),-cos(y0)*cos(p0)));r_=f.cross(V((0,1,0))).normalized();u=r_.cross(f);th=math.tan(rad(c['lens'])/2)
  def off(q,lim):
   d=q-cam;z=max(.1,d.dot(f));x,y=d.dot(r_)/z/th/(9/16),d.dot(u)/z/th;m=min(.3,2.9/z/th);lx,ly=lim[0]-min(.3,m*.8),lim[1]-m
   dx=max(0,x-lx)+min(0,x+lx);dy=max(0,y-ly)+min(0,y+ly);return -math.atan(dx*th*9/16),math.atan(dy*th),d.dot(f)>0
  lead=HF[i] if c['mix']>.5 else HB[i];second=HB[i] if c['mix']>.5 else HF[i];both=g.get('both',True)
  if not both and abs(c['mix']-g['mix'])>.03:return [0.,0.]      # the picture is still on its way from one fighter to the other
  a1=off(lead,wide if both else safe);a2=off(second,wide)
  if both:
   o=[(a1[k]+a2[k]) if a1[k]*a2[k]>=0 else a1[k] for k in (0,1)];return [max((a1[k],a2[k]),key=abs) if a1[k]*a2[k]>=0 else (a1[k]+a2[k])*.5 for k in (0,1)]
  if .12<c['mix']<.88 and abs(a2[0])+abs(a2[1])<abs(a1[0])+abs(a1[1]):return [a2[0],a2[1]]
  return [a1[0],a1[1]]
 w=[math.exp(-(j/2.6)**2) for j in range(-8,9)]
 for _ in range(34):
  e=[need(i,add[i]) for i in range(n_)]
  if max(abs(x) for q in e for x in q)<.004:break
  for k in (0,1):
   for i in range(n_):
    z=q=0
    for m,g in enumerate(w):
     j=i+m-8
     if 0<=j<n_:z+=g*max(-.9,min(.9,e[j][k]));q+=g
    add[i][k]=max(-1.1,min(1.1,add[i][k]+z/q*1.15))
 o=[]
 for i,(cam,aim,c) in enumerate(views):
  y0,p0=ang(look[i]);y0+=add[i][0];p0=max(-1.45,min(1.45,p0+add[i][1]));o.append((cam,cam+V((-sin(y0)*cos(p0),sin(p0),-cos(y0)*cos(p0)))*max(1,(aim-cam).length),c))
 print('CAMERA turned to keep the fighters in, max degrees',round(deg(max(math.hypot(*x) for x in add)),1));return o
