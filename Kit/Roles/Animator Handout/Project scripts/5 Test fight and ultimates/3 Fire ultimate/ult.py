# ult.py : femme's ultimate. femme (B) casts, Furina (A) is the opponent, 8 m apart. 30 fps, no freezes.
# Local space of both places: origin = femme, y = toward Furina, x = right, z = up. Yaw 0 looks at Furina, 180 (only in the fire realm) looks at the lens.
import sys,json,math,random,pickle
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here));from engine import *
root=here.parent;work=root/'Work';NF=148
tau=film=lambda f:f
CUT2=49
BD=29.0                                            # 8 m, the owner's range for an ultimate (1 stud = .28 m)
FB=V((8.2,66,0));_d=(V((3.8,25.2,0))-V((8.2,78,0))).normalized();FA=FB+_d*BD;H0=math.atan2(-_d.x,_d.y)
def base(f):return (FB,Q(Z,H0))
RQ=Q(Z,H0+math.pi)
def RW(p):return FB+RQ@V(p)                          # fire realm: grows round her in the same arena, y = behind her
def wld(f,v):o,q=base(f);return o+q@V(v)
def e(u,k='io'):return EASE[k](max(0,min(1,u)))
HIT=(68,75,82);GO=(50,54,58);BURST=101;ORDER=48;PULL=95      # cast = 0-48 (1.6 s, owner's limit 2.2 s); the thrust at the lens is the order
# ---------------- femme, the caster ----------------
UPR=D(0,88);AIR=((.38,.25,.35),(-.38,-.5,.95))
_Ch=Ch
def warp(P):
 def km(t):
  if t<=P[0][0]:return t
  for a,b in zip(P,P[1:]):
   if t<=b[0]:return a[1]+(t-a[0])*(b[1]-a[1])/(b[0]-a[0])
  return P[-1][1]+t-P[-1][0]
 return km
