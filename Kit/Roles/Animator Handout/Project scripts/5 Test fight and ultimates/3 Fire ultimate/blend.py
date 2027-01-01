# blend.py : puts the baked fight into one editable Blender scene, then opens it again and compares it with the bake
import bpy,pickle,sys,math
from pathlib import Path
from mathutils import Matrix as M,Vector as V,Quaternion as Q
here=Path(__file__).resolve().parent;root=here.parent;work=root/'Work';out=root/'Femme Ultimate v03.blend'
import json;D=pickle.load(open(work/'ult.pkl','rb'));fr=D['frames'];cam=D['cam'];PR=D['props'];names=list(fr[0][0]);NF=len(fr);ENV=json.load(open(work/'fight.json'))['env']
MARKS=json.load(open(here/'marks.json',encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Femme Ultimate v03'
with bpy.data.libraries.load(str(root.parent/'characters/Trio/Trio.blend')) as (a,b):b.collections=[c for c in a.collections if c.startswith(('Furina','femme'))]
for c in b.collections:s.collection.children.link(c)
s.render.fps=30;s.frame_start=0;s.frame_end=NF-1;s.render.resolution_x=1080;s.render.resolution_y=1920
bpy.context.view_layer.update();O=bpy.data.objects
def curve(o,path,idx,vals,group):
 act=o.animation_data.action;f=act.fcurve_ensure_for_datablock(o,path,index=idx) if hasattr(act,'fcurve_ensure_for_datablock') else act.fcurves.new(path,index=idx)
 f.keyframe_points.add(len(vals));f.keyframe_points.foreach_set('co',[x for i,v in enumerate(vals) for x in (i,v)]);f.keyframe_points.foreach_set('interpolation',[1]*len(vals));f.update()
def bake(o,ms,name,size=None):
 o.rotation_mode='QUATERNION';o.animation_data_clear();o.animation_data_create();o.animation_data.action=bpy.data.actions.new(name);L=[];R=[];last=None
 for m in ms:
  l,q,_=m.decompose()
  if last and last.dot(q)<0:q=-q
  last=q;L.append(l);R.append(q)
 for k in range(3):curve(o,'location',k,[v[k] for v in L],'loc')
 for k in range(4):curve(o,'rotation_quaternion',k,[v[k] for v in R],'rot')
 if size:
  for k in range(3):curve(o,'scale',k,[v[k] for v in size],'size')
for p in ('Furina | Placement','femme | Placement'):O[p].matrix_world=M()
W=[{k:M(v) for k,v in o.items()} for o,_ in fr]
for n in names:
 o=O[n];pa=o.parent.name;pi=o.matrix_parent_inverse
 bake(o,[((w[pa] if pa in w else M())@pi).inverted()@w[n] for w in W],n)
col=bpy.data.collections.new('Tracks, camera and stage');s.collection.children.link(col)
for k in fr[0][1]:
 e=O.new('Track | '+k,None);e.empty_display_size=.4;e.empty_display_type='SPHERE';col.objects.link(e);bake(e,[M.Translation(V(p[k])) for _,p in fr],'Track '+k)
cd=bpy.data.cameras.new('Fight camera');c=O.new('Fight camera',cd);col.objects.link(c);s.camera=c;bake(c,[M.Translation(V(p))@Q(q).to_matrix().to_4x4() for p,q,_,_ in cam],'Fight camera')
cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.clip_start=.2;cd.clip_end=600;cd.animation_data_create();cd.animation_data.action=bpy.data.actions.new('Fight camera lens');curve(cd,'lens',0,[12/math.tan(math.radians(l)/2) for _,_,l,_ in cam],'lens')
def box(n,x,y,z,a,b_,h,colr):
 me=bpy.data.meshes.new(n);v=[(sx*a/2,sy*b_/2,sz*h/2) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)];me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);m=bpy.data.materials.get(colr[0]) or bpy.data.materials.new(colr[0]);m.diffuse_color=(*colr[1],1);me.materials.append(m);o=O.new(n,me);o.location=(x,y,z);col.objects.link(o)
