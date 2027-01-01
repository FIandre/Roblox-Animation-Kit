# fall.py ID : lets the broken blocks fall (Bullet, no pictures). blender -b --factory-startup --python Build/fall.py -- ANIMATION_FOLDER ID [last frame]
import bpy,sys,json,time,math,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
a=sys.argv[sys.argv.index('--')+1:];work=Path(a[0])/'Work';id=a[1];t0=time.time()
d=np.load(work/(id+'-break.npz'));sites=json.loads((work/(id+'-sites.json')).read_text());tm=json.loads((work/(id+'-time.json')).read_text());tall=json.loads((work/(id+'-tall.json')).read_text())
rng=np.random.default_rng(11);keep=[i for i,h in enumerate(tm['hold']) if not i or not h];N=len(keep) if len(a)<3 else int(a[2]);G=72.
O,C,NC,T,solid,Lo,Hi=(d[k] for k in ('O','C','NC','T','solid','Lo','Hi'))
sc=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
sc.render.fps=30;sc.frame_start=0;sc.frame_end=N;sc.gravity=(0,0,-G)
bpy.ops.rigidbody.world_add();w=sc.rigidbody_world;w.substeps_per_frame=6;w.solver_iterations=10;w.point_cache.frame_start=0;w.point_cache.frame_end=N
col=bpy.data.collections.new('RB');sc.collection.children.link(col);w.collection=col
FC=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];CO=np.array([[x,y,z] for x in(0,1) for y in(0,1) for z in(0,1)],float)
def mesh(name,lo,hi):
 lo,hi=np.atleast_2d(lo),np.atleast_2d(hi);v=(lo[:,None]+CO[None]*(hi-lo)[:,None]).reshape(-1,3);f=(np.array(FC)[None]+8*np.arange(len(lo))[:,None,None]).reshape(-1,4)
 m=bpy.data.meshes.new(name);m.from_pydata(v.tolist(),[],f.tolist());return m
# ---- what stands: surface cells near any hit, joined to rows
near=np.zeros(NC,bool);cx=[O[k]+(np.arange(NC[k])+.5)*C[k] for k in range(3)]
for s in sites:
 p=s['p'];near|=((np.abs(cx[0]-p[0])<34)[:,None]&(np.abs(cx[1]-p[1])<34)[None])[...,None]
skin=np.zeros(NC,bool)
for k in range(3):
 for g in(-1,1):skin|=~np.roll(solid,g,axis=k)
skin&=solid&near;full=skin&(Lo==0).all(3)&(Hi==3).all(3);lo,hi=[],[]
for y in range(NC[1]):
 for z in range(NC[2]):
  r=full[:,y,z];e=np.flatnonzero(np.diff(np.r_[0,r.astype(int),0]))
  for i,j in zip(e[::2],e[1::2]):lo.append(O+np.array([i,y,z])*C);hi.append(O+np.array([j,y+1,z+1])*C)
g=np.argwhere(skin&~full);lo+=list(O+(g+Lo[tuple(g.T)]/3)*C);hi+=list(O+(g+Hi[tuple(g.T)]/3)*C)
st=bpy.data.objects.new('Stand',mesh('Stand',lo,hi));col.objects.link(st)
# ---- blocks
bl,bh,bt,bw,bo=(d[k] for k in ('bl','bh','bt','bw','bo'));mid=(bl+bh)/2;half=(bh-bl)/2-.03;n=len(bl);K0=np.ceil(bt*30-1e-3).astype(int);obs=[]
for i in range(n):
 o=bpy.data.objects.new('B%d'%i,mesh('B%d'%i,-half[i],half[i]));o.location=mid[i];o.rotation_mode='QUATERNION';col.objects.link(o);obs.append(o)
# ---- the golem: eight moving boxes, and its own blocks once they are loose
gf=work/(id+'-golem.npz');GO=np.load(gf) if gf.exists() else None;gb=[];gm=[];hold=np.array(tm['hold'],bool);hold[0]=False;clkf=np.cumsum(~hold)-1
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
for who in 'FB':
 o=bpy.data.objects.new('Body'+who,mesh('Body'+who,(-1.5,-1.5,-2.9),(1.5,1.5,2.7)));col.objects.link(o);fight.append(o)
 m=bpy.data.actions.new(who)
 for k in range(0,N):
  o.location=tall[who][keep[k]];o.keyframe_insert('location',frame=k)
bpy.context.view_layer.update();print('objects',n,'standing boxes',len(lo),round(time.time()-t0,1),flush=True)
for o in col.objects:
 r=o.rigid_body
 if r is None:
  with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o]):bpy.ops.rigidbody.object_add()
  r=o.rigid_body
 r.collision_margin=.02;r.use_margin=True;r.friction=.85;r.restitution=.08
