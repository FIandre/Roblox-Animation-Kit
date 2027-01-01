# The whole introduction as one Blender scene: blender -b --factory-startup --python take.py -- v03   -> Takes/IN2-v03.blend
# Every body part is a mesh under a named joint ("navy | armR"); the joints carry the motion, so other models can be hung on the same joints.
# Scene "IN2 Introduction", 30 fps, pictures 0-1589, 1 unit = 1 stud. Blender (x,y,z) = Studio (x,-z,y). Town and castle share the time line.
import bpy,json,math,sys,numpy as np
from pathlib import Path
from mathutils import Matrix,Quaternion,Vector
B=Path(__file__).resolve().parent;W=B.parent/'Work';X=W.parents[1]/'Work';ver=sys.argv[-1]
C=json.loads((W/'cast.json').read_text());cb=(W/'cast.bin').read_bytes();I=json.loads((W/'IN2.json').read_text());ib=np.fromfile(W/'IN2.bin','<f4')
sc=bpy.data.scenes.new('IN2 Introduction');S2B=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
def col(n,par=None):c=bpy.data.collections.new(n);(par or sc.collection).children.link(c);return c
CP,CT,CA=col('Characters'),col('Moving props'),col("Demon King's army")
def bag(o,name):
 a=bpy.data.actions.new(name);s=a.slots.new('CAMERA' if isinstance(o,bpy.types.Camera) else 'OBJECT',name);st=a.layers.new('L').strips.new(type='KEYFRAME');o.animation_data_create();o.animation_data.action=a;o.animation_data.action_slot=s;return st.channelbag(s,ensure=True)
def keys(b,path,i,f,v,const=False):
 c=b.fcurves.new(path,index=i);n=len(f);c.keyframe_points.add(n);q=np.empty(2*n);q[::2]=f;q[1::2]=v;c.keyframe_points.foreach_set('co',q);c.keyframe_points.foreach_set('interpolation',[0 if const else 1]*n);c.update()
def quats(R):
 q=np.array([Matrix(r.tolist()).to_quaternion()[:] for r in R]);s=np.sign((q[1:]*q[:-1]).sum(-1));s[s==0]=1;q[1:]*=np.cumprod(s)[:,None];return q
def motion(o,name,f,p,q):
 o.rotation_mode='QUATERNION';b=bag(o,name)
 for i in range(3):keys(b,'location',i,f,p[:,i])
 for i in range(4):keys(b,'rotation_quaternion',i,f,q[:,i])
 return b
def shown(b,on):                                                    # on: list of (first,last+1)
 f=[0];v=[0. if any(a<=0<z for a,z in on) else 1.]
 for a,z in on:
  if a>0:f.append(a);v.append(0.)
  if z<1590:f.append(z);v.append(1.)
 for h in ('hide_render','hide_viewport'):keys(b,h,0,f,v,True)
mats={}
def mat(t):
 if t not in mats:
  m=mats[t]=bpy.data.materials.new('IN2 '+(t or 'tone'));m.use_nodes=True;N=m.node_tree;s=N.nodes['Principled BSDF'];s.inputs['Roughness'].default_value=.8
  if t:
   i=N.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(str(W/t),check_existing=True);i.image.pack();N.links.new(i.outputs['Color'],s.inputs['Base Color'])
  else:
   i=N.nodes.new('ShaderNodeVertexColor');i.layer_name='tone';N.links.new(i.outputs['Color'],s.inputs['Base Color'])
 return mats[t]
