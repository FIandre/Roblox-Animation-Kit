# ult.py : Furina's ultimate. Motion of both fighters, the three sea guests, stage, fish, bubbles, and the camera. 30 fps, no freezes.
# Local space of both places: x = right, y = from Furina toward femme, z = up. Yaw 0 looks at femme, 180 looks at the lens.
import sys,json,math,random,pickle
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here));from engine import *
root=here.parent;work=root/'Work';NF=142
tau=film=lambda f:f
ORDER=50                                          # cast = 0-50 (1.67 s, owner's limit 2.2 s); the thrust is the order, the attack starts in the same picture
CUT2=51
FA,FB=V((3.8,25.2,0)),V((8.2,78,0));H0=math.atan2(-(FB-FA).x,(FB-FA).y);BD=(FB-FA).length
def base(f):return (FA,Q(Z,H0))
RQ=Q(Z,H0+math.pi)
def RW(p):return FA+RQ@V(p)                          # water theatre: grows round her in the same arena, y = behind her
def wld(f,v):o,q=base(f);return o+q@V(v)
HIT=(75,81,87);BURST=94
_Ch=Ch
def warp(P):
 def km(t):
  if t<=P[0][0]:return t
  for a,b in zip(P,P[1:]):
   if t<=b[0]:return a[1]+(t-a[0])*(b[1]-a[1])/(b[0]-a[0])
  return P[-1][1]+t-P[-1][0]
 return km
kmA=warp([(0,0),(7,3),(13,7),(20,11),(26,14),(36,19),(50,26),(62,31),(104,43),(108,46),(112,50),(118,54),(190,74),(218,98)])
def ChA(k,*a):      # the approved key poses, closer together; no second windup, and back to her guard at the end
 k=[x for x in k if (x[0]<=118.5 or 189<=x[0]<=218)];v0,v1=k[0][1],k[-1][1];k=[(kmA(x[0]),*x[1:]) for x in k]
 return _Ch(k+([(98.5,v1)] if k[-1][0]<98 else [])+[(114,v0,'io')],*a)