km=warp([(0,0),(7,3),(14,6),(26,11),(40,16),(50,21),(62,26),(104,42),(108,45),(112,48),(118,51),(126,58),(179,63),(185,68),(192,75),(199,82),(200,83),(206,86.5),(212,90),(217,95),(224,101),(234,111),(250,126),(257,131),(270,140),(295,152)])
def ChB(k,*a,keep=()):return _Ch([(km(x[0]),*x[1:]) for x in k if x[0]<=118.5 or x[0]>=179.5 or x[0] in keep],*a)
Ch=ChB
B=dict(
 h=_Ch([(0,0),(3,0),(7,2.4,'o'),(11,3.1),(16,3.5),(21,0,'i'),(51,0),(61,3.8,'o'),(72,5.2),(83,5.5),(90,7.2),(95,5.1,'i'),(111,5.0),(131,0,'i'),(148,0)]),
 yaw=Ch([(0,0),(118,0),(132,-14,'io'),(150,12,'io'),(162,0,'io'),(238,0),(270,98,'io'),(292,102)]),
 drop=Ch([(0,.45),(7,1.0),(14,.06,'o'),(26,.06),(43,.05),(50,.42,'i'),(58,.08),(106,.08),(112,.45,'i'),(118,.45),(126,.05),(255,.05),(260,.5,'o'),(273,.07)],keep=(126,)),
 lean=Ch([(0,12),(7,26),(14,-10,'o'),(26,-5),(40,-8),(45,-13),(50,18,'i'),(62,-2),(92,-5),(104,-9),(108,-12),(112,20,'i'),(118,22),(126,-8),(140,-4),(158,-8),(167,-22),(173,24,'i'),(186,12),(203,4),(212,-24),(217,30,'i'),(232,10),(255,6),(260,26,'o'),(275,-2),(292,-4)]),
 roll=Ch([(0,0),(26,0),(50,4),(74,-4),(100,3),(118,0),(128,6),(146,-6),(167,4),(173,-4),(212,3),(217,0),(270,-3),(292,-1)]),
 twist=Ch([(0,-14),(7,-34),(14,8,'o'),(26,0),(45,-16),(50,6,'i'),(70,10),(96,-6),(108,-26),(112,18,'i'),(118,20),(126,0),(134,16),(150,-14),(167,-34),(173,26,'i'),(200,12),(212,-6),(217,8,'i'),(257,0),(273,-8)]),
 grip=Ch([(0,V((1.2,1.0,-.2))),(7,V((1.35,.1,-.5))),(14,V((.95,.5,1.3)),'o'),(26,V((.9,.45,1.4))),(33,V((1.25,.6,1.15))),(42,V((1.25,.65,.95))),(50,V((1.3,.8,-.14)),'i'),(58,V((1.35,.7,-.5))),(104,V((1.35,.7,-.48))),(108,V((1.5,.2,0))),(110,V((.95,.7,.3))),(112,V((.6,1.4,.1)),'i'),(118,V((.6,1.4,.1))),(126,V((.9,.45,1.4))),(150,V((1.0,.5,1.3))),(167,V((1.0,-.05,1.35))),(170,V((1.15,.6,1.3))),(173,V((.85,1.4,.05)),'i'),(200,V((.95,1.3,.0))),(206,V((1.15,.8,.8))),(212,V((.9,.2,1.35))),(215,V((.95,.8,1.2))),(217,V((.6,1.35,-.15)),'i'),(234,V((.9,1.2,-.1))),(257,V((1.35,.7,-.1))),(260,V((1.3,.75,.3))),(273,V((1.35,.7,-.48)))]),
 shaft=Ch([(0,D(-34,24)),(7,D(150,20)),(14,D(4,84),'o'),(26,D(-8,86)),(50,UPR),(104,UPR),(108,D(150,62)),(110,D(8,82)),(112,D(-5,3),'i'),(118,D(-5,4)),(126,D(-8,84)),(130,D(-38,60)),(142,D(-4,82)),(152,D(-46,66)),(167,D(172,48)),(170,D(20,86)),(173,D(2,-14),'i'),(200,D(4,-8)),(206,D(8,86)),(212,D(176,40)),(215,D(10,84)),(217,D(0,-24),'i'),(234,D(6,10)),(257,UPR)],1),
 slide=Ch([(0,1.3),(200,-1.0)]),
 hold=Ch([(0,1),(7,1),(12,0),(203,0),(210,1),(222,1),(230,0)]),
 free=Ch([(0,V((-.6,.6,-1.2))),(14,V((-1.55,.1,.6)),'o'),(26,V((-1.6,.3,.5))),(50,V((-.5,.2,-1.65))),(66,V((.05,1.2,-.7)),'o'),(92,V((.02,1.15,-.5))),(104,V((-.05,1.1,-.45))),(108,V((.1,.9,-.45)),'o'),(112,V((-1.5,-.5,.2)),'i'),(118,V((-1.5,-.5,.2))),(126,V((-1.5,.2,.8))),(134,V((-1.6,.4,.4))),(150,V((-1.4,.3,1.0))),(167,V((-.9,1.3,.5))),(173,V((-1.5,-.5,.3)),'i'),(180,V((-.7,1.0,.6))),(185,V((-.9,1.5,-.2)),'i'),(189,V((-.7,1.0,.6))),(192,V((-.5,1.6,-.2)),'i'),(196,V((-.7,.9,.8))),(199,V((-.6,1.6,-.3)),'i'),(210,V((-.5,.9,.9))),(222,V((-.5,1.0,-.2))),(236,V((-1.3,.3,-.6))),(260,V((-1.2,.1,-.8))),(275,V((-.45,.55,-1.0)))]),
 gaze=Ch([(0,1),(6,.6),(14,1),(250,1),(292,1)]),
 lens=Ch([(0,0),(16,0),(24,1),(118,1),(126,0),(240,0),(266,1)],keep=(126,)),      # 0 = looks at Furina, 1 = looks into the lens
 nod=Ch([(0,0),(24,0),(36,16),(47,12),(56,0),(74,-6),(96,-9),(110,4),(126,0),(270,0),(280,-7)]),
 tilt=Ch([(0,0),(52,0),(70,7),(92,-5),(108,0),(270,0),(282,6)]),
 feet=Ch([(0,((.55,-.7,0),(-.6,.8,0))),(7,((.6,-.9,0),(-.65,.8,0))),(14,AIR,'o'),(26,AIR),(43,AIR),(50,((.42,-.1,0),(-.42,.15,0)),'i'),(106,((.42,-.1,0),(-.42,.15,0))),(112,((.5,.95,0),(-.5,-.75,0)),'i'),(118,((.5,.95,0),(-.5,-.75,0))),(126,AIR),(146,((.38,-.45,.9),(-.38,.25,.4))),(167,((.38,-.8,1.1),(-.38,-.2,.5))),(173,((.4,.45,.3),(-.4,-.9,.9)),'i'),(200,AIR),(212,((.38,-.9,1.1),(-.38,-.6,.9))),(217,((.42,.3,.25),(-.42,-.9,.9)),'i'),(238,AIR),(257,((.5,.4,0),(-.5,-.5,0))),(270,((.42,.1,0),(-.42,-.15,0)))],keep=(126,)))
