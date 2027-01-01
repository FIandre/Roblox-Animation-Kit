# Fast flying fight helpers: poses, paths and follow camera (numbers from thalazydog/STUDY.md). All points in Studio axes.
P=dict(
 hover=dict(root=(-6,0,0),waist=(4,0,0),neck=(4,0,0),ra=(-8,0,32),re=22,la=(-8,0,-32),le=22,rl=(16,0,2),rk=-30,rf=-28,ll=(-4,0,-2),lk=-14,lf=-30),
 fly=dict(root=(-64,0,0),waist=(-6,0,0),neck=(48,0,0),ra=(-38,0,22),re=10,la=(-38,0,-22),le=10,rl=(-4,0,2),rk=-8,rf=-40,ll=(14,0,-2),lk=-34,lf=-40),
 ram=dict(root=(-66,0,0),waist=(-4,14,0),neck=(46,-8,0),ra=(168,0,6),re=4,la=(-34,0,-26),le=20,rl=(-6,0,2),rk=-6,rf=-40,ll=(20,0,-2),lk=-46,lf=-40),
 dive=dict(root=(-30,0,0),waist=(10,-24,0),neck=(14,10,0),ra=(-60,0,44),re=40,la=(60,0,-40),le=30,rl=(78,0,0),rk=-6,rf=-20,ll=(30,0,-2),lk=-96,lf=-30),
 kick=dict(root=(14,0,0),waist=(-26,-16,0),neck=(-14,8,0),ra=(-40,0,58),re=26,la=(30,0,-62),le=30,rl=(72,0,0),rk=-2,rf=-8,ll=(4,0,-4),lk=-78,lf=-30),
 crouch=dict(root=(-34,0,0),waist=(-18,0,0),neck=(40,0,0),ra=(62,0,14),re=14,la=(-52,0,-44),le=26,rl=(92,0,8),rk=-104,rf=30,ll=(34,0,-8),lk=-84,lf=20),
 skid=dict(root=(-22,18,0),waist=(-26,10,0),neck=(38,-14,0),ra=(70,0,10),re=8,la=(-64,0,-58),le=24,rl=(74,0,14),rk=-92,rf=30,ll=(-8,0,-22),lk=-44,lf=30),
 kneel=dict(root=(-8,0,0),waist=(-26,0,0),neck=(16,0,0),ra=(40,0,6),re=34,la=(26,0,-8),le=40,rl=(88,0,4),rk=-92,rf=4,ll=(4,0,-4),lk=-94,lf=-30),
 stand=dict(root=(0,0,0),waist=(0,0,0),neck=(0,0,0),ra=(4,0,8),re=12,la=(4,0,-8),le=12,rl=(6,0,5),rk=-8,rf=2,ll=(-4,0,-5),lk=-6,lf=10),
 flung=dict(root=(38,0,0),waist=(-34,0,0),neck=(-22,0,0),ra=(84,0,26),re=14,la=(84,0,-26),le=14,rl=(62,0,6),rk=-26,rf=-30,ll=(46,0,-6),lk=-14,lf=-30),
 throw=dict(root=(-34,0,0),waist=(-26,34,0),neck=(30,-26,0),ra=(88,0,-18),re=4,la=(-48,0,-34),le=30,rl=(-14,0,4),rk=-20,rf=-40,ll=(44,0,-2),lk=-60,lf=-30),
 cast=dict(root=(-4,0,0),waist=(-4,22,0),neck=(2,-18,0),ra=(84,0,4),re=6,la=(-26,0,-36),le=30,rl=(12,0,2),rk=-26,rf=-30,ll=(-6,0,-2),lk=-10,lf=-30),
 charge=dict(root=(8,0,0),waist=(10,0,0),neck=(14,0,0),ra=(158,0,14),re=10,la=(120,0,-52),le=18,rl=(18,0,2),rk=-36,rf=-30,ll=(-8,0,-2),lk=-12,lf=-30),
 brace=dict(root=(10,0,0),waist=(-12,0,0),neck=(4,0,0),ra=(66,0,-8),re=10,la=(70,0,10),le=10,rl=(30,0,2),rk=-44,rf=-20,ll=(4,0,-2),lk=-24,lf=-30),
 wind=dict(root=(-14,0,0),waist=(2,-34,0),neck=(12,28,0),ra=(-46,0,30),re=20,la=(50,0,-30),le=30,rl=(30,0,2),rk=-60,rf=-30,ll=(-16,0,-2),lk=-20,lf=-30),
 swing=dict(root=(-10,0,0),waist=(6,30,0),neck=(8,-24,0),ra=(122,0,-6),re=4,la=(-50,0,-40),le=20,rl=(-14,0,2),rk=-16,rf=-40,ll=(40,0,-2),lk=-50,lf=-30),
)
# Staff in the root frame: lean forward, sideways sweep, roll.
STAFF=dict(hover=(38,14,8),fly=(6,6,0),cast=(84,-4,0),brace=(14,-78,0),charge=(4,4,0),wind=(-62,10,0),swing=(72,-6,0),flung=(34,18,0),skid=(58,16,0),kneel=(4,6,0),stand=(6,14,6),crouch=(50,20,0),ram=(12,-4,0))
JF=dict(root='rt',waist='wa',neck='ne')
def jq(a):return Q((1,0,0),rad(a[0]))@Q((0,0,1),rad(a[1]))@Q((0,1,0),rad(-a[2]))
def pick(list_,t):
 r=list_[0]
 for e in list_:
  if t>=e[0]-1e-9:r=e
 return r