Ch=ChA
A=dict(
 pos=Ch([(0,V((0,0,0))),(26,V((0,0,0))),(200,V((0,0,0)))]),
 h=_Ch([(0,0),(3,0),(7,.7,'o'),(10.5,0,'i'),(142,0)]),
 # she faces femme from the first picture until the water has hit; 180 in the theatre = toward the lens, which stands on femme's side
 yaw=Ch([(0,0),(5,-14),(13,0,'o'),(124,0),(131,-38,'io'),(140,36,'io'),(150,-22,'io'),(160,0,'io'),(168,0),(173,-10),(178,0,'io'),(218,0),(229,180,'io')]),
 lean=Ch([(0,2),(6,12),(13,-8,'o'),(20,4),(26,-6),(34,26),(44,8),(52,16,'b'),(64,2),(92,7),(102,-8),(108,-10),(112,18,'i'),(118,20),(125,-8),(128,4),(150,-5),(158,-10),(168,10),(173,-14),(178,26,'i'),(190,20),(218,16),(229,0),(240,34,'io'),(252,36),(266,8),(275,4)]),
 roll=Ch([(0,0),(13,5),(20,-3),(52,-5),(70,5),(92,-4),(108,3),(118,0),(125,8),(135,-6),(150,5),(168,0),(178,-4),(229,0),(240,4),(266,-3)]),
 twist=Ch([(0,10),(6,-22),(13,18,'o'),(20,0),(44,-14),(52,8),(80,-10),(104,-30),(112,16,'i'),(118,18),(125,-20),(150,10),(168,-30),(173,-44),(178,26,'i'),(218,14),(229,0),(240,12),(266,-6)]),
 hand=Ch([(0,D(42,-48)),(6,D(70,-52)),(13,D(40,62),'o'),(20,D(12,80)),(26,D(10,82)),(36,D(4,-30)),(50,D(66,-34),'o'),(70,D(58,-40)),(92,D(64,-36)),(103,D(78,-8)),(108,D(82,-6)),(112,D(6,2),'i'),(118,D(4,3)),(125,D(76,34)),(132,D(84,20)),(150,D(20,76)),(160,D(14,82)),(168,D(70,20)),(173,D(112,0)),(178,D(6,4),'i'),(218,D(8,0)),(229,D(60,10)),(240,D(98,-12),'io'),(252,D(100,-14)),(266,D(64,-42)),(275,D(60,-45))],1),
 blade=Ch([(0,D(58,-12)),(6,D(96,-20)),(13,D(30,70),'o'),(20,D(-10,84)),(26,D(-16,86)),(36,D(44,-26)),(50,D(74,-20),'o'),(70,D(62,-12)),(92,D(70,-16)),(103,D(60,60)),(108,D(70,64)),(112,D(2,3),'i'),(118,D(0,4)),(125,D(70,52)),(132,D(88,36)),(150,D(0,86)),(160,D(-20,82)),(168,D(80,50)),(173,D(128,26)),(178,D(0,6),'i'),(218,D(4,2)),(229,D(70,34)),(240,D(112,-8),'io'),(252,D(114,-10)),(266,D(76,-30)),(275,D(74,-32))],1),
 left=Ch([(0,D(-35,-75)),(6,D(-60,-50)),(13,D(-80,0),'o'),(26,D(-96,-14)),(36,D(10,-40)),(50,D(-76,4),'o'),(62,D(-70,-4)),(76,D(-26,2)),(92,D(-20,6)),(103,D(-60,-30)),(112,D(-116,-24),'i'),(125,D(-78,30)),(132,D(-84,16)),(150,D(-70,-8)),(160,D(-66,10)),(168,D(-30,4)),(178,D(-124,-16),'i'),(218,D(-110,-30)),(229,D(-60,10)),(240,D(24,-26),'io'),(252,D(26,-28)),(266,D(-44,-52)),(275,D(-42,-56))],1),
 gaze=Ch([(0,1),(6,.4),(12,0),(18,1),(26,1),(38,.3),(50,1),(118,1),(127,.1),(146,.1),(153,1),(168,1),(178,1),(219,1),(222,0),(229,.8),(238,.1),(252,.1),(262,1)]),
 # what she looks at: 0 = femme, 1 = the lens
 lens=_Ch([(0,0),(14,0),(21,1),(51,1),(57,0),(142,0)]),
 tilt=Ch([(0,0),(50,0),(62,-9),(80,8),(96,-7),(108,0),(119,0),(262,0),(272,-7)]),
 ground=_Ch([(0,1),(3,1),(4,0),(10,0),(11,1),(142,1)]),
 feet=Ch([(0,((.5,.3,0),(-.5,-.4,0))),(7,((.5,.2,0),(-.5,-.5,0))),(13,((.45,-.5,.7),(-.45,-1.1,1.1)),'o'),(20,((.5,.5,0),(-.5,-.5,0))),(30,((.5,.3,0),(-.5,-.3,0))),(50,((.5,-.3,0),(-.5,.5,0))),(104,((.5,-.5,0),(-.5,.5,0))),(112,((.5,1.0,0),(-.5,-1.0,0)),'i'),(125,((.3,.1,0),(-.4,-1.9,1.0))),(150,((.3,.1,0),(-.4,-1.6,.9))),(160,((.4,-1.2,.7),(-.4,.7,.8))),(169,((.5,-1.0,0),(-.5,.8,0))),(173,((.6,-1.3,0),(-.5,.9,0))),(178,((.5,1.4,0),(-.5,-1.2,0)),'i'),(218,((.5,1.2,0),(-.5,-1.1,0))),(229,((.5,.2,0),(-.5,-.3,0))),(240,((.5,-1.5,0),(-.4,.3,0)),'io'),(252,((.5,-1.5,0),(-.4,.3,0))),(266,((.5,-.3,0),(-.5,.4,0)))]))