def airB(f):return max(0,min(1,B['h'](f)/1.2))
def fighterB(f):
 o,q=base(f);ar=airB(f);p=wld(f,V((.22*math.sin(f*.085)*ar,.16*math.sin(f*.061+1)*ar,B['h'](f)+.20*math.sin(f*.135)*ar)));W=q@rz(B['yaw'](f));k=B['lens'](f)
 eye=wld(f,aloc(f)+V((0,0,3.8))).lerp(CP[f],k);br=math.sin(f*.17+1)
 S=dict(pos=p,W=W,drop=B['drop'](f),lean=B['lean'](f)+.8*br,roll=B['roll'](f),twist=B['twist'](f),grip=B['grip'](f)+V((0,0,.03*br)),shaft=B['shaft'](f),slide=B['slide'](f),hold=B['hold'](f),free=B['free'](f)+V((0,0,.05*math.sin(f*.14))),gaze=B['gaze'](f),feet=[p+W@(V(v)+V((0,.1*math.sin(f*.11+i*2)*ar,0))) for i,v in enumerate(B['feet'](f))],footup=[ar,ar],eye=eye)
 ob,g,t,b,er=solveB(S);ob['Head']=ob['Head']@(rx(-B['nod'](f))@ry(B['tilt'](f))).to_matrix().to_4x4();return ob,dict(B_grip=g,B_tip=t,B_butt=b),er