CURVE=dict(launch=lambda u:1-(1-u)**2.6,fall=lambda u:u**1.4,ram=lambda u:u**1.6,even=lambda u:u,soft=lambda u:u*u*(3-2*u))
def where(way,t):
 i=0
 while i<len(way)-1 and t>=way[i+1][0]-1e-9:i+=1
 leg=way[i]
 if i==0:return V(leg[2]),None
 a=V(way[i-1][2]);b=V(leg[2]);u=min(1,max(0,(t-leg[0])/(leg[1]-leg[0])));k=CURVE[leg[3]](u)
 p=a.lerp(b,k)
 if len(leg)>4:p+=V(leg[4])*4*k*(1-k)
 return p,(leg[3] if u<1 else None)
KEYS=('ra','la','rl','ll','rk','lk','rf','lf','root','waist','neck')
class Body:
 # Pose blending plus follow-through; angles become quaternions, blended every frame.
 def __init__(s,fr,way,act,soft):
  s.fr,s.way,s.act,s.soft=fr,way,act,soft;s.now={};s.look=None;s.staff=None;s.tail=[2,0,0];s.tv=[0,0];s.bank=0;s.fix=None;s.want=None;s.vel=V((0,0,0))
 def goal(s,name):
  p=P[name];g={}
  for k in KEYS:
   v=p[k]
   if k in('rk','lk','rf','lf'):v=(v,0,0)
   m=s.soft if k in('rl','ll','rk','lk') and name!='kick' else 1
   g[k]=jq((v[0]*m,v[1],v[2]*m))
  if s.fr:
   g['ra']=g['ra']@jq((p['re']*.6,0,0));g['la']=g['la']@jq((p['le']*.6,0,0))
  else:g['re']=jq((p['re'],0,0));g['le']=jq((p['le'],0,0))
  return g
 def step(s,t,dt,other,rate=.045):
  e=pick(s.act,t);name=e[1];rate=e[2] if len(e)>2 else rate
  k=1-math.exp(-dt/rate) if s.now else 1
  for key,q in s.goal(name).items():
   if key in s.now and s.now[key].dot(q)<0:q=-q
   s.now[key]=s.now[key].slerp(q,k) if key in s.now else q
  if s.fr:
   g=STAFF.get(name,STAFF['hover']);s.staff=list(g) if s.staff is None else [a+(b-a)*k for a,b in zip(s.staff,g)]
  p,_=where(s.way,t);p1,_=where(s.way,t+.02);p0,_=where(s.way,max(0,t-.02));v=(p1-p0)/.04
  d=other-p
  travel=v.length>8
  if name in('fly','ram') and travel:d=v
  elif name in('flung','skid') and travel:d=-v
  flat=V((d.x,0,d.z))
  if flat.length>.05:want=math.atan2(-d.x,-d.z)         # Studio heading, 0 looks along -z
  else:want=s.look[0] if s.look else 0
  climb=max(-1.25,min(1.25,atan2(d.y,flat.length))) if name in('fly','ram') else (max(-.5,min(.5,atan2(d.y,flat.length))) if name in('cast','hover','brace','wind','swing','throw') else 0)
  if s.look is None:s.look=[want,climb]
  kk=1-math.exp(-dt*20)
  s.look[0]+=((want-s.look[0]+pi)%(2*pi)-pi)*kk;s.look[1]+=(climb-s.look[1])*kk
  # bank into the bow of the path
  ac=(where(s.way,t+.04)[0]-2*p+where(s.way,max(0,t-.04))[0])/.0016;right=V((cos(s.look[0]),0,-sin(s.look[0])))
  tb=max(-28,min(28,-ac.dot(right)*.05)) if name in('fly','ram') else 0
  s.bank+=(tb-s.bank)*(1-math.exp(-dt/.09))
  s.vel+=(v-s.vel)*(1-math.exp(-dt/.06))
  return p,rz(deg(s.look[0]))@ee(deg(s.look[1]))@jq((0,0,s.bank)),v,name
 def apply(s,a,p,R,dt,lift=0,mid=.95):
  o=a.o;pre='F.' if s.fr else 'B.';N_=s.now
  rot=R@N_['root'];pt=xyz(p)-rot@V((0,0,mid));pt.z+=lift
  o[pre+'root'].location=pt;a.note(o[pre+'root'],'location');a.q(pre+'root',rot)
  a.q(pre+('chest' if s.fr else 'UpperTorso'),N_['waist']);a.q(pre+('neck' if s.fr else 'Head'),N_['neck'])
  for i,sd in enumerate('lr'):
   names=['F.'+j+'LR'[i] for j in ('hip','knee','ankle')] if s.fr else ['B.'+('Left','Right')[i]+j for j in ('UpperLeg','LowerLeg','Foot')]
   for nm,k in zip(names,(sd+'l',sd+'k',sd+'f')):a.q(nm,N_[k].copy())
  if not s.fr:
   for sd,S_ in (('l','Left'),('r','Right')):
    a.q('B.'+S_+'UpperArm',N_[sd+'a'].copy());a.q('B.'+S_+'LowerArm',N_[sd+'e'].copy());a.q('B.'+S_+'Hand',jq((8,0,0)))
  else:
   ch=N_['waist'];a.q('F.armL',N_['la'].copy());qt=N_['ra'].copy();a.q('F.armR',qt.copy())
   l,sw,ro=s.staff;sq=ee(-l,sw,0)@rz(ro);s.want=sq@V((0,0,1))
   if s.fix:sq=s.want.rotation_difference(V(s.fix[a.f]))@sq
   a.q('F.grip',qt.inverted()@ch.inverted()@sq)
   # hair and hem trail in the wind
   hd=rot@ch@N_['neck'];w=V((0,0,-1))*26-xyz(s.vel)*.55
   L=hd.inverted()@w;tb=max(-72,min(9,deg(atan2(L.y,max(.15*L.length,-L.z)))));tc=max(-26,min(26,deg(atan2(-L.x,max(.3*L.length,-L.z)))))
   for i,g in enumerate((tb,tc)):
    s.tv[i]+=((g-s.tail[i])*95-s.tv[i]*13)*dt;s.tail[i]+=s.tv[i]*dt
   s.tail[0]=max(-76,min(12,s.tail[0]))
   b,c=s.tail[0],s.tail[1];spread=min(9,abs(b)*.12)
   a.q('F.tailR',ee(b,c-spread*.3,spread));a.q('F.tailL',ee(b*.93,c+spread*.3,-spread))
   flex=[]
   for i,sd in enumerate('lr'):
    h,kn,an=N_[sd+'l'],N_[sd+'k'],N_[sd+'f'];Rk=h@kn;Ra=Rk@an
    ax=V((.34*(2*i-1),0,-.52))+h@V((0,0,-.852))+Rk@V((0,0,-.72))
    px=ch.inverted()@ax;d=ch.inverted()@Rk@Ra.inverted()@ch;nm='F.calf'+'LR'[i]
    a.q(nm,d);o[nm].location=px-d@px+ch.inverted()@Rk@V((0,0,.018));a.note(o[nm],'location')
    r=h@V((0,0,-1));flex.append(max(0.,deg(atan2(r.y,-r.z))-17.))
   cx=deg(ch.to_euler().x)
   a.q('F.hem',ee(max(-16,b*.2)+.61*max(flex)-cx*.55,c*.3+(flex[0]-flex[1])*.09,0))