K0=D(12,66)
kmB=warp([(0,0),(124,46),(138,53),(160,62),(178,67),(192,75),(199,81),(206,87),(213,93),(214,94),(246,126),(252,132)])
Ch=lambda k,*a:_Ch([(kmB(x[0]),*x[1:]) for x in k],*a)
B=dict(
 pos=Ch([(0,V((0,BD,0))),(192,V((0,BD,0))),(195,V((1.0,BD+1.4,0)),'o'),(199,V((.9,BD+1.6,0))),(202,V((-.9,BD+2.6,0)),'o'),(206,V((-.8,BD+2.8,0))),(209,V((0,BD+3.6,0)),'o'),(214,V((0,BD+3.6,0))),(246,V((.6,BD+8.5,0)),'l'),(252,V((.6,BD+9.1,0)),'o')]),
 h=Ch([(0,0),(213,0),(227,13,'o'),(246,-1.8,'i'),(250,-1.45,'o'),(254,-1.85,'i')]),
 spin=Ch([(0,0),(213,0),(246,448,'io'),(252,444)]),
 drop=Ch([(0,1.06),(138,1.06),(146,1.12),(160,.3),(178,.25),(188,.5),(192,.45),(195,.8,'o'),(199,.5),(202,.85,'o'),(206,.5),(209,.95,'o'),(213,1.0),(218,0,'o')]),
 lean=Ch([(0,24),(128,24),(138,4),(148,20),(160,-4),(176,2),(188,16),(192,10),(195,-18,'o'),(199,4),(202,-20,'o'),(206,6),(209,-22,'o'),(213,26),(218,-30,'o'),(232,-16),(246,-4)]),
 roll=Ch([(0,0),(150,0),(192,0),(195,14,'o'),(199,4),(202,-16,'o'),(206,-3),(209,6,'o'),(214,0),(224,10),(246,2)]),
 twist=Ch([(0,-8),(140,-4),(160,-10),(188,-22),(192,-14),(195,26,'o'),(199,0),(202,-34,'o'),(206,-10),(209,10,'o'),(214,0),(224,16),(246,0)]),
 grip=Ch([(0,V((1.35,1.15,.4))),(144,V((1.35,1.15,.4))),(160,V((1.1,1.0,-.1))),(178,V((.85,1.2,-.25))),(192,V((.75,1.25,-.1))),(195,V((.9,.9,.2)),'o'),(199,V((.75,1.2,-.1))),(202,V((.8,.8,.0)),'o'),(206,V((.75,1.2,0))),(209,V((.9,.85,.35)),'o'),(214,V((.9,1.0,-.3))),(220,V((1.45,.7,.9)),'o'),(246,V((1.6,.3,.0)))]),
 shaft=Ch([(0,K0),(144,K0),(160,D(-40,60)),(178,D(-68,42)),(192,D(-72,46)),(195,D(-60,66),'o'),(199,D(-74,40)),(202,D(-86,20),'o'),(206,D(-70,30)),(209,D(-70,60),'o'),(214,D(-60,20)),(220,D(0,80),'o'),(246,D(60,80))],1),
 slide=Ch([(0,1.5)]),
 hold=Ch([(0,0),(150,0),(166,1),(213,1),(216,0,'o')]),
 free=Ch([(0,V((-.7,.6,-1.45))),(128,V((-.7,.6,-1.45))),(140,V((-1.0,1.1,.5))),(152,V((-1.0,.9,-.6))),(213,V((-1,1,-.3))),(219,V((-1.5,.6,.9)),'o'),(246,V((-1.6,.2,.2)))]),
 gaze=Ch([(0,1),(214,1),(217,0),(275,0)]),
 look=Ch([(0,0),(124,0),(136,1),(148,1),(156,0)]),        # 1 = up at the falling night
 feet=Ch([(0,((.5,-1.25,0),(-.65,1.0,0))),(146,((.5,-1.25,0),(-.65,1.0,0))),(160,((.7,-.9,0),(-.6,.8,0))),(192,((.7,-1.1,0),(-.6,.9,0))),(213,((.8,-1.0,0),(-.7,.9,0))),(219,((.5,-.8,.9),(-.55,.7,.6)),'o'),(246,((.5,.1,.15),(-.55,.3,.1)))]))
