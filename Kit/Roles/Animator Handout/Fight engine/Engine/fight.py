# fight.py NAME TAG [--first] [--dry] [--save] : plays Fights/NAME.py on the two rigs. Runs inside Blender, started by run.py.
import sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];here=Path(args[0]);NAME,TAG=args[1:3]
home=here.parent;work=home/'Work'
for f_ in ('rig.py','moves.py'):exec((here/f_).read_text(encoding='utf8'))
S0=dict(mix=0,yaw=8,pitch=30,share=.12,lens=60,tilt=3,aim=.45,time=.35)
def sh(**k):
 bad_=[q for q in k if q not in S0 and q not in('both','cut','stand','follow','lag')];assert not bad_,('unknown camera setting',bad_,'allowed:',*S0,'both','cut','stand','follow','lag')
 return {**S0,**k}
# ---- the plan, with what a plan may leave out
HOLD=[];HIT=[];KICK=[];FLIP=[];GROUND={};MARK=None;START=None;VIEW_WIDE=None;PULL=None;LIVE=1;LABEL=[];PLACE=None
FLOAT=dict(size=.32,above=0,begin=0,stop=None)
exec((home/'Fights'/(NAME+'.py')).read_text(encoding='utf8'))
FLOAT={**dict(size=.32,above=0,begin=0,stop=None),**FLOAT};held=dict(HOLD);DT=1/30
if PLACE:                                                     # the whole fight somewhere else: turned around Frieren's starting point, then moved
 pt_=FWAY[0][2];mv_=PLACE.get('move',(0,0,0));an_=PLACE.get('turn',0);ca_,sa_=cos(rad(an_)),sin(rad(an_))
 sp=lambda v:(v[0]*ca_-v[2]*sa_,v[1],v[2]*ca_+v[0]*sa_)
 to=lambda v:tuple(a_+b_+c_ for a_,b_,c_ in zip(sp((v[0]-pt_[0],0,v[2]-pt_[2])),(pt_[0],v[1],pt_[2]),mv_))
 FWAY,BWAY=[[tuple(to(x) if i==2 else sp(x) if i==4 else x for i,x in enumerate(l)) for l in w] for w in (FWAY,BWAY)]
 GROUND={k:[(s_,e_,f_+mv_[1]) for s_,e_,f_ in l] for k,l in GROUND.items()};FLOAT['above']+=mv_[1]
 if START:START={**START,'pos':to(START['pos']),'aim':to(START['aim'])}
 at_=lambda l:l and [(t_,{**d_,'yaw':d_['yaw']+an_,**({'stand':to(d_['stand'])} if d_.get('stand') else {})}) for t_,d_ in l]
 VIEW,VIEW_WIDE=at_(VIEW),at_(VIEW_WIDE)
if MARK is None:                                              # story at normal speed, still pictures put in between
 MARK=[(0,0)];u_=0
 for t,h in HOLD:MARK.append((t,round((t-u_)*30)+MARK[-1][1]+(held.get(u_,1)-1)));u_=t
MARK=[(t,round(f)) for t,f in MARK]
assert all(b[0]>a[0] and b[1]>a[1] for a,b in zip(MARK,MARK[1:])),'MARK must rise'
assert all(t in dict(MARK) for t in held),'every HOLD time must also stand in MARK'
for n_,w_ in (('FWAY',FWAY),('BWAY',BWAY)):
 for a_,b_ in zip(w_,w_[1:]):assert b_[1]>b_[0]>=(a_[1] if len(a_)>3 else 0)-1e-9,(n_,'times must rise and not overlap',a_[:2],b_[:2])
for n_,w_ in (('FACT',FACT),('BACT',BACT),('VIEW',VIEW),('VIEW_WIDE',VIEW_WIDE or VIEW)):
 assert w_[0][0]==0 and all(b_[0]>a_[0] for a_,b_ in zip(w_,w_[1:])),(n_,'must start at 0 and rise')
for n_,w_ in (('FACT',FACT),('BACT',BACT)):
 for e_ in w_:assert e_[1] in P,(n_,'time',e_[0],'unknown pose',e_[1],'allowed:',*P)
for n_,w_ in (('FWAY',FWAY),('BWAY',BWAY)):
 for e_ in w_[1:]:assert e_[3] in CURVE,(n_,'time',e_[0],'unknown curve',e_[3],'allowed:',*CURVE)
for t_ in held:
 if min(abs(t_-l[1]) for w_ in (FWAY,BWAY) for l in w_[1:])>.035:print('NOTE: still picture at %.2f s, but no path ends there. The hit may miss.'%t_)