# ---------------- Furina, the opponent ----------------
GA=D(36,-14);BL=D(-20,38)
Ch=lambda k,*a:_Ch([(km(x[0]),*x[1:]) for x in k],*a)
A=dict(
 pos=Ch([(0,V((0,0,0))),(181,V((0,0,0))),(187,V((-3.6,.6,0)),'o'),(188.5,V((-3.7,.7,0))),(194,V((2.4,2.2,0)),'o'),(199,V((2.5,2.4,0))),(207,V((.8,6.2,0)),'o'),(224,V((.8,6.4,0))),(250,V((3.0,16.0,0)),'l'),(256,V((3.0,17.0,0)),'o')]),
 h=Ch([(0,0),(224,0),(236,11.5,'o'),(250,-2.30,'i'),(254,-1.9,'o'),(258,-2.33,'i')]),
 spin=Ch([(0,0),(224,0),(250,449,'io'),(256,446)]),
 lean=Ch([(0,10),(120,10),(128,-4),(160,2),(178,14),(184,20,'o'),(190,8),(193,-14,'o'),(198,2),(201,-22,'o'),(209,14),(214,-8),(222,-16),(228,-26,'o'),(250,0)]),
 roll=Ch([(0,0),(180,0),(184,-20,'o'),(190,-4),(192,18,'o'),(198,2),(201,-6),(209,0)]),
 twist=Ch([(0,16),(170,16),(184,-20,'o'),(190,10),(193,30,'o'),(198,-10),(201,20,'o'),(209,8),(250,0)]),
 hand=Ch([(0,GA),(120,GA),(132,D(30,4)),(178,D(24,-6)),(184,D(64,-26),'o'),(191,D(50,-20)),(195,D(20,14)),(198,D(6,34),'i'),(201,D(-4,58),'o'),(209,D(44,-40)),(217,D(10,48)),(224,D(6,54)),(229,D(80,50),'o'),(250,D(74,10))],1),
 blade=Ch([(0,BL),(132,D(-30,52)),(178,D(-36,40)),(184,D(40,4),'o'),(191,D(20,20)),(195,D(-50,30)),(198,D(-82,18),'i'),(201,D(-70,44),'o'),(209,D(70,-16)),(217,D(-76,24)),(224,D(-80,20)),(229,D(40,70),'o'),(250,D(88,20))],1),
 left=Ch([(0,D(-35,-60)),(132,D(-50,-40)),(184,D(-84,4),'o'),(191,D(-60,-20)),(193,D(-100,10),'o'),(199,D(-30,10)),(209,D(-70,-30)),(219,D(-20,40)),(224,D(-16,46)),(229,D(-80,40),'o'),(250,D(-76,20))],1),
 gaze=Ch([(0,1),(224,1),(228,0)]),
 look=Ch([(0,0),(119,0),(128,.35),(160,.3),(176,.5),(199,.2),(206,0),(212,1),(224,1)]),       # 1 = up at the big meteorite
 ground=Ch([(0,1),(223.5,1),(225,0)]),
 feet=Ch([(0,((.5,-.6,0),(-.5,.7,0))),(180,((.5,-.6,0),(-.5,.7,0))),(184,((.6,-.9,0),(-.55,.9,0)),'o'),(190,((.5,-.2,0),(-.5,.4,0))),(193,((.6,.9,0),(-.6,-.9,0)),'o'),(199,((.55,1.0,0),(-.55,-.9,0))),(207,((.6,1.1,0),(-.55,-1.1,0))),(224,((.55,.9,0),(-.55,-1.0,0))),(232,((.5,.7,.5),(-.5,.1,.3))),(250,((.5,.15,0),(-.5,.35,0)))]))
def aloc(f):
 v=soft(A['pos'],f,0);return V((v.x,BD+v.y,0))
Ch=_Ch
MP=Ch([(13,V((1.5,-46,-12))),(27,V((1.5,-46,11)),'o'),(44,V((1.5,-46,12.5))),(62,V((14,-30,40))),(85,V((14,-28,39))),(BURST,V((.8,BD+6.4,1.0)),'i')])          # the big meteorite
def fighterA(f):
 q=Q(Z,H0);body=FB+q@(aloc(f)+V((0,0,A['h'](f))));p=body;W=q@rz(180);sp=A['spin'](f);mid=V((0,0,3.0))
 if sp:S_=W@rx(sp);hi=V((0,0,2.995));p=body+mid-S_@mid;W=S_;body=p+S_@hi-hi
 B_=fighterBpos(f);eye=B_.lerp(FB+q@MP(f),A['look'](f));br=math.sin(f*.16)*.8
 S=dict(pos=body,W=W,lean=A['lean'](f)+br,roll=A['roll'](f),twist=A['twist'](f),hand=A['hand'](f),blade=A['blade'](f),left=A['left'](f),feet=[p+W@V(v) for v in A['feet'](f)],ground=A['ground'](f),eye=eye,gaze=A['gaze'](f))
 ob,g,tip,butt=solveA(S);return ob,dict(A_grip=g,A_tip=tip)
