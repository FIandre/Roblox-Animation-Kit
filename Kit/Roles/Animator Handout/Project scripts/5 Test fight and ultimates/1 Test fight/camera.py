# camera.py : one continuous camera. Keys in story frames + extra pictures inside a freeze (t,extra).
from fight import *
H_=5.6
# az: 0 = behind Furina, 90 = from her right side, 180 = behind femme, 360 = behind Furina again (round the line between the two)
def K(l):return [(F(k[0]) if not isinstance(k[0],tuple) else F(k[0][0])+k[0][1],)+tuple(k[1:]) for k in l]
CAM=dict(
 az=K([(0,24),(14,31,'l'),(22,68),(45,100,'l'),(58,112,'l'),(74,118,'l'),((83,0),244),((83,6),253,'l'),(102,318),(118,344,'l'),(158,392),(170,398,'l'),(178,448),(200,470,'l'),(224,488,'l'),(238,498),((238,7),502,'l'),(252,560),(290,690),(308,738),(330,747,'l')]),
 el=K([(0,15),(14,13),(22,17),(58,24),(72,27),(83,15),((83,6),14),(102,24),(118,20),(158,8),(170,7),(178,15),(200,18),(224,22),(238,15),((238,7),14),(252,24),(285,24),(308,13),(330,11.5,'l')]),
 share=K([(0,.185),(13,.215),(16,.17,'o'),(22,.235),(45,.22),(58,.23),(72,.2),((83,0),.24),((83,6),.25),(92,.10,'o'),(104,.11),(117,.14),(122,.12,'o'),(158,.30),(170,.335),(174,.14,'o'),(178,.21),(222,.30),(231,.23),(238,.24),((238,7),.255),(246,.06,'o'),(256,.045),(285,.06),(308,.15),(330,.165,'l')]),
 lens=K([(0,50),(13,46),(15,66,'o'),(22,60),(28,55),(72,56),(83,52),((83,6),50),(86,72,'o'),(100,62),(117,58),(122,72,'o'),(158,44),(170,40),(173,74,'o'),(178,62),(190,52),(222,46),(231,56),(238,54),((238,7),52),(243,76,'o'),(262,70),(308,54),(330,52,'l')]),
 mix=K([(0,.3),(14,.35),(22,.5),(83,.5),(92,.62),(118,.6),(124,.9),(158,1),(170,1),(176,.5),(224,.5),(238,.5),(252,.52),(290,.5),(308,.34),(330,.34)]),
 both=K([(0,1),(118,1),(128,0),(170,0),(174,1),(320,1)]),
 roll=K([(0,0),(13,0),(17,-6,'o'),(28,0),(45,3),(58,-3),(83,0),(88,6,'o'),(104,0),(170,0),(174,-7,'o'),(184,0),(222,2),(238,0),((238,7),0),(243,7,'o'),(262,0)]))
CAM={k:Ch(v) for k,v in CAM.items()}
JOLT={22:.05,45:.05,58:.035,72:.05,83:.085,178:.08,224:.04,238:.11}
def smooth(a,w):
 n=len(a);o=[];r=int(w*3)+1;g=[math.exp(-.5*(d/w)**2) for d in range(-r,r+1)]
 for i in range(n):
  q=None;z=0
  for d,x in zip(range(-r,r+1),g):
   j=max(0,min(n-1,i+d));q=a[j]*x if q is None else q+a[j]*x;z+=x
  o.append(q/z)
 return o
def camera(frames):
 """frames: list of (objects, points, story time). Gives position, rotation, lens per film frame"""
 n=len(frames);bodyA=[f[0]['Furina | Torso'].translation for f in frames];bodyB=[f[0]['LowerTorso'].translation+V((0,0,1)) for f in frames]
 ca=smooth(bodyA,2.2);cb=smooth(bodyB,2.2);ln=[]
 for a,b in zip(smooth(bodyA,6),smooth(bodyB,6)):d=b-a;ln.append(math.atan2(d.x,d.y))
 out=[];need=[];dirs=[];tg=[]
 for f in range(n):
  g={k:c(f) for k,c in CAM.items()};t=ca[f].lerp(cb[f],g['mix']);t=t+V((0,0,.15));a=ln[f]+math.pi-rad(g['az']);e=rad(g['el'])
  d=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));dirs.append((g,t,d));tg.append(t)
 auth=[H_/(2*g['share']*math.tan(rad(g['lens'])/2)) for g,_,_ in dirs]
 def pts(f):
  o,p,_=frames[f];T=o['Furina | Torso'];L=o['LowerTorso'];P=[T@V((x,0,z)) for x in (-1.2,1.2) for z in (-3.0,3.4)]+[p['A_tip']];R=[L@V((x,0,z)) for x in (-1.4,1.4) for z in (-1.9,3.7)]+[p['B_tip'],p['B_butt']]
  return P,R
 def fits(f,dist,margin=.93):
  g,t,d=dirs[f];cp=t+d*dist;fw=-d;r=fw.cross(Z).normalized();u=r.cross(fw);th=math.tan(rad(g['lens'])/2);P,R=pts(f);use=(P if g['both']>.5 else [])+R
  for q in use:
   v=q-cp;z=v.dot(fw)
   if z<1.0 or abs(v.dot(r))/z/th/(9/16)>margin or abs(v.dot(u))/z/th>margin:return False
  return True
 for f in range(n):
  lo=auth[f]
  if not fits(f,lo):
   hi=lo
   while not fits(f,hi) and hi<400:hi*=1.15
   a=hi/1.15
   for _ in range(8):
    m=(a+hi)/2
    if fits(f,m):hi=m
    else:a=m
   lo=hi
  need.append(lo)
 wide=[max(need[max(0,f-3):f+4]) for f in range(n)];dist=[math.exp(x) for x in smooth([math.log(x) for x in wide],1.9)]
 dist=[max(a,b) if fits(f,b*1.0) else max(a,b) for f,(a,b) in enumerate(zip(dist,need))]
 for f in range(n):
  g,t,d=dirs[f];cp=t+d*dist[f];j=V((0,0,0));jr=0
  for h,a in JOLT.items():
   q=f-F(h)
   if 0<=q<15:k=math.exp(-q/4.2);s=math.cos(q*2.25);j+=V((.55*math.sin(h),.3,.8))*(a*.32*dist[f]**.75*k*s);jr+=a*22*k*math.sin(q*2.25+.8)
  cp=cp+j
  if cp.z<1.0:cp.z=1.0
  q=(t+j*.35-cp).to_track_quat('-Z','Y')@Q(Z,rad(g['roll']+jr));out.append((cp,q,g['lens'],t))
 return out,auth,dist