T=[];froz=[]
for (t0,f0),(t1,f1) in zip(MARK,MARK[1:]+[(END,MARK[-1][1]+held.get(MARK[-1][0],1)+round((END-MARK[-1][0])*30))]):
 h=held.get(t0,1);q=f1-f0-h+1
 for j in range(h):T.append(t0+.0004*j);froz.append(1 if j else 0)
 T.extend(t0+(t1-t0)*j/q for j in range(1,q));froz.extend([0]*(q-1))
 print('MARK story %.2f s = picture %d, speed %.2f'%(t0,f0,(t1-t0)*30/q))
rdt=[0 if z else DT for z in froz];N=len(T);print('LENGTH',N,'pictures',round(N/30,2),'s')
F0=lambda s:next(i for i,q in enumerate(T) if q>=s-1e-6)
# ---- paths. Hovering bodies float, fading out before a blow
DOWN=GROUND if LIVE else {}
def path(way,t,ph,who):
 p,k=where(way,t);p=p.copy();near=min([abs(t-h[0]) for h in HOLD],default=9);w=min(1,near/.35)*(1 if p.y>FLOAT['above'] else 0)
 if FLOAT['begin']:w*=min(1,t/FLOAT['begin'])
 if FLOAT['stop']:w*=min(1,max(0,FLOAT['stop']-t)/.5)
 for s_,e_,_ in DOWN.get(who,[]):w*=min(1,max(0,s_-.3-t,t-e_)/.4)
 p.y+=FLOAT['size']*w*sin(t*2.6+ph)
 if LIVE:p.x+=.16*w*LIVE*sin(t*1.7+ph*2);p.z+=.16*w*LIVE*sin(t*1.3+ph)
 return p
HF=[path(FWAY,t,0,'F') for t in T];HB=[path(BWAY,t,1.7,'B') for t in T]
# ---- both cameras
def film(view,shape,most,opening=None):
 rig_,sm,_=shots(view,T,HF,HB,rdt,shape,most);cams=[]
 if START:
  AP,AA,AV=V(START['pos']),V(START['aim']),START['lens'];AD=(AA-AP).normalized()
  if opening:r_=AD.cross(V((0,1,0))).normalized();u_=r_.cross(AD);AD=(AD+math.tan(rad(AV)/2)*(16/9*(2*opening[0]-1)*r_+(1-2*opening[1])*u_)).normalized()
 for i,t in enumerate(T):
  cam,aim,c=rig_[i];d=(aim-cam).normalized();fov=c['lens'];bank=c['tilt']
  for q,z in KICK:
   if t>=q:l=1-min(1,max(0,(t-q-.18)/.35));fov+=z*l*l*(3-2*l)*min(1,(t-q)/.04)
  push=0
  for q,z in HIT:
   g=t-q
   if 0<g<.5 and not froz[i]:w=z*math.exp(-8*g)*sin(20*g);push+=.10*w;bank+=3*w
  cam=cam-d*(HB[i]-cam).length*push
  if START:
   w=1-ease((t-START.get('hold',.12))/START.get('blend',.85))
   if START.get('back'):w=max(w,ease((t-START['back'][0])/START['back'][1]))
   if w>0:cam=cam.lerp(AP,w);d=d.lerp(AD,w).normalized();fov+=(AV-fov)*w;bank*=1-w
  cams.append((cam,d,fov,bank))
 if PULL is not None and shape<1:                             # last pull-back in the narrow picture
  def way(d):return -d if d.y<=0 else -V((d.x,0,d.z)).normalized()
  def inside(i,back):
   cam,d,fov,b=cams[i];cam=cam+way(d)*back;r=d.cross(V((0,1,0))).normalized();u=r.cross(d);th=math.tan(rad(fov)/2)
   for p in (HF[i],HB[i]):
    q=p-cam;z=q.dot(d);m=2.9/z/th
    if z<1 or abs(q.dot(r))/z/th/shape+m/shape>.96 or abs(q.dot(u))/z/th+m>.93:return False
   return True
  need=[0]*N
  for i,t in enumerate(T):
   if t>PULL:
    while need[i]<40 and not inside(i,need[i]):need[i]+=.5
  mx=[max(need[max(0,i-6):i+7]) for i in range(N)];gs=[math.exp(-(k/5)**2) for k in range(-10,11)]
  back=[sum(mx[min(N-1,max(0,i+k-10))]*g for k,g in enumerate(gs))/sum(gs) for i in range(N)]
  cams=[(c+way(d)*b_,d,f,k) for (c,d,f,k),b_ in zip(cams,back)]
 return cams,sm
