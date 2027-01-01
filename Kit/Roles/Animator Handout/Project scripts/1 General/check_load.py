import bpy
bpy.ops.wm.open_mainfile(filepath=r"PROJECT\World Builder\Moonrise\Lighting\Moonrise - Lighting.blend",load_ui=False)
print("LOADED",[(s.name,len(s.objects),s.camera.name if s.camera else None) for s in bpy.data.scenes])
print("MISSING",[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not i.has_data and not __import__('os').path.exists(bpy.path.abspath(i.filepath))])
with bpy.data.libraries.load(r"PROJECT\World Builder\Moonrise\Motion\Takes\BG1-v03.blend") as (s,d): d.scenes=['BG1']
sc=d.scenes[0]
print("RIG",sc.name,len(sc.objects))
from mathutils import Vector as V
sc2=sc
bpy.context.window.scene=sc
sc.frame_set(0)
for o in sc.objects:
  if 'staff' in o.name or o.name.endswith(('F.root','B.root','F.grip')):
    print(o.name,tuple(round(x,2) for x in o.matrix_world.translation),[tuple(round(c,2) for c in b) for b in (o.bound_box[0],o.bound_box[6])] if o.type=='MESH' else '')
