"""Open the finished files again and print what is really in them.

blender -b --factory-startup --python-exit-code 1 --python verify.py -- file.blend file.fbx
"""
import os
import sys

import bpy

for path in map(os.path.abspath, sys.argv[sys.argv.index("--") + 1:]):
    if path.endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=path)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=path)
    objs = bpy.context.scene.objects
    meshes = [o for o in objs if o.type == "MESH"]
    arms = [o for o in objs if o.type == "ARMATURE"]
    skinned = sum(1 for o in meshes if o.vertex_groups and any(m.type == "ARMATURE" for m in o.modifiers))
    images = [(i.name, tuple(i.size), bool(i.packed_file)) for i in bpy.data.images if i.source == "FILE" and i.users]
    z = [(o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices]
    print("CHECK", os.path.basename(path), "meshes", len(meshes), "skinned", skinned,
          "bones", sum(len(a.data.bones) for a in arms), "height", round(min(z), 2), "to", round(max(z), 2),
          "images", images)