def mesh(name,v,tri,uv=None,tone=None,nr=None):
 m=bpy.data.meshes.new(name);m.from_pydata(v.tolist(),[],tri.tolist());m.polygons.foreach_set('use_smooth',[True]*len(tri))
 if uv is not None:
  l=m.uv_layers.new(name='UVMap');k=np.empty(len(m.loops),int);m.loops.foreach_get('vertex_index',k);l.data.foreach_set('uv',uv[k].ravel())
 if tone is not None:a=m.color_attributes.new('tone','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[tone,np.ones(len(tone))].ravel())
 if nr is not None:m.normals_split_custom_set_from_vertices(nr.tolist())
 return m
geo={}
def part(p,name):
 if p['v'] not in geo:
  g=lambda k,s:np.frombuffer(cb,'<f4',p['n']*s,p[k]).reshape(-1,s);geo[p['v']]=mesh(name,g('v',3),np.frombuffer(cb,'<u4',p['i'],p['ix']).reshape(-1,3),None if 'tone' in p else g('uv',2),g('tone',3) if 'tone' in p else None,g('nr',3))
 return geo[p['v']]
err=0
for a in I['actors']:
 J=len(a['joints']);n=a['n'];f=np.arange(a['f0'],a['f0']+n);D=ib[a['at']//4:a['at']//4+n*J*12].reshape(n,J,4,3).astype(float);c=col(a['id']+' ('+a['avatar']+')',CP);av=C['avatars'][a['avatar']];em={}
 on=[];s=a['f0']
 for x,y in a.get('off',[]):
  if x>s:on.append((s,x))
  s=y
 if s<a['f0']+n:on.append((s,a['f0']+n))
 for j,nm in enumerate(a['joints']):
  R=S2B@D[:,j,:3].transpose(0,2,1);p=D[:,j,3]@S2B.T;e=em[nm]=bpy.data.objects.new(a['id']+' | '+nm,None);e.empty_display_size=.4;c.objects.link(e);q=quats(R);motion(e,e.name,f,p,q)
  err=max(err,np.abs(np.array(Quaternion(q[-1]).to_matrix())-R[-1]).max())
 L=[(p,(a.get('tex')or{}).get(p['tex'],p['tex']),p['joint']) for p in av['parts']]+([(C['weapons'][a['weapon']],None,'weapon')] if a.get('weapon') else [])
 for i,(p,t,j) in enumerate(L):
  o=bpy.data.objects.new(f"{a['id']} | {j} | {a['weapon'] if j=='weapon' else i}",part(p,a['avatar']+' '+j));c.objects.link(o);o.parent=em[j]
  if not o.data.materials:o.data.materials.append(None)
  o.material_slots[0].link='OBJECT';o.material_slots[0].material=mat(t);shown(bag(o,o.name),on)
# slabs and crates: box size in Studio axes, turned yaw, pitch, roll
for t in I['things']:
 h=np.array(t['size'])/2;v=np.array([[x,y,z] for x in (-1,1) for y in (-1,1) for z in (-1,1)])*h;tri=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]])
 o=bpy.data.objects.new(t['id'],mesh(t['id'],v,tri));o.data.polygons.foreach_set('use_smooth',[False]*12);CT.objects.link(o);P=np.array(t['p'],float);r=np.radians(P[:,3:])
 R=np.array([S2B@np.array(Matrix.Rotation(y,3,'Y')@Matrix.Rotation(x,3,'X')@Matrix.Rotation(z,3,'Z')) for y,x,z in r]);shown(motion(o,t['id'],np.arange(t['f0'],t['f0']+len(P)),P[:,:3]@S2B.T,quats(R)),[(t['show'][0],t['show'][1]+1)])
# the Demon King's army (already Blender axes). Mages: one armature per mage, bones as delivered. Slimes: one mesh per slime, one shape per picture, because they are squashed at a slant, which bones cannot do.
MO=json.loads((W/'IN2-army.json').read_text());md=np.fromfile(W/'IN2-army.bin','<f4').reshape(MO['n'],MO['stride']);RG=json.loads((W/'IN2-army-rig.json').read_text());rb=(W/'IN2-army-rig.bin').read_bytes()
F0,N0,OUT=MO['f0'],MO['n'],MO['leave'];af=np.arange(F0,F0+N0);WHO=dict(P4=' (breaks the roof)',H4=' (breaks the wall)',E5=' (points at the house)');base=bpy.context.scene;kinds={};H=lambda x:np.concatenate([x,np.broadcast_to([0,0,0,1.],(*x.shape[:-2],1,4))],-2)
def skin(t,eye=None):
 key=(t,eye);n='army '+Path(t).stem+(' '+eye if eye else '')
 if key in mats:return mats[key]
 m=mats[key]=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree;s=N.nodes['Principled BSDF'];s.inputs['Roughness'].default_value=.8;i=N.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(str(B.parent/t),check_existing=True);i.image.pack();N.links.new(i.outputs['Color'],s.inputs['Base Color'])
 if eye:N.links.new(i.outputs['Alpha'],s.inputs['Alpha'])
 return m
