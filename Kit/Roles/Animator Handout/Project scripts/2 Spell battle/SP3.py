# SP3.py : version 2 of SP2.py, over the whole map. Spell duel with the owner's Spell Kit v2, Frieren against femme. Native 9:16 camera. All times in beats of the song (145 a minute).
import sys
from pathlib import Path
here=Path(sys.argv[sys.argv.index('--')+1]);tag=sys.argv[sys.argv.index('--')+2]
__file__=str(here/'common.py')
def fly_(t):
 for a_,b_ in (('16/9','9/16'),('while s<3 and','while s<4.6 and'),
  ("for q in prm:cur[q]+=(g[q]-cur[q])*e","""if 'rel' in g:
   dl=f-h if g['near']=='B' else h-f;tl=dict(yaw=deg(atan2(dl.x,-dl.z))+g['rel'],pitch=deg(atan2(-dl.y,math.hypot(dl.x,dl.z)))+g['relp'])
   if abs(g['rel'])>90:tl['pitch']=g['relp']-deg(atan2(-dl.y,math.hypot(dl.x,dl.z)))
   if dl.length<14:tl['pitch']=g['relp']
  else:tl=g
  for q in prm:
   if q=='share':cur[q]=math.exp(math.log(cur[q])+(math.log(g[q])-math.log(cur[q]))*e)
   elif q=='yaw':
    st_=((tl['yaw']-cur[q]+180)%360-180)*e;mx_=g.get('turn',330)*rdt[i];cur[q]+=max(-mx_,min(mx_,st_)) if rdt[i] else 0
   elif q in('mix','aim'):cur[q]+=(g[q]-cur[q])*(1-math.exp(-rdt[i]/g.get('mt',g['time']*.42)))
   elif q=='pitch':cur[q]+=(max(-38,min(50,tl[q]))-cur[q])*e
   else:cur[q]+=(g[q]-cur[q])*e"""),
  (" def view(i,s):\n  fo,fe,c,k,_=out[i];d=vdir(c['yaw'],c['pitch'])"," up_=[0]*n_\n def view(i,s):\n  fo,fe,c,k,_=out[i];d=vdir(c['yaw'],c['pitch']+up_[i])"),
  (" return [view(i,s) for i,s in enumerate(sm)],sm,S",""" def free_(i):
  cam,_,c=view(i,sm[i]);q=W.find_nearest(xyz(cam))[3]
  if q is not None and q<3.2:return False
  for p in ((HB[i],HF[i]) if out[i][3][1].get('both',True) else (HB[i].lerp(HF[i],round(c['mix'])),)):
   L=xyz(p)-xyz(cam)
   if W.ray_cast(xyz(cam),L.normalized(),L.length-1.8)[0]:return False
  return True
 need=[]
 for i in range(n_):
  for up_[i] in range(0,61,3):
   if out[i][3][1].get('free') or free_(i):break
  else:up_[i]=0
  need.append(up_[i])
 M_=[max(need[j] for j in nb(i,5)) for i in range(n_)]
 for i in range(n_):
  js=nb(i,9);w=[math.exp(-((j-i)/4.5)**2) for j in js];up_[i]=sum(M_[j]*q for j,q in zip(js,w))/sum(w)
 print('CAMERA lifted over stone',[(round(T[i]/BEAT,1),need[i]) for i in range(n_) if need[i] and (i==0 or need[i]!=need[i-1])])
 return [view(i,s) for i,s in enumerate(sm)],sm,S"""),
  ("  cam,aim,c=view(i,s);f=","  if out[i][3][1].get('free') or not out[i][3][1].get('both',True):return True\n  cam,aim,c=view(i,s);f="),
  ("M_=[max(S[j] for j in nb(i,7)) for i in range(n_)]","M_=[max(S[j] for j in nb(i,3) if out[j][3][1].get('both',True)==out[i][3][1].get('both',True)) for i in range(n_)]"),("js=nb(i,9);w=[math.exp(-((j-i)/5)**2)","js=nb(i,7);w=[math.exp(-((j-i)/3.5)**2)"),
  ("mx=g.get('lag',15)","mx=g.get('lag',15) if g.get('free') else min(g.get('lag',15),.74*Hb*9/32/cur['share'])"),
  ("CURVE=dict(","CURVE=dict(dash=lambda u:1-(1-u)**1.7,"),("sq=ee(-l,sw,0)@rz(ro);","sq=s.aimstaff(ee(-l,sw,0)@rz(ro),rot);")):
  t=t.replace(a_,b_)
 return t
for f_ in ('common.py','world.py','fly.py','act.py'):exec(fly_((here/f_).read_text(encoding='utf8')))
load_rig('BG1',motion/'Takes'/'BG1-v03.blend')
sc=bpy.data.scenes['BG1'];sc.name='SP3'
for o in list(sc.objects):
 if o.name.startswith('BG1'):o.name='SP3'+o.name[3:]
class Take9(Take):
 def __init__(self,id,nfr,labels):
  self.sc,self.o=init_take(id,nfr,labels);self.id=id;self.count=nfr
  self.plan=json.loads((lit/'Work/layout.json').read_text())['BG4'];self.ang=self.plan['v'];self.env=[];self.key={};self.prevq={};self.observed={};self.track=[];self.f=0
src_w=(here/'world.py').read_text(encoding='utf8');k_="  if o['kind']!='castle' and i:continue";k2=k_ if k_ in src_w else k_.replace('  if','   if')
assert src_w.count("if o['kind']!='castle' and i:continue")==1
exec(src_w.replace("if o['kind']!='castle' and i:continue","if o['kind']!='castle' and i and not str(o.get('key')).startswith('Tree00'):continue"))
W,_=build_world((-420,-330),(420,420))
W1=W
if (work/'SP3-outer.npz').exists():
 from mathutils.bvhtree import BVHTree
 z_=np.load(work/'SP3-outer.npz');W=Walls(W1,BVHTree.FromPolygons(z_['v'].tolist(),z_['f'].tolist(),all_triangles=True))
BEAT=60/145;b=lambda n:n*BEAT;G2=45.2+2.7;G0=1.25+2.7
P.update(
 bloom=dict(root=(-4,0,0),waist=(-8,10,0),neck=(4,-8,0),ra=(48,0,8),re=8,la=(18,0,-24),le=18,rl=(8,0,6),rk=-14,rf=4,ll=(-8,0,-6),lk=-8,lf=14),
 calm=dict(root=(4,8,0),waist=(4,-10,0),neck=(16,16,-6),ra=(26,0,22),re=20,la=(34,0,-18),le=52,rl=(10,0,8),rk=-16,rf=6,ll=(-8,0,-7),lk=-8,lf=14),
 wonder=dict(root=(4,-10,2),waist=(6,12,0),neck=(18,-14,5),ra=(82,0,24),re=26,la=(10,0,-16),le=26,rl=(9,0,7),rk=-14,rf=5,ll=(-6,0,-6),lk=-7,lf=12),
 rest=dict(root=(0,-8,0),waist=(-2,0,0),neck=(-4,8,0),ra=(8,0,10),re=22,la=(8,0,-10),le=22,rl=(5,0,5),rk=-8,rf=2,ll=(-4,0,-5),lk=-6,lf=10))
