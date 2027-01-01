# SP2.py : spell duel with the owner's Spell Kit v2, Frieren against femme. Native 9:16 camera. All times in beats of the song (145 a minute).
import sys
from pathlib import Path
here=Path(sys.argv[sys.argv.index('--')+1]);tag=sys.argv[sys.argv.index('--')+2]
__file__=str(here/'common.py')
for f_ in ('common.py','world.py','fly.py'):exec((here/f_).read_text(encoding='utf8').replace('16/9','9/16').replace('while s<3 and','while s<4.6 and'))
load_rig('BG1',motion/'Takes'/'BG1-v03.blend')
sc=bpy.data.scenes['BG1'];sc.name='SP2'
for o in list(sc.objects):
 if o.name.startswith('BG1'):o.name='SP2'+o.name[3:]
class Take9(Take):
 def __init__(self,id,nfr,labels):
  self.sc,self.o=init_take(id,nfr,labels);self.id=id;self.count=nfr
  self.plan=json.loads((lit/'Work/layout.json').read_text())['BG4'];self.ang=self.plan['v'];self.env=[];self.key={};self.prevq={};self.observed={};self.track=[];self.f=0
src_w=(here/'world.py').read_text(encoding='utf8');k_="  if o['kind']!='castle' and i:continue";k2=k_ if k_ in src_w else k_.replace('  if','   if')
assert src_w.count("if o['kind']!='castle' and i:continue")==1
exec(src_w.replace("if o['kind']!='castle' and i:continue","if o['kind']!='castle' and i and not str(o.get('key')).startswith('Tree000'):continue"))
W,_=build_world()
BEAT=60/145;b=lambda n:n*BEAT;G2=45.2+2.7
P.update(
 open=dict(root=(6,0,0),waist=(6,0,0),neck=(6,0,0),ra=(16,0,62),re=16,la=(16,0,-62),le=16,rl=(12,0,3),rk=-26,rf=-30,ll=(-6,0,-3),lk=-12,lf=-30),
 still=dict(root=(-2,0,0),waist=(2,0,0),neck=(-2,0,0),ra=(12,0,10),re=30,la=(12,0,-10),le=30,rl=(6,0,1),rk=-12,rf=-30,ll=(-3,0,-1),lk=-10,lf=-30),
 aim=dict(root=(-6,0,0),waist=(-4,20,0),neck=(2,-18,0),ra=(88,0,2),re=2,la=(58,0,24),le=34,rl=(20,0,2),rk=-40,rf=-30,ll=(-10,0,-3),lk=-14,lf=-30),
 aimL=dict(root=(-6,0,0),waist=(-4,-20,0),neck=(2,18,0),ra=(-24,0,34),re=26,la=(88,0,-2),le=2,rl=(-8,0,3),rk=-14,rf=-30,ll=(20,0,-2),lk=-40,lf=-30),
 palms=dict(root=(4,0,0),waist=(-6,0,0),neck=(4,0,0),ra=(62,0,-16),re=48,la=(62,0,16),le=48,rl=(26,0,2),rk=-52,rf=-30,ll=(4,0,-2),lk=-26,lf=-30),
 orb=dict(root=(-4,0,0),waist=(-4,-22,0),neck=(2,18,0),ra=(-18,0,40),re=20,la=(90,0,0),le=4,rl=(-6,0,3),rk=-12,rf=-30,ll=(18,0,-2),lk=-34,lf=-30),
 plant=dict(root=(0,0,0),waist=(-4,0,0),neck=(4,0,0),ra=(46,0,8),re=26,la=(10,0,-16),le=16,rl=(8,0,6),rk=-12,rf=4,ll=(-6,0,-6),lk=-8,lf=12),
 bloom=dict(root=(-4,0,0),waist=(-8,10,0),neck=(4,-8,0),ra=(48,0,8),re=8,la=(18,0,-24),le=18,rl=(8,0,6),rk=-14,rf=4,ll=(-8,0,-6),lk=-8,lf=14),
 rest=dict(root=(0,0,0),waist=(-2,0,0),neck=(-4,0,0),ra=(8,0,10),re=22,la=(8,0,-10),le=22,rl=(5,0,5),rk=-8,rf=2,ll=(-4,0,-5),lk=-6,lf=10))
