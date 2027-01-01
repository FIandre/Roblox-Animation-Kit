import sys
from pathlib import Path
here=Path(sys.argv[sys.argv.index('--')+1]);tag=sys.argv[sys.argv.index('--')+2]
__file__=str(here/'common.py')
for f_ in ('common.py','world.py','fly.py'):exec((here/f_).read_text(encoding='utf8'))
load_rig('BG1',motion/'Takes'/'BG1-v03.blend')
sc=bpy.data.scenes['BG1'];sc.name='BG4'
for o in list(sc.objects):
 if o.name.startswith('BG1'):o.name='BG4'+o.name[3:]
W,_=build_world()
def floor(p,top=1.5):
 h=W.ray_cast(xyz(p)+V((0,0,top)),V((0,0,-1)))[0];return h.z if h else 0
A,B=(-37.767,128.927,-11.598),(-27.406,127.149,-12.57)       # approved Frieren, femme
G1,G2=1.2+2.75,45.2+2.7
FWAY=[(0,0,A),(.56,1.2,(-28,122,-88),'launch',(0,5,0)),(2.47,2.95,(-30,119,-98),'launch',(0,1,0)),(3.0,4.1,(-28,121,-90),'soft'),
 (4.30,4.92,(-38,G1,-152),'fall',(0,2,0)),(4.92,5.55,(-40,G1,-186),'launch'),
 (6.62,6.95,(-36.4,27.2,-154.2),'ram'),(6.98,7.5,(-37,40,-148),'launch'),(7.75,8.85,(-44,86,-84),'soft',(0,11,0)),
 (9.75,10.15,(-52,118,-70),'launch',(-3,0,0)),(10.2,10.6,(-62,137,-34),'launch',(0,3,-4)),(10.64,10.84,(-35.6,130,-13.4),'ram'),(10.86,11.5,(-49,131,-14),'launch',(0,2,0)),(11.55,12.7,A,'soft')]
BWAY=[(0,0,B),(.9,1.34,(-58,110,-36),'launch',(-6,0,6)),(1.34,1.8,(8,121,-46),'launch',(0,-5,-6)),(1.8,2.22,(-48,133,-60),'launch',(0,6,0)),
 (2.25,2.45,(-28.6,122.9,-84.2),'ram'),(2.47,3.0,(-20,128,-64),'launch',(0,4,0)),(3.05,3.65,(-20,129,-65),'soft'),
 (3.65,4.02,(-2,143,-82),'launch',(6,2,0)),(4.05,4.28,(-27.7,124.7,-87.6),'ram',(0,3,0)),(4.30,4.8,(-29,128,-84),'launch'),(4.85,5.75,(-36,30,-150),'soft',(0,8,6)),
 (6.98,7.62,(-46,G2,-45),'even',(0,40,0)),(7.62,8.5,(-49,G2,-17),'launch'),
 (9.3,9.72,(-13,86,-48),'launch',(6,0,8)),(9.72,10.12,(-64,116,-56),'launch',(0,3,8)),(10.12,10.56,(-4,140,-28),'launch',(0,5,-6)),(10.62,10.84,(-30.4,130,-13.2),'ram'),(10.86,11.5,(-14,132,-9),'launch',(0,3,0)),(11.55,12.7,B,'soft')]