P['charge2']=dict(P['charge'],root=(22,-14,0),waist=(22,0,0),la=(92,0,-96),rk=-100,lk=-70)          # the last part of a long charge: she draws herself together
P['gather2']=dict(P['gather'],root=(-14,0,0),waist=(-26,0,0),re=100,le=100,rk=-100,lk=-90)
STAFF.update(charge2=STAFF['charge'],open=(8,26,0),bloom=(96,-16,0),calm=(20,-6,0))
A,B=(-176,84,-6),(-222,100,-14)
AX=V((-18,76,-78))                         # axis of the climbing spiral, over the middle of the castle
CATCH=(-70,71,-30)                          # where the golem's fist meets her (Build/golem.py prints it)
def legs(L):return [(0,0,L[0][2])]+[(b(x[0]),b(x[1]))+tuple(x[2:]) for x in L[1:]]
FWAY=legs([(0,0,A),(8.7,10.5,(-104,77,8),'launch'),(10.5,12.5,(-74,69,2),'soft'),(12.6,14.2,(0,69,33),'launch',(0,5,3)),(14.3,15.7,(26,64,24),'soft'),(15.8,17.2,(80,73,2),'launch',(0,-3,0)),(17.3,19.7,(88,82,-6),'soft'),
 (19.97,20.45,(112,76,-3),'even'),(20.45,21.6,(138,76,-66),'launch',(8,14,0)),(21.6,23.8,(138,92,-62),'soft'),
 (29,31,(10,124,-150),'dash',(0,8,0)),(31,35,(8,126,-149),'soft'),(35.2,36.4,(4,131,-146),'launch'),(41.5,45.8,(-16,106,-84),'soft'),(46.2,50.5,(-54,88,-40),'soft'),(50.5,56.5,(-58,84,-42),'soft'),
 (57,59,(-52,G2,-30),'fall'),(59,60.7,(-45,G2,-20),'launch'),(70.6,72.1,(-77,90,-58),'launch',(0,14,0)),(72.9,74.2,(-75,93,-61),'soft'),
 (75.1,76.3,(-72,97,-56),'soft',(0,3,-3)),(77.7,79.1,(-76,124,-66),'dash'),(80.6,86,(-78,126,-64),'soft'),(86.6,88.7,(-70,76,-78),'dash',(-6,14,12)),
 (98.9,99.3,(-126,116,-62),'even'),(99.4,103,(-122,117,-64),'soft'),(103,109.6,(-126,120,-63),'soft'),(110.1,116,(-40,114.5,-82),'even'),(116,118.4,(-122,112,-64),'launch'),(118.8,122.6,(-58,G2,-6.6),'soft',(30,30,14))])
BWAY=legs([(0,0,B),(8,9.3,(-160,98,-8),'launch',(0,4,0)),(9.4,10.9,(-142,94,-5),'soft'),(11,12.3,(-90,95,-10),'launch',(0,4,0)),(12.4,13.9,(-74,94,-6),'soft'),(14,15.3,(-16,101,-8),'launch',(0,3,-4)),(15.4,16.9,(6,100,-8),'soft'),(17,18.4,(48,99,-12),'launch',(0,4,0)),
 (20.3,21.9,(84,74,-112),'dash',(0,10,0)),(22.5,23.0,(80.4,75.6,-108.6),'launch'),(23.5,24.0,(85.4,74.4,-113.6),'launch'),(24.6,26,(85,74.6,-113),'soft'),
 (26.5,27.3,(122,118,-12),'launch',(8,8,0)),(27.3,28.2,(160,110,-24),'launch',(0,4,6)),(28.3,29.0,(141,95.5,-55),'ram'),(29.1,30.4,(114,88,-114),'launch'),(30.7,34.7,(98,84,-134),'soft'),
 (35.0,35.7,(42,64,-192),'launch',(0,12,0)),(36,36.7,(2,62,-226),'launch',(4,0,0)),(36.95,37.6,(-56,50,-208),'launch',(0,-3,0)),(37.75,38.4,(-112,64,-222),'launch'),(38.5,39.1,(-100,74,-152),'launch',(-6,0,0)),(39.2,39.85,(-34,68,-146),'launch',(0,4,-4)),
 (40,41.8,(6,G0,-168),'fall'),(41.8,43.3,(9,G0,-185),'launch'),(45.4,46.9,(-80,120,-180),'launch',(0,12,0)),(46.9,50.2,(-172,130,-330),'soft',(0,14,0)),(50.3,56,(-170,132,-329),'soft'),(56,57.2,(-173,135,-336),'launch'),
 (57.6,61.9,(-35,95,-50),'soft',(0,16,0)),(62,63,(-38,84,-49),'launch'),(63.85,64.65,(-50,74,-10),'launch',(3,2,4)),
 (66.45,67.1,(-58,54,-22),'launch',(0,-2,0)),(67.2,68.0,(-34,66,-16),'launch',(0,-3,3)),(68.3,69.4,(-34,90,-32),'launch'),(70.05,70.7,(-44,84,-18),'launch'),(70.75,71.2,CATCH,'ram'),(71.25,71.7,(-85.4,71,-46),'ram'),
 (74.15,74.9,(-70,94,-20),'launch',(4,0,3)),(75.0,76.2,(-56,88,-4),'soft'),(77.05,78.1,(-38,85,9),'soft'),(78.3,79.7,(-2,104,-28),'launch'),(83.2,83.6,(-88,62,-170),'even'),(83.62,84.1,(-90,64,-168),'soft'),(84.1,86.3,(-77.2,121.4,-68.6),'ram'),(86.6,88.7,(34,76,-78),'dash',(0,10,4)),
 (98.7,99.1,(88,111,-104),'even'),(99.4,103,(82,111,-103),'soft'),(103,109.6,(86,114,-104),'soft'),(110.1,116,(3,113,-88),'even'),(116,118.4,(84,110,-102),'launch'),(118.8,122.6,(-46,G2,-17),'soft',(0,6,0))])
# femme runs from the fire: one curve over the east keep, the town, the street and the north gate
RUN=[V(p) for p in ((-40,108,-6),(-2,104,-28),(44,86,-94),(35,62,-160),(-30,54,-200),(-88,62,-170),(-104,72,-120))];R0,R1=80.02,83.6
def run(n):
 u=(n-R0)/(R1-R0);u=(u+.35*u*(1-u)*(1-u))*4;k=min(3,int(u));u-=k;p0,p1,p2,p3=RUN[k:k+4];return .5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u*u*u)
# both climb around one axis, closer and faster, until the two shields meet (88.8-96.4)
SR,SA=52,0.
def spiral(k,u):
 g=u**2.4;r=SR*(1-g)+4.3*g;a_=SA+(pi if k=='F' else 0)+3.25*pi*(.45*u+.55*u*u);return AX+V((r*cos(a_),47*u*(2-u)+(5*sin(u*9+(pi if k=='F' else 0)))*(1-u),r*sin(a_)))
where0=where
def where(way,t):
 n=t/BEAT;k='F' if way is FWAY else 'B'
 if k=='B' and R0<=n<R1:return run(n),'even'
 if 88.8<=n<96.4:return spiral(k,(n-88.8)/7.6),'fly'
 for w_,e,to in ((FWAY,99.3,(-126,116,-62)),(BWAY,99.1,(88,111,-104))):
  if way is w_ and 96.4<=n<e:return spiral(k,1).lerp(V(to),CURVE['launch']((n-96.4)/(e-96.4))),'launch'
 return where0(way,t)