STAFF.update(open=(8,26,0),aim=(84,-4,0),orb=(20,34,0),plant=(2,4,0),bloom=(96,-16,0))
A,B=(-56,94,-32),(-34,106,-12)
AX=V((-46,118,-36))                        # axis of the climbing spiral
CATCH=(-70,71,-30)                          # where the golem's fist meets her (Build/golem.py prints it)
def legs(L):return [(0,0,L[0][2])]+[(b(x[0]),b(x[1]))+tuple(x[2:]) for x in L[1:]]
FWAY=legs([(0,0,A),(8.7,10.5,(-68,90,-22),'launch'),(12.6,14.2,(-72,98,-42),'launch',(0,4,0)),(15.8,17.2,(-60,86,-47),'launch',(-4,-3,0)),(20,21.3,(-67,79,-40),'launch'),(21.4,23.6,(-60,86,-36),'soft'),
 (29,30.3,(-50,121,-38),'launch',(-4,0,0)),(30.6,35,(-50,123,-37),'soft'),(35.2,36.4,(-53,126,-39),'launch'),(41.5,45.8,(-50,99,-31),'soft'),(46.2,50.5,(-52,92,-28),'soft'),
 (57,59,(-52,G2,-30),'fall'),(59,60.7,(-45,G2,-20),'launch'),(70.6,72.1,(-77,90,-58),'launch',(0,14,0)),(72.9,74.2,(-75,93,-61),'soft'),
 (75.1,76.3,(-72,97,-56),'soft',(0,3,-3)),(80.6,86,(-70.5,106,-47),'soft'),(86.6,88.6,(-62,118,-53),'launch',(-3,0,0)),(96.4,98.8,(-66,94,-54),'launch'),(99.4,103,(-60,87,-41),'soft'),
 (110.3,116,(-62.5,85.5,-43.5),'even'),(116,118.4,(-73,79,-50),'launch'),(118.8,122.6,(-58,G2,-6.6),'soft',(0,3,0))])
BWAY=legs([(0,0,B),(8,9.3,(-20,116,-26),'launch',(4,0,0)),(11,12.3,(-34,120,-50),'launch',(6,0,0)),(14,15.3,(-50,121,-54),'launch',(0,3,-4)),(17,18.4,(-37,118,-15),'launch',(6,6,0)),
 (22.5,23.0,(-33.4,117.6,-16.6),'launch'),(23.5,24.0,(-38.4,119.2,-15.6),'launch'),(24.6,26,(-38.6,119,-15.4),'soft'),
 (26.5,27.3,(-58,106,-8),'launch',(-4,-4,4)),(27.3,28.2,(-72,94,-26),'launch',(-3,0,0)),(28.3,29.0,(-62,89.5,-34),'ram'),(29.1,30.4,(-44,82,-26),'launch'),(30.7,34.7,(-38,86,-24),'soft'),
 (35.0,35.7,(-18,92,-40),'launch'),(36,36.7,(-30,74,-10),'launch',(4,0,0)),(37,37.6,(-62,70,-14),'launch',(0,-5,0)),(37.75,38.35,(-68,88,-36),'launch',(-4,0,0)),(38.5,39.0,(-44,78,-44),'launch'),(39.1,39.75,(-26,98,-26),'launch',(3,0,-3)),
 (40,41.8,(-34,G2,-24),'fall'),(41.8,43.3,(-20,G2,-25),'launch'),(45.4,46.6,(-10,78,-42),'launch'),(46.6,49.4,(-66,150,-102),'soft',(20,16,0)),(50,56,(-64,152,-101),'soft'),(56,57.2,(-66,154.5,-106),'launch'),
 (58.5,61.5,(-35,95,-50),'soft',(4,6,0)),(62,63,(-38,84,-49),'launch'),(63.85,64.65,(-50,74,-10),'launch',(3,2,4)),
 (66.45,67.1,(-58,54,-22),'launch',(0,-2,0)),(67.2,68.0,(-34,66,-16),'launch',(0,-3,3)),(68.3,69.4,(-34,90,-32),'launch'),(70.05,70.7,(-44,84,-18),'launch'),(70.75,71.2,CATCH,'ram'),(71.25,71.7,(-85.4,71,-46),'ram'),
 (74.15,74.9,(-70,94,-20),'launch',(4,0,3)),(75.0,76.2,(-56,88,-4),'soft'),(77.05,78.1,(-51,91,1),'soft'),(78.3,79.7,(-15,100,-15),'launch'),(80.2,81.6,(-20,99,-17),'soft'),(81.8,86.3,(-64.9,103.3,-41.8),'ram'),(86.6,88.6,(-30,118,-19),'launch',(0,3,0)),
 (96.4,98.6,(-20,112,-6),'launch'),(99.4,103,(-34,104,-17),'soft'),(110.3,116,(-31.5,105.5,-14.5),'even'),(116,118.4,(-15,113,-4),'launch'),(118.8,122.6,(-46,G2,-17),'soft',(0,3,0))])