box('Stage | floor',0,0,-.5,480,480,1,('Grey floor',(.27,.29,.32)))
for i,(x,y,a,b_,h) in enumerate(json.load(open(here/'boxes.json'))):box(f'Stage | box {i+1:02}',x,y,h/2,a,b_,h,('Grey box',(.17,.19,.23)))
# stand-ins: simple shapes with the real moves, sizes 0 = not there
COL={'meteor':(.9,.25,.04),'rock':(.1,.06,.06),'bigmeteor':(.6,.12,.03),'flame':(1,.45,.08),'ember':(1,.55,.15),'ring':(1,.55,.15),'burst':(1,.45,.1),'column':(1,.4,.08),'crater':(.03,.015,.02),'shadow':(0,0,0),'stagefloor':(.06,.015,.02),'moon':(.5,.1,.04),'spire':(.03,.015,.02),'throne':(.03,.015,.02)}
def shape(k):
 X=bpy.ops.mesh;me=None;parts=[]
 def a(f,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1),**q):
  f(location=loc,rotation=rot,**q);o=bpy.context.object;o.scale=sc;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);parts.append(o)
 sp=lambda loc,sc:a(X.primitive_uv_sphere_add,loc,(0,0,0),sc,segments=20,ring_count=12,radius=1);H=math.pi/2
 if k=='meteor':a(X.primitive_ico_sphere_add,(0,0,0),(.3,.4,0),(.85,.85,.85),radius=1,subdivisions=2);a(X.primitive_cone_add,(0,-3.3,0),(H,0,0),radius1=.95,radius2=0,depth=6)
 elif k=='rock':a(X.primitive_ico_sphere_add,(0,0,0),(.5,.2,.1),(.8,.9,.62),radius=1,subdivisions=1)
 elif k=='bigmeteor':a(X.primitive_ico_sphere_add,radius=1,subdivisions=3);a(X.primitive_cone_add,(0,-2.7,0),(H,0,0),radius1=1.05,radius2=0,depth=5)
 elif k=='flame':sp((0,0,-.18),(.34,.34,.34));a(X.primitive_cone_add,(0,0,.35),radius1=.34,radius2=0,depth=1.3)
 elif k=='ember':sp((0,0,0),(1,1,1))
 elif k=='ring':a(X.primitive_torus_add,major_radius=1,minor_radius=.045,major_segments=90)
 elif k=='burst':a(X.primitive_ico_sphere_add,radius=1,subdivisions=2)
 elif k=='column':a(X.primitive_cone_add,(0,0,.5),radius1=1.3,radius2=1,depth=1)
 elif k=='crater':a(X.primitive_circle_add,radius=1,vertices=40,fill_type='NGON');a(X.primitive_torus_add,major_radius=.97,minor_radius=.05,major_segments=40)
 elif k=='shadow':a(X.primitive_circle_add,radius=1,vertices=48,fill_type='NGON')
 elif k=='stagefloor':a(X.primitive_circle_add,radius=70,vertices=60,fill_type='NGON')
 elif k=='moon':a(X.primitive_circle_add,(0,0,0),(H,0,0),radius=1,vertices=70,fill_type='NGON')
 elif k=='spire':a(X.primitive_cone_add,(0,0,.5),radius1=1,radius2=0,depth=1,vertices=6)
 elif k=='throne':
  bx=lambda l,z:a(X.primitive_cube_add,l,(0,0,0),z,size=1);bx((0,0,.75),(3.6,2.2,1.5));bx((0,1,2.8),(2.7,.5,4.2))
  for x in(-1.65,1.65):bx((x,-.1,2),(.5,2,1.1))
  for x,h in((-1.25,1.3),(-.7,1.7),(0,2.3),(.7,1.7),(1.25,1.3)):a(X.primitive_cone_add,(x*1.15,1,4.8+h/2),(0,x*.22,0),radius1=.17,radius2=0,depth=h)
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0]
 if len(parts)>1:bpy.ops.object.join()
 o=bpy.context.object;me=o.data;me.name='PLACEHOLDER '+k;m=bpy.data.materials.new('PLACEHOLDER '+k);m.diffuse_color=(*COL[k],.35 if k in('flame','ring','burst','column','shadow') else 1);me.materials.clear();me.materials.append(m);O.remove(o);return me
