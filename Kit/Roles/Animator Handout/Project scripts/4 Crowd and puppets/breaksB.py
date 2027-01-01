# breaksB.py : the house (from picture 1200) and the west gate tower with its arch and grating (from 1474/1500) fall apart into their own blocks.
#   ... -- --pack : only copies the outer castle world (Outer + Stone without the far ruins in the south) to Work/IN2-outer.json/.bin for thingsB.mjs
#   "blender.exe" -b --factory-startup --python breaksB.py -- [--only house,tower]   ->  Work/IN2-blocks.json/.bin   (geometry and rigid bodies only, no rendering)
# Blender axes (X, -Z, Y) of the Studio world. Every block keeps texture, colour and normals of the building it comes from, so nothing jumps at the picture where the whole building is hidden.
import sys,math,json
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector as V, Quaternion as Q, Matrix as M
ROOT=Path(__file__).resolve().parents[1];W=ROOT/'Work';RL='PROJECT/RenderLab/World/Set/'
SRC={n:(json.loads(open(RL+n+'.json',encoding='utf8').read()),np.memmap(RL+n+'.bin',dtype='u1',mode='r')) for n in('Outer','Stone')}
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];ONLY=arg[arg.index('--only')+1].split(',') if '--only' in arg else ['house','tower']
if '--pack' in arg:
 at=0;L=[]
 with open(W/'IN2-outer.bin','wb') as o:
  for n in('Outer','Stone'):
   for i,s in enumerate(SRC[n][0]):
    if (n,i)==('Stone',5):continue
    k=s['v']*44+s['f']*12;o.write(SRC[n][1][s['p']:s['p']+k].tobytes());q={a:b for a,b in s.items() if a!='bounds'};q.update(file=n,part=i,p=at);at+=k;L.append(q)
 (W/'IN2-outer.json').write_text(json.dumps(L));print('packed',len(L),'parts',at,'bytes');sys.exit()
def part(n,i):
 S,b=SRC[n];s=S[i];v=np.frombuffer(b[s['p']:s['p']+s['v']*44].tobytes(),'<f4').reshape(-1,11);o=s['p']+s['v']*44;return s,v,np.frombuffer(b[o:o+s['f']*12].tobytes(),'<u4').reshape(-1,3).astype(int)
def frame(co,tri):
 """own axes of a piece: normal of its largest flat side, longest edge on that side (rows = axes)"""
 e1=co[tri[:,1]]-co[tri[:,0]];e2=co[tri[:,2]]-co[tri[:,0]];n=np.cross(e1,e2);a=np.linalg.norm(n,axis=1);k=a>1e-7;n=n[k]/a[k,None];a=a[k]
 if not len(a):return np.eye(3)
 s=((abs(n@n.T)>.999)*a[None]).sum(1);z=n[int(s.argmax())]
 if max(abs(z))>.9995:return np.eye(3)
 ed=np.concatenate([e1[k],e2[k],(co[tri[:,2]]-co[tri[:,1]])[k]]);l=np.linalg.norm(ed,axis=1);u=ed/np.maximum(l,1e-9)[:,None];ok=(abs(u@z)<.02)&(l>1e-3)
 if not ok.any():return np.eye(3)
 # of the long edges the one that is nearest to a right angle with others: sides, not diagonals
 c=np.nonzero(ok)[0];best=max(c,key=lambda i:sum(l[j] for j in c if abs(u[i]@u[j])>.999 or abs(u[i]@u[j])<.02));x=u[best];y=np.cross(z,x);return np.array([x,y/np.linalg.norm(y),z])
