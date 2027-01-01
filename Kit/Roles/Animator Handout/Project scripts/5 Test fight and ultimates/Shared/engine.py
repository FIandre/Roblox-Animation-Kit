# engine.py : key channels, arm/leg solvers and poses for Furina (A, R6) and femme (B, R15). Studs, Blender axes (Z up, characters face +Y).
import math
from mathutils import Vector as V, Quaternion as Q, Matrix as M
rad=math.radians;deg=math.degrees
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def D(az,el):
 a,e=rad(az),rad(el);return V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
def rx(a):return Q(X,rad(a))
def ry(a):return Q(Y,rad(a))
def rz(a):return Q(Z,rad(a))
EASE=dict(io=lambda u:u*u*(3-2*u),o=lambda u:1-(1-u)**2.6,i=lambda u:u**2.2,l=lambda u:u,
 s=lambda u:1-(1-u)**4,   # whip: most of the way in the first picture
 b=lambda u:1+2.4*(u-1)**3+1.4*(u-1)**2) # overshoots and settles
def mix(a,b,u):
 if isinstance(a,(int,float)):return a+(b-a)*u
 if isinstance(a,V):
  return a.lerp(b,u)
 return tuple(mix(x,y,u) for x,y in zip(a,b))
class Ch:
 """channel: list of (time,value,ease into this key)"""
 def __init__(s,keys,unit=False):
  s.k=[(k[0],k[1],k[2] if len(k)>2 else 'io') for k in keys];s.unit=unit
  assert all(a[0]<b[0] for a,b in zip(s.k,s.k[1:])),[(a[0],b[0]) for a,b in zip(s.k,s.k[1:]) if a[0]>=b[0]]
 def __call__(s,t):
  k=s.k
  if t<=k[0][0]:return k[0][1]
  for a,b in zip(k,k[1:]):
   if t<b[0]:
    u=EASE[b[2]]((t-a[0])/(b[0]-a[0]))
    if s.unit:
     q=a[1].rotation_difference(b[1]);ax,an=q.to_axis_angle();return Q(ax,an*u)@a[1] if an>1e-5 else a[1].copy()
    return mix(a[1],b[1],u)
  return k[-1][1]
def soft(f,t,w):
 """small smoothing in time, takes the corners off a channel"""
 if w<=0:return f(t)
 o=None;n=0
 for d,g in ((-1,.06),(-.5,.24),(0,.4),(.5,.24),(1,.06)):
  v=f(t+d*w);o=(v*g if o is None else o+v*g) if not isinstance(v,tuple) else tuple((0 if o is None else o[i])+x*g for i,x in enumerate(v))
 return o
def basis(d,ax):
 d=d.normalized();a=(ax-d*ax.dot(d)).normalized();m=M((a,d.cross(a),d)).transposed();return m.to_quaternion()
def two(h,t,l1,l2,pole):
 """middle joint position for a two-part limb from h to t, bending toward pole"""
 d=t-h;L=max(abs(l1-l2)+.02,min(l1+l2-.004,d.length));u=d.normalized();x=(l1*l1-l2*l2+L*L)/(2*L);y=math.sqrt(max(0,l1*l1-x*x));p=(pole-u*pole.dot(u))
 p=p.normalized() if p.length>1e-4 else X;return h+u*x+p*y,h+u*L
def leg_target(body,ft,i):return ft[i]
# ---------- rest data ----------
A_J=dict(RA=V((.653,0,.465)),LA=V((-.653,0,.465)),RL=V((.49,0,-.74)),LL=V((-.49,0,-.74)),Head=V((0,0,.947)))
A_G=V((.823,.292,-1.52))
B_J=dict(UT=V((0,.079,.575)),Head=V((0,-.079,1.492)),RUA=V((.61,-.079,1.066)),LUA=V((-.61,-.079,1.066)),RLA=V((.403,-.067,-.577)),LLA=V((-.403,-.067,-.577)),RH=V((.384,.273,-.79)),LH=V((-.365,.273,-.79)),RUL=V((.35,0,.257)),LUL=V((-.35,0,.257)),LL=V((0,0,-.877)),FT=V((0,0,-.981)))
B_G=V((.072,.101,-.287));B_GL=V((-.072,.101,-.287))
GRIP_R=B_J['RH']+B_G;GRIP_L=B_J['LH']+B_GL
def mt(p,q):return M.Translation(p)@q.to_matrix().to_4x4()
def look(Rb,frm,to,keep,lim=52):
 """head rotation in the body's space that looks from frm to to; keep 0 = head stays with the body"""
 d=Rb.inverted()@(to-frm);az=math.atan2(-d.x,d.y);el=math.atan2(d.z,math.hypot(d.x,d.y));L=rad(lim)
 az=max(-L,min(L,az));el=max(-rad(42),min(rad(38),el));return Q().slerp(Q(Z,az)@Q(X,el),keep)