# both climb around one axis, closer and faster, until the two shields meet (88.8-96.4)
SR,SA=math.hypot(16,17),atan2(17,16)
def spiral(k,u):
 g=u**2.4;r=SR*(1-g)+4.3*g;a_=SA+(pi if k=='F' else 0)+4*pi*(.38*u+.62*u*u);return AX+V((r*cos(a_),21*u*(2-u)*.98+(3.2*sin(u*7+(pi if k=='F' else 0)))*(1-u),r*sin(a_)))
where0=where
def where(way,t):
 n=t/BEAT;k='F' if way is FWAY else 'B'
 if 88.8<=n<96.4:return spiral(k,(n-88.8)/7.6),'fly'
 for w_,e,to in ((FWAY,98.8,(-66,94,-54)),(BWAY,98.6,(-20,112,-6))):
  if way is w_ and 96.4<=n<e:return spiral(k,1).lerp(V(to),CURVE['launch']((n-96.4)/(e-96.4))),'launch'
 return where0(way,t)
def acts(L):return [(b(x[0]),)+tuple(x[1:]) for x in L]
FACT=acts([(0,'hover'),(1.3,'open',.12),(7.4,'hover',.09),(8.7,'brace'),(12.4,'fly'),(13.6,'brace'),(15.7,'fly'),(16.8,'brace'),(19.98,'flung'),(21.2,'hover',.07),(21.7,'wind'),(22.1,'cast'),(25.4,'hover',.09),(27.2,'brace'),(28.8,'crouch',.05),(29.05,'fly'),(30.2,'hover'),(30.7,'charge',.14),(34.8,'cast',.035),(36.6,'charge',.08),(39.7,'cast',.035),(41.4,'hover',.12),(46.6,'open',.12),(50,'hover',.12),(56.1,'brace',.035),
 (57.1,'flung'),(59,'skid',.03),(60.7,'kneel'),(61.3,'plant',.10),(68.5,'wind',.08),(69.93,'cast',.035),(70.45,'crouch',.05),(70.65,'fly',.06),(71.9,'hover',.08),(72.85,'fly',.06),(74.1,'hover',.08),(75.05,'fly',.06),(76.2,'hover',.08),(78.8,'charge',.06),(79.9,'cast',.04),(86.2,'brace',.035),(86.7,'flung'),(88.3,'hover',.07),(88.9,'fly',.08),(90.1,'cast',.05),(91.4,'aimL',.07),(92.6,'cast',.06),(94,'aimL',.06),(95.5,'brace',.05),(96.45,'flung'),(98.6,'hover',.09),
 (103.4,'charge',.14),(109.8,'cast',.04),(116.05,'flung'),(118.2,'hover',.14),(121.8,'plant',.16),(123.4,'bloom',.16),(129,'plant',.3)])