def fighterBpos(f):return FB+V((0,0,3.8+B['h'](f)))
# ---------------- camera ----------------
CAM=[(0,(8.6,-14,7.4),(2.1,3,3.6),56,0),(2.5,(8.8,-13,6.6),(2.0,3,3.6),56,-1),(6,(11.5,1,4.8),(0,0,5.4),55,-4),(10,(10.8,7.0,3.6),(0,-.3,6.2),55,-4),(14,(7.6,10.0,2.6),(0,-.6,6.6),55,-3),(18,(3.6,11.4,2.5),(0,-.6,5.6),52,0),(22,(.5,11.3,3.2),(0,0,4.1),48,2),(26,(.5,10.6,3.8),(0,0,4.0),42,0),(42,(.1,9.2,3.9),(0,0,4.15),29,0),(45,(0,9.7,3.8),(0,0,4.1),34,0),(49,(-.9,11.2,3.4),(0,0,4.3),46,0),(53,(-9.5,10,4.5),(0,0,4.9),57,-3),(57,(-14.8,-2,7),(-.3,2,5.6),60,0),(60.5,(-9.7,-13.5,9.4),(-1.2,4.6,5.8),61,2),(62.5,(-9,-15,9.8),(-1.3,5,5.8),61,2),(66,(-13.5,-2,8.4),(-.8,18,4.6),62,-3),(69.5,(-15,11,6.0),(-1.2,BD,3.6),58,-3),(75,(-14,13,4.8),(-.4,BD+1,3.6),57,2),(82,(-14.5,17,4.2),(.8,BD+3,3.6),57,-2),(86,(-15.5,BD+8,3.6),(.7,BD+5,4.6),62,0),(88.5,(-12.5,BD+16,3.0),(.4,BD+2.5,7.2),66,2),(91.5,(-7.5,BD+19.5,2.8),(.2,BD-3,10.5),69,3),(97.5,(-6.5,BD+21,2.6),(.2,BD-3,9.5),71,0),(102,(-17,BD+22,4.5),(.6,BD+8,7),70,-4),(110,(-30,BD+15,9.5),(1,BD+12.5,10),66,0),(118.5,(-31,BD-5,8.2),(2.5,BD+13,5.4),58,2),(125,(-27.5,1,7.4),(2.2,BD+10,3.4),54,1),(129.5,(-20,-16,6.9),(.6,11,3.4),62,0),(134.5,(-13,-17,6.2),(-1.6,4.5,3.8),60,-1),(147,(-7.2,-13.9,5.5),(-.8,4,4.1),56,0)]
def lin(k,f):
 if f<=k[0][0]:return k[0][1:]
 for a,b in zip(k,k[1:]):
  if f<=b[0]:u=(f-a[0])/(b[0]-a[0]);return tuple(mix(V(x) if isinstance(x,tuple) else x,V(y) if isinstance(y,tuple) else y,u) for x,y in zip(a[1:],b[1:]))
 return tuple(V(x) if isinstance(x,tuple) else x for x in k[-1][1:])
JOLT={22:.06,48:.10,50:.05,68:.07,75:.07,82:.09,101:.17,126:.06}
CPL=[];CAMO=[]
class _C:
 def __getitem__(s,t):return CPL[max(0,min(NF-1,int(round(t))))]
CP=_C()
for f in range(NF):
 w=2.4;r=[0]*4;z=0
 for d in range(-7,8):
  g=math.exp(-.5*(d/w)**2);x=lin(CAM,max(0,min(NF-1,f+d)));x=[V(x[0]),V(x[1]),x[2],x[3]];r=[x[i]*g+(r[i] if z else x[i]*0) for i in range(4)];z+=g
 p,t,l,ro=[x/z for x in r];p=p+V((.10*math.sin(f*.11),.05*math.sin(f*.09+2),.08*math.sin(f*.13+1)));dist=(t-p).length
 for h,a in JOLT.items():
  q=f-h
  if 0<=q<15:k=math.exp(-q/4.2);p=p+V((.55*math.sin(h),.3,.8))*(a*.3*dist**.75*k*math.cos(q*2.25));ro+=a*18*k*math.sin(q*2.25+.8)
 p.z=max(.8,p.z);P,T=wld(f,p),wld(f,t);CPL.append(P);CAMO.append((P,(T-P).to_track_quat('-Z','Y')@Q(Z,rad(ro)),l,T))