def solveA(s):
 """s: pos(ground point + h), W (heading/spin), lean,roll,twist, hand,blade,left (directions in W), feet [R,L] world ankle points or None, ground, eye"""
 o={};R=s['W']@rz(s['twist'])@rx(-s['lean'])@ry(s['roll']);hip=2.995
 P=s['pos']+V((0,0,hip));Wi=s['W'];Ri=R.inverted()
 legs=[];
 for i,k in enumerate(('RL','LL')):
  h=P+R@A_J[k];d=s['feet'][i]-h;d=Ri@d
  # a one-piece leg only swings at the hip; sideways swing stays small so the blocks do not cross
  az=max(-.42,min(.42,math.atan2(d.x*(1 if i==0 else -1),-d.z if d.z<-.05 else .05)));az=max(-.05,az)*(1 if i==0 else -1);pt=math.atan2(d.y,max(.05,-d.z));pt=max(-1.15,min(1.5,pt))
  legs.append(Q(X,pt)@Q(Y,-az))
 if s['ground']>0:
  low=min((P+R@(A_J[k]+legs[i]@V((x,y,-2.25)))).z for i,k in enumerate(('RL','LL')) for x in ((-.19,.49) if i else (-.49,.19)) for y in (-.32,.57))
  P=P-V((0,0,(low-s['pos'].z)*s['ground']))
 T=mt(P,R);o['Furina | Torso']=T
 for i,k in enumerate(('RightLeg','LeftLeg')):o['Furina | '+k]=T@mt(A_J[k[0]+'L'],legs[i])
 rest=A_G.normalized()
 def arm(j,dv,g):
  d=(Ri@(Wi@dv)).normalized();q=V((0,0,-1)).rotation_difference(d);return q@(q.inverted()@d).rotation_difference(d).inverted() if 0 else g.rotation_difference(d)
 qa=arm('RA',s['hand'],rest);AR=T@mt(A_J['RA'],qa);o['Furina | RightArm']=AR
 o['Furina | LeftArm']=T@mt(A_J['LA'],arm('LA',s['left'],V((-rest.x,rest.y,rest.z))))
 g=AR@A_G;b=(Wi@s['blade']).normalized();flat=s.get('flat',None)
 ax=(Wi@s['hand']).cross(b);ax=ax if ax.length>.05 else Wi@X
 o['Splendor of Tranquil Waters']=mt(g,basis(b,ax));hp=T@A_J['Head'];o['Furina | Head']=T@mt(A_J['Head'],look(R,hp,s['eye'],s['gaze']))
 return o,g,g+b*3.91,g-b*.74