SHOW={'9x16':(film(VIEW,9/16,4.5,globals().get('OPEN')),9/16),'16x9':(film(VIEW_WIDE or VIEW,16/9,3),16/9)}
# ---- bodies
sc=load_rig(home/'Approved fight.blend')
a=Take(sc,N,[(0,'Start')]+[(F0(t),n_) for t,n_ in (LABEL or [(h[0],'HIT %d'%(i+1)) for i,h in enumerate(HOLD)])])
first='--first' in args;keep=lambda s:json.loads((work/(NAME+s)).read_text()) if (work/(NAME+s)).exists() and not first else None
lift=keep('-lift.json');lift=lift if lift and len(lift['F'])==N else None
F_=Body(True,FWAY,FACT,.62);B_=Body(False,BWAY,BACT,.62);fix=keep('-staff.json');F_.fix=fix if fix and len(fix)==N else None
wants=[];out={k:[] for k in SHOW}
for i,t in enumerate(T):
 a.frame(i);dt=0 if froz[i] else DT
 for s,H,O_,k in ((F_,HF,HB,'F'),(B_,HB,HF,'B')):
  p,R,v,nm=s.step(t,dt if i else 0,O_[i])
  for s0,s1,who,deg_ in FLIP:
   if k==who and s0<=t<=s1:R=R@jq((deg_*(lambda u:u*(2-u)*.6+u*.4)((t-s0)/(s1-s0)),0,0))
  a.track[-1][k]={'v':v.length,'pose':nm};same=s.now
  if LIVE:                                                    # small balance corrections in the limbs
   down=min([max(s_-t,t-e_,0) for s_,e_,_ in GROUND.get(k,[])],default=9);w=LIVE*min(1,down/.4)*(1-.7*min(1,v.length/80));s.now=dict(same)
   for q_,w_,h_ in (('ra',4,2.1),('la',5,1.7),('rl',5,1.5),('ll',4,1.9),('rk',4,1.4),('lk',4,1.8),('waist',2,1.3),('neck',2,1.1)):s.now[q_]=same[q_]@jq((w*w_*sin(t*h_+(0 if k=='F' else 1.7)),0,0))
  s.apply(a,H[i],R,dt,lift[k][i] if lift else 0);s.now=same
  if k=='F':wants.append(list(s.want))
 for c_,k in ((a.main,'9x16'),(a.wide,'16x9')):
  cam,d,fov,bank=SHOW[k][0][0][i];out[k].append(a.cam(c_,xyz(cam),xyz(cam+d*30),fov,bank))
# ---- checks
def runs(l):
 o=[]
 for i in l:
  if o and i==o[-1][1]+1:o[-1][1]=i
  else:o.append([i,i])
 return o