def vdir(yaw,pitch):
 y,p=rad(yaw),rad(pitch);return V((sin(y)*cos(p),-sin(p),-cos(y)*cos(p)))
def shots(keys,T,HF,HB,rdt,Hb=5.4):
 # Causal follow, then the smallest pull-back that keeps both bodies in the picture.
 n_=len(T);prm=('mix','yaw','pitch','share','lens','tilt','aim');cur=None;foc=None;out=[];last=None
 for i,t in enumerate(T):
  k=pick(keys,t);g=k[1];cut=k is not last and g.get('cut');last=k
  h,f=HB[i],HF[i]
  if cur is None or cut:cur={q:g[q] for q in prm};foc=h.lerp(f,cur['mix']);foe=f.lerp(h,cur['mix'])
  e=1-math.exp(-rdt[i]/g.get('time',.3))
  for q in prm:cur[q]+=(g[q]-cur[q])*e
  tg=h.lerp(f,cur['mix']);foc=foc.lerp(tg,1-math.exp(-rdt[i]/g.get('follow',.17)));lag=tg-foc;mx=g.get('lag',15)
  if lag.length>mx:foc=tg-lag.normalized()*mx
  foe=foe.lerp(f.lerp(h,cur['mix']),1-math.exp(-rdt[i]/.2))
  out.append((foc.copy(),foe.copy(),dict(cur),k,cut))
 def view(i,s):
  fo,fe,c,k,_=out[i];d=vdir(c['yaw'],c['pitch']);dist=Hb/(c['share']*2*math.tan(rad(c['lens'])/2))*s
  cam=fo-d*dist;aim=fo.lerp(fe,c['aim'])
  if k[1].get('stand'):cam=V(k[1]['stand'])
  return cam,aim,c
 def fits(i,s):
  cam,aim,c=view(i,s);f=(aim-cam).normalized();r=f.cross(V((0,1,0))).normalized();u=r.cross(f);th=math.tan(rad(c['lens'])/2)
  who=(HB[i],HF[i]) if out[i][3][1].get('both',True) else (HB[i].lerp(HF[i],round(c['mix'])),)
  for p in who:
   d=p-cam;z=d.dot(f)
   if z<1:return False
   m=2.9/z/th
   if abs(d.dot(r))/z/th/(16/9)+m/(16/9)>.93 or abs(d.dot(u))/z/th+m>.92:return False
  return True
 S=[]
 for i in range(n_):
  s=1.
  while s<3 and not fits(i,s):s+=.04
  S.append(s)
 # look ahead, smooth, never across a cut
 seg=[0]
 for i in range(1,n_):seg.append(seg[-1]+(1 if out[i][4] else 0))
 def nb(i,w):return [j for j in range(max(0,i-w),min(n_,i+w+1)) if seg[j]==seg[i]]
 M_=[max(S[j] for j in nb(i,7)) for i in range(n_)]
 sm=[]
 for i in range(n_):
  js=nb(i,9);w=[math.exp(-((j-i)/5)**2) for j in js];sm.append(sum(M_[j]*q for j,q in zip(js,w))/sum(w))
 return [view(i,s) for i,s in enumerate(sm)],sm,S