BACT=acts([(0,'still'),(7.6,'crouch',.07),(8.05,'fly'),(8.8,'aim'),(10.9,'fly'),(11.6,'aimL'),(13.9,'fly'),(14.7,'aim'),(16.9,'fly'),(17.7,'aimL'),(19.2,'palms',.05),(19.75,'aim',.03),(21.4,'still',.09),(26.3,'dive',.05),(26.55,'fly'),(28.6,'ram',.03),(29.1,'flung'),(30.2,'hover'),(32,'still',.12),(34.6,'dive',.06),(35,'fly'),(39.6,'brace',.03),
 (40.1,'flung'),(41.8,'skid',.03),(43.3,'kneel'),(45.1,'crouch',.07),(45.4,'fly'),(49,'still',.12),(50.6,'palms',.14),(55.2,'aim',.10),(57.4,'hover',.1),(58.6,'fly',.08),(61.5,'aim',.09),(63.1,'aimL',.05),(63.85,'fly',.05),(64.6,'aim',.05),(65.5,'aimL',.05),(66.42,'fly',.05),(66.95,'aimL',.04),(67.18,'fly',.04),(67.95,'aim',.05),(68.3,'fly',.05),(69.3,'brace',.05),(70.02,'fly',.03),(71.21,'flung',.03),(73.3,'brace',.10),(74.12,'fly',.04),(74.9,'hover',.06),(75.1,'palms',.10),(76.85,'aim',.04),(77.1,'flung',.05),(77.9,'hover',.08),(78.3,'fly',.05),(78.7,'hover',.07),(80.1,'brace',.04),(81.8,'ram',.05),(85.7,'aim',.04),(86.7,'flung'),(88.3,'hover',.07),(88.9,'fly',.08),(89.7,'aim',.05),(91,'aimL',.06),(92.2,'aim',.06),(93.5,'aimL',.06),(94.6,'aim',.05),(95.6,'palms',.05),(96.45,'flung'),(98.6,'hover',.09),
 (103.4,'palms',.14),(109.8,'aim',.04),(116.05,'flung'),(118.2,'hover',.14),(121.8,'rest',.16)])
