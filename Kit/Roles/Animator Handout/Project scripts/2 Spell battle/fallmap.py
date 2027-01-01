# fallmap.py ID JOB : fall.py for the whole map, in independent parts. blender -b --factory-startup --python Build/fallmap.py -- ANIMATION_FOLDER ID JOB
# JOB = early-yard | early-east | early-nw | early-ne | last-0 ... last-5. Every job reads break.npz and writes Work/ID-fall-JOB.npz. Build/blockmap.py joins them.
import bpy,sys,json,time,math,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
a=sys.argv[sys.argv.index('--')+1:];work=Path(a[0])/'Work';id=a[1];job=a[2];t0=time.time();early=job.startswith('early')
d=np.load(work/(id+'-break.npz'));sites=json.loads((work/(id+'-sites.json')).read_text());tm=json.loads((work/(id+'-time.json')).read_text());tall=json.loads((work/(id+'-tall.json')).read_text())
rng=np.random.default_rng(11+sum(map(ord,job)));keep=[i for i,h in enumerate(tm['hold']) if not i or not h];N=len(keep);G=72.
O,C,NC,solid,Lo,Hi=(d[k] for k in ('O','C','NC','solid','Lo','Hi'));solid=solid.copy()
bl,bh,bt,bw,bo=(d[k] for k in ('bl','bh','bt','bw','bo'));mid=(bl+bh)/2;late=np.array([bool(s.get('map') or s.get('big')) for s in sites])[bw]
x,y=mid[:,0],mid[:,1];town=y>=115
if early:zone=np.select([(x<-32)&~town,~town,x<12],['yard','east','nw'],'ne');mine=(~late)&(zone==job.split('-')[1])
else:
 zone=np.select([~town&(x<-88),~town&(x<-30),~town&(x<45),~town,town&(x<20)],[0,1,2,3,4],5);mine=late&(zone==int(job.split('-')[1]))
own=np.flatnonzero(mine);T0=0 if early or not len(own) else int(np.floor(bt[own].min()*30))-3
O_=O;K0=np.ceil(bt*30-1e-3).astype(int)
sc=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
sc.render.fps=30;sc.frame_start=0;sc.frame_end=N-T0;sc.gravity=(0,0,-G)
bpy.ops.rigidbody.world_add();w=sc.rigidbody_world;w.substeps_per_frame=6 if early else 4;w.solver_iterations=10 if early else 6;w.point_cache.frame_start=0;w.point_cache.frame_end=N-T0
col=bpy.data.collections.new('RB');sc.collection.children.link(col);w.collection=col
FC=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];CO=np.array([[x,y,z] for x in(0,1) for y in(0,1) for z in(0,1)],float)
def mesh(name,lo,hi):
 lo,hi=np.atleast_2d(lo),np.atleast_2d(hi);v=(lo[:,None]+CO[None]*(hi-lo)[:,None]).reshape(-1,3);f=(np.array(FC)[None]+8*np.arange(len(lo))[:,None,None]).reshape(-1,4)
 m=bpy.data.meshes.new(name);m.from_pydata(v.tolist(),[],f.tolist());return m
if not len(own):np.savez(work/(id+'-fall-'+job+'.npz'),own=own,track=np.zeros((0,8),'f4'),off=np.zeros(0,int),len=np.zeros(0,int),K0=np.zeros(0,int),goff=np.zeros(0,int),glen=np.zeros(0,int),gk0=np.zeros(0,int));print(job,'nothing');sys.exit()
# ---- what stands: surface cells near my blocks, joined to rows
reach=30 if early else 22;near=np.zeros((NC[0],NC[1]),bool);ci=np.unique(np.floor((mid[own][:,:2]-O[:2])/C[:2]/6).astype(int),axis=0);r_=int(reach/1.5)
for i,j in ci:near[max(0,i*6-r_):i*6+6+r_,max(0,j*6-r_):j*6+6+r_]=True
if early:                                           # what only breaks in the last clash still stands now
 for i in np.flatnonzero(late):
  i0=np.floor((bl[i]-O)/C+.05).astype(int);i1=np.maximum(np.ceil((bh[i]-O)/C-.05).astype(int),i0+1)
  if near[min(i0[0],NC[0]-1),min(i0[1],NC[1]-1)]:solid[i0[0]:i1[0],i0[1]:i1[1],i0[2]:i1[2]]|=(Hi[i0[0]:i1[0],i0[1]:i1[1],i0[2]:i1[2]]>Lo[i0[0]:i1[0],i0[1]:i1[1],i0[2]:i1[2]]).all(3)
skin=np.zeros(NC,bool)
for k in range(3):
 for g in(-1,1):skin|=~np.roll(solid,g,axis=k)
