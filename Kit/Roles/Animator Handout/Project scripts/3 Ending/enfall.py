# enfall.py : the ending's stone falls (Bullet, processor only, nothing is drawn). blender -b --factory-startup --python Build/enfall.py -- ROOT
#  new blocks break out at each hit; the fight's rubble that lay on them goes along. SP4's files are read, never written.
import bpy,sys,json,time
import numpy as np
from pathlib import Path
from mathutils import Quaternion as Q,Vector as V
W=Path(sys.argv[sys.argv.index('--')+1])/'Work';t0=time.time();rng=np.random.default_rng(5)
d=np.load(W/'SP4-break.npz');e=np.load(W/'EN1-break.npz');O,C,NC,Lo,Hi=(d[k] for k in ('O','C','NC','Lo','Hi'));S=json.loads((W/'EN1-sites.json').read_text())
T0=1587+186;END=1587+989+20;N=END-T0;G=72.
bl,bh,bt,bw,bo=(e[k] for k in ('bl','bh','bt','bw','bo'));mid=(bl+bh)/2;half=(bh-bl)/2-.03;K0=np.ceil(bt*30-1e-3).astype(int)-T0;m=len(bl)
# the fight's rubble as it lies
h=json.loads((W/'SP4-blocks.json').read_text());b=np.memmap(W/'SP4-blocks.bin','u1','r');F=lambda o,n:np.frombuffer(b[o:o+n*4].tobytes(),'f4')
def lay(k0,ln,of,hs,tag):
 q=np.flatnonzero((k0<1588)&(ln>0));p=tr[(of+ln-1)[q]][:,1:8];g=(p[:,2]>-20)&(p[:,0]>-112)&(p[:,0]<0)&(p[:,1]>-50)&(p[:,1]<65);return q[g],p[g],hs[q[g]],np.full(g.sum(),tag)
n=h['blocks'];tr=F(h['track'],h['samples']*8).reshape(-1,8);A=F(h['a'],n*10).reshape(-1,10);g=h['g'];gj=json.loads((W/'SP4-golem.json').read_text());ng=gj['chunks'];gb=np.memmap(W/'SP4-golem.bin','u1','r');gh=np.frombuffer(gb[gj['h']:gj['h']+ng*12].tobytes(),'f4').reshape(-1,3)
L1=lay(F(h['k0'],n),F(h['len'],n).astype(int),F(h['off'],n).astype(int),A[:,3:6],0);L2=lay(np.zeros(ng),F(g['len'],ng).astype(int),F(g['off'],ng).astype(int),gh,1)
ri,rp,rh,rg=(np.concatenate([a,b_]) for a,b_ in zip(L1,L2))
dist=np.full(len(ri),1e9);who=np.zeros(len(ri),int)
for i,s in enumerate(S):
 if s['kind']=='trench':continue
 q=rp[:,:3]-np.array(s['p']);D=np.linalg.norm(q,axis=1)/s['rad'];c=D<dist;dist[c]=D[c];who[c]=i
near=np.min(np.linalg.norm(rp[:,None,:3]-mid[None],axis=2)-np.linalg.norm(half,axis=1)[None]-np.linalg.norm(rh,axis=1)[:,None],axis=1)
wake=(near<.35)&(np.linalg.norm(rh,axis=1)<9)&(ri!=12558);still=~wake&(near<26)&(ri!=12558)
sc=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
sc.render.fps=30;sc.frame_start=0;sc.frame_end=N;sc.gravity=(0,0,-G);bpy.ops.rigidbody.world_add();w=sc.rigidbody_world;w.substeps_per_frame=6;w.solver_iterations=10;w.point_cache.frame_start=0;w.point_cache.frame_end=N
col=bpy.data.collections.new('RB');sc.collection.children.link(col);w.collection=col
FC=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);CO=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)
def mesh(name,v):v=np.asarray(v).reshape(-1,3);k=len(v)//8;q=bpy.data.meshes.new(name);q.from_pydata(v.tolist(),[],(FC[None]+8*np.arange(k)[:,None,None]).reshape(-1,4).tolist());return q
def rot(q,v):u=q[...,:3];return v+2*np.cross(u,np.cross(u,v)+q[...,3:4]*v)
stand=e['stand0']&~e['sel'];skin=np.zeros_like(stand)
for a in range(3):
 for s_ in(-1,1):skin|=~np.roll(stand,s_,a)
