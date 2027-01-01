import sys
from pathlib import Path
here=Path(sys.argv[sys.argv.index('--')+1])
__file__=str(here/'common.py');exec((here/'common.py').read_text(encoding='utf8'))
load_rig('BG1',motion/'Takes'/'BG1-v03.blend')
N=420
a=Take('BG1',N,[(0,'Approved frame'),(30,'Frieren notices the moon'),(46,'femme walks'),(62,'Frieren turns'),(190,'Side by side'),(214,'Glance'),(252,'femme points'),(345,'Quiet hold')])
D=a.sep
def hv(y):y=rad(y);return cos(y),-sin(y)       # heading in lane (d,s)
def rv(y):y=rad(y);return sin(y),cos(y)        # performer's right in lane (d,s)
def g(t,c,w):return math.exp(-((t-c)/w)**2)
def ramp(t,x,y):return ease((t-x)/(y-x))
# ---- Frieren : four small pivot steps towards the moon
def ff(side,y,c=(0,0),w=.37,fore=0):
 r=rv(y);h=hv(y);k=1 if side else -1
 return c[0]+r[0]*w*k+h[0]*fore,c[1]+r[1]*w*k+h[1]*fore
fs=[[(.215,-.5,-32)],[(-.22,.52,-41)]]
for side,b,e,y,fore in [(1,60,78,-92,.05),(0,79,99,-128,.12),(1,100,117,-176,-.05),(0,118,134,-184,.06)]:
 p=ff(side,y,fore=fore);fs[side].append((b,e,p[0],p[1],y+(-6 if side else 6),.24,-9))
F=[(0,0,0,-.068,-38),(30,0,.0,-.062,-38),(56,-.02,.05,-.10,-42),(78,-.03,.03,-.12,-72),(99,0,.0,-.13,-108),(117,0,.0,-.12,-148),(134,0,.0,-.09,-178),(152,0,0,-.065,-186),(230,.0,.02,-.07,-185),(330,0,-.02,-.062,-187),(419,0,-.02,-.062,-187)]
body=[(0,-3,1,3,-4,0,20),(26,-3,1,3,-4,0,20),(42,-1,1,-6,8,-2,-22),(60,0,1,-14,14,-3,-40),(82,-2,2,-16,13,-3,-34),(105,-2,1,-12,14,-2,-22),(132,-1,0,-4,18,0,-6),(160,1,0,0,19,0,0),(202,1,0,1,18,0,3),(218,0,1,-8,1,-4,-34),(238,0,1,-8,1,-5,-34),(262,1,0,-2,17,-1,-6),(300,2,0,1,20,1,2),(419,2,0,1,20,1,2)]
hands=[(0,-6,5,-6,29,-5,4),(44,-4,5,-6,27,-5,4),(80,8,8,-8,31,-5,4),(118,-8,7,-4,28,-5,2),(150,-2,5,-2,26,-5,2),(419,-2,5,-2,26,-5,2)]
staff=[(0,-16,23,12),(50,-14,20,12),(90,-6,12,8),(130,2,5,2),(160,3,3,0),(419,3,3,0)]
tail=[(0,2,0,0),(40,2,0,0),(66,3,4,2),(92,0,9,4),(118,-1,7,3),(140,3,-5,-1),(162,1,3,1),(186,2,0,0),(214,2,-2,0),(228,2,3,1),(250,2,0,0),(419,2,0,0)]
# ---- femme : an unhurried walk along the terrace, stopping on Frieren's right
end=(.50,-3.55);T0,STEP,SWING=44,13,11
def path(u):                                    # u 0..1 along a gentle bend
 return D+(end[0]-D)*u, end[1]*ease(u*.92+.04) if 0<u<1 else (0 if u<=0 else end[1])
steps=11;bs=[[(16.31,.52,27)],[(16.98,-.48,37)]]
WY=lambda u:-10-4*u
t=T0
for k in range(1,steps+1):
 side=1 if k%2 else 0
 u=k/steps
 y=WY(u) if k<steps-1 else -6
 c=path(u);w=.33 if k<steps-1 else .38
 # femme faces against the lane; her right is -s
 yy=180+y;r=rv(yy);q=1 if side else -1
 slow=0 if k<steps-1 else 3
 bs[side].append((t,t+SWING+slow,c[0]+r[0]*w*q,c[1]+r[1]*w*q,y+(-5 if side else 5),.30,-20))
 t+=STEP+slow
# close the stance beside Frieren
side=1 if (steps+1)%2 else 0
yy=180-8;r=rv(yy);q=1 if side else -1
bs[side].append((t,t+15,end[0]+r[0]*.38*q+.04,end[1]+r[1]*.38*q,-8+(-6 if side else 6),.2,-9))
STOP=t+15
print('femme stops at',STOP)
def footlane(seq,t):
 old=seq[0][:2]
 for (b,e,d,s,*_) in seq[1:]:
  if t>=e:old=(d,s);continue
  if t<b:break
  u=ease((t-b)/(e-b));return old[0]+(d-old[0])*u,old[1]+(s-old[1])*u
 return old
def mid(t):
 l,r=footlane(bs[0],t),footlane(bs[1],t);return (l[0]+r[0])/2,(l[1]+r[1])/2