skin&=solid&near[...,None];full=skin&(Lo==0).all(3)&(Hi==3).all(3);lo,hi=[],[]
ys,zs=np.nonzero(full.any(0))
for y_,z_ in zip(ys,zs):
 e=np.flatnonzero(np.diff(np.r_[0,full[:,y_,z_].astype(int),0]))
 for i,j in zip(e[::2],e[1::2]):lo.append(O+np.array([i,y_,z_])*C);hi.append(O+np.array([j,y_+1,z_+1])*C)
g=np.argwhere(skin&~full);lo+=list(O+(g+Lo[tuple(g.T)]/3)*C);hi+=list(O+(g+Hi[tuple(g.T)]/3)*C)
# grass around the masonry
for p,q in (((-420,-200,-9),(420,4,-1.4)),((-420,246,-9),(420,420,-1.4)),((-420,4,-9),(-270,246,-1.4)),((242,4,-9),(420,246,-1.4))):lo.append(np.array(p,float));hi.append(np.array(q,float))
st=bpy.data.objects.new('Stand',mesh('Stand',lo,hi));col.objects.link(st)
half=(bh-bl)/2-.03;obs=[]
for i in own:
 o=bpy.data.objects.new('B%d'%i,mesh('B%d'%i,-half[i],half[i]));o.location=mid[i];o.rotation_mode='QUATERNION';col.objects.link(o);obs.append(o)
gf=work/(id+'-golem.npz');GO=np.load(gf) if gf.exists() and job=='early-yard' else None;gb=[];gm=[];hold=np.array(tm['hold'],bool);hold[0]=False;clkf=np.cumsum(~hold)-1
def QM(q,v):x,y,z,w_=q;u=np.array([x,y,z]);return v+2*np.cross(u,np.cross(u,v)+w_*v)
if GO is not None:
 born=int(63.9*60/145*30);J_=json.loads((work/(id+'-golem.json')).read_text());gone=int(clkf[J_['broke']])
 for a_ in range(len(GO['bp'])):
  lo_,hi_=GO['lo'][a_],GO['hi'][a_];c_=(lo_+hi_)/2;h_=(hi_-lo_)/2-.12;o=bpy.data.objects.new('G%d'%a_,mesh('G%d'%a_,-h_,h_));o.rotation_mode='QUATERNION';col.objects.link(o);gb.append(o);b_=int(GO['bp'][a_])
  for k in range(born-1,min(gone+1,N)):
   f_=keep[k];q_=GO['rot'][f_,b_];away=k<born or k>=gone;p_=GO['pos'][f_,b_]+QM(q_,c_);o.location=(p_[0],p_[1],p_[2]+(400 if away else 0));o.rotation_quaternion=(q_[3],q_[0],q_[1],q_[2]);o.keyframe_insert('location',frame=k);o.keyframe_insert('rotation_quaternion',frame=k)
 for i in range(len(GO['kb'])):
  o=bpy.data.objects.new('C%d'%i,mesh('C%d'%i,-(GO['h'][i]-.03),GO['h'][i]-.03));o.rotation_mode='QUATERNION';col.objects.link(o);gm.append(o)
fight=[]
if early:
 for who in 'FB':
  o=bpy.data.objects.new('Body'+who,mesh('Body'+who,(-1.5,-1.5,-2.9),(1.5,1.5,2.7)));col.objects.link(o);fight.append(o)
  for k in range(0,N):o.location=tall[who][keep[k]];o.keyframe_insert('location',frame=k)
bpy.context.view_layer.update();print(job,'objects',len(own),'standing boxes',len(lo),'from frame',T0,round(time.time()-t0,1),flush=True)
for o in col.objects:
 r=o.rigid_body
 if r is None:
  with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o]):bpy.ops.rigidbody.object_add()
  r=o.rigid_body
 r.collision_margin=.02;r.use_margin=True;r.friction=.85;r.restitution=.08
st.rigid_body.type='PASSIVE';st.rigid_body.collision_shape='MESH'
for o in fight:o.rigid_body.type='ACTIVE';o.rigid_body.kinematic=True;o.rigid_body.collision_shape='BOX'
for o in gb:
 r=o.rigid_body;r.type='ACTIVE';r.kinematic=True;r.collision_shape='BOX';r.collision_collections=[False,True]+[False]*18
for o in obs:o.rigid_body.collision_collections=[True,True]+[False]*18
if GO is not None:
 GK=clkf[GO['kb']].astype(int);gv=(GO['h']*2).prod(1)
 for i,o in enumerate(gm):
  r=o.rigid_body;r.collision_shape='BOX';r.mass=float(gv[i]*1.4);r.linear_damping=.05;r.angular_damping=.25;r.use_deactivation=True;r.deactivate_linear_velocity=.7;r.deactivate_angular_velocity=.7
  k=int(GK[i]);p_,q_,v_,w_=GO['p'][i],GO['q'][i],GO['v'][i],GO['w'][i];ang=max(np.linalg.norm(w_),1e-6);q0=Q((q_[3],q_[0],q_[1],q_[2]))
  o.location=(p_[0],p_[1],p_[2]+300);o.rotation_quaternion=q0;o.keyframe_insert('location',frame=k-3);o.location=p_;o.keyframe_insert('location',frame=k-2);o.keyframe_insert('location',frame=k);o.keyframe_insert('rotation_quaternion',frame=k)
  o.location=p_+v_/30;o.rotation_quaternion=Q(V(w_/ang),ang/30)@q0;o.keyframe_insert('location',frame=k+1);o.keyframe_insert('rotation_quaternion',frame=k+1)
  r.kinematic=True;o.keyframe_insert('rigid_body.kinematic',frame=0);o.keyframe_insert('rigid_body.kinematic',frame=k+1);r.kinematic=False;o.keyframe_insert('rigid_body.kinematic',frame=k+2)