FACT=[(0,'hover'),(.48,'fly'),(1.0,'cast'),(1.32,'hover'),(1.42,'cast'),(1.75,'wind'),(1.9,'cast'),(2.2,'brace'),(2.47,'flung'),(2.85,'hover'),(4.02,'brace'),(4.30,'flung'),(4.92,'skid',.03),(5.5,'kneel'),(6.05,'stand',.12),(6.32,'crouch',.06),(6.6,'wind',.03),(6.84,'swing',.03),(7.3,'hover'),(8.2,'hover'),(9.3,'cast'),(9.74,'fly'),(10.05,'cast'),(10.2,'fly'),(10.55,'wind',.03),(10.74,'swing',.03),(10.88,'flung'),(11.3,'hover',.12)]
BACT=[(0,'hover'),(.78,'dive'),(.9,'fly'),(2.24,'ram',.03),(2.47,'flung'),(2.8,'hover'),(3.5,'dive',.06),(3.65,'fly'),(4.05,'kick',.035),(4.4,'hover'),(4.85,'fly',.08),(5.4,'hover'),(6.72,'brace'),(6.98,'flung'),(7.62,'skid',.03),(8.45,'kneel'),(9.12,'crouch',.07),(9.3,'fly'),(10.6,'ram',.03),(10.88,'flung'),(11.3,'hover',.12)]
# Still pictures at the hits: story time, number of pictures
HOLD=[(2.45,6),(4.28,7),(4.92,5),(6.95,8),(7.62,7),(10.84,8)]
HIT=[(2.45,.8),(4.28,1),(4.92,.8),(6.95,1.1),(7.62,1),(10.84,1.1)]
KICK=[(.56,6),(.9,8),(1.34,6),(1.8,6),(3.65,8),(6.62,12),(9.3,10),(9.72,6),(10.12,6)]
# One tumble while thrown
FLIP=[(4.30,4.92,'F',360),(6.98,7.62,'B',360)]
S0=dict(mix=0,yaw=8,pitch=30,share=.12,lens=60,tilt=3,aim=.45,time=.35)
def sh(**k):d=dict(S0);d.update(k);return d
VIEW=[(0,sh(yaw=20,pitch=52,share=.13)),(.9,sh(yaw=0,pitch=24,share=.10,lens=62,tilt=-5)),(1.75,sh(yaw=-26,pitch=20,share=.11,lens=62,tilt=5)),(2.18,sh(yaw=-58,pitch=15,share=.17,lens=60,tilt=4,time=.17,aim=.5)),(2.47,sh(yaw=-52,pitch=14,share=.16,lens=58,tilt=0,time=.45,aim=.5)),
 (3.6,sh(yaw=-46,pitch=20,share=.12,lens=62,tilt=5)),(3.98,sh(yaw=-60,pitch=16,share=.16,lens=62,tilt=5,time=.18,aim=.5)),(4.30,sh(mix=.75,yaw=-52,pitch=34,share=.10,lens=64,tilt=-4,time=.22,aim=.35,lag=26)),(5.1,sh(mix=.5,yaw=-56,pitch=24,share=.13,lens=62,tilt=0,aim=.5,time=.5)),(6.55,sh(mix=.3,yaw=-64,pitch=16,share=.15,lens=62,tilt=5,aim=.5,time=.2)),
 (6.98,sh(mix=1,yaw=-58,pitch=12,share=.15,lens=66,tilt=3,aim=.1,time=.3,both=False)),
 (7.21,sh(mix=0,yaw=8,pitch=-17,share=.13,lens=74,tilt=4,aim=.12,cut=True,stand=(-54,49.6,-19),follow=.05)),
 (7.625,sh(yaw=6,pitch=27,share=.05,lens=64,tilt=-4,aim=.3,cut=True)),(7.95,sh(yaw=-6,pitch=20,share=.12,lens=60,tilt=0,aim=.4,time=1.0)),
 (9.3,sh(yaw=-2,pitch=23,share=.10,lens=62,tilt=5)),(10.12,sh(yaw=6,pitch=28,share=.11,lens=62,tilt=-5)),(10.58,sh(yaw=14,pitch=24,share=.16,lens=60,tilt=-4,time=.16,aim=.5)),(10.86,sh(yaw=24,pitch=46,share=.13,lens=58,tilt=0,time=.5))]
DT=1/30;END=13.7
# Music: Zoltraak Extended Ver., 145 beats a minute. The clash sits on its accent at 106.417 s, every other mark on a beat before it.
CLASH=351;BEAT=30*60/145;MUSIC=106.417-CLASH/30
MARK=[(0,0),(2.45,CLASH-22*BEAT),(4.28,CLASH-18*BEAT),(4.92,CLASH-16*BEAT),(6.95,CLASH-10*BEAT),(7.62,CLASH-8*BEAT),(9.3,CLASH-4*BEAT),(9.72,CLASH-2.5*BEAT),(10.12,CLASH-1.5*BEAT),(10.84,CLASH)]
MARK=[(t,round(f)) for t,f in MARK];held=dict(HOLD)
T=[];froz=[]
for (t0,f0),(t1,f1) in zip(MARK,MARK[1:]+[(END,CLASH+held[10.84]+round((END-10.84)*30))]):
 h=held.get(t0,1);q=f1-f0-h+1
 for j in range(h):T.append(t0+.0004*j);froz.append(1 if j else 0)
 T.extend(t0+(t1-t0)*j/q for j in range(1,q));froz.extend([0]*(q-1))
 print('mark',t0,'frame',f0,'pace %.2f'%((t1-t0)*30/q))