def kind(k):                                                        # corners, weights and one joined mesh of an enemy
 if k in kinds:return kinds[k]
 K=RG['kinds'][k];g=lambda m,q,t,s:np.frombuffer(rb,t,m['n']*s,m[q]).reshape(-1,s);L=K['meshes'];o=np.cumsum([0]+[m['n'] for m in L]);J=lambda q,t,s:np.concatenate([g(m,q,t,s) for m in L])
 tri=[np.frombuffer(rb,'<u4',m['i'],m['ix']).reshape(-1,3)+o[i] for i,m in enumerate(L)];r=dict(v=J('v','<f4',3).astype(float),nr=J('nr','<f4',3),uv=J('uv','<f4',2),j=J('j','<u4',4).astype(int),w=J('w','<f4',4).astype(float),tri=np.concatenate(tri),slot=np.repeat(range(len(L)),[len(t) for t in tri]),K=K,rest=np.frombuffer(rb,'<f4',len(K['bones'])*12,K['rest']).reshape(-1,3,4).astype(float));kinds[k]=r;return r
def bent(r,M):return np.einsum('vk,vkij,vj->vi',r['w'],M[r['j']],np.c_[r['v'],np.ones(len(r['v']))])
def bmesh_(r,name,v):
 m=mesh(name,v,r['tri'],r['uv'],None,None);m.polygons.foreach_set('material_index',r['slot'].astype(np.int32));return m
def mage(a):
 r=kind(a['kind']);K=r['K'];s=a['scale'];nb=len(K['bones']);M=md[:,a['at']:a['at']+nb*12].reshape(-1,nb,3,4).astype(float)/s;c=col(a['id']+' '+a['kind']+' cicin mage'+WHO.get(a['id'],''),CA)
 ad=bpy.data.armatures.new(a['id']+' bones');ob=bpy.data.objects.new(a['id']+' | rig',ad);base.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT')
 P=[b['parent'] for b in K['bones']];nm=[];h=r['rest'][:,:,3]
 for i,b in enumerate(K['bones']):
  e=ad.edit_bones.new(b['name']);nm.append(e.name);l=[np.linalg.norm(h[q]-h[i]) for q in range(nb) if P[q]==i];e.length=max(.02,min(.3,max(l) if l else .05));e.matrix=Matrix(H(r['rest'][i]).tolist())
  if P[i]>=0:e.parent=ad.edit_bones[nm[P[i]]];e.use_connect=False
 bpy.ops.object.mode_set(mode='OBJECT');Bm=np.array([np.array(ad.bones[n].matrix_local) for n in nm]);T=H(M)@Bm;ob.scale=(s,)*3;ad.display_type='STICK';bg=bag(ob,a['id']+' motion')
 for i,n in enumerate(nm):
  loc=np.linalg.inv(T[:,P[i]]@np.linalg.inv(Bm[P[i]])@Bm[i])@T[:,i] if P[i]>=0 else np.linalg.inv(Bm[i])@T[:,i]
  ob.pose.bones[n].rotation_mode='QUATERNION'
  for path,v in (('location',loc[:,:3,3]),('rotation_quaternion',quats(loc[:,:3,:3]))):
   for q in range(v.shape[1]):
    x=v[:,q];still=np.ptp(x)<2e-6;keys(bg,f'pose.bones["{n}"].{path}',q,af[:1] if still else af,x[:1] if still else x)
 if 'me' not in r:
  r['me']=bmesh_(r,a['kind']+' cicin mage',r['v']);r['me'].normals_split_custom_set_from_vertices(r['nr'].tolist())
  for m in K['meshes']:r['me'].materials.append(skin(m['tex']))
 o=bpy.data.objects.new(a['id']+' | body',r['me']);c.objects.link(o);o.parent=ob
 if not o.vertex_groups:
  G=[o.vertex_groups.new(name=n) for n in nm]
  for v,(j,w) in enumerate(zip(r['j'],r['w'])):
   for q,x in zip(j,w):
    if x>0:G[q].add([v],float(x),'ADD')
 md_=o.modifiers.new('rig','ARMATURE');md_.object=ob;shown(bag(o,o.name),[(1059,OUT)]);base.collection.objects.unlink(ob);c.objects.link(ob);return o