vol=(half*2).prod(1)
for i,o in zip(own,obs):
 r=o.rigid_body;r.collision_shape='BOX';r.mass=float(max(.1,vol[i]));r.linear_damping=.05;r.angular_damping=.25;r.use_deactivation=True;r.deactivate_linear_velocity=.7;r.deactivate_angular_velocity=.7
 s=sites[bw[i]];p,nn,dd=(np.array(s[k],float) for k in 'pnd');nn/=np.linalg.norm(nn);q=mid[i]-p;lat=q-(q@nn)*nn;L=np.linalg.norm(lat);out=lat/max(L,.3);u=rng.random();side=rng.normal(size=3);yard=-113<mid[i][0]<1 and 0<mid[i][1]<72
 near_=max(0,1-L/(s['rad']*1.7))
 if s['kind']=='wave':v=q/np.linalg.norm(q)*(16+16*u)+np.array([0,0,8+13*u])+side*3
 elif bo[i]:v=nn*(2+4*u)+side*.8+np.array([0,0,0 if nn[2]<.6 else 3])
 elif nn[2]>.6 and mid[i][2]>(46.5 if yard else 2.6):v=dd*(8+10*u)+out*6+side*3+np.array([0,0,5*u])           # roofs are pushed in
 elif nn[2]>.6:v=nn*(9+19*u*near_+4*near_)+out*(5+9*u)+side*2
 else:v=nn*(12+20*u*(.4+.6*near_))+out*(4+7*u)+np.array([0,0,3+7*rng.random()])+side*2
 if s['kind'] in('fall','stomp'):v=v*np.array([1.15,1.15,.85])
 w_=rng.normal(size=3)*(1.0 if bo[i] else 3.0 if late[i] else 4.5);k=int(K0[i])-T0;ang=np.linalg.norm(w_)
 o.keyframe_insert('location',frame=k);o.keyframe_insert('rotation_quaternion',frame=k)
 o.location=mid[i]+v/30;o.rotation_quaternion=Q(V(w_/ang),ang/30);o.keyframe_insert('location',frame=k+1);o.keyframe_insert('rotation_quaternion',frame=k+1)
 r.kinematic=True;o.keyframe_insert('rigid_body.kinematic',frame=0);o.keyframe_insert('rigid_body.kinematic',frame=k+1);r.kinematic=False;o.keyframe_insert('rigid_body.kinematic',frame=k+2)
print(job,'set up',round(time.time()-t0,1),flush=True)
al=obs+gm;m_=len(al);n=len(own);KA=np.r_[K0[own],GK] if GO is not None else K0[own];trk=[[] for _ in range(m_)];last=np.full((m_,7),1e9);out_=np.zeros(m_,bool);eps=(.01,.003) if early else (.03,.008)
for f in range(N-T0):
 sc.frame_set(f)
 if f%200==0:print(job,'step',f+T0,round(time.time()-t0,1),flush=True)
 dg=bpy.context.evaluated_depsgraph_get()
 for i in np.flatnonzero((KA<=f+T0)&~out_):
  m=al[i].evaluated_get(dg).matrix_world;l=m.translation;r=m.to_quaternion();x=np.array([l.x,l.y,l.z,r.x,r.y,r.z,r.w])
  if trk[i] and x[3:]@last[i][3:]<0:x[3:]*=-1
  if l.z<-12:out_[i]=True;x[2]=-500
  e=np.abs(x-last[i])
  if e[:3].max()>eps[0] or e[3:].max()>eps[1]:last[i]=x;trk[i].append(np.r_[f+T0,x])
le=np.array([len(t) for t in trk]);off=np.r_[0,np.cumsum(le)][:-1]
np.savez(work/(id+'-fall-'+job+'.npz'),own=own,track=np.array([x for t in trk for x in t],np.float32),off=off[:n],len=le[:n],K0=K0[own],goff=off[n:],glen=le[n:],gk0=KA[n:])
z=np.array([t[-1][3] if t else 0 for t in trk]);lt=np.array([t[-1][0] if t else 0 for t in trk]);print(job,'done',round(time.time()-t0,1),'s, samples',int(le.sum()),'left the set',int((z<-100).sum()),'still moving in the last second',int((lt>N-30).sum()),'of',m_,'golem blocks',m_-n,'without record',int((le==0).sum()))