Ch=_Ch
# ---------------- fighters ----------------
def fighterA(f):
 o,q=base(f);p=wld(f,soft(A['pos'],f,0)+V((0,0,max(0,A['h'](f)))));W=q@rz(A['yaw'](f));k=A['lens'](f);eye=(wld(f,V((0,BD,3.6)))).lerp(CP[f],k)
 if 14<f<26:eye=eye.lerp(p+W@V((0,3,0)),1-A['gaze'](f))
 br=math.sin(f*.16)*.8
 S=dict(pos=p,W=W,lean=A['lean'](f)+br,roll=A['roll'](f),twist=A['twist'](f),hand=A['hand'](f),blade=A['blade'](f),left=A['left'](f),feet=[p+W@V(v) for v in A['feet'](f)],ground=A['ground'](f),eye=eye,gaze=A['gaze'](f))
 ob,g,tip,butt=solveA(S);ob['Furina | Head']=ob['Furina | Head']@ry(A['tilt'](f)).to_matrix().to_4x4();return ob,dict(A_grip=g,A_tip=tip)
def fighterB(f):
 q=Q(Z,H0);hh=B['h'](f);p=FA+q@(B['pos'](f)+V((0,0,hh)));W=q@rz(180);sp=B['spin'](f);mid=V((0,0,2.6))
 body=p
 if sp:S_=W@rx(sp);p=p+mid-S_@mid;W=S_;hi=V((0,0,1.86-B['drop'](f)));body=p+S_@hi-hi      # hips turn round the same middle as the feet
 eye=(FA+V((0,0,3.6))).lerp(FB+q@V((0,-6,16)),B['look'](f));air=max(0,min(1,(f-BURST+1)/4))
 ft=[p+W@V(v) for v in B['feet'](f)];br=math.sin(f*.17+1)
 S=dict(pos=body,W=W,drop=B['drop'](f),lean=B['lean'](f)+br,roll=B['roll'](f),twist=B['twist'](f),grip=B['grip'](f)+V((0,0,.04*br)),shaft=B['shaft'](f),slide=B['slide'](f),hold=B['hold'](f),free=B['free'](f),gaze=B['gaze'](f),feet=ft,footup=[air,air],eye=eye)
 ob,g,t,b,e=solveB(S);return ob,dict(B_grip=g,B_tip=t,B_butt=b),e
# ---------------- camera: (frame, position, target, vertical lens angle, roll), straight between keys, then smoothed inside each place ----------------
c0=pickle.load(open(root.parent/'Test Fight/Work/cam.pkl','rb'))[-1];inv=lambda p:tuple(Q(Z,H0).inverted()@(V(p)-FA))
CAM=[(0,inv(c0[0]),inv(c0[3]),c0[2],0),(2,inv(c0[0]),inv(c0[3]),c0[2],0),(7,(19,-8,7.5),(0,0,4.2),50,-5),(10.5,(13.5,3,4.4),(0,0,4.8),50,-5),(14,(10.6,5.6,2.5),(0,0,4.8),47,-6),(19,(8.0,8.2,2.6),(0,0,4.5),44,-4),(22,(5.2,9.7,3.4),(0,0,4.5),43,-1),(26,(-.2,10.5,4.5),(0,0,4.5),42,3),(31,(-.4,10.2,4.8),(0,0,4.55),38,0),(43,(0,9.3,4.95),(0,0,4.75),29,0),(46,(-.1,9.6,4.9),(0,0,4.75),32,0),(50,(-.8,10.6,4.7),(0,0,4.8),42,0),(54,(-9.5,9.5,5),(0,.5,4.7),54,-3),(58,(-14.5,-2.5,5.8),(0,1.5,4.5),58,0),(62,(-7.2,-16.6,6),(-1.9,2.8,4.5),61,2),(66,(-7.2,-16.6,5.7),(-2.0,3,4.5),62,1),(69.5,(-14.5,0,6),(-1.5,17,4.4),63,-3),(72.5,(-16.5,17,7),(-.5,BD-13,4),63,-5),(75.5,(-15,BD-17,5.6),(0,BD,3.4),58,-3),(87,(-11,BD-18,4.4),(0,BD+2,3.6),56,2),(94,(-10,BD-18.5,3.6),(0,BD+3,4.2),54,0),(103,(-12,BD-21,3.8),(0,BD+4,8.5),66,4),(111,(-13,3,6.5),(0,BD-20,7),62,0),(119,(-7.4,-16,5.9),(-1.9,3,5.0),61,0),(142,(-6.2,-17.6,5.3),(-1.85,3,4.6),58,0)]
def lin(k,f):
 if f<=k[0][0]:return k[0][1:]
 for a,b in zip(k,k[1:]):
  if f<=b[0]:u=(f-a[0])/(b[0]-a[0]);return tuple(mix(V(x) if isinstance(x,tuple) else x,V(y) if isinstance(y,tuple) else y,u) for x,y in zip(a[1:],b[1:]))
 return tuple(V(x) if isinstance(x,tuple) else x for x in k[-1][1:])