HB_=[(40,7),(41.8,4),(57,8),(59,5),(67.45,3),(71.2,5),(74.5,3),(77,6),(86.4,6),(96.4,6),(116,9)]
HOLD=[(b(x),n) for x,n in HB_]
HIT=[(b(x),z) for x,z in ((19.95,.6),(40,1),(41.8,.8),(57,1.1),(59,1),(65.1,.25),(67.45,1),(71.2,1),(71.7,.7),(72.95,.3),(73.55,.3),(74.5,1),(75.95,.25),(77,1.2),(86.4,1),(96.4,1.2),(116,1.3))]
KICK=[(b(x),z) for x,z in ((8,8),(11,6),(14,6),(17,6),(29,8),(35,8),(37,5),(45.4,8),(62,6),(67.45,5),(70,6),(71.25,8),(74.15,6),(77,9),(80,8),(88.8,6),(110.2,8))]
FLIP=[(b(40),b(41.8),'B',0,308),(b(41.8),b(42.7),'B',308,360),(b(57),b(59),'F',0,308),(b(59),b(59.9),'F',308,360)]   # they hit the yard with the back first
S0=dict(mix=.5,yaw=-40,pitch=18,share=.10,lens=64,tilt=0,aim=.5,time=.35)
def sh(**k):d=dict(S0);d.update(k);return d
VIEW=[(b(t),k) for t,k in [
 (0,sh(yaw=-34,pitch=8,share=.12,time=.6)),(1.2,sh(yaw=-18,pitch=9,share=.135,time=1.6)),
 (8,sh(yaw=-22,pitch=22,share=.085,lens=74,tilt=-4,time=.28)),(11,sh(yaw=-84,pitch=22,share=.10,lens=72,tilt=4)),(14,sh(yaw=-104,pitch=24,share=.10,lens=72,tilt=-4)),(17,sh(yaw=-58,pitch=27,share=.095,lens=70,tilt=4)),
 (19.4,sh(mix=1,yaw=-52,pitch=17,share=.13,lens=64,tilt=-3,aim=.3,time=.2)),(21.5,sh(mix=.6,yaw=-64,pitch=17,share=.10,lens=68,tilt=3)),
 (23.9,sh(mix=.3,yaw=-24,pitch=13,share=.13,lens=62,tilt=-4,aim=.2,time=.25)),(26.1,sh(mix=.5,yaw=-40,pitch=24,share=.095,lens=70,tilt=4,time=.25)),
 (28.9,sh(mix=1,yaw=-24,pitch=6,share=.12,lens=76,tilt=0,aim=.05,time=.2,both=False)),(30.7,sh(mix=1,yaw=-8,pitch=-7,share=.33,lens=42,tilt=6,aim=0,time=.72,both=False)),
 (34.75,sh(mix=.3,yaw=-48,pitch=27,share=.07,lens=80,tilt=-4,time=.13)),(37,sh(mix=.2,yaw=-72,pitch=25,share=.074,lens=78,tilt=4,time=.3)),(39.4,sh(mix=.1,yaw=-66,pitch=20,share=.12,lens=68,tilt=-4,time=.18)),
 (40.1,sh(mix=0,yaw=-24,pitch=32,share=.11,lens=66,tilt=3,aim=.05,time=.25,lag=26,both=False)),(41.9,sh(mix=0,yaw=2,pitch=17,share=.17,lens=58,tilt=0,aim=.05,time=.4,both=False)),
 (45.4,sh(mix=1,yaw=-22,pitch=17,share=.13,lens=62,aim=0,time=.5,follow=.35,lag=90,both=False)),(47.8,sh(mix=1,yaw=-8,pitch=21,share=.10,lens=70,tilt=4,aim=0,time=.6,both=False)),
 (50.2,sh(mix=0,yaw=-13.6,pitch=-33,share=.13,lens=60,tilt=0,aim=0,time=.2,follow=.3,lag=200,both=False)),(51.4,sh(mix=0,yaw=-13.6,pitch=-35.4,share=.30,lens=26,tilt=-5,aim=0,time=.62,both=False)),
 (55.75,sh(mix=.8,yaw=-10,pitch=-14,share=.13,lens=78,tilt=0,aim=.42,time=.13,follow=.12,lag=60)),(57.1,sh(mix=1,yaw=-22,pitch=24,share=.12,lens=66,tilt=-4,aim=.05,time=.25,lag=26,both=False)),
 (59.2,sh(mix=1,yaw=-50,pitch=12,share=.17,lens=58,aim=0,time=.4,both=False)),(60.9,sh(mix=1,yaw=-38,pitch=10,share=.17,lens=58,tilt=3,aim=.05,time=.5,both=False)),
 (62.1,sh(mix=1,yaw=-18,pitch=6,share=.105,lens=76,tilt=-3,aim=.3,time=.45,both=False)),(63.1,sh(mix=.7,yaw=-14,pitch=5,share=.09,lens=76,tilt=-3,aim=.2,time=.45)),(64.0,sh(mix=.85,yaw=-26,pitch=9,share=.092,lens=76,tilt=2,aim=.2,time=.45)),(65.2,sh(mix=.7,yaw=-36,pitch=9,share=.088,lens=76,tilt=-3,aim=.3,time=.5)),
 (66.7,sh(mix=.8,yaw=-34,pitch=14,share=.09,lens=76,tilt=4,aim=.2,time=.3)),(68.3,sh(mix=.8,yaw=-14,pitch=14,share=.10,lens=76,tilt=-3,aim=.2,time=.42)),(70.0,sh(mix=.5,yaw=-18,pitch=9,share=.078,lens=84,tilt=0,time=.16)),
 (70.75,sh(mix=.5,yaw=-38,pitch=13,share=.085,lens=78,tilt=4,time=.25)),(71.3,sh(mix=.25,yaw=-62,pitch=14,share=.09,lens=74,tilt=-4,time=.25)),(72.5,sh(mix=.5,yaw=-58,pitch=13,share=.072,lens=76,tilt=2,time=.5)),
 (74.05,sh(mix=.6,yaw=-46,pitch=15,share=.08,lens=80,tilt=-3,time=.25)),(75.1,sh(mix=.36,yaw=-50,pitch=17,share=.088,lens=72,tilt=4,time=.42)),(76.0,sh(mix=.34,yaw=-54,pitch=15,share=.105,lens=66,tilt=-3,time=.5)),
 (76.92,sh(mix=.6,yaw=-52,pitch=13,share=.085,lens=82,tilt=0,time=.12)),(77.7,sh(mix=.75,yaw=-40,pitch=12,share=.095,lens=78,tilt=3,time=.5)),
 (79.4,sh(mix=.45,yaw=-28,pitch=20,share=.075,lens=80,tilt=5,time=.3)),(82,sh(mix=.4,yaw=-24,pitch=20,share=.095,lens=72,tilt=-4,time=.5)),(85.4,sh(mix=.5,yaw=-20,pitch=15,share=.18,lens=60,tilt=4,time=.22)),
 (86.6,sh(mix=.5,yaw=-24,pitch=20,share=.09,lens=72,tilt=-3,time=.4)),(88.8,sh(mix=.5,yaw=-34,pitch=17,share=.10,lens=72,tilt=5,time=.5)),(91.6,sh(mix=.5,yaw=-46,pitch=14,share=.10,lens=72,tilt=-5,time=.9)),
 (94.4,sh(mix=.5,yaw=-14,pitch=10,share=.15,lens=66,tilt=4,time=.6)),(96.5,sh(mix=.5,yaw=-10,pitch=15,share=.075,lens=82,tilt=0,time=.2)),(99,sh(mix=.5,yaw=-4,pitch=12,share=.105,lens=68,time=.6)),(103.4,sh(mix=.45,yaw=8,pitch=7,share=.092,lens=64,tilt=4,time=1.0)),
 (109.75,sh(mix=.45,yaw=-4,pitch=8,share=.085,lens=78,tilt=-3,time=.16)),(112,sh(mix=.45,yaw=8,pitch=12,share=.088,lens=68,tilt=4,time=.9)),(116,sh(mix=.5,yaw=-10,pitch=18,share=.075,lens=76,time=.3)),
 (118.8,sh(mix=.5,yaw=-84,pitch=24,share=.13,lens=62,time=.8,lag=26)),(122.4,sh(mix=.55,yaw=-91,pitch=17,share=.17,lens=56,time=1.1)),(126,sh(mix=.5,yaw=-97,pitch=31,share=.115,lens=60,time=1.7))]]