st.rigid_body.type='PASSIVE';st.rigid_body.collision_shape='MESH'
for o in fight:o.rigid_body.type='ACTIVE';o.rigid_body.kinematic=True;o.rigid_body.collision_shape='BOX'
for o in gb:
 r=o.rigid_body;r.type='ACTIVE';r.kinematic=True;r.collision_shape='BOX';r.collision_collections=[False,True]+[False]*18      # does not push its own blocks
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
for i,o in enumerate(obs):
 r=o.rigid_body;r.collision_shape='BOX';r.mass=float(max(.1,vol[i]));r.linear_damping=.05;r.angular_damping=.25;r.use_deactivation=True;r.deactivate_linear_velocity=.7;r.deactivate_angular_velocity=.7
 s=sites[bw[i]];p,nn,dd=(np.array(s[k],float) for k in 'pnd');nn/=np.linalg.norm(nn);q=mid[i]-p;lat=q-(q@nn)*nn;L=np.linalg.norm(lat);out=lat/max(L,.3);u=rng.random();side=rng.normal(size=3)
 near_=max(0,1-L/(s['rad']*1.7))
 if s['kind']=='wave':v=q/np.linalg.norm(q)*(16+14*u)+np.array([0,0,6+10*u])+side*3
 elif bo[i]:v=nn*(2+4*u)+side*.8+np.array([0,0,0 if nn[2]<.6 else 3])
 elif nn[2]>.6 and mid[i][2]>46.5:v=dd*(8+10*u)+out*6+side*3+np.array([0,0,5*u])           # roofs are pushed in
 elif nn[2]>.6:v=nn*(9+19*u*near_+4*near_)+out*(5+9*u)+side*2
 else:v=nn*(12+20*u*(.4+.6*near_))+out*(4+7*u)+np.array([0,0,3+7*rng.random()])+side*2
 if s['kind'] in('fall','stomp'):v=v*np.array([1.15,1.15,.85])
 w_=rng.normal(size=3)*(1.0 if bo[i] else 4.5);k=int(K0[i]);ang=np.linalg.norm(w_)
 o.keyframe_insert('location',frame=k);o.keyframe_insert('rotation_quaternion',frame=k)
 o.location=mid[i]+v/30;o.rotation_quaternion=Q(V(w_/ang),ang/30);o.keyframe_insert('location',frame=k+1);o.keyframe_insert('rotation_quaternion',frame=k+1)
 r.kinematic=True;o.keyframe_insert('rigid_body.kinematic',frame=0);o.keyframe_insert('rigid_body.kinematic',frame=k+1);r.kinematic=False;o.keyframe_insert('rigid_body.kinematic',frame=k+2)
print('set up',round(time.time()-t0,1),flush=True)
# record: a sample only when a block has moved, over the whole film (a later hit can wake it again)
al=obs+gm;m_=len(al);KA=np.r_[K0,GK] if GO is not None else K0;trk=[[] for _ in range(m_)];last=np.full((m_,7),1e9);out_=np.zeros(m_,bool)
for f in range(N):
 sc.frame_set(f)
 if f%200==0:print('step',f,round(time.time()-t0,1),flush=True)
 dg=bpy.context.evaluated_depsgraph_get()
 for i in np.flatnonzero((KA<=f)&~out_):
  m=al[i].evaluated_get(dg).matrix_world;l=m.translation;r=m.to_quaternion();x=np.array([l.x,l.y,l.z,r.x,r.y,r.z,r.w])
  if trk[i] and x[3:]@last[i][3:]<0:x[3:]*=-1
  if l.z<16:out_[i]=True;x[2]=-500
  e=np.abs(x-last[i])
  if e[:3].max()>.01 or e[3:].max()>.003:last[i]=x;trk[i].append(np.r_[f,x])
le=np.array([len(t) for t in trk]);off=np.r_[0,np.cumsum(le)][:-1]
np.savez(work/(id+'-fall.npz'),track=np.array([x for t in trk for x in t],np.float32),off=off[:n],len=le[:n],K0=K0,goff=off[n:],glen=le[n:],gk0=KA[n:])
z=np.array([t[-1][3] if t else 0 for t in trk]);late=np.array([t[-1][0] if t else 0 for t in trk]);print('done',round(time.time()-t0,1),'s, samples',int(le.sum()),'left the set',int((z<0).sum()),'still moving in the last second',int((late>N-30).sum()),'of',m_,'golem blocks',m_-n,'without record',int((le==0).sum()))