def smooth(fn,t,w=7):
 ws=[(k,math.exp(-(k/w)**2)) for k in range(-2*w,2*w+1)];S=sum(q for _,q in ws)
 v=[(fn(t+k),q) for k,q in ws];return [sum(p[i]*q for p,q in v)/S for i in range(len(v[0][0]))]
B_yaw=[(0,32),(34,30),(56,2),(80,-9),(165,-13),(STOP,-10),(STOP+14,-8),(419,-8)]
def walk(t):                                    # envelope and phase of the walk
 e=ramp(t,T0-6,T0+16)*(1-ramp(t,STOP-16,STOP+4))
 return e,pi*(t-T0)/STEP
ch=[(0,-5,4,-6,0,-3,-18),(26,-5,4,-6,0,-3,-18),(44,-5,1,-3,2,-1,-6),(70,-6,0,0,3,0,-2),(150,-6,0,0,6,0,-3),(STOP,-2,0,0,6,0,-6),(216,-1,0,7,2,3,36),(236,-1,0,7,2,4,36),(258,1,0,3,15,0,6),(300,2,-1,5,17,-2,7),(338,1,0,1,17,0,4),(419,1,0,0,17,-3,5)]
# x,y,z of upper arm, elbow, two elbow angles, wrist
ba=[(0,-14,13,-5,14,54,-6,-4,21),(24,-14,13,-5,14,54,-6,-4,21),(56,0,6,-3,18,2,-6,3,18),(STOP,0,6,-3,16,0,-6,3,16),(238,0,6,-3,16,0,-6,3,16),(252,0,6,-3,16,38,-7,3,44),(272,1,6,-3,17,134,34,-4,14),(306,1,6,-3,17,137,36,-5,10),(324,0,6,-3,16,92,16,-2,30),(348,0,6,-3,16,6,-6,3,21),(362,0,6,-3,16,-1,-6,3,15),(419,0,6,-3,16,0,-6,3,16)]
# ---- One continuous camera move, Studio axes. Begins on the approved BG1 crop.
A0=(-15,53.1,-25);P0=(-76,49.65,-14)
aim0=[P0[i]+(A0[i]-P0[i])*.42 for i in range(3)]
C=[(0,*P0,*aim0,48.561,0),(26,*P0,*aim0,48.561,0),(90,-73.6,49.9,-9.8,-51.6,50.7,-19.3,48.2,0),(150,-68.6,49.8,-6.4,-52.6,50.6,-22.3,48.5,0),(205,-62.4,49.2,-5.2,-53.0,51.0,-25.3,49.5,0),(262,-57.2,48.3,-5.8,-54.0,53.2,-27.5,51.5,0),(330,-54.6,47.9,-6.2,-54.6,54.5,-28,52,0),(419,-53.4,48.3,-4.6,-54.9,55.2,-28,52,0)]
# Hip height: lowest reachable envelope, then smoothed, so a new foot plant never tugs the body.
def hipz(i):
 e,ph=walk(i);low=-.12*(1-ramp(i,T0-10,T0+8))-.07*ramp(i,STOP-6,STOP+16)
 return low+e*(-.135-.055*cos(2*ph))
zr=[]
for i in range(N):
 a.f=i;m=smooth(mid,i);z=hipz(i)
 lg=a.legs(False,(m[0],m[1],z),a.y+180+ip(B_yaw,i)[0],bs,i)[2];zr.append(z-max(0,lg['lower'])-.003)
zm=[min(zr[max(0,i-5):i+6]) for i in range(N)]
kw=[math.exp(-(k/2.6)**2) for k in range(-5,6)]
HZ=[sum(kw[k+5]*zm[min(N-1,max(0,i+k))] for k in range(-5,6))/sum(kw) for i in range(N)]
for i in range(N):
 a.frame(i);br=sin(2*pi*i/92);br2=sin(2*pi*i/84+1.1)
 b=ip(body,i);h=ip(hands,i);tl=ip(tail,i)
 b[0]+=.7*br;b[3]-=.35*br;tl[0]+=1.3*sin(2*pi*i/76);tl[2]+=.6*sin(2*pi*i/61)
 a.ground(True,ip(F,i),fs,b[:3],b[3:],(h[:3],h[3:]),ip(staff,i),tl)
 e,ph=walk(i);sw=sin(ph)                         # right foot leads on the first half cycle
 m=smooth(mid,i);yaw=ip(B_yaw,i)[0]
 z=HZ[i]
 b=ip(ch,i);h=ip(ba,i)
 lead=-cos(ph)                                   # -1 right foot back, +1 right foot forward
 b[0]+=.8*br2;b[2]+=e*5*lead;b[1]+=e*1.2*sw;b[5]-=e*5*lead;b[3]-=.4*br2
 L=list(h[:4]);R=list(h[4:])
 L[0]+=e*21*lead;R[0]-=e*21*lead;L[3]+=e*9*max(0,lead);R[3]+=e*9*max(0,-lead)
 a.ground(False,(m[0],m[1],z,yaw),bs,b[:3],b[3:],(L,R))
 a.framecam(C)
miss=[(f,k,t[k]['miss']) for f,t in enumerate(a.track) for k in 'FB' if t[k].get('miss')]
print('OVERREACH',len(miss),miss[:4]);print('HIP CLAMP max',max((round(t[k]['lower'],3),f,k) for f,t in enumerate(a.track) for k in 'FB'))
finish(a,'calm-v01')