def slime(a):
 r=kind(a['kind']);K=r['K'];nb=len(K['bones']);M=md[:,a['at']:a['at']+nb*12].reshape(-1,nb,3,4).astype(float);c=col(a['id']+' large '+a['kind']+' slime'+WHO.get(a['id'],''),CA);V=[bent(r,x) for x in M]
 m=bmesh_(r,a['id']+' slime',V[0]);o=bpy.data.objects.new(a['id']+' | body',m);c.objects.link(o)
 for p in K['meshes']:
  eye='Eye' in p['name'];t=skin(p['tex'],a['id'] if eye else None);m.materials.append(t)
  if eye and not t.animation_data and not t.node_tree.animation_data:                # the picture holds 4 x 4 looks
   N=t.node_tree;u=N.nodes.new('ShaderNodeUVMap');q=N.nodes.new('ShaderNodeMapping');q.name='look';q.inputs['Scale'].default_value=(.25,.25,1);N.links.new(u.outputs[0],q.inputs['Vector']);N.links.new(q.outputs[0],next(x for x in N.nodes if x.type=='TEX_IMAGE').inputs['Vector']);E=a['eyes']
   ac=bpy.data.actions.new(a['id']+' eyes');sl=ac.slots.new('NODETREE','eyes');st=ac.layers.new('L').strips.new(type='KEYFRAME');N.animation_data_create();N.animation_data.action=ac;N.animation_data.action_slot=sl;cb_=st.channelbag(sl,ensure=True)
   for i,val in ((0,[x[1]/4 for x in E]),(1,[(3-x[2])/4 for x in E])):keys(cb_,'nodes["look"].inputs[1].default_value',i,[x[0] for x in E],val,True)
 for i,v in enumerate(V):o.shape_key_add(name=str(F0+i),from_mix=False).points.foreach_set('co',v.astype(np.float32).ravel())
 k=m.shape_keys;k.use_relative=False
 for b in k.key_blocks:b.interpolation='KEY_LINEAR'
 ac=bpy.data.actions.new(a['id']+' motion');sl=ac.slots.new('KEY',a['id']);st=ac.layers.new('L').strips.new(type='KEYFRAME');k.animation_data_create();k.animation_data.action=ac;k.animation_data.action_slot=sl;keys(st.channelbag(sl,ensure=True),'eval_time',0,[F0,F0+N0-1],[k.key_blocks[0].frame,k.key_blocks[-1].frame])
 shown(bag(o,o.name),[(1059,OUT)]);return o
