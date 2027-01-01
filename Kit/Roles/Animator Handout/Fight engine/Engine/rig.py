# Rig, keyframes and motion export. Runs inside Blender. Do not change this file for a new fight.
import bpy, json, math, sys, numpy as np
from math import radians as rad, degrees as deg, sin, cos, atan2, pi
from mathutils import Vector as V, Matrix as M, Euler as E, Quaternion as Q
from mathutils.bvhtree import BVHTree
def xyz(p):return V((p[0],-p[2],p[1]))                    # Studio axes (X, Y up, Z) to Blender axes (X, -Z, Y)
def ee(a,b=0,c=0):return E((rad(a),rad(b),rad(c)),'XYZ').to_quaternion()
def rz(y):return ee(0,0,y)
def ease(v):
 v=min(1,max(0,v));return v*v*(3-2*v)
def load_rig(blend):
 for s in list(bpy.data.scenes):s.name='empty'
 with bpy.data.libraries.load(str(blend)) as (s,d):d.scenes=['FIGHT']
 sc=d.scenes[0];sc.name='FIGHT';bpy.context.window.scene=sc
 return sc
def actors(sc):
 return {o.name[len(sc.name)+1:]:o for o in sc.objects if o.name.startswith((sc.name+'.F.',sc.name+'.B.'))}
class Take:
 def __init__(self,sc,count,marks):
  self.sc,self.o=sc,actors(sc);self.count=count;self.key={};self.prevq={};self.track=[];self.f=0
  self.main=sc.camera;self.wide=sc.camera.copy();self.wide.data=sc.camera.data.copy();sc.camera.users_collection[0].objects.link(self.wide)
  self.main.name='Camera 9x16';self.wide.name='Camera 16x9'
  for x in [*self.o.values(),self.main,self.main.data,self.wide,self.wide.data]:
   if x.animation_data:x.animation_data_clear()
  sc.frame_start=0;sc.frame_end=count-1;sc.frame_step=1;sc.frame_set(0)
  sc.render.resolution_x=1080;sc.render.resolution_y=1920
  sc.timeline_markers.clear()
  for z,nm in marks:sc.timeline_markers.new(nm,frame=z)
 def frame(self,f):
  self.f=f;self.track.append({})
 def note(self,o,prop):
  v=getattr(o,prop);self.key.setdefault((o,prop),[]).append(list(v) if prop!='lens' else [v])
 def q(self,key,q):
  q.normalize()
  if key in self.prevq and q.dot(self.prevq[key])<0:q.negate()
  self.prevq[key]=q.copy();self.o[key].rotation_quaternion=q;self.note(self.o[key],'rotation_quaternion')
 def cam(self,c,p,focus,fov,bank=0):
  v=(focus-p).to_track_quat('-Z','Y')@rz(bank)
  if c in self.prevq and v.dot(self.prevq[c])<0:v.negate()
  self.prevq[c]=v.copy();c.rotation_quaternion=v;c.location=p;c.data.lens=12/math.tan(rad(fov)*.5)
  self.note(c,'location');self.note(c,'rotation_quaternion');self.note(c.data,'lens')
  m=c.rotation_quaternion.to_matrix().to_4x4();m.translation=c.location
  return dict(cam=[round(float(x),8) for row in m.transposed() for x in row],angle=round(float(fov),5))
 def write(self):
  for (o,prop),arr in self.key.items():
   assert len(arr)==self.count,(o.name,prop,len(arr))
   o.keyframe_insert(data_path=prop,frame=0)
   an=o.animation_data;ch=an.action.layers[0].strips[0].channelbag(an.action_slot)
   for j in range(len(arr[0])):
    fcu=ch.fcurves.find(prop,index=j);p=fcu.keyframe_points;p.add(self.count-1)
    buf=np.empty((self.count,2),'f4');buf[:,0]=np.arange(self.count);buf[:,1]=np.array(arr)[:,j]
    p.foreach_set('co',buf.ravel())
    for x in p:x.interpolation='LINEAR'
    fcu.update()
  self.sc.frame_set(0)
def flat(mm):return [float(x) for row in mm.transposed() for x in row]
def bake(sc,work,name):
 # Work/NAME.bin + NAME.json: every mesh, every picture, ready for the viewer and the checks
 O=actors(sc);ms=[(k,o) for k,o in sorted(O.items()) if o.type=='MESH'];st,ed=sc.frame_start,sc.frame_end
 sc.frame_set(st);res={'id':name,'fps':sc.render.fps,'meshes':[],'frames':[]}
 with (work/(name+'.bin')).open('wb') as out:
  for tag,o in ms:
   d=o.data;d.calc_loop_triangles()
   v=np.zeros((len(d.vertices),3),'f4');nor=np.zeros_like(v);uv=np.zeros((len(d.loops),2),'f4')
   tri=np.zeros((len(d.loop_triangles),3),np.int32);vi=np.zeros(len(d.loops),np.int32)
   d.vertices.foreach_get('co',v.ravel());d.vertices.foreach_get('normal',nor.ravel())
   d.uv_layers.active.data.foreach_get('uv',uv.ravel());d.loops.foreach_get('vertex_index',vi);d.loop_triangles.foreach_get('loops',tri.ravel())
   uniq=np.unique(np.column_stack([vi,uv]),axis=0,return_inverse=True)       # one drawn point per texture seam
   verts=uniq[0][:,0].astype(np.int32);tuv=uniq[0][:,1:].astype('f4');faces=uniq[1].ravel()[tri.ravel()].astype('u4')
   nt=o.active_material.node_tree;tex=nt.nodes.active.image;fn='T-'+tex.name.replace('.png','')+'.png'
   if not (work/fn).exists():(work/fn).write_bytes(tex.packed_file.data)
   extra=''
   if tag.startswith('F.staff'):
    extra='T-Ruby.png';en=next(k.image for k in nt.nodes if k.type=='TEX_IMAGE' and k.image.name.startswith('Image_2'))
    if not (work/extra).exists():(work/extra).write_bytes(en.packed_file.data)
   off=out.tell()
   for a in (v,nor,verts,tuv,faces):out.write(a.tobytes())
   res['meshes'].append({'key':tag,'count':len(v),'num':len(verts),'idx':len(faces),'p':off,'file':fn,'e':extra,'live':len(o.modifiers)>0})
  for z in range(st,ed+1):
   sc.frame_set(z);dp=bpy.context.evaluated_depsgraph_get();info={'fr':z,'p':out.tell()}
   w=lambda k,p=None:list(O[k].matrix_world@V(p) if p else O[k].matrix_world.translation)
   info['hands']=[w('F.grip'),w('B.RightHand')];info['eyes']=[w('F.neck',(0,.31,.595)),w('B.Head',(0,.34,.49))]
   info['feet']=[w(k) for k in ('F.ankleL','F.ankleR','B.LeftFoot','B.RightFoot')];info['top']=w('F.grip',(0,0,3.85))
   for (k,o),rec in zip(ms,res['meshes']):
    ob=o.evaluated_get(dp);out.write(np.array(flat(ob.matrix_world),dtype='f4').tobytes())
    if rec['live']:
     dv=ob.data.vertices;assert len(dv)==rec['count'];v=np.empty(len(dv)*3,dtype='f4')
     dv.foreach_get('co',v);out.write(v.tobytes());dv.foreach_get('normal',v);out.write(v.tobytes())
   res['frames'].append(info)
 (work/(name+'.json')).write_text(json.dumps(res,separators=(',',':')))
 sc.frame_set(st);return res