rdt=[0 if z else DT for z in froz]
N=len(T);print('FRAMES',N,round(N/30,2),'s')
F0=lambda s:next(i for i,q in enumerate(T) if q>=s-1e-6)
a=Take('BG4',N,[(0,'Approved frame'),(F0(.56),'Frieren backs off'),(F0(.9),'Zigzag'),(F0(2.45),'HIT 1 ram on staff'),(F0(4.28),'HIT 2 axe kick'),(F0(4.92),'Frieren lands'),(F0(6.95),'HIT 3 staff'),(F0(7.62),'femme lands'),(F0(9.3),'Counter'),(F0(10.84),'HIT 4 clash'),(F0(12.69),'Approved frame')])
# floating while hovering, faded near ground and contacts
def path(way,t,ph):
 p,k=where(way,t);p=p.copy()
 near=min([abs(t-h[0]) for h in HOLD]);w=min(1,near/.35)*(1 if p.y>60 else 0)*min(1,t/.6)*min(1,max(0,(12.95-t))/.5 if t<13 else 0)
 p.y+=.32*w*sin(t*2.6+ph);return p
HF=[path(FWAY,t,0) for t in T];HB=[path(BWAY,t,1.7) for t in T]
rig_,sm,raw=shots(VIEW,T,HF,HB,rdt)
lift=json.loads((work/'BG4-lift.json').read_text()) if (work/'BG4-lift.json').exists() and '--first' not in sys.argv else None
if lift and len(lift['F'])!=N:lift=None
F_=Body(True,FWAY,FACT,.62);B_=Body(False,BWAY,BACT,.62)
sf=work/'BG4-staff.json'
if sf.exists() and '--first' not in sys.argv:
 F_.fix=json.loads(sf.read_text());F_.fix=F_.fix if len(F_.fix)==N else None
wants=[]
lay=json.loads((lit/'Work/layout.json').read_text())['BG4'];AP,AA,AV=V(lay['pos']),V(lay['aim']),lay['v'];AD=(AA-AP).normalized()
cams=[]
for i,t in enumerate(T):
 a.frame(i);dt=0 if froz[i] else DT
 for s,H,O_,k in ((F_,HF,HB,'F'),(B_,HB,HF,'B')):
  p,R,v,nm=s.step(t,dt if i else 0,O_[i])
  for s0,s1,who,deg_ in FLIP:
   if k==who and s0<=t<=s1:R=R@jq((deg_*(lambda u:u*(2-u)*.6+u*.4)((t-s0)/(s1-s0)),0,0))
  a.track[-1][k]={'position':list(H[i]),'air':True,'pose':nm,'v':v.length}
  s.apply(a,H[i],R,dt,lift[k][i] if lift else 0)
  if k=='F':wants.append(list(s.want))
 cam,aim,c=rig_[i];d=(aim-cam).normalized();fov=c['lens'];bank=c['tilt']
 for q,z in KICK:
  if t>=q:
   l=1-min(1,max(0,(t-q-.18)/.35));fov+=z*l*l*(3-2*l)*min(1,(t-q)/.04)
 push=0
 for q,z in HIT:
  g=t-q
  if 0<g<.5 and not froz[i]:w=z*math.exp(-8*g)*sin(20*g);push+=.10*w;bank+=3*w
 cam=cam-d*(HB[i]-cam).length*push
 w=max(1-ease((t-.12)/.85),ease((t-11.35)/1.35))                 # approved BG4 camera at both ends
 if w>0:cam=cam.lerp(AP,w);d=d.lerp(AD,w).normalized();fov+=(AV-fov)*w;bank*=1-w
 cams.append((cam,d,fov,bank))
 a.cam(xyz(cam),xyz(cam+d*30),fov,bank)
