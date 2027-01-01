# set.py ENGINEFOLDER SETFILE : turns a set (.blend or .glb in Set/) into Work/SET-set.json/.bin for the viewer and Work/SET-solid.npz for the checks.
# All mesh objects of the file count. 1 stud = 1 unit, Z up. Name a mesh "nohit ..." and it is drawn, but not checked (leaves, clouds).
import bpy,sys,json,numpy as np
from pathlib import Path
here,file=[Path(p) for p in sys.argv[sys.argv.index('--')+1:][:2]];work=here.parent/'Work';name=file.stem
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
sc=bpy.context.scene
if file.suffix.lower()=='.blend':
 with bpy.data.libraries.load(str(file)) as (s,d):d.scenes=s.scenes
 sc=d.scenes[0];bpy.context.window.scene=sc
elif file.suffix.lower() in('.glb','.gltf'):bpy.ops.import_scene.gltf(filepath=str(file))
else:raise SystemExit('Set must be .blend, .glb or .gltf: '+file.name)
dp=bpy.context.evaluated_depsgraph_get();parts={};solid=[];images={}
def look(m):
 # base colour picture or plain colour of a material
 if not m:return '',(.6,.6,.6)
 nt=m.node_tree;b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None) if nt else None
 if not b:return '',tuple(m.diffuse_color[:3])
 s=b.inputs['Base Color']
 if s.is_linked:
  todo=[s.links[0].from_node];seen=set()
  while todo:
   n=todo.pop(0)
   if n in seen:continue
   seen.add(n)
   if n.type=='TEX_IMAGE' and n.image:
    if n.image.name not in images:
     fn='S-'+name.replace(' ','_')+'-%d.png'%len(images);images[n.image.name]=fn
     im=n.image.copy();im.scale(*[min(1024,x) for x in im.size]) if max(im.size)>1024 else None
     im.file_format='PNG';im.filepath_raw=str(work/fn);im.save()
    return images[n.image.name],(1,1,1)
   todo+=[l.from_node for i in n.inputs for l in i.links]
 return '',tuple(s.default_value[:3])
for inst in dp.object_instances:
 o=inst.object
 if o.type not in('MESH','CURVE','SURFACE','FONT','META'):continue
 me=o.to_mesh()
 if not me or not me.polygons:continue
 mw=np.array(inst.matrix_world);me.calc_loop_triangles();nt=len(me.loop_triangles)
 co=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
 vi=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',vi)
 li=np.empty(nt*3,'i4');me.loop_triangles.foreach_get('loops',li);mi=np.empty(nt,'i4');me.loop_triangles.foreach_get('material_index',mi)
 no=np.empty(len(me.loops)*3,'f4');me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3)@np.linalg.inv(mw[:3,:3]);no/=np.maximum(np.linalg.norm(no,axis=1),1e-9)[:,None]
 uv=np.zeros(len(me.loops)*2,'f4')
 if me.uv_layers.active:me.uv_layers.active.data.foreach_get('uv',uv)
 uv=uv.reshape(-1,2);P=co[vi[li]].astype('f4')
 if np.linalg.det(mw[:3,:3])<0:no=-no
 for j in np.unique(mi):
  t,c=look(o.material_slots[j].material if j<len(o.material_slots) else None);k=np.repeat(mi==j,3);q=li[k]
  parts.setdefault(t,[]).append(np.column_stack([P[k],no[q],uv[q],np.tile(np.array(c,'f4'),(len(q),1))]).astype('f4'))
 if not o.name.lower().startswith('nohit'):solid.append(P)
 o.to_mesh_clear()
assert solid,'No solid mesh found in '+file.name
rec=[]
with (work/(name+'-set.bin')).open('wb') as f:
 for t,l in parts.items():
  a=np.concatenate(l);rec.append({'p':f.tell(),'v':len(a),'t':t});f.write(a.tobytes())
(work/(name+'-set.json')).write_text(json.dumps(rec))
v=np.concatenate(solid);np.savez(work/(name+'-solid.npz'),v=v,f=np.arange(len(v)).reshape(-1,3))
print('SET',file.name,'triangles',sum(r['v'] for r in rec)//3,'from X %.0f to %.0f, Z %.0f to %.0f, height %.0f to %.0f (Studio axes, without nohit meshes)'%(v[:,0].min(),v[:,0].max(),-v[:,1].max(),-v[:,1].min(),v[:,2].min(),v[:,2].max()))