SH={k:shape(k) for k in sorted({v[0] for v in PR.values()})}
NOTE={'meteor':'Real burning rock: cracked lava surface, flame trail and smoke behind it (trail points to -Y)','bigmeteor':'Huge cracked meteorite, glowing lava in the cracks, pieces breaking off, fire skin that grows while it falls','rock':'Real broken stones with sharp edges, glowing cracks','throne':'Real dark demon throne, stone and worn gold, spikes','moon':'Burning red moon with surface detail','spire':'Real jagged volcanic rock','flame':'Real 3D fire, alive, with a bright core','column':'Pillar of fire, rolling flames and smoke','crater':'Real broken ground with glowing cracks','burst':'3D explosion: fire, dust, stones','ring':'Shock wave of fire along the floor','ember':'Small glowing sparks and ash','stagefloor':'Dark cracked lava floor','shadow':'Only the shadow of the meteorite, soft edge'}
pc=bpy.data.collections.new('PLACEHOLDERS, replace with real models');s.collection.children.link(pc)
for n,(k,tr) in PR.items():
 o=O.new('PLACEHOLDER | '+n,SH[k]);pc.objects.link(o);bake(o,[M.Translation(V(p))@Q(q).to_matrix().to_4x4() for p,q,_ in tr],'Stand-in '+n,[z for _,_,z in tr])
 o['replace_with']=NOTE.get(k,'real model or effect, see the handout');o.show_name=k in('bigmeteor','throne','moon')
e=O.new('Light cues',None);col.objects.link(e);e.animation_data_create();e.animation_data.action=bpy.data.actions.new('Light cues')
for key in('flash','day','blur'):
 e[key]=0.0;curve(e,f'["{key}"]',0,[float(x[key]) for x in ENV],'cues')
s.animation_data_create();s.animation_data.action=bpy.data.actions.new('Motion blur shutter');curve(s,'render.motion_blur_shutter',0,[float(x['blur']) for x in ENV],'shutter');s.render.use_motion_blur=True
for f,n in MARKS:s.timeline_markers.new(n,frame=f)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(out));s=bpy.context.scene;worst=0;wl=0
for f in range(0,NF,7):
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 for n in names:
  m=bpy.data.objects[n].evaluated_get(dg).matrix_world
  for p in ((0,0,0),(1,0,0),(0,0,2)):worst=max(worst,(m@V(p)-M(fr[f][0][n])@V(p)).length)
 for k,p in fr[f][1].items():worst=max(worst,(bpy.data.objects['Track | '+k].evaluated_get(dg).matrix_world.translation-V(p)).length)
 for n,(k,tr) in PR.items():
  m=bpy.data.objects['PLACEHOLDER | '+n].evaluated_get(dg).matrix_world;worst=max(worst,(m.translation-V(tr[f][0])).length)
 ce=s.camera.evaluated_get(dg);worst=max(worst,(ce.matrix_world.translation-V(cam[f][0])).length);wl=max(wl,abs(math.degrees(ce.data.angle_y)-cam[f][2]))
print('SAVED',out.stat().st_size//1024,'KB frames',NF,'largest difference',round(worst,5),'lens',round(wl,4),'cards',[i.name for i in bpy.data.images if not i.packed_file and i.source=='FILE'])
for m in s.timeline_markers:print('MARK',m.frame,m.name)