DT=1/30;ENDB=132;CLASH=round(116*BEAT*30);MUSIC=106.417-CLASH/30
marks=sorted(set([0]+[x[0] for x in HB_]));held={x:n for x,n in HB_}
MARK=[(b(m),round(m*BEAT*30)) for m in marks];end_=(b(ENDB),round(ENDB*BEAT*30));T=[];froz=[]
for m,(t0,f0),(t1,f1) in zip(marks,MARK,MARK[1:]+[end_]):
 h=held.get(m,1);q=f1-f0-h+1
 for j in range(h):T.append(t0+.0004*j);froz.append(1 if j else 0)
 T.extend(t0+(t1-t0)*j/q for j in range(1,q));froz.extend([0]*(q-1))
rdt=[0 if z else DT for z in froz];N=len(T);print('FRAMES',N,round(N/30,2),'s, song from',round(MUSIC,3),'clash frame',CLASH)
F0=lambda s:next(i for i,q in enumerate(T) if q>=s-1e-6)
a=Take9('SP2',N,[(F0(b(x)),y) for x,y in ((0,'Mana'),(8,'Rapid fire'),(21.5,'White answer'),(30.7,'Lightning charge'),(40,'HIT 1 lightning'),(47.8,'Mana search'),(51.4,'Sniper charge'),(57,'HIT 2 sniper'),(61.3,'Golem'),(67.45,'Golem: slam'),(70,'Five beams'),(71.2,'Golem: backhand'),(74.5,'Golem: tower'),(77,'Golem breaks'),(80,'Hellfire'),(88.8,'Spiral'),(103.4,'Final charge'),(116,'HIT 3 clash'),(123.4,'Flowers'))])
GND={'F':[(59,70.3),(122.6,ENDB)],'B':[(41.8,45.3),(122.6,ENDB)]};GZ={'F':[(58,71.6),(120,ENDB+1)],'B':[(41,46),(120,ENDB+1)]}
def path(way,t,ph,k):
 p,_=where(way,t);p=p.copy();n=t/BEAT
 w=min([1]+[abs(t-h[0])/.35 for h in HOLD])
 for s,e in GZ[k]:w*=min(1,max(0,max(s-n,n-e))/2)
 p.y+=w*(.34*sin(t*2.5+ph)+.10*sin(t*4.1+ph*2));p.x+=w*.16*sin(t*1.7+ph);p.z+=w*.14*sin(t*1.9+2*ph);return p
