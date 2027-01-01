# Castle triangles as a ray-cast tree (Blender axes). Trees are checked by height only.
def build_world(lo=(-190,-60),hi=(110,290)):
 src_=json.loads((motion/'Work'/'Map.json').read_text());mm=np.memmap(motion/'Work'/'Map.bin',mode='r',dtype=np.uint8)
 Vs=[];Ts=[];k=0
 for o in src_:
  if o['kind']=='impact' or o['r']>400 or o['a']<.3:continue
  for i in o.get('tr',[None]):
   if o['kind']!='castle' and i:continue
   c=np.array(o['c']);r=o['r']
   if i:t=np.array(i[:12]).reshape(3,4);c=t[:,:3]@c+t[:,3];r*=np.linalg.norm(t[:,:3],axis=0).max()
   if c[0]+r<lo[0] or c[0]-r>hi[0] or c[1]+r<lo[1] or c[1]-r>hi[1]:continue
   v=np.ndarray((o['v'],8),'f4',mm,o['p'])[:,:3]
   if i:v=v@t[:,:3].T+t[:,3]
   f=np.ndarray((o['f'],3),'u4',mm,o['p']+o['v']*32)
   Vs.append(np.array(v));Ts.append(f.astype('i8')+k);k+=len(v)
 Vs=np.concatenate(Vs);Ts=np.concatenate(Ts)
 return BVHTree.FromPolygons(Vs.tolist(),Ts.tolist()),len(Ts)