# ---- checks before the slow bake
bad=[];occ={'F':[],'B':[]};off={'F':[],'B':[]};size=[]
for i,(cam,d,fov,b) in enumerate(cams):
 r=d.cross(V((0,1,0))).normalized();u=r.cross(d);th=math.tan(rad(fov)/2)
 near=W.find_nearest(xyz(cam))[3]
 if near is not None and near<2.5:bad.append((i,round(near,1)))
 for k,H in (('F',HF),('B',HB)):
  z=(H[i]-cam).dot(d);x,y=(H[i]-cam).dot(r)/z/th/(16/9),(H[i]-cam).dot(u)/z/th
  if z<0 or abs(x)>.95 or abs(y)>.93:off[k].append(i)
  if k=='B':size.append(5.4/(2*z*th))
  L=xyz(H[i])-xyz(cam);hit=W.ray_cast(xyz(cam),L.normalized(),L.length-1.5)[0]
  if hit:occ[k].append(i)
def runs(l):
 o=[]
 for i in l:
  if o and i==o[-1][1]+1:o[-1][1]=i
  else:o.append([i,i])
 return o
print('CAMERA near stone',runs([x[0] for x in bad]),min([x[1] for x in bad],default=None));print('OUT OF FRAME',{k:runs(v) for k,v in off.items()});print('COVERED',{k:runs(v) for k,v in occ.items()})
print('BODY SHARE min %.3f median %.3f max %.3f'%(min(size),sorted(size)[N//2],max(size)),'fit max %.2f'%max(sm))
path_hit={k:runs([i for i in range(N) if (lambda n_:n_ is not None and n_<1.6)(W.find_nearest(xyz(H[i]))[3])]) for k,H in (('F',HF),('B',HB))};print('BODY near stone',path_hit)
print('SPEED max studs/s',{k:round(max(x[k]['v'] for x in a.track)) for k in 'FB'},'gap at hits',[(h[0],round((HF[F0(h[0])]-HB[F0(h[0])]).length,2)) for h in HOLD])
print('CAM low y',min((round(c[0].y,1),i) for i,c in enumerate(cams)))
if '--dry' in sys.argv:sys.exit()
a.write();res=bake(a.sc)
raw_=np.memmap(work/'BG4.bin',mode='r',dtype=np.uint8);ms=res['meshes']
def low(pre,i,skip=()):
 o=0;m_=1e9
 for m in ms:
  if m['key'].startswith(pre) and not any(q in m['key'] for q in skip):
   k=np.ndarray((4,4),'f4',raw_,res['frames'][i]['p']+o)
   v=np.ndarray((m['count'],3),'f4',raw_,res['frames'][i]['p']+o+64) if m['live'] else np.ndarray((m['count'],3),'f4',raw_,m['p'])
   m_=min(m_,float((v@k[:3,2]+k[3,2]).min()))
  o+=64+(m['count']*24 if m['live'] else 0)
 return m_
new={'F':[0]*N,'B':[0]*N};gap={'F':[],'B':[]}
GR={'F':(4.92,6.62),'B':(7.62,9.3)}
for k,(s,e) in GR.items():
 for i,t in enumerate(T):
  if s-1e-6<=t<=e:
   fl=1.2 if k=='F' else 45.2;g=low(k+'.',i,('staff','Hair'))-fl;gap[k].append(g);new[k][i]=(lift[k][i] if lift else 0)-g
 js=[i for i in range(N) if new[k][i]];
 for i in range(js[0]-7,js[0]):new[k][i]=new[k][js[0]]*(1-(js[0]-i)/8)
 for i in range(js[-1]+1,js[-1]+6):new[k][i]=new[k][js[-1]]*(1-(i-js[-1])/6)
 print('GROUND GAP',k,round(min(gap[k]),3),round(max(gap[k]),3))
if not lift or '--relift' in sys.argv:(work/'BG4-lift.json').write_text(json.dumps(new))
st=[low('F.staff',i)-1.2 for i,t in enumerate(T) if 4.92<=t<6.62];print('STAFF over court floor min',round(min(st),2))
(work/'BG4-time.json').write_text(json.dumps({'music':MUSIC,'marks':MARK,'T':T,'hold':froz,'staff':wants,'root':a.key[(a.o['F.root'],'rotation_quaternion')]}))
if '--save' in sys.argv:
 a.sc['Take']=tag;a.sc.frame_set(0)
 bpy.data.libraries.write(str(anim/'Takes'/('BG4-'+tag+'.blend')),{a.sc},fake_user=True,compress=True)