JOLT={27:.05,50:.10,75:.07,81:.07,87:.08,94:.16,126:.05}
CPL=[];CAMO=[]
class _C:
 def __getitem__(s,t):return CPL[min(NF-1,int(round(film(t))))]
CP=_C()
for f in range(NF):
 w=2.4;r=[0]*4;z=0
 for d in range(-7,8):
  g=math.exp(-.5*(d/w)**2);x=lin(CAM,tau(max(0,min(NF-1,f+d))));x=[V(x[0]),V(x[1]),x[2],x[3]];r=[x[i]*g+(r[i] if z else x[i]*0) for i in range(4)];z+=g
 p,t,l,ro=[x/z for x in r]
 if f==0:p,t,l,ro=V(inv(c0[0])),V(inv(c0[3])),c0[2],0
 p=p+V((.10*math.sin(f*.11),.05*math.sin(f*.09+2),.08*math.sin(f*.13+1)))*min(1,f/12);dist=(t-p).length
 for h,a in JOLT.items():
  q=f-film(h)
  if 0<=q<15:k=math.exp(-q/4.2);p=p+V((.55*math.sin(h),.3,.8))*(a*.3*dist**.75*k*math.cos(q*2.25));ro+=a*18*k*math.sin(q*2.25+.8)
 p.z=max(.8,p.z);P,T=wld(f,p),wld(f,t);CPL.append(P);CAMO.append((P,(T-P).to_track_quat('-Z','Y')@Q(Z,rad(ro)),l,T))
# ---------------- props: name -> (kind, [10 numbers per picture: place, turn xyzw, size]) ----------------
CLIMB=Ch([(0,0),(31,0),(42,.62),(47,.5),(51,.2)])
PROPS={};UP=Q()
def prop(name,kind,fn):PROPS[name]=(kind,[fn(tau(f)) for f in range(NF)])
OFF=(V((0,0,-50)),Q(),V((0,0,0)))
def e(u,k='io'):return EASE[k](max(0,min(1,u)))
def back(f):return 1-e((f-118)/18)                     # the normal arena comes back: the fight goes on
def face(d):return d.to_track_quat('Y','Z') if d.length>1e-5 else Q()
GUEST=('Usher octopus','Chevalmarin seahorse','Crabaletta crab');POP=(27,29,31);LEAP=(50,51,52)
def toy(i,f):        # place of guest i on the toy stage, arena space (x mirrored: the stage faces the lens)
 u=e((f-POP[i])/5,'b') if f>=POP[i] else 0;bob=.09*math.sin(f*.5+i*1.9)*(1 if f>POP[i]+4 else 0);return V((-(-.86,0,.86)[i],3.35,1.95+1.05*u+bob+CLIMB(f)-.9*e((f-45)/4)))
def gpos(i,f):
 """local place of guest i: straight out of the stage at femme, through her, round her, up with the water"""
 go=LEAP[i];hit=HIT[i];sd=(-1,1,0)[i];tgt=V((0,BD+(0,1.6,2.8)[i],3.4))
 if f<=go:return toy(i,f)
 if f<=hit:
  u=(f-go)/(hit-go);u=.45*u+.55*u*u;a=toy(i,go);b=V((sd*(5 if sd<0 else 13),BD*.42,11 if sd else 19));return a*(1-u)**2+b*2*u*(1-u)+tgt*u*u
 if f<BURST:
  u=(f-hit)/(BURST-hit);a=rad((210,35,90)[i]+300*u);r=6.2*min(1,(f-hit)/3.5,(BURST-f)/2.5+.25);return V((math.cos(a)*r,BD+3.6+math.sin(a)*r,3.4*(1-u)+1.0+4*math.sin(math.pi*u)))
 u=(f-BURST)/18;a=rad((150,-90,30)[i]+420*u);return V((math.cos(a)*5.4,BD+3.6+math.sin(a)*5.4,1+17*EASE['o'](min(1,u))))