def acts(L):return [(b(x[0]),)+tuple(x[1:]) for x in L]
def series(n,gap,k,low_,end):
 o=[]
 while n<end:o.append(n);n+=gap;gap=max(low_,gap*k)
 return o
CLIMB=series(89.5,.52,.92,.2,95.3)                 # shot against shot (SP3fx.mjs): even = femme, odd = Frieren
def duel(w):
 o=[]
 for i,n in enumerate(CLIMB):
  if n>93.6:break
  me=(i%2==1)==(w=='F')
  if me:o.append((n-.13,'cast' if w=='F' else ('aim','aim2')[i//2%2],.032))
  elif i%4<2:o.append((n-.08,'brace' if w=='F' else 'guard',.04))
 return o+[(93.6,'cast' if w=='F' else 'aim',.05),(95.0,'brace' if w=='F' else 'palms',.05)]
LASH=[x for n in (36.05,36.7,37.3,37.9,38.55,39.1) for x in ((n-.36,'charge',.05),(n-.06,'cast',.028))]      # every bolt is a blow of the staff
FACT=acts([(0,'hover'),(1.2,'open',.11),(6.9,'hover',.09),(8.35,'tuck',.07),(8.7,'fly',.04),(9.35,'brace',.05),(12.3,'dive',.05),(12.6,'fly',.035),(13.45,'brace',.045),(15.5,'dive',.05),(15.8,'fly',.035),(16.65,'brace',.045),(19.97,'flung',.03),(21.05,'brake',.06),(21.75,'wind',.07),(22.42,'cast',.03),(22.85,'wind',.06),(23.42,'cast',.03),(24.05,'aimL',.07),(25.4,'hover',.10),(26.9,'brace',.05),(28.7,'dive',.05),(29.05,'fly',.04),(30.3,'brake',.06),(31,'charge',.12),(32.8,'charge2',.18),(34.35,'wind',.06),(34.8,'cast',.028)]+LASH+[(39.42,'charge',.05),(39.78,'cast',.028),(41.2,'hover',.12),(46.6,'look',.11),(48.55,'open',.14),(50.4,'look',.14),(54.2,'hover',.14),(56.0,'brace',.035),
 (57.1,'flung',.03),(59,'skid',.03),(59.9,'kneel',.07),(61.05,'lift',.05),(61.32,'plant',.028),(63.6,'raise_',.12),(65.2,'order',.05),(66.25,'raise_',.09),(67.33,'smash',.03),(68.35,'wind',.08),(69.93,'cast',.03),(70.42,'crouch',.05),(70.65,'fly',.045),(71.75,'brake',.06),(72.85,'tuck',.05),(73.6,'wind',.06),(74.36,'cast',.03),(74.85,'wind',.05),(75.34,'cast',.03),(76.1,'hover',.08),(76.93,'brace',.045),(77.7,'fly',.05),(78.65,'charge',.06),(79.62,'wind',.045),(79.95,'cast',.03),(86.1,'brace',.04),(86.45,'flung',.03),(88.05,'brake',.06),(88.75,'fly',.06)]+duel('F')+[(96.43,'flung',.03),(98.55,'brake',.07),(99.9,'hover',.10),
 (103.2,'charge',.14),(104.3,'charge2',.22),(109.2,'wind',.08),(109.95,'cast',.03),(116.03,'flung',.03),(118.15,'brake',.10),(119.4,'hover',.16),(121.75,'breathe',.13),(123.2,'bloom',.12),(125.3,'calm',.17),(128.6,'plant',.3)])
BACT=acts([(0,'still',.1),(1.6,'open',.16),(4.7,'gather',.13),(6.2,'hoverB',.12),(7.5,'dive',.07),(8.05,'fly',.04),(8.75,'aim',.05),(10.75,'dive',.05),(11.03,'fly',.035),(11.95,'aimL',.05),(13.75,'dive',.05),(14.03,'fly',.035),(14.65,'aim',.045),(16.75,'dive',.05),(17.03,'fly',.035),(17.95,'aim2',.045),(18.95,'gather',.055),(19.5,'palms',.028),(20.3,'fly',.05),(21.5,'brake',.06),(22.15,'hoverB',.06),(22.48,'tuck',.045),(22.95,'hoverB',.05),(23.48,'brake',.04),(24.15,'hoverB',.06),(24.6,'guard',.045),(26.1,'dive',.05),(26.52,'fly',.035),(26.88,'aim',.03),(27.3,'fly',.035),(27.58,'aim2',.03),(27.98,'aim',.03),(28.28,'ram',.03),(29.1,'flung',.03),(30.15,'brake',.06),(31.1,'hoverB',.12),(34.45,'dive',.06),(35,'fly',.035),(39.32,'guard',.035),
 (40.1,'flung',.03),(41.8,'skid',.03),(43.0,'kneel',.07),(44.2,'crouch',.16),(45.4,'fly',.04),(49.3,'brake',.10),(50.3,'gather',.13),(52.3,'snipe',.15),(55.55,'wind',.07),(56.1,'snipe',.028),(57.35,'hoverB',.08),(57.7,'fly',.07),(61.2,'brake',.08),(61.85,'aim',.06),(63.1,'aimL',.05),(63.83,'fly',.035),(64.5,'aim',.045),(65.5,'aim2',.05),(66.42,'fly',.035),(67.1,'fly',.04),(67.85,'aim',.035),(68.28,'fly',.035),(68.5,'aim2',.03),(68.95,'aim',.035),(69.4,'aim2',.035),(69.78,'guard',.035),(70.04,'fly',.03),(70.7,'guard',.03),(71.21,'flung',.028),(72.15,'crouch',.10),(73.85,'dive',.06),(74.13,'fly',.035),(74.8,'brake',.05),(75.2,'gather',.07),(75.95,'snipe',.06),(77.12,'flung',.04),(77.95,'brake',.05),(78.3,'fly',.045),(79.1,'hoverB',.06),(79.72,'dive',.05),(80.0,'fly',.035),(83.35,'brake',.04),(83.7,'guard',.045),(84.1,'ram',.04),(85.6,'aim',.04),(86.62,'brake',.045),(87.9,'hoverB',.08),(88.75,'fly',.06)]+duel('B')+[(96.43,'flung',.03),(98.55,'brake',.07),(99.9,'hoverB',.10),
 (103.2,'gather',.14),(107.0,'gather2',.22),(109.0,'wind',.09),(109.95,'snipe',.035),(116.03,'flung',.03),(118.15,'brake',.10),(119.4,'hoverB',.16),(121.75,'breathe',.13),(123.9,'rest',.16),(124.9,'wonder',.17),(126.6,'rest',.2)])
# recoil: every own shot and every hit on the guard (beat, strength, arm). The beats are those of SP3fx.mjs
VOL=series(9.0,.62,.94,.19,19.1);VOL2=series(62.5,.34,.965,.155,66.35);WARD=[(9.25,11.85),(12.5,14.6),(15.1,17.4),(17.9,20)]
FSHOT=[(n+.12,.42,'la') for i,n in enumerate(VOL) if i%5 not in(1,3) and any(x<n<y for x,y in WARD)]+[(22.47,1.3,'ra'),(23.47,1.3,'ra'),(34.97,1.4,'ra')]+[(n,1.0,'ra') for n in (35.3,36.05,36.7,37.3,37.9,38.55,39.1,39.82)]+[(70,1.7,'ra'),(74.42,1.0,'ra'),(75.4,1.0,'ra'),(80,1.6,'ra')]+[(n,.42,'ra') for n in (80.7,81.3,81.9,82.5,83.1,83.7,84.3,84.9,85.5)]+[(n,.8,'ra') for i,n in enumerate(CLIMB) if i%2]+[(n+.1,.5,'la') for i,n in enumerate(CLIMB) if i%4==0]+[(110.1,1.7,'ra')]+[(n,.5,'ra') for n in (111,111.6,112.3,113,113.6,114.1,114.6,115,115.4,115.7)]
BSHOT=[(n,.36,None) for n in VOL]+[(19.55,1.6,'ra'),(24.92,.7,'ra'),(25.15,.5,'ra'),(27,1.0,'ra'),(27.7,1.0,'ra'),(28.1,1.0,'ra'),(39.85,.8,'ra'),(56.25,1.7,'ra')]+[(n,.34,None) for n in VOL2]+[(68.05,1.0,'ra'),(68.62,1.0,'ra'),(69.12,1.0,'ra'),(69.55,1.0,'ra'),(76.95,1.7,'ra'),(83.8,.6,'ra')]+[(86.33,1.3,'ra')]+[(n,.8,'ra') for i,n in enumerate(CLIMB) if i%2==0]+[(n+.1,.5,'ra') for i,n in enumerate(CLIMB) if i%4==1]+[(110.1,1.7,'ra')]+[(n,.5,'ra') for n in (110.9,111.5,112.1,112.8,113.4,113.9,114.4,114.9,115.3,115.6,115.8)]
SHOTS={k:sorted((b(n),z,m) for n,z,m in L) for k,L in (('F',FSHOT),('B',BSHOT))}
# whole turns of the body (from, to, 0 = somersault, 1 = pirouette, 2 = barrel roll, turns)
SPIN={k:[(b(x),b(y),m,n) for x,y,m,n in L] for k,L in dict(
 F=[(12.62,13.45,2,1),(15.82,16.65,2,-1),(19.99,21.2,0,1),(29.1,30.35,2,1),(70.68,71.6,2,-1),(77.72,78.7,1,1),(86.45,88.1,0,1),(96.44,98.6,0,2),(116.04,118.2,0,2)],
 B=[(11.05,11.95,2,-1),(17.05,17.95,2,1),(23.46,24.1,1,1),(29.1,30.2,0,1),(35.04,35.66,2,1),(37.0,37.55,2,-1),(38.52,39.08,2,1),(63.86,64.5,2,-1),(66.46,67.08,2,1),(74.15,74.85,2,-1),(77.14,78.0,0,1),(80.95,81.6,2,1),(82.35,82.95,2,-1),(84.15,85.55,2,1),(96.44,98.6,0,2),(116.04,118.2,0,2)]).items()}
def key_(L,n):
 for (a_,x),(c_,y) in zip(L,L[1:]):
  if a_<=n<=c_:u=(n-a_)/(c_-a_);return x+(y-x)*u*u*(3-2*u)
 return L[0][1] if n<L[0][0] else L[-1][1]
def seeF(t):
 n=t/BEAT
 if 46.7<n<55.9:                                   # she cannot see femme: her look goes round the whole horizon
  h_=rad(key_([(46.7,-10),(48.4,-105),(50.4,-60),(52.6,75),(53.6,95),(55.2,60),(55.9,28)],n));return where(FWAY,t)[0]+V((-sin(h_)*90,8*sin(n),-cos(h_)*90))
 return None
def seeB(t):
 n=t/BEAT
 if 124.0<n<127.2:                                  # she looks around the ruins: once past the camera, then back
  h_=rad(key_([(124.0,131),(124.8,214),(125.8,216),(126.7,131)],n));return where(BWAY,t)[0]+V((-sin(h_)*90,0,-cos(h_)*90))
 return V(lin(GOL,n)) if 64.2<n<69.9 or 71.9<n<73.8 or 74.8<n<77.4 else None
HB_=[(40,7),(41.8,4),(57,8),(59,5),(67.45,3),(71.2,5),(74.5,3),(77,6),(86.4,6),(96.4,6),(116,9)]
HOLD=[(b(x),n) for x,n in HB_]
HIT=[(b(x),z) for x,z in ((19.95,.6),(40,1),(41.8,.8),(57,1.1),(59,1),(65.1,.25),(67.45,1),(71.2,1),(71.7,.7),(72.95,.3),(73.55,.3),(74.5,1),(75.95,.25),(77,1.2),(86.4,1),(96.4,1.2),(116,1.3))]
KICK=[(b(x),z) for x,z in ((8,10),(13.7,8),(19.95,9),(22.47,7),(23.47,7),(11,6),(14,6),(17,6),(29,8),(35,8),(37,5),(45.4,8),(62,6),(67.45,5),(70,6),(71.25,8),(74.15,6),(77,9),(80,10),(86.4,8),(88.8,6),(96.45,9),(110.2,10),(116.02,12))]
FLIP=[(b(40),b(41.8),'B',0,308),(b(41.8),b(42.5),'B',308,300),(b(42.5),b(43.6),'B',300,360),(b(57),b(59),'F',0,308),(b(59),b(59.6),'F',308,300),(b(59.6),b(60.5),'F',300,360)]   # they hit the yard with the back first
S0=dict(mix=.5,yaw=-40,pitch=18,share=.10,lens=64,tilt=0,aim=.5,time=.35)
def sh(**k):d=dict(S0);d.update(k);return d
VIEW=[(b(t),k) for t,k in [
 # the whole castle, then in to both; round to her face while her orbs gather
 (0,sh(mix=.1,yaw=62,pitch=24,share=.017,lens=62,time=.6,free=1)),(.05,sh(near='B',mix=0,rel=-20,relp=5,share=.17,lens=60,tilt=-3,aim=.12,time=.80)),(4.6,sh(near='B',mix=0,rel=-128,relp=4,share=.34,lens=46,tilt=5,aim=0,time=.62,turn=125,both=False)),
 # volley: out on the first shots, along the whole south wall, in and out with every dodge
 (7.85,sh(near='B',mix=0,rel=-22,relp=13,share=.105,lens=84,tilt=-7,aim=.2,time=.16,turn=560)),(10.2,sh(near='B',mix=0,rel=24,relp=10,share=.20,lens=66,tilt=5,aim=.25,time=.24)),(11.9,sh(near='F',mix=1,rel=-20,relp=30,share=.115,lens=84,tilt=-7,aim=.2,time=.20,turn=460)),(14.3,sh(near='F',mix=1,rel=22,relp=32,share=.20,lens=66,tilt=5,aim=.2,time=.26)),
 (15.7,sh(near='F',mix=1,rel=-26,relp=32,share=.110,lens=84,tilt=-6,aim=.2,time=.20)),(17.6,sh(near='B',mix=0,rel=-20,relp=24,share=.11,lens=84,tilt=4,aim=.35,time=.34)),(19.5,sh(near='F',mix=1,rel=-16,relp=28,share=.080,lens=92,tilt=0,aim=.2,time=.09)),(20.25,sh(mix=1,yaw=-44,pitch=22,share=.115,lens=78,tilt=8,aim=0,time=.18,lag=14,both=False,follow=.07)),
 # white answer: in on each charge, out on each release
 (21.5,sh(mix=1,yaw=-22,pitch=5,share=.33,lens=46,tilt=-5,aim=.05,time=.19,both=False)),(22.44,sh(near='F',mix=1,rel=-20,relp=16,share=.085,lens=88,tilt=5,aim=.2,time=.08)),(22.9,sh(near='F',mix=1,rel=22,relp=8,share=.25,lens=54,tilt=-4,aim=.15,time=.15)),(23.44,sh(near='F',mix=1,rel=-16,relp=18,share=.080,lens=90,tilt=0,aim=.2,time=.08)),
 (24.0,sh(near='B',mix=0,rel=152,relp=6,share=.27,lens=50,tilt=-6,aim=0,time=.18,turn=520,both=False)),(25.4,sh(near='F',mix=1,rel=22,relp=18,share=.105,lens=84,tilt=5,aim=.2,time=.17,lag=34,both=False,mt=.08,follow=.09)),
 (26.5,sh(near='F',mix=1,rel=24,relp=26,share=.115,lens=84,tilt=-6,aim=.15,time=.20,turn=440,both=False)),(28.1,sh(near='F',mix=1,rel=-26,relp=14,share=.22,lens=60,tilt=6,aim=.2,time=.18)),
 # lightning: a slow push while it charges, out over the whole town when it strikes, one jolt for every bolt
 (28.98,sh(mix=1,yaw=150,pitch=16,share=.095,lens=88,tilt=-4,aim=.05,time=.14,lag=26,both=False,mt=.02,follow=.09)),(30.7,sh(mix=1,yaw=72,pitch=-10,share=.40,lens=38,tilt=8,aim=0,time=.70,both=False)),
 (34.85,sh(near='F',mix=1,rel=14,relp=16,share=.075,lens=92,tilt=-6,aim=.25,time=.09)),(35.75,sh(mix=0,yaw=160,pitch=14,share=.13,lens=86,tilt=7,aim=0,time=.15,both=False,mt=.02,follow=.06,turn=520)),(37.0,sh(mix=0,yaw=100,pitch=34,share=.13,lens=88,tilt=-7,aim=0,time=.22,both=False,follow=.06)),(38.2,sh(mix=0,yaw=50,pitch=34,share=.13,lens=88,tilt=6,time=.20,both=False,follow=.05,aim=0)),(39.98,sh(mix=0,yaw=35,pitch=24,share=.095,lens=88,tilt=0,aim=0,time=.14,both=False,follow=.04)),
 (40.55,sh(mix=0,yaw=22,pitch=40,share=.16,lens=66,tilt=8,aim=.05,time=.18,lag=18,both=False,follow=.09)),(41.82,sh(mix=0,yaw=34,pitch=17,share=.12,lens=80,tilt=-5,aim=.05,time=.10,both=False)),(42.5,sh(mix=0,yaw=62,pitch=8,share=.31,lens=46,tilt=0,aim=.03,time=.50,both=False)),
 # she is gone: the camera climbs with her into the forest, the search runs over the whole castle
 (45.35,sh(mix=0,yaw=18,pitch=4,share=.13,lens=80,tilt=5,aim=0,time=.16,follow=.08,lag=30,both=False)),(46.5,sh(mix=1,yaw=44,pitch=20,share=.075,lens=80,tilt=-3,aim=0,time=.30,follow=.12,lag=160,both=False,mt=.02)),(48.4,sh(mix=1,yaw=132,pitch=16,share=.24,lens=54,tilt=-4,aim=0,time=.62,both=False)),
 (50.3,sh(mix=0,yaw=-13.6,pitch=-30,share=.13,lens=64,tilt=0,aim=0,time=.18,follow=.12,lag=420,both=False,mt=.02)),(51.3,sh(mix=0,yaw=-13.6,pitch=-34.5,share=.40,lens=25,tilt=-7,aim=0,time=.72,both=False)),
 (56.2,sh(mix=1,yaw=-20,pitch=1,share=.115,lens=86,tilt=0,aim=0,time=.07,follow=.05,lag=.6,both=False,mt=.02)),(57.1,sh(mix=1,yaw=-26,pitch=24,share=.15,lens=68,tilt=-7,aim=.05,time=.20,lag=18,both=False,follow=.09)),
 (59.05,sh(mix=1,yaw=-46,pitch=15,share=.12,lens=82,tilt=5,aim=0,time=.09,both=False)),(59.7,sh(mix=1,yaw=-52,pitch=8,share=.32,lens=46,tilt=-3,aim=0,time=.42,both=False)),
 # golem: out and up while it builds, in on its eyes
 (61.6,sh(mix=1,yaw=-10,pitch=7,share=.080,lens=90,tilt=-4,aim=.3,time=.38,both=False)),(63.1,sh(mix=.75,yaw=18,pitch=7,share=.095,lens=80,tilt=4,aim=.2,time=.42)),(63.95,sh(mix=.9,yaw=8,pitch=7,share=.15,lens=70,tilt=-5,aim=.12,time=.22,both=False)),(65.1,sh(mix=.7,yaw=-42,pitch=11,share=.095,lens=82,tilt=4,aim=.3,time=.34)),
 (66.6,sh(mix=.8,yaw=-26,pitch=8,share=.135,lens=70,tilt=-6,aim=.2,time=.24)),(67.42,sh(mix=.8,yaw=-36,pitch=18,share=.080,lens=92,tilt=0,aim=.2,time=.08)),(68.2,sh(mix=.85,yaw=-8,pitch=11,share=.17,lens=62,tilt=-6,aim=.12,time=.36)),(69.95,sh(mix=.5,yaw=-20,pitch=11,share=.080,lens=92,tilt=4,time=.10)),
 (70.7,sh(mix=.5,yaw=-40,pitch=13,share=.12,lens=74,tilt=7,time=.17)),(71.25,sh(mix=.25,yaw=-66,pitch=15,share=.095,lens=84,tilt=-8,time=.12)),(72.4,sh(mix=.5,yaw=-46,pitch=10,share=.13,lens=66,tilt=4,time=.36)),
 (74.1,sh(mix=.6,yaw=-54,pitch=17,share=.085,lens=88,tilt=-5,time=.12)),(75.0,sh(mix=.36,yaw=-38,pitch=17,share=.13,lens=68,tilt=5,time=.28)),(75.7,sh(mix=0,yaw=-82,pitch=13,share=.26,lens=54,tilt=-5,aim=.12,time=.28,both=False,mt=.02,follow=.10)),
 (76.9,sh(mix=.2,yaw=-36,pitch=24,share=.085,lens=94,tilt=0,aim=.3,time=.08)),
 # hellfire: in on the charge, out over the whole castle, in on her turn, in through the fire
 (77.7,sh(mix=1,yaw=88,pitch=-6,share=.36,lens=44,tilt=7,aim=0,time=.28,lag=34,both=False,mt=.02,follow=.09)),(79.96,sh(near='F',mix=1,rel=-18,relp=14,share=.080,lens=94,tilt=-6,aim=.2,time=.08)),(80.9,sh(mix=0,yaw=120,pitch=34,share=.13,lens=88,tilt=6,aim=0,time=.18,lag=20,both=False,mt=.02,follow=.06,turn=420)),(82.1,sh(mix=0,yaw=90,pitch=34,share=.13,lens=88,tilt=-7,aim=0,time=.24,lag=16,both=False,follow=.06)),
 (83.4,sh(mix=0,yaw=62,pitch=10,share=.30,lens=54,tilt=5,aim=0,time=.15,both=False,mt=.02,turn=600)),(84.2,sh(mix=0,yaw=96,pitch=14,share=.13,lens=90,tilt=-7,aim=0,time=.12,both=False,follow=.07,lag=16)),(85.3,sh(mix=.4,yaw=74,pitch=14,share=.21,lens=60,tilt=7,aim=.1,time=.20)),(86.42,sh(mix=.5,yaw=60,pitch=22,share=.080,lens=92,tilt=-4,time=.08)),
 # climb around the middle of the castle, closer with every turn
 (87.0,sh(near='F',mix=1,rel=24,relp=20,share=.135,lens=84,tilt=7,aim=.1,time=.28,turn=190,both=False)),(89.4,sh(near='F',mix=1,rel=-20,relp=16,share=.175,lens=76,tilt=-7,aim=.15,time=.30,turn=210,both=False)),(91.0,sh(near='F',mix=1,rel=-140,relp=6,share=.24,lens=62,tilt=7,aim=0,time=.26,turn=430,both=False)),(92.3,sh(near='F',mix=1,rel=-338,relp=13,share=.150,lens=80,tilt=-6,aim=.1,time=.24,turn=430,both=False)),(93.8,sh(mix=.5,yaw=150,pitch=14,share=.105,lens=70,tilt=5,time=.28)),(94.5,sh(mix=.5,yaw=262,pitch=7,share=.17,lens=54,tilt=-4,time=.42)),
 (96.42,sh(mix=.5,yaw=276,pitch=20,share=.050,lens=94,tilt=0,time=.10)),(97.4,sh(mix=0,yaw=262,pitch=12,share=.13,lens=74,tilt=8,aim=0,time=.45,both=False,follow=.08,mt=.02,lag=26)),(99.4,sh(near='B',mix=0,rel=58,relp=24,share=.080,lens=92,tilt=-6,aim=.1,time=.45,both=False,turn=300)),(100.5,sh(near='B',mix=0,rel=-74,relp=5,share=.30,lens=58,tilt=6,aim=.04,time=.42,both=False,turn=260)),
 # last charge: in on Frieren, in on femme, out on the release
 (102.5,sh(near='F',mix=1,rel=-148,relp=-8,share=.36,lens=42,tilt=6,aim=0,time=.40,follow=.05,lag=60,both=False,mt=.02,turn=300)),(106.1,sh(near='B',mix=0,rel=148,relp=-8,share=.20,lens=58,tilt=-6,aim=0,time=.12,follow=.05,lag=60,both=False,mt=.02,turn=900)),
 # clash: one wide look at both beams, over Frieren's shoulder, over femme's shoulder, then side on until it bursts
 (107.0,sh(near='B',mix=0,rel=138,relp=-4,share=.40,lens=40,tilt=5,aim=0,time=.62,follow=.05,lag=60,both=False,turn=120)),(109.78,sh(near='F',mix=1,rel=32,relp=17,share=.070,lens=96,tilt=0,aim=.1,time=.08,follow=.05,lag=60,mt=.02,turn=1000)),(110.9,sh(near='F',mix=1,rel=17,relp=10,share=.22,lens=64,tilt=6,aim=.12,time=.34,follow=.09,lag=300,both=False)),(112.8,sh(near='B',mix=0,rel=-19,relp=11,share=.22,lens=64,tilt=-6,aim=.12,time=.18,follow=.05,lag=60,mt=.02,turn=1000,both=False)),(114.3,sh(near='F',mix=.5,rel=52,relp=9,share=.075,lens=78,tilt=5,time=.34,turn=300)),
 # everything breaks: out until the whole map is in the picture
 (116.0,sh(mix=.5,yaw=286,pitch=40,share=.0085,lens=78,tilt=0,time=.27,free=1)),(119.6,sh(mix=.5,yaw=250,pitch=30,share=.026,lens=66,tilt=3,time=.35,lag=60,free=1)),
 (120.2,sh(mix=.5,yaw=268,pitch=32,share=.15,lens=62,tilt=0,time=.5,lag=40)),(122.9,sh(mix=.55,yaw=250,pitch=10,share=.27,lens=46,time=.70)),(125.0,sh(mix=.55,yaw=238,pitch=10,share=.33,lens=42,time=.9)),(127.0,sh(mix=.5,yaw=262,pitch=44,share=.0150,lens=72,time=1.0,free=1))]]
DT=1/30;ENDB=132;CLASH=round(116*BEAT*30);MUSIC=106.417-CLASH/30
marks=sorted(set([0]+[x[0] for x in HB_]));held={x:n for x,n in HB_}
MARK=[(b(m),round(m*BEAT*30)) for m in marks];end_=(b(ENDB),round(ENDB*BEAT*30));T=[];froz=[]
for m,(t0,f0),(t1,f1) in zip(marks,MARK,MARK[1:]+[end_]):
 h=held.get(m,1);q=f1-f0-h+1
 for j in range(h):T.append(t0+.0004*j);froz.append(1 if j else 0)
 T.extend(t0+(t1-t0)*j/q for j in range(1,q));froz.extend([0]*(q-1))
rdt=[0 if z else DT for z in froz];N=len(T);print('FRAMES',N,round(N/30,2),'s, song from',round(MUSIC,3),'clash frame',CLASH)
F0=lambda s:next(i for i,q in enumerate(T) if q>=s-1e-6)
a=Take9('SP3',N,[(F0(b(x)),y) for x,y in ((0,'Mana'),(8,'Rapid fire'),(21.5,'White answer'),(30.7,'Lightning charge'),(40,'HIT 1 lightning'),(47.8,'Mana search'),(51.4,'Sniper charge'),(57,'HIT 2 sniper'),(61.3,'Golem'),(67.45,'Golem: slam'),(70,'Five beams'),(71.2,'Golem: backhand'),(74.5,'Golem: tower'),(77,'Golem breaks'),(80,'Hellfire'),(88.8,'Spiral'),(103.4,'Final charge'),(116,'HIT 3 clash'),(123.4,'Flowers'))])
GND={'F':[(59,70.3,45.2),(122.6,ENDB,45.2)],'B':[(41.8,45.3,1.25),(122.6,ENDB,45.2)]};GZ={'F':[(58,71.6),(120,ENDB+1)],'B':[(41,46),(120,ENDB+1)]}
def path(way,t,ph,k):
 p,_=where(way,t);p=p.copy();n=t/BEAT
 w=min([1]+[abs(t-h[0])/.35 for h in HOLD])
 for s,e in GZ[k]:w*=min(1,max(0,max(s-n,n-e))/2)
 p.y+=w*(.46*sin(t*2.3+ph)+.12*sin(t*4.1+ph*2));p.x+=w*.42*sin(t*1.3+ph);p.z+=w*.40*sin(t*1.5+2*ph);return p
HF=[path(FWAY,t,0,'F') for t in T];HB=[path(BWAY,t,1.7,'B') for t in T]
# every shot pushes the shooter back a little
def push_(k,H,O):
 o=[]
 for t,p,q in zip(T,H,O):
  z=0
  for s_,g_,_ in SHOTS[k]:
   if s_<t<s_+.6:z+=g_*((t-s_)/.07)*math.exp(1-(t-s_)/.07)
  n=t/BEAT
  for x,y in GZ[k]:z*=min(1,max(0,max(x-n,n-y))/2)
  o.append(p-(q-p).normalized()*min(1.1,z*.62))
 return o
HF,HB=push_('F',HF,HB),push_('B',HB,HF)
# while the golem fights, the camera takes it for the second fighter
def lin(L,n):
 for x,y in zip(L,L[1:]):
  if x[0]<=n<=y[0]:u=(n-x[0])/(y[0]-x[0]);u=u*u*(3-2*u);return [p+(q-p)*u for p,q in zip(x[1],y[1])]
 return L[0][1] if n<L[0][0] else L[-1][1]
GOL=[(60,(-58,60,-46)),(72.3,(-58,60,-43)),(74.3,(-68,60,-45.5)),(76.6,(-66.6,60,-46.5))];GW=[(62.2,(0,)),(64.3,(1,)),(68.0,(1,)),(69.0,(0,)),(70.2,(.1,)),(70.9,(.9,)),(77.35,(1,)),(77.95,(0,))]
HG=[f.lerp(V(lin(GOL,t/BEAT)),lin(GW,t/BEAT)[0]) for f,t in zip(HF,T)]
rig_,sm,raw=shots(VIEW,T,HG,HB,rdt);rig_=keep_in(rig_,VIEW,T,HF,HB,HG)
lift=json.loads((work/'SP3-lift.json').read_text()) if (work/'SP3-lift.json').exists() and '--first' not in sys.argv else None
if lift and len(lift['F'])!=N:lift=None
F_=Actor(True,FWAY,FACT,.80,SHOTS['F'],SPIN['F'],seeF);B_=Actor(False,BWAY,BACT,.92,SHOTS['B'],SPIN['B'],seeB)
sf=work/'SP3-staff.json'
if sf.exists() and '--first' not in sys.argv:
 F_.fix=json.loads(sf.read_text());F_.fix=F_.fix if len(F_.fix)==N else None
wants=[];cams=[];out=[];vel_={'F':0,'B':0}
for i,t in enumerate(T):
 a.frame(i);dt=0 if froz[i] else DT;nb=t/BEAT
 for s,H,O_,k,ph in ((F_,HF,HB,'F',0),(B_,HB,HF,'B',1.7)):
  p,R,v,nm=s.step(t,dt if i else 0,O_[i])
  for s0,s1,who,d0,d1 in FLIP:
   if k==who and s0<t<=s1:R=R@jq((d0+(d1-d0)*(lambda u:u*(2-u)*.6+u*.4)((t-s0)/(s1-s0)),0,0))
  a.track[-1][k]={'position':list(H[i]),'air':True,'pose':nm,'v':v.length}
  vel_[k]=max(vel_[k],round(v.length));w=1.
  for q0,q1 in GZ[k]:w*=min(1,max(0,max(q0-nb,nb-q1))/2)
  g=nb>122.6 or (k=='F' and 60.7<nb<70.3) or (k=='B' and 43.3<nb<45)
  air=w>.5 and not g and nm not in('flung','fly','ram','skid');w=(w*(1-min(1,v.length/50)) if not g else 0);kp=s.play(t,w,ph,R,air)
  if g:s.now['waist']=s.now['waist']@jq((1.3*sin(t*1.9+ph),0,0));s.now['neck']=s.now['neck']@jq((-1.2*sin(t*1.6+ph),2*sin(t*.7+ph),0))
  for q0,q1,who in ((32.4,34.3,'F'),(104,109.1,'F'),(106.5,109,'B')):                # the strength makes her tremble
   if k==who and q0<nb<q1:
    q_=2.5*((nb-q0)/(q1-q0))**1.5*min(1,(q1-nb)/.12)*sin(t*38)
    for j_ in ('waist','ra','la'):s.now[j_]=s.now[j_]@jq((q_,0,.6*q_))
  if nb>121.9:                                     # out of breath after the clash, calmer with every beat
   e_=min(1,(nb-121.9)/.8)*math.exp(-(nb-122)/5.5);q_=sin(t*6.6+ph)*e_
   for j_,x_,z_ in (('waist',5.5,0),('neck',-4.5,0),('ra',4,3.5),('la',4,-3.5)):s.now[j_]=s.now[j_]@jq((x_*q_,0,z_*q_))
  s.apply(a,H[i],R,dt,lift[k][i] if lift else 0);s.now=kp
  if k=='F':wants.append(list(s.want))
 cam,aim,c=rig_[i];cam0=cam;mix0=c['mix'];d=(aim-cam).normalized();fov=c['lens'];bank=c['tilt'];big=not pick(VIEW,t)[1].get('free')
 for q,z in KICK:
  if t>=q:l=1-min(1,max(0,(t-q-.18)/.35));fov+=z*l*l*(3-2*l)*min(1,(t-q)/.04)
 push=0
 for q,z in HIT:
  g=t-q
  if 0<g<.5 and not froz[i]:w=z*math.exp(-8*g)*sin(20*g);push+=.10*w;bank+=3*w
 if 110.3<nb<116:u=(nb-110.3)/5.7;bank+=.5*u*sin(t*41);z_=(HB[i].lerp(HF[i],.5)-cam).length/45;cam=cam+V((.12*z_*u*sin(t*37),.12*z_*u*sin(t*43+1),0))   # beam struggle
 cam=cam-d*min(60,(HB[i]-cam).length)*push
 cams.append((cam,d,fov,bank));a.cam(xyz(cam),xyz(cam+d*30),fov,bank);c=a.sc.camera;q=c.rotation_quaternion.to_matrix().to_4x4();q.translation=c.location
 out.append(dict(haze=round(max(188.,(188.**4+(2.9*(HB[i].lerp(HF[i],mix0)-cam0).length)**4)**.25),1),cam=[round(float(x),8) for row in q.transposed() for x in row],angle=round(float(fov),5)))
(work/'SP3-tall.json').write_text(json.dumps(dict(topple=dict(frame=F0(b(116)),m=list(xyz((HF[F0(b(116))]+HB[F0(b(116))])/2)),speed=170),keep=[[-58,6.6,45.2],[-46,17,45.2],[9,185,1.25]],T=T,frames=out,F=[list(xyz(p)) for p in HF],B=[list(xyz(p)) for p in HB])))
def save_time():
 (work/'SP3-time.json').write_text(json.dumps({'music':MUSIC,'marks':MARK,'T':T,'hold':froz,'staff':wants,'root':a.key[(a.o['F.root'],'rotation_quaternion')]}))
# ---- checks before the slow bake
bad=[];occ={'F':[],'B':[]};off={'F':[],'B':[]};size=[]
for i,(cam,d,fov,b_) in enumerate(cams):
 r=d.cross(V((0,1,0))).normalized();u=r.cross(d);th=math.tan(rad(fov)/2);near=W.find_nearest(xyz(cam))[3]
 if near is not None and near<2.5:bad.append((i,round(near,1)))
 only=pick(VIEW,T[i])[1];z=[]
 if only.get('free'):size.append(0);continue
 for k,H in (('F',HF),('B',HB)):
  if not only.get('both',True) and k!=('F' if only['mix']>.5 else 'B'):continue
  q=(H[i]-cam).dot(d);x,y=(H[i]-cam).dot(r)/q/th/(9/16),(H[i]-cam).dot(u)/q/th
  if q<0 or abs(x)>.95 or abs(y)>.93:off[k].append(i)
  z.append(5.4/(2*max(q,.1)*th));L=xyz(H[i])-xyz(cam)
  if W.ray_cast(xyz(cam),L.normalized(),L.length-1.5)[0]:occ[k].append(i)
 size.append(max(z))
def runs(l):
 o=[]
 for i in l:
  if o and i==o[-1][1]+1:o[-1][1]=i
  else:o.append([i,i])
 return [(x,y,'beat %.1f'%(T[x]/BEAT)) for x,y in o]
print('CAMERA near stone',runs([x[0] for x in bad]),min([x[1] for x in bad],default=None));print('OUT OF FRAME',{k:runs(v) for k,v in off.items()});print('COVERED',{k:runs(v) for k,v in occ.items()})
gone=[]
for i,(cam,d,fov,b_) in enumerate(cams):
 r=d.cross(V((0,1,0))).normalized();u=r.cross(d);th=math.tan(rad(fov)/2);ok=0
 for H in (HF,HB):
  e_=H[i]-cam;q=e_.dot(d)
  if q>0 and abs(e_.dot(r))/q/th/(9/16)<.93 and abs(e_.dot(u))/q/th<.95 and 5.4/(2*q*th)>.015 and not W.ray_cast(xyz(cam),xyz(e_).normalized(),e_.length-1.8)[0]:ok=1
 if not ok:gone.append(i)
print('NO FIGHTER in the picture',runs(gone),'share %.3f'%(len(gone)/N));print('BODY SHARE per 2 beats',[(int(m),round(size[F0(b(m))],3)) for m in range(0,132,3)],'max %.2f at beat %.1f'%(max(size),T[size.index(max(size))]/BEAT),'fit max %.2f'%max(sm))
print('LINE (beat: camera yaw along the pair, distance, height B-F)',[(int(m),round(deg(atan2(d_.x,-d_.z))),round(d_.length),round(d_.y)) for m in range(0,132,3) for d_ in [HB[F0(b(m))]-HF[F0(b(m))]]])
air={k:runs([i for i in range(N) if (lambda n_:n_ is not None and n_<1.6)(W.find_nearest(xyz(H[i]))[3])]) for k,H in (('F',HF),('B',HB))};print('BODY near stone',air)
print('SPEED max',vel_,'gaps at hits',[(x,round((HF[F0(b(x))]-HB[F0(b(x))]).length,1)) for x,_ in HB_])
cp=[xyz(c[0]) for c in cams];sp=[(cp[i+1]-cp[i]).length*30 for i in range(N-1)];top_=sorted(range(N-1),key=lambda i:-sp[i])[:6];print('CAMERA speed peaks',[(round(T[i]/BEAT,1),round(sp[i])) for i in top_],'low',min((round(c[0].y,1),round(T[i]/BEAT,1)) for i,c in enumerate(cams)))
still=[];M3=[]
for i in range(N-1):
 (c0,d0,f0_,b0),(c1,d1,f1_,b1)=cams[i],cams[i+1];foc_=HB[i].lerp(HF[i],rig_[i][2]['mix']);D_=max(12.,(foc_-c0).length)
 M3.append((c1-c0).length*30/D_+deg(d0.angle(d1,0))*30/25+abs(math.log(math.tan(rad(f1_)/2)/math.tan(rad(f0_)/2)))*30+abs(b1-b0)*30/60)   # travel by distance, turn, zoom, roll
mv=[sum(M3[max(0,i-4):i+5])/len(M3[max(0,i-4):i+5]) for i in range(N-1)];low_=[i for i,x in enumerate(mv) if x<.35];print('CAMERA nearly still',[(x[2],round((x[1]-x[0]+1)/30,2)) for x in runs(low_) if x[1]-x[0]>8],'share of the film %.2f'%(len(low_)/N))
if '--table' in sys.argv:
 for m2 in range(0,264):
  i=F0(b(m2/2));k_=pick(VIEW,T[i]);d_=HB[i]-HF[i];c_=rig_[i][2];print('T %5.1f key %5.1f yaw %4d line %4d dist %4d dh %4d want %.3f got %.3f x%.1f lens %d pitch %d mix %.2f'%(m2/2,k_[0]/BEAT,round(c_['yaw']),round(deg(atan2(d_.x,-d_.z))),round(d_.length),round(d_.y),c_['share'],5.4/(2*max(.1,(HB[i].lerp(HF[i],c_['mix'])-cams[i][0]).length)*math.tan(rad(cams[i][2])/2)),sm[i],round(cams[i][2]),round(c_['pitch']),c_['mix']),'both' if k_[1].get('both',True) else 'one','free' if k_[1].get('free') else '')
if '--dry' in sys.argv:save_time();sys.exit()
a.write();res=bake(a.sc)
raw_=np.memmap(work/'SP3.bin',mode='r',dtype=np.uint8);ms=res['meshes']
def low(pre,i,skip=()):
 o=0;m_=1e9
 for m in ms:
  if m['key'].startswith(pre) and not any(q in m['key'] for q in skip):
   k=np.ndarray((4,4),'f4',raw_,res['frames'][i]['p']+o);v=np.ndarray((m['count'],3),'f4',raw_,res['frames'][i]['p']+o+64) if m['live'] else np.ndarray((m['count'],3),'f4',raw_,m['p'])
   m_=min(m_,float((v@k[:3,2]+k[3,2]).min()))
  o+=64+(m['count']*24 if m['live'] else 0)
 return m_
new={'F':[0]*N,'B':[0]*N}
for k,L in GND.items():
 for s,e,fl in L:
  js=[i for i,t in enumerate(T) if b(s)-1e-6<=t<=b(e)];gap=[]
  for i in js:g=low(k+'.',i,('staff','Hair'))-fl;gap.append(g);new[k][i]=(lift[k][i] if lift else 0)-g
  for i in range(max(0,js[0]-8),js[0]):new[k][i]=new[k][js[0]]*(1-(js[0]-i)/9)
  for i in range(js[-1]+1,min(N,js[-1]+7)):new[k][i]=new[k][js[-1]]*(1-(i-js[-1])/7)
  print('GROUND GAP',k,s,round(min(gap),3),round(max(gap),3))
if not lift or '--relift' in sys.argv:(work/'SP3-lift.json').write_text(json.dumps(new))
for s,e,_ in GND['F']:st=[low('F.staff',i)-45.2 for i,t in enumerate(T) if b(s)<=t<b(e)];print('STAFF over floor min',s,round(min(st),2))
save_time()
if '--save' in sys.argv:
 a.sc['Take']=tag;a.sc.frame_set(0);bpy.data.libraries.write(str(anim/'Takes'/('SP3-'+tag+'.blend')),{a.sc},fake_user=True,compress=True)