# ---------------- props: name -> (kind, place, turn, size per picture) ----------------
PROPS={};OFF=(V((0,0,-50)),Q(),V((0,0,0)));ONE=V((1,1,1));BF=[fighterB(f) for f in range(NF)]
def prop(name,kind,fn):PROPS[name]=(kind,[fn(f) for f in range(NF)])
def face(d):return d.to_track_quat('Y','Z') if d.length>1e-5 else Q()
qa=Q(Z,H0);rnd=random.Random(11)
def back(f):return 1-e((f-124)/18)                     # the normal arena comes back: the fight goes on
def grow(pos,q,s,H_,a,b):       # comes up out of the floor at a, breaks and sinks back from b
 def fn(f):
  u=e((f-a)/10,'o');d=e((f-b)/10,'i')
  if f<a or d>=1:return OFF
  return RW(V(pos)+V((.05*math.sin(f*2.3)*(u<1 or d>0),0,-H_*(1-u+d)))),RQ@q@rx(-9*d),s
 return fn
prop('Realm | floor','stagefloor',lambda f:(RW((0,0,0)),RQ,V((1,1,0))*3.4*e((f-9)/14,'i')*(1-e((f-124)/18,'o'))+V((0,0,1))) if 9<f<142 else OFF)
prop('Realm | throne','throne',grow((0,3.4,0),Q(),ONE,8,10,52))
for i,(x,y,h,r) in enumerate(((-7.5,8,8,6),(7.8,9,10,-7),(-12,15,13,4),(12.5,17,11,-5))):prop(f'Realm | rock spire {i+1}','spire',grow((x,y,0),ry(r),V((1.5,1.5,h)),h+1,(9,12,11,13)[i],(53,51,55,54)[i]))
prop('Realm | fire ring of the staff','ring',lambda f:(RW((-1.3,-.8,.12)),RQ,ONE*(.5+15*e((f-21)/15,'o'))) if 21<=f<38 else OFF)
MD=V((-.60,-.10,-.79)).normalized()
for i in range(16):
 y0,sp,off,sz=rnd.uniform(15,34),1.6*rnd.uniform(.75,1.15),rnd.uniform(0,40),rnd.uniform(.45,.95);w_=(y0+10)*.17;x0=(-1)**i*rnd.uniform(.45,1.25)*w_+.76*(25-rnd.uniform(6,11));n=26/.79/sp;st=13+off*.2 if i<3 else 19+off*.45
 def fn(f,x0=x0,y0=y0,sp=sp,sz=sz,n=n,st=st,i=i):
  if f<st or st+((f-st)//(n+5))*(n+5)>48:return OFF
  u=(f-st)%(n+5);k=int((f-st)//(n+5));p=V((x0+(k*1.7)%3-1.5,y0,25))+MD*sp*u
  return (RW(p),RQ@face(MD),ONE*sz) if p.z>.2 else OFF
 prop(f'Realm | meteorite {i+1:02}','meteor',fn)
 def fb(f,x0=x0,y0=y0,sp=sp,sz=sz,n=n,st=st):
  if f<st or st+((f-st)//(n+5))*(n+5)>48:return OFF
  L=24.8/.79/sp;u=(f-st)%(n+5)-L;k=int((f-st)//(n+5));p=V((x0+(k*1.7)%3-1.5,y0,25))+MD*sp*L
  return (RW((p.x,p.y,.3)),RQ,ONE*sz*(.5+2.2*e(u/4,'o'))*(1-.85*e(u/7))) if 0<=u<n+5-L else OFF
 if i<8:prop(f'Realm | impact {i+1}','burst',fb)
# the flame in her left hand
def palm(f):
 m=BF[f][0]['LeftHand'];return m@V((-.07,.1,-.3))
prop('Flame in her hand','flame',lambda f:(palm(f)+V((0,0,.28)),Q(),V((1,1,1.25+.18*math.sin(f*1.1)))*(.55*e((f-25)/5,'b')+.1*e((f-35)/8))*(1-e((f-43)/3))) if 25<=f<46 else OFF)
prop('Flame crushed','burst',lambda f:(palm(f),Q(),ONE*.6*e((f-44)/3,'o')*(1-e((f-47)/4))) if 44<=f<51 else OFF)
prop('Fire on the staff','flame',lambda f:(V(BF[f][1]['B_tip'])-(V(BF[f][1]['B_tip'])-V(BF[f][1]['B_grip'])).normalized()*.7,(V(BF[f][1]['B_tip'])-V(BF[f][1]['B_grip'])).to_track_quat('Z','Y'),ONE*.8*e((f-46)/5)*(1+.5*e((f-85)/6))*(1-e((f-103)/10))) if 46<=f<113 else OFF)
# stones break out of the floor, rise round her, catch fire, then go one by one
def stone(i,f):
 u=e((f-21-i*2)/14,'o');x,y=((3.5,-3.4),(5.4,-1.6),(3.0,-5.4))[i];return V((x+.3*math.sin(f*.08+i),y+.3*math.cos(f*.09+i),-1.6+u*(B['h'](f)*.5+(6.2,6.9,8.8)[i])+.3*math.sin(f*.2+i*2)))
def tgt(i):return (V((0,BD,.6)),V((-3.7,BD+.7,.6)),V((2.2,BD+1.1,5.6)))[i]
def spos(i,f):
 g=GO[i]
 if f<g:return stone(i,f)
 w=stone(i,g)
 u=(f-g)/(HIT[i]-g);u=.35*u+.65*u**2.2;c=w.lerp(tgt(i),.5)+V(((3,-4,0)[i],0,(4,4,7)[i]));return w*(1-u)**2+c*2*u*(1-u)+tgt(i)*u*u
for i in range(3):
 def fn(f,i=i):
  if f<21 or f>HIT[i]:return OFF
  p=spos(i,f);d=spos(i,min(HIT[i],f+.5))-spos(i,f-.5);return wld(f,p),qa@(face(d) if f>=GO[i] else rz(f*3+i*50)@rx(f*2)),ONE*1.25
 prop(f'Thrown meteorite {i+1}','meteor',lambda f,fn=fn,i=i:fn(f) if f>=GO[i]-1 else OFF);prop(f'Floating stone {i+1}','rock',lambda f,fn=fn,i=i:fn(f) if f<GO[i]-1 else OFF)
 prop(f'Arena | explosion {i+1}','burst',lambda f,i=i:(wld(f,tgt(i)),Q(),ONE*(.5+2.6*e((f-HIT[i])/5,'o'))*(1-e((f-HIT[i]-3)/7))) if HIT[i]<=f<HIT[i]+10 else OFF)
 if i<2:
  prop(f'Arena | scorch {i+1}','crater',lambda f,i=i:(wld(f,(tgt(i).x,tgt(i).y,.04)),Q(),ONE*2.0*e((f-HIT[i])/3,'o')) if f>=HIT[i] else OFF)
# the big one
def big(f):return MP(f)+V((.3*math.sin(f*.05),0,.4*math.sin(f*.07)))*(1-e((f-82)/6))
prop('BIG METEORITE','bigmeteor',lambda f:(wld(f,big(f)),qa@face(V((-.05,1,-.62)))@ry(f*1.2),ONE*(11-2*e((f-48)/16)-1.2*e((f-85)/12))) if 13<=f<=BURST+1 else OFF)
prop('Arena | shadow of the big meteorite','shadow',lambda f:(wld(f,(.8,BD+6.4,.06)),Q(),ONE*8*e((f-85)/14)) if 85<=f<=BURST else OFF)
C0=(.8,BD+6.4)
prop('Arena | crater','crater',lambda f:(wld(f,(*C0,.05)),Q(),ONE*8.5*e((f-BURST)/4,'o')) if f>=BURST else OFF)
prop('Arena | pillar of fire','column',lambda f:(wld(f,(*C0,0)),Q(Z,rad(f*16)),V((1,1,0))*((1+4.2*e((f-BURST)/7,'o'))*(1-.93*e((f-BURST-12)/15)))+V((0,0,26*e((f-BURST)/8,'o')*(1-e((f-BURST-10)/18))+.01))) if BURST<=f<BURST+29 else OFF)
prop('Arena | big explosion','burst',lambda f:(wld(f,(*C0,2)),Q(),ONE*(3+8*e((f-BURST)/7,'o'))*(1-e((f-BURST-5)/11))) if BURST<=f<BURST+16 else OFF)
prop('Arena | shock ring','ring',lambda f:(wld(f,(*C0,.2)),Q(),ONE*(2+34*e((f-BURST)/26,'o'))) if BURST<=f<BURST+24 else OFF)
for i in range(14):       # broken pieces fly out and stay
 a=rnd.uniform(1.35*math.pi,2.05*math.pi);r=rnd.uniform(10,18);z=rnd.uniform(4,13);T_=rnd.uniform(18,32);s=rnd.uniform(.5,1.4)
 if math.sin(a)*r+C0[1]>BD+10 and abs(math.cos(a)*r)<6:a+=1.2
 prop(f'Arena | broken piece {i+1:02}','rock',lambda f,a=a,r=r,z=z,T_=T_,s=s:(lambda u:(wld(f,(C0[0]+math.cos(a)*r*(.15+.85*u),C0[1]+math.sin(a)*r*(.15+.85*u),s*.4+4*z*u*(1-u))),rx(u*420)@rz(a*60),ONE*s))(min(1,(f-BURST)/T_)) if f>=BURST else OFF)
for i in range(11):
 a=2.2+i*.46;r=(7.2,4.5,6.2)[i%3];prop(f'Arena | fire left {i+1:02}','flame',lambda f,a=a,r=r,i=i:(wld(f,(C0[0]+math.cos(a)*r,C0[1]+math.sin(a)*r,.9)),Q(),V((1.3,1.3,1.9+.4*math.sin(f*.7+i)))*(.5+.07*i)*e((f-BURST-8-i)/10)) if f>=BURST+8+i else OFF)
for i in range(70):       # embers, rising
 x,y,z0,v,s=rnd.uniform(-9,9),rnd.uniform(-6,10),rnd.uniform(0,16),1.5*rnd.uniform(.05,.17),rnd.uniform(.035,.11)
 def fn(f,x=x,y=y,z0=z0,v=v,s=s,i=i):
  if f<5:return OFF
  z=(z0+v*f)%16;w=V((.4*math.sin(f*.07+i),.3*math.cos(f*.06+i*2),0));k=min(1,(f-5)/8)*back(f)*(min(1,abs(f-56)/4) if i%2 else 1)
  c=V((x*1.5,y*1.5+(BD if i%2 and f>=56 else 0),z))
  c.x+=(4.5 if x>0 else -4.5) if abs(c.x)<3.2 and -1<c.y<13 else 0;g=wld(f,c)+w;return g,Q(),ONE*s*1.5*k*max(0,min(1,((g-CP[f]).length-3)/4))
 prop(f'Ember {i+1:02}','ember',fn)
# ---------------- light: day turns to a red night ----------------
NIGHT=(.17,.045,.05)
def env(f):
 k=e((f-3)/14)*back(f);m=e((f-48)/12);REAL=(.075,.014,.026);to=[a+(b-a)*m for a,b in zip(REAL,NIGHT)];c=[a+(b-a)*k for a,b in zip((.485,.515,.565),to)];fl=0
 for a,pk,b,m in ((BURST-2,BURST+.5,BURST+6,.12),):fl=max(fl,m*(e((f-a)/(pk-a)) if f<pk else 1-e((f-pk)/(b-pk))) if a<=f<=b else 0)
 blur=.35+.55*max(math.exp(-((f-a)/w)**2) for a,w in ((6,4),(18,4),(55,5),(66,4),(88,4),(130,6)))
 return dict(bg=c,day=1-k,blur=round(blur,3),flash=round(fl,3),place=1)