def pieces(n,i,lo,hi,size):
 """closed pieces of one part inside the box, cut into blocks: list of dict(v = n x 11 floats, three per triangle; c,h,R = own box), small things apart"""
 s,v,t=part(n,i);c=v[t][:,:,:3].mean(1);t=t[((c>=lo)&(c<=hi)).all(1)]
 if not len(t):return [],[]
 u,inv=np.unique(np.round(v[:,:3],3),axis=0,return_inverse=True);inv=inv.ravel()
 e1=v[t[:,1]]-v[t[:,0]];e2=v[t[:,2]]-v[t[:,0]];ar=np.linalg.norm(np.cross(e1[:,:3],e2[:,:3]),axis=1);ua=abs(e1[:,6]*e2[:,7]-e1[:,7]*e2[:,6]);k=ar>1e-6;dens=math.sqrt(max(float(np.median(ua[k]/ar[k])),1e-8)) if k.any() else .1
 par=np.arange(len(u))
 def root(a):
  while par[a]!=a:par[a]=par[par[a]];a=par[a]
  return a
 T=inv[t]
 for a,b,c in T:q=(root(a),root(b),root(c));m=min(q);par[q[0]]=par[q[1]]=par[q[2]]=m
 lab=np.array([root(a) for a in T[:,0]]);big=[];small=[]
 for g_ in np.unique(lab):
  tt=t[lab==g_];co=v[tt.ravel(),:3].astype(float);d=co.max(0)-co.min(0)
  if d.max()<1.05:small.append({'v':v[tt.ravel()].astype('f4'),'c':(co.max(0)+co.min(0))/2});continue
  F=frame(co,np.arange(len(co)).reshape(-1,3));b=bmesh.new();LA,LB,LC=(b.loops.layers.float_color.new(k) for k in 'abc');vs={}
  for tr in tt:
   key=[int(inv[k]) for k in tr]
   if len(set(key))<3:continue
   for k in key:
    if k not in vs:vs[k]=b.verts.new((F@u[k]).tolist())
   try:f=b.faces.new([vs[k] for k in key])
   except ValueError:f=b.faces.new([b.verts.new((F@u[k]).tolist()) for k in key])
   for l,k in zip(f.loops,tr):q=v[k];l[LA]=(*map(float,q[3:6]),1);l[LB]=(float(q[6]),float(q[7]),0,0);l[LC]=(*map(float,q[8:11]),1)
  X=np.array([x.co[:] for x in b.verts]);d=X.max(0)-X.min(0);g=size(np.sort(d),i);stack=[b]
  while stack:
   b=stack.pop();X=np.array([x.co[:] for x in b.verts])
   if len(X)<3:b.free();continue
   lo_,hi_=X.min(0),X.max(0);d=hi_-lo_;ax=int(d.argmax())
   if d[ax]<=g*1.35:
    LA,LB,LC=(b.loops.layers.float_color[k] for k in 'abc');bmesh.ops.triangulate(b,faces=b.faces[:]);R=[];own=False;side=False
    for f in b.faces:
     for l in f.loops:R.append((*l.vert.co,*l[LA][:3],*l[LB][:2],*l[LC][:3]))
     if l[LA][3]>.5:own=True;side|=abs(l[LA][2])<.3
    if own:R=np.array(R,'f8');R[:,:3]=R[:,:3]@F;big.append({'v':R.astype('f4'),'c':((lo_+hi_)/2)@F,'h':d/2,'R':F,'side':side,'src':(n,i),'comp':int(g_),'cut':len(tt)})
    b.free();continue
   k=max(2,round(d[ax]/g));at=lo_[ax]+d[ax]*(k//2)/k+math.sin(lo_[0]*3+lo_[1]*7+lo_[2]*5)*.12*g;no=V((0,0,0));no[ax]=1.
   for q in range(3):
    if q!=ax and d[q]>1.5:no[q]=.16*math.sin(lo_[0]*5+lo_[1]*3+lo_[2]*11+q*2)
   no.normalize();pc=V(((lo_+hi_)/2).tolist());pc[ax]=at
   for sg in(0,1):
    k=b.copy();LA,LB,LC=(k.loops.layers.float_color[x] for x in 'abc');rs=bmesh.ops.bisect_plane(k,geom=k.verts[:]+k.edges[:]+k.faces[:],dist=1e-4,plane_co=pc,plane_no=no,clear_outer=sg==0,clear_inner=sg==1)
    ed=[e for e in rs['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
    if len(ed)>2:
     fl=set(bmesh.ops.holes_fill(k,edges=ed,sides=0)['faces']);nn=no*(1 if sg==0 else -1);wn=np.array(nn[:])@F;o1,o2=[x for x in range(3) if x!=ax]
     for f in fl:
      f.normal_update()
      if f.normal.dot(nn)<0:f.normal_flip()
      for l in f.loops:
       w=[m for m in l.vert.link_loops if m.face not in fl];l[LA]=(*wn,0);l[LB]=(l.vert.co[o1]*dens,l.vert.co[o2]*dens,0,0)
       if w:l[LC]=[x*.82 for x in w[0][LC][:3]]+[1]
    stack.append(k)
   b.free()
 return big,small
sc=bpy.data.scenes.new('RB');bpy.context.window.scene=sc
def cube(name,c,h,q=None):
 me=bpy.data.meshes.new(name);p=[(x*h[0],y*h[1],z*h[2]) for x in(-1,1) for y in(-1,1) for z in(-1,1)];me.from_pydata(p,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);o=bpy.data.objects.new(name,me);o.location=c;o.rotation_mode='QUATERNION'
 if q is not None:o.rotation_quaternion=q
 sc.collection.objects.link(o);return o
def sim(C,H,Q0,vel,ang,delay,floor,n,movers,shrink,grav=64.,fr=.75,bounce=.1,damp=(.05,.35)):
 for o in list(sc.objects):bpy.data.objects.remove(o,do_unlink=True)
 sc.frame_start=0;sc.frame_end=n;sc.render.fps=30;sc.gravity=(0,0,-grav)
 with bpy.context.temp_override(scene=sc):
  if sc.rigidbody_world:bpy.ops.rigidbody.world_remove()
  bpy.ops.rigidbody.world_add()
 w=sc.rigidbody_world;w.substeps_per_frame=8;w.solver_iterations=16;w.point_cache.frame_start=0;w.point_cache.frame_end=n;col=bpy.data.collections.new('RBc');sc.collection.children.link(col);w.collection=col
 def body(o,kin,m=1.):
  col.objects.link(o);r=o.rigid_body;r.type='PASSIVE' if kin=='floor' else 'ACTIVE';r.collision_shape='BOX';r.friction=fr;r.restitution=bounce;r.use_margin=True;r.collision_margin=.01;r.mass=m;r.angular_damping=damp[1];r.linear_damping=damp[0];return r
 for c,h in floor:body(cube('floor',c,h),'floor')
 for h,tr in movers:
  o=cube('mover',tr[0][0],h,tr[0][1]);r=body(o,'m',500.);r.kinematic=True
  for f,(p,q) in enumerate(tr):o.location=p;o.rotation_quaternion=q;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
 ob=[]
 for i,(c,h) in enumerate(zip(C.tolist(),H.tolist())):
  o=cube('b%d'%i,c,[max(.2,x*shrink) for x in h],Q0[i]);r=body(o,'b',max(.05,8*h[0]*h[1]*h[2]));d=int(delay[i]);o.keyframe_insert('location',frame=0);o.keyframe_insert('rotation_quaternion',frame=0);r.kinematic=True;r.keyframe_insert('kinematic',frame=0)
  if d<=n:
   if d>0:o.keyframe_insert('location',frame=d);o.keyframe_insert('rotation_quaternion',frame=d)
   a=V(ang[i]);o.location=V(c)+V(vel[i])*(2/30);o.rotation_quaternion=Q(a.normalized() if a.length else V((0,0,1)),a.length*2/30)@Q0[i];o.keyframe_insert('location',frame=d+2);o.keyframe_insert('rotation_quaternion',frame=d+2);r.keyframe_insert('kinematic',frame=d+1);r.kinematic=False;r.keyframe_insert('kinematic',frame=d+2);ac=o.animation_data.action
   for fc in (ac.fcurves if hasattr(ac,'fcurves') else ac.layers[0].strips[0].channelbags[0].fcurves):
    for k in fc.keyframe_points:k.interpolation='CONSTANT' if 'kinematic' in fc.data_path else 'LINEAR'
  ob.append(o)
 R=np.zeros((n+1,len(ob),7),'f4')
 for f in range(n+1):
  sc.frame_set(f);dp=bpy.context.evaluated_depsgraph_get()
  for i,o in enumerate(ob):m=o.evaluated_get(dp).matrix_world;q=m.to_quaternion();R[f,i]=(*m.translation,q.x,q.y,q.z,q.w)
 return R
def turnv(q,v):
 a=q[...,:3];w=q[...,3:];c=np.cross(a,v)+w*v;return v+2*np.cross(a,c)
res={'axes':'Blender X,-Z,Y','stride':11,'sets':[]};out=(W/'IN2-blocks.bin').open('wb')
def put(a,t='<f4'):
 p=out.tell();out.write(np.ascontiguousarray(np.asarray(a).astype(t)).tobytes());return p
def building(name,f0,n,src,box,size,hits,ground,movers=(),keep=None,drop=None,shrink=.78,lim=40.,noise=1.4,seed=5,wait=0,settle=None,**rb):
 """src: (file, part, box or None). hits: dict(f,at,power,reach,push,spread,near,late,first) ; near = distance that breaks at once, spread = studs per 7 pictures behind it; first = furthest distance released by this hit (None = all)"""
 rng=np.random.default_rng(seed);P=[];SM=[];hide=[]
 for n_,i,bx in src:
  lo,hi=bx or box;b,s=pieces(n_,i,np.array(lo),np.array(hi),size);P+=b;SM+=[((n_,i),x) for x in s];hide.append([n_,i,list(map(float,lo)),list(map(float,hi))])
 if drop is not None:P=[p for p in P if not drop(p)]
 # boards, beams and frames that lie on or in a larger piece stay on it
 P.sort(key=lambda p:-float(np.prod(np.maximum(p['h'],.15))));roots=[];on=[]
 for p in P:
  j=-1;best=1e9
  for k,r in enumerate(roots):
   dd=abs(r['R']@(p['c']-r['c']))
   if (dd<r['h']+.55).all() and p['h'].max()<r['h'].max()*1.45 and (e:=float(np.linalg.norm(p['c']-r['c'])))<best:j=k;best=e
  if j<0:roots.append(p)
  else:on.append((j,p))
 nall=len(P);P=roots;C=np.array([p['c'] for p in P]);HB=np.array([p['h'] for p in P]);Q0=[M(p['R'].T.tolist()).to_quaternion() for p in P]
 lo=np.array([p['v'][:,:3].min(0) for p in P]).astype(float);hi=np.array([p['v'][:,:3].max(0) for p in P]).astype(float);H=(hi-lo)/2
 m=len(P);delay=np.full(m,999.);vel=np.zeros((m,3));ang=np.zeros((m,3))
 for h in hits:
  d=C-np.array(h['at'],float);r=np.linalg.norm(d,axis=1);u=d/np.maximum(r,1e-3)[:,None];pw=h['power']*np.exp(-(r/h['reach'])**1.4);t=h['f']-f0+np.clip((r-h.get('near',0))/h['spread']*7,0,h.get('late',18));hit=(r<h['first'] if h.get('first') else r<1e9)&(t<delay)
  if h.get('only') is not None:hit&=h['only'](C,H)
  v=u*pw[:,None]+np.array(h['push'],float)*np.exp(-(r/h['reach'])**2)[:,None]+rng.normal(0,noise,C.shape);w=rng.normal(0,1,C.shape)*np.minimum(6,pw*.2+.5)[:,None];delay[hit]=t[hit];vel[hit]=v[hit];ang[hit]=w[hit]
 if keep is not None:delay[keep(C,H,lo,hi)]=999
 # what has lost most of its support falls too, a few pictures later
 fixed=delay>=999 if keep is None else keep(C,H,lo,hi)
 for i in np.argsort(C[:,2]):
  if fixed[i] or lo[i,2]<ground+.8:continue
  s=np.nonzero((abs(C[:,0]-C[i,0])<H[:,0]+H[i,0]+.4)&(abs(C[:,1]-C[i,1])<H[:,1]+H[i,1]+.4)&(C[:,2]<C[i,2]-.3)&(hi[:,2]>lo[i,2]-1.2))[0]
  if len(s):
   q=float(np.average(delay[s],weights=np.prod(H[s]+.2,1)) if (delay[s]<999).all() else np.median(delay[s]))+2.
   if q<delay[i]:
    if delay[i]>=999:vel[i]=rng.normal(0,noise,3)+(0,0,-3);ang[i]=rng.normal(0,.7,3)
    delay[i]=q
 delay=np.where(delay>n,n+5,np.round(delay)).astype(int)
 floor=[((*np.array(h0),ground-1+(.06)),(160,160,1.)) for h0 in [C[:,:2].mean(0)]]
 R=sim(C,HB,Q0,vel.tolist(),ang.tolist(),delay,floor,n,movers,shrink,**rb)
 rel=delay<=n;sp=np.linalg.norm(np.diff(R[:,:,:3],axis=0),axis=2).max(0);far=np.linalg.norm(R[:,:,:2]-C[None,:,:2],axis=2).max(0);top=R[:,:,2].max(0)-C[:,2];bad=np.nonzero(rel&((far>lim)|(top>10)|(sp>3.6)))[0];st=[]
 for i in bad: # a block that shoots out of a tight pile gets a plain throw instead and lands flat on its broad side
  vv=vel[i]*min(1,18/max(np.linalg.norm(vel[i]),1e-6));k=int(HB[i].argmin());h=float(HB[i,k]);w=float(np.linalg.norm(ang[i]));ax=V((ang[i]/max(w,1e-6)).tolist());land=(vv[2]+math.sqrt(max(vv[2]**2+128*max(C[i,2]-ground-h,0),0)))/64
  q1=Q(ax,w*land)@Q0[i];e=V((0,0,0));e[k]=1.;z=q1@e;qf=z.rotation_difference(V((0,0,1 if z.z>0 else -1)))@q1
  for f in range(len(R)):
   T=max(0,f-delay[i])/30;tt=min(T,land);q=Q(ax,w*tt)@Q0[i];a=min(1,max(0,(T-land+.2)/.33));q=q.slerp(qf,a*a*(3-2*a));R[f,i]=(C[i,0]+vv[0]*tt,C[i,1]+vv[1]*tt,max(ground+h,C[i,2]+vv[2]*tt-32*tt*tt),q.x,q.y,q.z,q.w)
 # the pile calms down: from picture `settle` on each block that only slides or rolls (never one in free fall) slows to a stop along its own path
 if settle:
  for i in np.nonzero(rel)[0]:
   v=np.linalg.norm(np.diff(R[:,i,:3],axis=0),axis=1);fast=np.nonzero(v>.8)[0];a=max(settle,int(fast.max())+1 if len(fast) else 0)
   if a>=n:continue
   old=R[:,i].copy();u=np.clip((np.arange(n)-a)/16,0,1);tau=np.concatenate([[0],np.cumsum(1-u*u*(3-2*u))])
   for f in range(a,n+1):
    k=min(int(tau[f]),n-1);w=float(tau[f]-k);q0,q1=old[k,3:],old[k+1,3:];q=q0*(1-w)+q1*w*(1 if q0@q1>=0 else -1);R[f,i,:3]=old[k,:3]*(1-w)+old[k+1,:3]*w;R[f,i,3:]=q/np.linalg.norm(q)
 # come to rest: what only creeps at the end stands still
 for i in np.nonzero(rel)[0]:
  mv=np.linalg.norm(R[:,i,:3]-R[-1,i,:3],axis=1)>.05;l=int(np.nonzero(mv)[0].max()) if mv.any() else 0;R[l+1:,i]=R[-1,i] if l<n-4 else R[l+1:,i]
 # geometry in the own axes of each block, with all that sits on it
 mats={};own=[[] for _ in P]
 def add(m_,i,q):
  q=q.astype('f8').copy();F=P[i]['R'];q[:,:3]=(q[:,:3]-C[i])@F.T;q[:,3:6]=q[:,3:6]@F.T;mats.setdefault(m_,[]).append((i,q));own[i].append(np.unique(np.round(q[:,:3],3),axis=0))
 for i,p in enumerate(P):add(p['src'],i,p['v'])
 for j,p in on:add(p['src'],j,p['v'])
 for m_,p in SM:
  c=p['c'];e=np.array([np.linalg.norm(np.maximum(abs(r['R']@(c-r['c']))-r['h'],0)) for r in P]);add(m_,int((e+.02*np.linalg.norm(C-c,axis=1)).argmin()),p['v'])
 # no corner in the ground (the bodies are a little smaller than the blocks)
 deep=0;left=0
 for i in np.nonzero(rel)[0]:
  p=np.concatenate(own[i]);z=(turnv(R[:,i,None,3:].astype('f8'),p[None])[...,2]).min(1)+R[:,i,2];need=np.maximum(0,ground-z);deep=max(deep,float(need[-1]));a=np.clip((np.arange(n+1)-delay[i])/10,0,1);R[:,i,2]+=need*a;left=max(left,float((z[-1]+need[-1])-ground) if z[-1]-ground>0 else 0)
 groups=[]
 for (a,b),l in mats.items():q=np.concatenate([x for _,x in l]);ci=np.concatenate([[i]*len(x) for i,x in l]);groups.append({'file':a,'part':b,'verts':len(q),'p':put(q),'ci':put(ci,'<u4')})
 res['sets'].append({'name':name,'f0':f0,'n':n+1,'blocks':m,'rt':put(R),'half':put(HB),'delay':[int(x) for x in delay],'hide':hide,'groups':groups,'box':[lo.min(0).tolist(),hi.max(0).tolist()],'hits':[[h['f'],[h['at'][0],h['at'][2],-h['at'][1]]] for h in hits]})
 e=R[-1];mv=np.linalg.norm(R[-1,:,:3]-R[-6,:,:3],axis=1);far=np.linalg.norm(e[:,:2]-C[:,:2],axis=1)
 print('SET',name,'pieces',nall,'blocks',m,'small',len(SM),'triangles',sum(g['verts'] for g in groups)//3,'released',int(rel.sum()),'plain throws',len(bad),'deepest at rest before lift',round(deep,2),'far max',round(float(far.max()),1),'median',round(float(np.median(far[rel])),1),'moving at the end',int((mv>.15).sum()),'height now',round(float((e[:,2]+H.max(1))[rel].max()),1),'was',round(float(hi[:,2].max()),1),flush=True)
 for i in np.argsort(-(e[:,2]+H.max(1)))[:6]:
  if rel[i]:print('   high at the end',i,P[i]['src'],'from',C[i].round(1),'to',e[i,:3].round(1),'half',HB[i].round(1),'delay',int(delay[i]))
 for q in(0,2,4,6,10,16,26,30,36,46,60,80,100,115,146):
  if q<=n:print('   +%d'%q,'moved',int((np.linalg.norm(R[q,:,:3]-C,axis=1)>.5).sum()),'mean height',round(float(R[q,rel,2].mean()),1),'top of the moved',round(float(np.max(np.where(rel,R[q,:,2],-9))),1),flush=True)
# ------------------------------------------------------------------ the two slimes that break the house, as moving boxes (Work/IN2-army.* of armyC.py)
G=json.loads((W/'IN2-army.json').read_text());g0=G['f0'];A=np.memmap(W/'IN2-army.bin','<f4','r').reshape(G['n'],-1);mob={a['id']:a for a in G['actors']}
def slime(id,a,n):
 k=mob[id];tr=[]
 for f in range(a,a+n+1):
  m=np.array(A[min(f-g0,len(A)-1),k['at']:k['at']+12],float).reshape(3,4);u,_,v=np.linalg.svd(m[:,:3]);tr.append((V((m@[0,0,.15,1]).tolist()),__import__("mathutils").Matrix((u@v).tolist()).to_quaternion()))
 return (np.array([.2,.2,.125])*k['scale']).tolist(),tr
GR=-1.61
if 'house' in ONLY:
 box=((570.,260.,-4.),(613.,286.,30.));src=[('Outer',i,None) for i in(99,100,101,102,103,239,240,241,242,243,244,245,246,247,248,249)]
 size=lambda d,i:6.5 if d[1]<1.7 else 4.6 if d[0]<1.7 else 4.4
 def keep(C,H,lo,hi):
  low=hi[:,2]<1.15;r=np.random.default_rng(3).uniform(0,1,len(C));south=(C[:,1]<266.8)&(hi[:,2]<5.2+2*r)&(r>.25);return low|south
 hx=[dict(f=1200,at=(592,279.2,23.),power=31.,reach=10.5,push=(0,-15,-22),spread=16.,near=7.,late=10,first=17.),dict(f=1226,at=(606,281.6,7.6),power=27.,reach=11.,push=(-7,-25,-3),spread=18.,near=7.,late=12)]
 building('house',1200,146,src,box,size,hx,GR,[slime('P4',1200,146),slime('H4',1200,146)],keep=keep,drop=lambda p:p['src'][1]==100 and p['h'].min()>1. and not p['side'] and p['c'][2]>13.5)
if 'tower' in ONLY:
 box=((-567.,150.,-4.),(-532.,182.2,90.));gate=((-560.,150.,-4.),(-536.,218.,90.));src=[('Outer',85,None),('Outer',86,None),('Outer',81,None),('Outer',82,None),('Stone',0,gate),('Stone',1,None),('Stone',2,gate)]
 size=lambda d,i:9. if d[1]<2.2 else 5.4
 ax=np.array([-549.95,166.05])
 def keep(C,H,lo,hi):
  r=np.random.default_rng(4).uniform(0,1,len(C));e=(C[:,0]-ax[0])*.8-(C[:,1]-ax[1])*.6;return (hi[:,2]<9+.62*e+7*r)|((C[:,1]>199)&(hi[:,2]<30))|((lo[:,2]<ground_)&(hi[:,2]<6))
 ground_=GR+.4
 D=np.array([-604.,206.,58.])
 hx=[dict(f=1474,at=(-556.5,177.8,52.),power=15.,reach=6.,push=(-3,3,-2),spread=9.,late=5,first=5.2,only=lambda C,H:(np.hypot(C[:,0]-ax[0],C[:,1]-ax[1])>9.5)&(C[:,1]<182)),dict(f=1500,at=(-556,171.5,41.),power=36.,reach=13.,push=(14,-8,-2),spread=24.,near=9.,late=12)]
 building('tower',1474,115,src,box,size,hx,GR,(),keep=keep,lim=48.,noise=1.6,settle=82,fr=1.,bounce=.02,damp=(.05,.5))
# ---- what the roaming mages blast off (roam.py, BLAST): small breaks, everything else of the building stays
sys.path.insert(0,str(Path(__file__).parent) if "Path" in globals() else __import__("os").path.dirname(__import__("os").path.abspath(__file__)));import roam
def blast(by):b=next(b for b in roam.BLAST if b['by']==by);p=roam.place(roam.ROUTE[by][2])(b['fire']);d=np.array([b['at'][0]-p[0],b['at'][1]-p[1]]);return b['hit'],b['at'],d/np.linalg.norm(d)
for name_,by,y0,y1 in (('gateN','C1',318.,358.),('gateS','E3',258.,298.)):
 if name_ in ONLY:
  f_,at_,_=blast(by);box=((548.,y0,64.),(570.,y1,92.))
  building(name_,f_,112,[('Outer',98,None),('Outer',99,None)],box,lambda d,i:4.2,[dict(f=f_,at=(at_[0]-3.,at_[1],at_[2]-1.),power=17.,reach=8.,push=(13.,0.,7.),spread=11.,near=4.,late=7,first=9.5,only=lambda C,H:C[:,0]>553)],GR,lim=60.,noise=1.8,settle=95)
if 'houseB' in ONLY:
 box=((644.,270.,2.),(672.,285.5,30.));f1,a1,_=blast('E1');f2,a2,_=blast('C2')
 building('houseB',f1,130,[('Outer',i,None) for i in(102,103,104,240,241,243,245,246,250)],box,lambda d,i:3.8,[dict(f=f1,at=(a1[0],a1[1]-2.5,a1[2]-1.),power=9.,reach=6.,push=(7.,5.,5.),spread=10.,near=3.5,late=6,first=7.5),dict(f=f2,at=(a2[0],a2[1]-2.,a2[2]-1.),power=9.,reach=6.,push=(3.,5.,4.),spread=10.,near=3.5,late=6,first=7.)],GR,lim=34.,noise=1.2,settle=100)
if 'stones' in ONLY:
 f_,at_,d_=blast('E2');box=((674.,312.,-4.),(690.,326.,8.))
 building('stones',f_,80,[('Outer',95,None)],box,lambda d,i:30.,[dict(f=f_,at=(at_[0]-d_[0]*3,at_[1]-d_[1]*3,-1.2),power=9.,reach=7.,push=(d_[0]*8,d_[1]*8,11.),spread=14.,near=4.,late=4,first=8.5)],GR,lim=26.,noise=1.5,settle=55)
if '--old' in arg: # sets that were not made again are copied from an older pair of files:  --old folder
 o=Path(arg[arg.index('--old')+1]);oj=json.loads((o/'IN2-blocks.json').read_text());ob_=(o/'IN2-blocks.bin').read_bytes();have={s['name'] for s in res['sets']};L=oj['sets']
 L.sort(key=lambda s:min([s['rt'],s['half']]+[g[k] for g in s['groups'] for k in('p','ci')]))   # in the order of the file
 for i,s in enumerate(L):
  if s['name'] in have:continue
  a=s['rt'] if i else 0;a=min([a,s['half']]+[g[k] for g in s['groups'] for k in('p','ci')]);b=min([len(ob_)]+[min([t['rt'],t['half']]+[g[k] for g in t['groups'] for k in('p','ci')]) for t in L[i+1:]]);d=out.tell()-a;out.write(ob_[a:b]);s['rt']+=d;s['half']+=d
  for g in s['groups']:g['p']+=d;g['ci']+=d
  res['sets'].append(s)
res['sets'].sort(key=lambda t:['house','tower','gateN','gateS','houseB','stones'].index(t['name']))   # the house stays the first
out.close();(W/'IN2-blocks.json').write_text(json.dumps(res));print('written',(W/'IN2-blocks.bin').stat().st_size,flush=True)