HF=[path(FWAY,t,0,'F') for t in T];HB=[path(BWAY,t,1.7,'B') for t in T]
# while the golem fights, the camera takes it for the second fighter
def lin(L,n):
 for x,y in zip(L,L[1:]):
  if x[0]<=n<=y[0]:u=(n-x[0])/(y[0]-x[0]);u=u*u*(3-2*u);return [p+(q-p)*u for p,q in zip(x[1],y[1])]
 return L[0][1] if n<L[0][0] else L[-1][1]
GOL=[(60,(-58,60,-46)),(72.3,(-58,60,-43)),(74.3,(-68,60,-45.5)),(76.6,(-66.6,60,-46.5))];GW=[(62.2,(0,)),(64.3,(1,)),(68.0,(1,)),(69.0,(0,)),(70.2,(.1,)),(70.9,(.9,)),(78.4,(1,)),(79.6,(0,))]
HG=[f.lerp(V(lin(GOL,t/BEAT)),lin(GW,t/BEAT)[0]) for f,t in zip(HF,T)]
rig_,sm,raw=shots(VIEW,T,HG,HB,rdt)
lift=json.loads((work/'SP2-lift.json').read_text()) if (work/'SP2-lift.json').exists() and '--first' not in sys.argv else None
if lift and len(lift['F'])!=N:lift=None
F_=Body(True,FWAY,FACT,.62);B_=Body(False,BWAY,BACT,.62)
sf=work/'SP2-staff.json'
if sf.exists() and '--first' not in sys.argv:
 F_.fix=json.loads(sf.read_text());F_.fix=F_.fix if len(F_.fix)==N else None
def alive(s,t,w,ph):
 # floating: limbs keep correcting the balance
 kp={k:s.now[k].copy() for k in KEYS}
 for k,x,z,f in (('ra',5,4,2.1),('la',5,-4,2.3),('rl',6,1.5,1.7),('ll',-6,-1.5,1.9),('rk',5,0,2.2),('lk',-5,0,2.0),('waist',1.8,0,1.5),('neck',-2,0,1.3),('root',2,1.6,1.1)):
  s.now[k]=s.now[k]@jq((x*w*sin(f*t+ph),0 if k!='root' else 1.5*w*sin(.8*t+ph),z*w*sin(f*.8*t+ph+1)))
 return kp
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
  w=(w*(1-min(1,v.length/50)) if not g else 0);kp=alive(s,t,w,ph)
  if g:s.now['waist']=s.now['waist']@jq((1.3*sin(t*1.9+ph),0,0));s.now['neck']=s.now['neck']@jq((-1.2*sin(t*1.6+ph),2*sin(t*.7+ph),0))
  s.apply(a,H[i],R,dt,lift[k][i] if lift else 0);s.now=kp
  if k=='F':wants.append(list(s.want))
 cam,aim,c=rig_[i];d=(aim-cam).normalized();fov=c['lens'];bank=c['tilt']
 for q,z in KICK:
  if t>=q:l=1-min(1,max(0,(t-q-.18)/.35));fov+=z*l*l*(3-2*l)*min(1,(t-q)/.04)
 push=0
 for q,z in HIT:
  g=t-q
  if 0<g<.5 and not froz[i]:w=z*math.exp(-8*g)*sin(20*g);push+=.10*w;bank+=3*w
 if 110.3<nb<116:u=(nb-110.3)/5.7;bank+=.5*u*sin(t*41);cam=cam+V((.12*u*sin(t*37),.12*u*sin(t*43+1),0))   # beam struggle
 cam=cam-d*min(60,(HB[i]-cam).length)*push
 cams.append((cam,d,fov,bank));a.cam(xyz(cam),xyz(cam+d*30),fov,bank);c=a.sc.camera;q=c.rotation_quaternion.to_matrix().to_4x4();q.translation=c.location
 out.append(dict(cam=[round(float(x),8) for row in q.transposed() for x in row],angle=round(float(fov),5)))
