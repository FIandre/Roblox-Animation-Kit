# blend.py : puts the baked fight into one editable Blender scene, then opens it again and compares it with the bake
import bpy,pickle,sys,math
from pathlib import Path
from mathutils import Matrix as M,Vector as V,Quaternion as Q
here=Path(__file__).resolve().parent;root=here.parent;work=root/'Work';out=root/'Test Fight v01.blend'
fr=pickle.load(open(work/'fight.pkl','rb'));cam=pickle.load(open(work/'cam.pkl','rb'));names=list(fr[0][0]);NF=len(fr);import json
src=open(here/'fight.py',encoding='utf8').read();i=src.index('HITS=[');HITS=eval(src[i+5:src.index('\nEND=',i)])
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Test Fight v01'
with bpy.data.libraries.load(str(root.parent/'characters/Trio/Trio.blend')) as (a,b):b.collections=[c for c in a.collections if c.startswith(('Furina','femme'))]
for c in b.collections:s.collection.children.link(c)
s.render.fps=30;s.frame_start=0;s.frame_end=NF-1;s.render.resolution_x=1080;s.render.resolution_y=1920
bpy.context.view_layer.update();O=bpy.data.objects
def curve(o,path,idx,vals,group):
 act=o.animation_data.action;f=act.fcurve_ensure_for_datablock(o,path,index=idx) if hasattr(act,'fcurve_ensure_for_datablock') else act.fcurves.new(path,index=idx)
 f.keyframe_points.add(len(vals));f.keyframe_points.foreach_set('co',[x for i,v in enumerate(vals) for x in (i,v)]);f.keyframe_points.foreach_set('interpolation',[1]*len(vals));f.update()
def bake(o,ms,name):
 o.rotation_mode='QUATERNION';o.animation_data_clear();o.animation_data_create();o.animation_data.action=bpy.data.actions.new(name);L=[];R=[];last=None
 for m in ms:
  l,q,_=m.decompose()
  if last and last.dot(q)<0:q=-q
  last=q;L.append(l);R.append(q)
 for k in range(3):curve(o,'location',k,[v[k] for v in L],'loc')
 for k in range(4):curve(o,'rotation_quaternion',k,[v[k] for v in R],'rot')
for p in ('Furina | Placement','femme | Placement'):O[p].matrix_world=M()
W=[{k:M(v) for k,v in o.items()} for o,_,_ in fr]
for n in names:
 o=O[n];pa=o.parent.name;pi=o.matrix_parent_inverse
 bake(o,[((w[pa] if pa in w else M())@pi).inverted()@w[n] for w in W],n)
col=bpy.data.collections.new('Tracks, camera and stage');s.collection.children.link(col)
for k in fr[0][1]:
 e=O.new('Track | '+k,None);e.empty_display_size=.4;e.empty_display_type='SPHERE';col.objects.link(e);bake(e,[M.Translation(V(p[k])) for _,p,_ in fr],'Track '+k)
cd=bpy.data.cameras.new('Fight camera');c=O.new('Fight camera',cd);col.objects.link(c);s.camera=c;bake(c,[M.Translation(V(p))@Q(q).to_matrix().to_4x4() for p,q,_,_ in cam],'Fight camera')
cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.clip_start=.2;cd.clip_end=600;cd.animation_data_create();cd.animation_data.action=bpy.data.actions.new('Fight camera lens');curve(cd,'lens',0,[12/math.tan(math.radians(l)/2) for _,_,l,_ in cam],'lens')
def box(n,x,y,z,a,b_,h,colr):
 me=bpy.data.meshes.new(n);v=[(sx*a/2,sy*b_/2,sz*h/2) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)];me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);m=bpy.data.materials.get(colr[0]) or bpy.data.materials.new(colr[0]);m.diffuse_color=(*colr[1],1);me.materials.append(m);o=O.new(n,me);o.location=(x,y,z);col.objects.link(o)
box('Stage | floor',0,0,-.5,480,480,1,('Grey floor',(.27,.29,.32)))
for i,(x,y,a,b_,h) in enumerate(json.load(open(here/'boxes.json'))):box(f'Stage | box {i+1:02}',x,y,h/2,a,b_,h,('Grey box',(.17,.19,.23)))
add=0
for h,n,name,size in HITS:s.timeline_markers.new(f'{name} ({size}), hold {n}',frame=h+add);add+=n
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out));s=bpy.context.scene;worst=0;wl=0
for f in range(0,NF,7):
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 for n in names:
  m=bpy.data.objects[n].evaluated_get(dg).matrix_world
  for p in ((0,0,0),(1,0,0),(0,0,2)):worst=max(worst,(m@V(p)-M(fr[f][0][n])@V(p)).length)
 for k,p in fr[f][1].items():worst=max(worst,(bpy.data.objects['Track | '+k].evaluated_get(dg).matrix_world.translation-V(p)).length)
 ce=s.camera.evaluated_get(dg);worst=max(worst,(ce.matrix_world.translation-V(cam[f][0])).length);wl=max(wl,abs(math.degrees(ce.data.angle_y)-cam[f][2]))
print('SAVED',out.stat().st_size//1024,'KB frames',NF,'largest difference',round(worst,5),'lens',round(wl,4),'cards',[i.name for i in bpy.data.images if not i.packed_file and i.source=='FILE'])
for m in s.timeline_markers:print('MARK',m.frame,m.name)