def guest(i):
 def fn(f):
  q=Q(Z,H0);go=LEAP[i]
  if f<POP[i]-1 or f>=BURST+18:return OFF
  s0=.58;qa=RQ@rz(180+14*math.sin(f*.3+i*2))@ry(9*math.sin(f*.4+i*1.3))
  if f<=go:return wld(f,toy(i,f)),qa,V((s0,s0,s0*(1+.14*math.sin(f*.5+i*1.9+1.2))))
  p=gpos(i,f);d=gpos(i,f+.5)-gpos(i,f-.5) if not f in(HIT[i],BURST) else gpos(i,f+1)-p;k=e((f-go)/12);s=(s0+(2.5-s0)*k)*(1-e((f-BURST-12)/6));sp=min(1.5,d.length/3)*k
  return wld(f,p),qa.slerp(q@face(d),e((f-go)/5)),V((s*(1-.18*sp),s*(1+.45*sp),s*(1-.18*sp)))
 return fn
for i,n in enumerate(GUEST):prop(n,('octopus','seahorse','crab')[i],guest(i))
def grow(pos,q,s,H_,a,b,w=14,w2=17):      # comes up out of the floor at a, sinks back from b
 def fn(f):
  u=e((f-a)/w,'o');d=e((f-b)/w2,'i')
  if f<a or d>=1:return OFF
  return RW(V(pos)-V((0,0,H_*(1-u+d)))),RQ@(q(f) if callable(q) else q),s
 return fn
prop('Theatre | floor','stagefloor',lambda f:(RW((0,0,.02)),RQ,V((1,1,0))*e((f-15)/12,'i')*(1-e((f-118)/18,'o'))+V((0,0,1))) if 15<f<136 else OFF)      # dark water spreads from the sword stroke and stays
rise=lambda f:e((f-21)/6,'b')
prop('Theatre | toy stage','ledge',lambda f:(RW((0,-3.35,-3.6+3.6*rise(f)+CLIMB(f)-5*e((f-51)/4))),RQ,V((1,1,1))) if 21<f<56 else OFF)
prop('Theatre | proscenium arch','arch',grow((0,7,0),Q(),V((1,1,1)),13.5,14,52,10,10))
prop('Theatre | wheel','wheel',grow((3.1,2.6,3.0),lambda f:rz(-10)@ry(f*4),V((1,1,1)),5.3,16,50,9,7))
for i in range(5):
 x=(-6,-3,0,3,6)[i];prop(f'Theatre | spotlight {i+1}','cone',lambda f,x=x,i=i:(RW((x*1.1,4.5,15)),RQ@ry(x*-1.6+(7 if i%2 else -7)*math.sin(f*.05+i)),V((1,1,1))*max(.0001,e((f-(13 if i==2 else 20))/5)*(1-e((f-52)/7)))) if 13<f<59 else OFF)
rnd=random.Random(4)
for i in range(18):       # a school of fish circles behind her, one way round, like water round a drain
 a0,r,z,v,s=rnd.uniform(0,360),rnd.uniform(4.6,6.6),rnd.uniform(2.6,9.5),1.5*rnd.uniform(2.0,2.9),rnd.uniform(.7,1.25)
 def fn(f,a0=a0,r=r,z=z,v=v,s=s):
  k=e((f-15-(a0%6))/6)*(1-e((f-52-(a0%4))/8))
  if k<=0:return OFF
  P=lambda t:V((math.cos(rad(a0+v*t))*r,1.5+math.sin(rad(a0+v*t))*r*.55+r*.55,z+.5*math.sin(t*.1+a0)));p=P(f);return RW(p+V((0,0,5*e((f-51)/14)))),RQ@face(P(f+.5)-P(f-.5))@rz(14*math.sin(f*.9+a0)),V((s,s,s))*k
 prop(f'Fish {i+1:02}','fish',fn)