z_=np.load(work/(Path(SET).stem+'-solid.npz'));W=BVHTree.FromPolygons(z_['v'].tolist(),z_['f'].tolist())
def share(i,cam,d,fov,p):return 5.4/(2*(p-cam).dot(d)*math.tan(rad(fov)/2))
for name,((cams,sm),shape) in SHOW.items():
 bad=[];occ={'F':[],'B':[]};off={'F':[],'B':[]};size=[];cut=[]
 for i,(cam,d,fov,b) in enumerate(cams):
  r=d.cross(V((0,1,0))).normalized();u=r.cross(d);th=math.tan(rad(fov)/2);near=W.find_nearest(xyz(cam))[3]
  if near is not None and near<2.5:bad.append((i,round(near,1)))
  for k,H in (('F',HF),('B',HB)):
   z=(H[i]-cam).dot(d);x,y=(H[i]-cam).dot(r)/z/th/shape,(H[i]-cam).dot(u)/z/th;m=2.7/max(z,.1)/th
   if z<0 or abs(x)>.95 or abs(y)>.93:off[k].append(i)
   elif abs(x)+m/shape>1 or abs(y)+m>1:cut.append(i)
   L=xyz(H[i])-xyz(cam);hit=W.ray_cast(xyz(cam),L.normalized(),L.length-1.5)[0]
   if hit:occ[k].append(i)
  size.append(max(share(i,cam,d,fov,p) for p in (HF[i],HB[i])))
 step=[(cams[i][0]-cams[i-1][0]).length for i in range(1,N)]
 print('==',name);print('CAMERA near the set',runs([x[0] for x in bad]),'below ground' if min(c[0].y for c in cams)<0 else '')
 print('OUT OF PICTURE',{k:runs(v) for k,v in off.items()},'| body may touch the edge',runs(sorted(set(cut))));print('COVERED BY THE SET',{k:runs(v) for k,v in occ.items()})
 print('BODY SHARE, larger body: min %.3f middle %.3f max %.3f'%(min(size),sorted(size)[N//2],max(size)),'| back-off max %.2f of %.1f'%(max(sm),4.5 if shape<1 else 3))
 print('CAMERA jumps over 25 studs in one picture',[(i+1,round(x)) for i,x in enumerate(step) if x>25])
print('== bodies');print('BODY near the set',{k:runs([i for i in range(N) if (lambda n_:n_ is not None and n_<1.6)(W.find_nearest(xyz(H[i]))[3])]) for k,H in (('F',HF),('B',HB))})
for k,l_ in GROUND.items():                                   # real floor of the set under the body, against the height typed in GROUND
 for s_,e_,fl in l_:
  q_=[(lambda h_:None if h_[0] is None else h_[0].z-fl)(W.ray_cast(xyz(H_[i])+V((0,0,.5)),V((0,0,-1)))) for H_ in ((HF,) if k=='F' else (HB,)) for i,t in enumerate(T) if s_-1e-6<=t<=e_];g_=[x for x in q_ if x is not None]
  ok_=len(g_)==len(q_) and max(map(abs,g_),default=9)<.15
  print('FLOOR of the set against GROUND',k,'%.2f s:'%s_,'ok' if ok_ else 'WRONG, set minus plan %s to %s studs'%(round(min(g_),2),round(max(g_),2)) if g_ else 'WRONG, no floor under the body')
print('TOP SPEED studs/s',{k:round(max(x[k]['v'] for x in a.track)) for k in 'FB'},'| distance at hits',[(F0(h[0]),round((HF[F0(h[0])]-HB[F0(h[0])]).length,2)) for h in HOLD])
if '--dry' in args:sys.exit()
a.write();res=bake(sc,work,NAME);raw_=np.memmap(work/(NAME+'.bin'),mode='r',dtype=np.uint8);ms=res['meshes']
def low(pre,i,skip=()):
 o=0;m_=1e9
 for m in ms:
  if m['key'].startswith(pre) and not any(q in m['key'] for q in skip):
   k=np.ndarray((4,4),'f4',raw_,res['frames'][i]['p']+o)
   v=np.ndarray((m['count'],3),'f4',raw_,res['frames'][i]['p']+o+64) if m['live'] else np.ndarray((m['count'],3),'f4',raw_,m['p'])
   m_=min(m_,float((v@k[:3,2]+k[3,2]).min()))
  o+=64+(m['count']*24 if m['live'] else 0)
 return m_
new={'F':[0]*N,'B':[0]*N}
for k,l_ in GROUND.items():
 for s,e,fl in l_:
  gap=[];js=[i for i,t in enumerate(T) if s-1e-6<=t<=e]
  for i in js:g=low(k+'.',i,('staff','Hair'))-fl;gap.append(g);new[k][i]=(lift[k][i] if lift else 0)-g
  for i in range(js[0]-7,js[0]):new[k][i]=new[k][js[0]]*(1-(js[0]-i)/8)
  for i in range(js[-1]+1,min(N,js[-1]+6)):new[k][i]=new[k][js[-1]]*(1-(i-js[-1])/6)
  print('GROUND GAP',k,round(min(gap),3),round(max(gap),3))
  if k=='F':print('STAFF over the ground, lowest',round(min(low('F.staff',i)-fl for i in js),2))
if not lift:(work/(NAME+'-lift.json')).write_text(json.dumps(new))
(work/(NAME+'-time.json')).write_text(json.dumps({'T':T,'hold':froz,'staff':wants,'root':a.key[(a.o['F.root'],'rotation_quaternion')],'marks':MARK}))
(work/(NAME+'-cam.json')).write_text(json.dumps(dict(set=Path(SET).stem,feet=[f['feet'] for f in res['frames']],**out)))
if '--save' in args:
 for i_ in bpy.data.images:                                    # no folder names of this computer in the file
  for x_ in ('-'*900,'//'+i_.name):
   i_.filepath_raw=x_
   for q_ in i_.packed_files:q_.filepath=x_
 sc.render.filepath='//';sc['Take']=NAME+' '+TAG;sc.frame_set(0);p_=home/'Output'/(NAME+'-'+TAG+'.blend')
 bpy.data.libraries.write(str(p_),{sc},fake_user=True,compress=True);print('SAVED Output/'+p_.name)