body=[(a,(slime if a['bones']==6 else mage)(a)) for a in MO['actors']]
# camera
cd=bpy.data.cameras.new('IN2 camera');cam=bpy.data.objects.new('IN2 camera',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.clip_start=.3;cd.clip_end=6000
E=np.array([v[0] for v in I['cam']])@S2B.T;A=np.array([v[1] for v in I['cam']])@S2B.T;R=[]
for f in range(1590):R.append(np.array(((Vector(A[f])-Vector(E[f])).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(I['cam'][f][3])*(1 if f<1059 else -1))).to_matrix()))
fr=np.arange(1590);motion(cam,'IN2 camera',fr,E,quats(np.array(R)));keys(bag(cd,'IN2 lens'),'lens',0,fr,[12/math.tan(math.radians(v[2])/2) for v in I['cam']])
sc.frame_start,sc.frame_end=0,1589;sc.render.fps=30;sc.render.resolution_x,sc.render.resolution_y=1080,1920
for f,n in ((0,'01 duel over the city'),(80,'02 water'),(127,'HIT water release'),(186,'HIT water slam'),(201,'03 fire'),(257,'HIT fire release'),(305,'HIT clash'),(334,'04 down to the people'),(405,'05 Demon King clip'),(589,'06 people do magic'),(691,'07 Nixon on the cathedral'),(791,'08 failed spell'),(855,'09 flight'),(931,'landing'),(944,'HIT staff, stone steps'),(1016,'blast over the city'),(1040,'exit'),(1059,'10 army'),(1097,'HIT mage C1, north gate tower'),(1118,'HIT mage E1, second house'),(1131,'HIT mage E3, south gate tower'),(1140,'HIT mage E2, stones'),(1154,'HIT mage C2, second house'),(1200,'HIT pyro slime, roof'),(1226,'HIT hydro slime, wall'),(1255,'11 Femme'),(1327,'army kneels'),(1343,'12 Nixon alone'),(1474,'HIT tower'),(1500,'HIT tower falls'),(1524,'take-off'),(1546,'13 face to face'),(1560,'both leave'),(1584,'joins the fight')):sc.timeline_markers.new(n,frame=f)
# check: the enemies in Blender against the baked data
bpy.context.window.scene=sc;worst=0
for f in (1059,1100,1190,1200,1226,1240,1300,1335,1352):
 sc.frame_set(f);dg=sc.view_layers[0].depsgraph
 for a,o in body:
  r=kinds[a['kind']];q=o.evaluated_get(dg);x=np.empty(len(q.data.vertices)*3,np.float32);q.data.vertices.foreach_get('co',x);x=x.reshape(-1,3)@np.array(q.matrix_world)[:3,:3].T+np.array(q.matrix_world)[:3,3];nb=len(r['K']['bones']);d=np.abs(x-bent(r,md[f-F0,a['at']:a['at']+nb*12].reshape(nb,3,4).astype(float))).max()
  if d>.01:print('OFF',f,a['id'],round(float(d),3))
  worst=max(worst,d)
sc.frame_set(1084);print('army off by at most',round(float(worst),4),'studs')
out=B.parent/'Takes'/f'IN2-{ver}.blend';out.parent.mkdir(exist_ok=True);assert worst < .01
# Write a normal project so Open lands in the shot, with the army visible and the camera active.
if not bpy.app.background or '--factory-startup' not in sys.argv or bpy.data.filepath:
 raise RuntimeError('Build the take in a separate background Blender with --factory-startup')
assert set(bpy.data.scenes)=={sc,base} and bpy.context.scene==sc
bpy.data.scenes.remove(base)
sc.render.resolution_percentage=100
sc.camera.data.passepartout_alpha=1.
sc.render.fps_base=1
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type!='VIEW_3D':continue
  view=area.spaces.active
  view.camera=cam
  view.clip_end=6000
  view.overlay.show_overlays=False
  view.shading.type='SOLID'
  view.shading.color_type='TEXTURE'
  view.shading.light='STUDIO'
  view.shading.background_type='VIEWPORT'
  view.shading.background_color=(.035,.053,.09)
  view.region_3d.view_perspective='CAMERA'
  view.region_3d.view_camera_zoom=-6
bpy.context.view_layer.update()
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)
print('SAVED',out.name,round(out.stat().st_size/1e6,1),'MB','objects',len(sc.objects),'rotation error',err)