for i in range(70):       # rain that falls upward, as bubbles
 x,y,z0,v,s=rnd.uniform(-9,9),rnd.uniform(-7,9),rnd.uniform(0,16),1.5*rnd.uniform(.07,.2),rnd.uniform(.07,.3)
 def fn(f,x=x,y=y,z0=z0,v=v,s=s,i=i):
  k=e((f-6-i%6)/6)*back(f)
  if i%2 and 98<f<118:k*=abs(f-108)/10
  if k<=0:return OFF
  m=e((f-50-i%4)/10);k*=abs(1-2*m);z=(z0+v*(f+14*e((f-50)/14)))%16;k*=min(1,z/1.2,(16-z)/1.2)
  if y<-1.5 and abs(x)<2.3:k*=m                   # free view of her face in the close-up
  g=RW((x,y,z)).lerp(wld(f,V((x*1.5,y*1.4+(BD if i%2 and f<108 else 0),z))),m)+V((.25*math.sin(f*.08+i),0,0));k*=max(0,min(1,((g-CP[f]).length-4)/4))
  return g,Q(),V((s,s,s))*(1+.5*m)*k
 prop(f'Bubble {i+1:02}','bubble',fn)
for i in range(4):
 a=90*i+45;prop(f'Arena | spotlight {i+1}','cone',lambda f,a=a,i=i:(wld(f,V((0,9,0))+V((math.cos(rad(a))*4.6,math.sin(rad(a))*4.6,17))),Q(Z,H0)@ry(-math.cos(rad(a))*(15+4*math.sin(f*.06+i)))@rx(math.sin(rad(a))*12),V((1,1,1))*max(.0001,e((f-54)/6))*(1-e((f-68)/7))) if 54<f<75 else OFF)
prop('Arena | water ring at Furina','ring',lambda f:(wld(f,V((0,0,.15))),Q(),V((1,1,1))*(1+12*e((f-50)/16,'o'))*(1 if f<66 else max(.001,1-(f-66)/8))) if 50<=f<74 else OFF)
for i,h in enumerate(HIT):prop(f'Arena | splash {i+1}','burst',lambda f,h=h,i=i:(wld(f,V(((-1.6,1.6,0)[i],BD+(0,1.6,2.8)[i]-1,(3,3.4,5)[i]))),Q(),V((1,1,1))*(.3+1.5*e((f-h)/6,'o'))*(1-e((f-h-3)/6))) if h<=f<h+9 else OFF)
prop('Arena | water column','column',lambda f:(wld(f,V((0,BD+3.6,0))),Q(Z,rad(f*14)),V((lambda u,d:(.5+2.3*u)*(1-.9*d) and ((.5+2.3*u)*(1-.9*d),(.5+2.3*u)*(1-.9*d),24*u*(1-d)+.01))(e((f-BURST)/9,'o'),e((f-BURST-20)/14)))) if BURST<=f<BURST+34 else OFF)
prop('Arena | ring at femme','ring',lambda f:(wld(f,V((0,BD+3.6,.15))),Q(),V((1,1,1))*(1+20*e((f-BURST)/22,'o'))) if BURST<=f<BURST+26 else OFF)
# ---------------- light: one slow fade, no flashes that hide anything ----------------
NIGHT=(.035,.07,.20);DEEP=(.012,.025,.10)
def env(f):
 k=e((f-3)/14)*back(f);m=e((f-50)/12);to=[a+(b-a)*m for a,b in zip(DEEP,NIGHT)];c=[(a**.45+(b**.45-a**.45)*k)**(1/.45) for a,b in zip((.485,.515,.565),to)];g=tau(f)
 g=f-BURST;fl=.07*(e((g+1)/1.5) if g<.5 else 1-e((g-.5)/4.5)) if -1<=g<=5 else 0
 blur=.35+.55*max(math.exp(-((g-a)/w)**2) for a,w in ((8.5,4),(22,3),(56,5),(70,4),(112,6)))      # longer shutter in the five fast camera moves
 return dict(bg=c,day=1-k,flash=round(fl,3),blur=round(blur,3),place=1)