c_=np.argwhere(stand&skin);lo=O+(c_+Lo[tuple(c_.T)]/3)*C;hi=O+(c_+Hi[tuple(c_.T)]/3)*C;ce=(lo+hi)/2;ok=np.zeros(len(c_),bool)
for i,s in enumerate(S):ok|=np.linalg.norm((ce-np.array(s['p']))[:,:2],axis=1)<s['rad']+(28 if s['rad']>5 else 14)
vs=(((lo+hi)/2)[ok][:,None]+CO[None]*((hi-lo)/2)[ok][:,None]).reshape(-1,3)
vr=(rp[still][:,None,:3]+rot(np.repeat(rp[still][:,None,3:],8,1),CO[None]*(rh[still]-.01)[:,None])).reshape(-1,3)
gr=np.array([[(x*400-60),(y*400),-5.2+3.8*z] for x,y,z in CO])                  # the meadow below the rock
st=bpy.data.objects.new('Stand',mesh('Stand',np.concatenate([vs,vr,gr])));col.objects.link(st);obs=[]
ah=np.concatenate([half,rh[wake]-.03]);ap=np.concatenate([np.c_[mid,np.zeros((m,3)),np.ones(m)],rp[wake]]);wt=np.array([np.ceil(s['t']*30)-T0 for s in S]).astype(int)
ak=np.concatenate([K0,wt[who[wake]]+1]);aw=np.concatenate([bw,who[wake]]);old=np.arange(len(ah))>=m
for i in range(len(ah)):
 o=bpy.data.objects.new('B%d'%i,mesh('B%d'%i,CO*ah[i]));o.rotation_mode='QUATERNION';o.location=ap[i,:3];o.rotation_quaternion=(ap[i,6],*ap[i,3:6]);col.objects.link(o);obs.append(o)
print('new',m,'rubble that goes along',int(wake.sum()),'rubble at rest',int(still.sum()),'standing cells',int(ok.sum()),round(time.time()-t0,1),flush=True)
for o in col.objects:
 with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o]):bpy.ops.rigidbody.object_add()
 r=o.rigid_body;r.collision_margin=.02;r.use_margin=True;r.friction=.85;r.restitution=.08
st.rigid_body.type='PASSIVE';st.rigid_body.collision_shape='MESH'
for i,o in enumerate(obs):
 r=o.rigid_body;r.collision_shape='BOX';r.mass=float(max(.1,(ah[i]*2).prod()));r.linear_damping=.05;r.angular_damping=.25;r.use_deactivation=True;r.deactivate_linear_velocity=.7;r.deactivate_angular_velocity=.7
 s=S[aw[i]];p,nn,dd=(np.array(s[k],float) for k in 'pnd');nn/=np.linalg.norm(nn);q=ap[i,:3]-p;lat=q-(q@nn)*nn;L=np.linalg.norm(lat);out=lat/max(L,.3);u=rng.random();side=rng.normal(size=3);nr=max(0,1-L/(s['rad']*1.7));big=s['rad']>5
 if s['rad']<2:v=nn*(5+5*u)+out*3+side
 elif not big:v=nn*(8+8*u)+out*(4+5*u)+side*1.5
 elif aw[i]==1:v=dd*np.array([1,1,.2])*(16+22*u*(.4+.6*nr))+np.array([0,0,7+13*u*nr])+out*(3+5*u)+side*2     # her shot carries the edge of the yard away with it
 else:v=dd*np.array([1,1,0])*(12+16*u*(.4+.6*nr))+np.array([0,0,5+8*u])+out*(3+5*u)+side*2
 if old[i]:v=v*.55
 elif bo[i]:v=dd*(2+3*u)+side*.6
 w_=rng.normal(size=3)*(1. if (not old[i] and bo[i]) else 3.5);ang=max(np.linalg.norm(w_),1e-6);k=int(ak[i]);q0=o.rotation_quaternion.copy()
 o.keyframe_insert('location',frame=k);o.keyframe_insert('rotation_quaternion',frame=k);o.location=ap[i,:3]+v/30;o.rotation_quaternion=Q(V(w_/ang),ang/30)@q0;o.keyframe_insert('location',frame=k+1);o.keyframe_insert('rotation_quaternion',frame=k+1)
 r.kinematic=True;o.keyframe_insert('rigid_body.kinematic',frame=0);o.keyframe_insert('rigid_body.kinematic',frame=k+1);r.kinematic=False;o.keyframe_insert('rigid_body.kinematic',frame=k+2)
trk=[[] for _ in obs];last=np.full((len(obs),7),1e9);dead=np.zeros(len(obs),bool)
for f in range(N):
 sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 for i in np.flatnonzero((ak<=f)&~dead):
  M=obs[i].evaluated_get(dg).matrix_world;l=M.translation;r=M.to_quaternion();x=np.array([l.x,l.y,l.z,r.x,r.y,r.z,r.w])
  if trk[i] and x[3:]@last[i][3:]<0:x[3:]*=-1
  if l.z<-12:dead[i]=True;x[2]=-500
  z=np.abs(x-last[i])
  if z[:3].max()>.01 or z[3:].max()>.003:last[i]=x;trk[i].append(np.r_[f+T0,x])
le=np.array([len(t) for t in trk]);lt=np.array([t[-1][0] if t else 0 for t in trk])
np.savez(W/'EN1-fall.npz',m=m,track=np.array([x for t in trk for x in t],'f4'),len=le,off=np.r_[0,np.cumsum(le)][:-1],K0=ak+T0,wake=ri[wake],wakeg=rg[wake])
print('done',round(time.time()-t0,1),'s samples',int(le.sum()),'left',int(dead.sum()),'still moving at the end',int((lt>END-30).sum()),'without record',int((le==0).sum()))