def solveB(s):
 o={};R=s['W']@rz(s['twist']*.45)@rx(-s['lean']*.5)@ry(s['roll']);P=s['pos']+V((0,0,1.86-s['drop']));LT=mt(P,R);o['LowerTorso']=LT
 Ru=s['W']@rz(s['twist'])@rx(-s['lean'])@ry(s['roll']*1.0);UT=LT@mt(B_J['UT'],R.inverted()@Ru);o['UpperTorso']=UT;Ui=Ru.inverted();W=s['W']
 base=UT@V((0,-.079,1.066));g=base+W@s['grip'];d=(W@s['shaft']).normalized()
 if s.get('push') is not None:g=g+s['push']
 err=0
 # the left hand slides along the shaft to the nearest place it can really reach
 shl=UT@B_J['LUA'];mx=B_J['LLA'].length+GRIP_L.length-.03
 cand=[(max(0,(g+d*q-shl).length-mx)*12+max(0,.62-(g+d*q-shl).length)*12+abs(q-s['slide']),q) for q in [i*.04-1.6 for i in range(95)] if abs(q)>.55];slide=min(cand)[1]
 for side in 'RL':
  sh=UT@B_J[side+'UA'];sg=1 if side=='R' else -1;rest1=B_J[side+'LA'];rest2=GRIP_R if side=='R' else GRIP_L
  tg=g if side=='R' else (g+d*slide).lerp(sh+W@s['free'],1-s['hold']);pole=W@V((sg*.8,-.35,-.75))
  el,ha=two(sh,tg,rest1.length,rest2.length,pole);err=max(err,(ha-tg).length*(1 if side=='R' else s['hold']))
  n=(el-sh).cross(ha-el);n=n if n.length>1e-3 else Ru@X
  # hinge axis: +X bends the forearm forward
  q1=basis(el-sh,n)@basis(rest1,X).inverted();q2=basis(ha-el,n)@basis(rest2,X).inverted()
  a=('Right' if side=='R' else 'Left');o[a+'UpperArm']=mt(sh,q1);o[a+'LowerArm']=mt(el,q2);o[a+'Hand']=mt(el+q2@B_J[side+'H'],q2)
  if side=='R':g=ha
 o['Staff of Homa']=mt(g,basis(d,W@X if abs(d.dot(W@X))<.95 else W@Y))
 for i,side in enumerate('RL'):
  h=LT@B_J[side+'UL'];a='Right' if side=='R' else 'Left';ft=s['feet'][i]+V((0,0,.26))
  kn,an=two(h,ft,.877,.981,R@V((.12*(1 if i==0 else -1),1,0)));n=(R@X)
  q1=basis(kn-h,n)@basis(V((0,0,-1)),X).inverted();q2=basis(an-kn,n)@basis(V((0,0,-1)),X).inverted()
  up=s['footup'][i];flat=W@rz(-8 if i==0 else 8);o[a+'UpperLeg']=mt(h,q1);o[a+'LowerLeg']=mt(kn,q2);o[a+'Foot']=mt(an,flat.slerp(q2@rx(-18),up))
 hp=UT@B_J['Head'];o['Head']=UT@mt(B_J['Head'],look(Ru,hp,s['eye'],s['gaze']));return o,g,g+d*4.0,g-d*3.0,err
PAR={'Furina | Head':'Furina | Torso','Furina | RightArm':'Furina | Torso','Furina | LeftArm':'Furina | Torso','Furina | RightLeg':'Furina | Torso','Furina | LeftLeg':'Furina | Torso','Splendor of Tranquil Waters':'Furina | RightArm',
 'UpperTorso':'LowerTorso','Head':'UpperTorso','RightUpperArm':'UpperTorso','LeftUpperArm':'UpperTorso','RightLowerArm':'RightUpperArm','LeftLowerArm':'LeftUpperArm','RightHand':'RightLowerArm','LeftHand':'LeftLowerArm','Staff of Homa':'RightHand','RightUpperLeg':'LowerTorso','LeftUpperLeg':'LowerTorso','RightLowerLeg':'RightUpperLeg','LeftLowerLeg':'LeftUpperLeg','RightFoot':'RightLowerLeg','LeftFoot':'LeftLowerLeg'}
def segseg(p1,q1,p2,q2):
 """closest points of two segments"""
 d1,d2,r=q1-p1,q2-p2,p1-p2;a,e,f=d1.dot(d1),d2.dot(d2),d2.dot(r);c,b=d1.dot(r),d1.dot(d2);den=a*e-b*b
 s=max(0,min(1,(b*f-c*e)/den)) if den>1e-6 else 0;t=(b*s+f)/e
 if t<0:t=0;s=max(0,min(1,-c/a))
 elif t>1:t=1;s=max(0,min(1,(b-c)/a))
 return p1+d1*s,p2+d2*t,s,t