(work/'SP2-tall.json').write_text(json.dumps(dict(T=T,frames=out,F=[list(xyz(p)) for p in HF],B=[list(xyz(p)) for p in HB])))
def save_time():
 (work/'SP2-time.json').write_text(json.dumps({'music':MUSIC,'marks':MARK,'T':T,'hold':froz,'staff':wants,'root':a.key[(a.o['F.root'],'rotation_quaternion')]}))
# ---- checks before the slow bake
bad=[];occ={'F':[],'B':[]};off={'F':[],'B':[]};size=[]
for i,(cam,d,fov,b_) in enumerate(cams):
 r=d.cross(V((0,1,0))).normalized();u=r.cross(d);th=math.tan(rad(fov)/2);near=W.find_nearest(xyz(cam))[3]
 if near is not None and near<2.5:bad.append((i,round(near,1)))
 only=pick(VIEW,T[i])[1];z=[]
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
print('BODY SHARE per 2 beats',[(int(m),round(size[F0(b(m))],3)) for m in range(0,132,3)],'max %.2f at beat %.1f'%(max(size),T[size.index(max(size))]/BEAT),'fit max %.2f'%max(sm))
print('LINE (beat: camera yaw along the pair, distance, height B-F)',[(int(m),round(deg(atan2(d_.x,-d_.z))),round(d_.length),round(d_.y)) for m in range(0,132,3) for d_ in [HB[F0(b(m))]-HF[F0(b(m))]]])
air={k:runs([i for i in range(N) if (lambda n_:n_ is not None and n_<1.6)(W.find_nearest(xyz(H[i]))[3])]) for k,H in (('F',HF),('B',HB))};print('BODY near stone',air)
print('SPEED max',vel_,'gaps at hits',[(x,round((HF[F0(b(x))]-HB[F0(b(x))]).length,1)) for x,_ in HB_])
cp=[xyz(c[0]) for c in cams];sp=[(cp[i+1]-cp[i]).length*30 for i in range(N-1)];top_=sorted(range(N-1),key=lambda i:-sp[i])[:6];print('CAMERA speed peaks',[(round(T[i]/BEAT,1),round(sp[i])) for i in top_],'low',min((round(c[0].y,1),round(T[i]/BEAT,1)) for i,c in enumerate(cams)))
if '--dry' in sys.argv:save_time();sys.exit()
a.write();res=bake(a.sc)
raw_=np.memmap(work/'SP2.bin',mode='r',dtype=np.uint8);ms=res['meshes']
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
 for s,e in L:
  js=[i for i,t in enumerate(T) if b(s)-1e-6<=t<=b(e)];gap=[]
  for i in js:g=low(k+'.',i,('staff','Hair'))-45.2;gap.append(g);new[k][i]=(lift[k][i] if lift else 0)-g
  for i in range(max(0,js[0]-8),js[0]):new[k][i]=new[k][js[0]]*(1-(js[0]-i)/9)
  for i in range(js[-1]+1,min(N,js[-1]+7)):new[k][i]=new[k][js[-1]]*(1-(i-js[-1])/7)
  print('GROUND GAP',k,s,round(min(gap),3),round(max(gap),3))
if not lift or '--relift' in sys.argv:(work/'SP2-lift.json').write_text(json.dumps(new))
for s,e in GND['F']:st=[low('F.staff',i)-45.2 for i,t in enumerate(T) if b(s)<=t<b(e)];print('STAFF over floor min',s,round(min(st),2))
save_time()
if '--save' in sys.argv:
 a.sc['Take']=tag;a.sc.frame_set(0);bpy.data.libraries.write(str(anim/'Takes'/('SP2-'+tag+'.blend')),{a.sc},fake_user=True,compress=True)
