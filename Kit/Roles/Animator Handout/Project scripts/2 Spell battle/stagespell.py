# stagespell.py ID : set for the upright film camera, with the shadow casters around the yard
from pathlib import Path
import sys,numpy as np,json,math
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
work=root/'Work';mapw=root.parent/'Work'
id=sys.argv[1]
src=json.loads((mapw/'Map.json').read_text())
m=np.memmap(mapw/'Map.bin',mode='r',dtype=np.uint8)
layout=json.loads((root.parent.parent/'Lighting/Work/layout.json').read_text())
def basis(k):
 v=layout[k];a,b=(np.array([p[0],-p[2],p[1]]) for p in (v['pos'],v['aim']))
 f=a-b;f=f/np.linalg.norm(f)
 r=np.cross([0,0,1],f);r/=np.linalg.norm(r)
 w=np.eye(4);w[:3,:3]=np.array([r,np.cross(f,r),f]).T;w[:3,3]=a
 return {'cam':w.T.ravel().tolist(),'angle':v['v']}
allcam=id=='Studio'
if allcam:fs=[basis(k) for k in layout]
else:fs=json.loads((work/(id+'-tall.json')).read_text())['frames'][::4]
view=np.asarray([t['cam'] for t in fs]).reshape(-1,4,4)
offset=5 if not allcam else 15
fov=np.tan(np.radians([min(109,c['angle']+offset)*.5 for c in fs]))
fx=fov*(9/16)
# Real material and transform data from Studio. Test bounds before allocating geometry.
coords=[];refs=[];rad=[]
for a in src:
 if a['kind']=='impact' and id!='BG7' and not allcam:continue
 for inst in a.get('tr',[None]):
  v=np.array(a['c']);r=a['r']
  if inst:
   rot=np.array(inst[:12]).reshape(3,4)
   v=rot[:,:3]@v+rot[:,3];r*=max(np.linalg.norm(rot[:,:3],axis=0))
  refs.append((a,inst));coords.append(v);rad.append(r)
p=np.array(coords);r=np.array(rad)
mask=np.zeros(len(refs),bool)
for j,t in enumerate(view):
 c=(p-t[3,:3])@t[:3,:3].T
 d=-c[:,2];far=400 if allcam else (270 if id in ['BG3','BG6','BG7','BG8'] else (82 if id=='BG5' else 900 if id[:2]=='SP' else 385))
 near=0
 v=(d+r>near)&(d-r<far)&(abs(c[:,0])<fx[j]*d+r*math.hypot(1,fx[j]))&(abs(c[:,1])<fov[j]*d+r*math.hypot(1,fov[j]))
 mask|=v
# everything that can throw a moon shadow into the pictures
mask|=(np.linalg.norm(p[:,:2]-np.array([-15,98] if id=='SP3' else [-22,50]),axis=1)-r<(330 if id=='SP3' else 170))&(r<400)
def streams(o):
 nv=o['v'];off=o['p']
 verts=np.ndarray((nv,8),np.float32,m,off)
 tri=np.ndarray((o['f'],3),np.uint32,m,off+nv*32)
 return verts,tri
# WebGL and the viewport share this file, including the texture UVs.
buf=(work/(id+'-tall-set.bin')).open('wb')
groups=defaultdict(list);trees=defaultdict(list)
shared={}
for i,(o,q) in enumerate(refs):
 if not mask[i]:continue
 if q and id=='SP3' and o['key'][:6]=='Tree00':       # towers, houses, market: plain stone, so that it can break
  groups[(o['t'],'base',tuple((np.floor(p[i]/[68,68,130])).astype('int32')),round(o['a'],2))].append(dict(o,at=q))
 elif q:
  trees[o['key']].append(q);shared[o['key']]=o
 else:
  grid=(np.floor(p[i]/[68,68,130])).astype('int32')
  cat='impact' if o['kind']=='impact' else 'base'
  if r[i]>2300:cat='ridge'
  key=(o['t'],cat,tuple(grid) if not allcam and r[i]<75 else (0,0,0),round(o['a'],2))
  groups[key].append(o)
data=[]
def emit(g,t,cat,a,tr,st):
 if a<.12:return
 vs,ts,n=0,0,0
 for q in g:vs+=q['v'];ts+=q['f']
 if vs==0:return
 entry={'v':vs,'f':ts,'t':t,'kind':cat,'a':a,'p':buf.tell(),'name':st}
 if tr:entry['tr']=tr
 data.append(entry)
 verts=np.empty((vs,11),'f4')
 ind=np.empty((ts,3),'u4')
 k=0
 for o in g:
  v,tri=streams(o)
  verts[n:n+len(v),:8]=v;verts[n:n+len(v),8:]=o['kd'] if not tr else [1,1,1]
  if o.get('at'):
   M=np.array(o['at'][:12]).reshape(3,4);A3=M[:,:3];nn=v[:,3:6]@np.linalg.inv(A3);nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]
   verts[n:n+len(v),:3]=v[:,:3]@A3.T+M[:,3];verts[n:n+len(v),3:6]=nn;verts[n:n+len(v),8:]=o['at'][12:15]
  ind[k:k+len(tri)]=tri+n
  k+=len(tri);n+=len(v)
 buf.write(verts.tobytes());buf.write(ind.tobytes())
for i,((t,cat,area,alpha),g) in enumerate(groups.items()):emit(g,t,cat,alpha,None,'Zone'+str(i))
for tag,inst in trees.items():
 o=shared[tag];emit([o],o['t'],'plant',o['a'],inst,tag)
buf.close()
(work/(id+'-tall-set.json')).write_text(json.dumps(data,separators=(',',':')))
print(id,'geometry',len(data),int(mask.sum()),'of',len(mask),'placed objects',sum(d['v'] for d in data),'vertices',sum(d['f']*len(d.get('tr',[1])) for d in data),'triangles',round((work/(id+'-tall-set.bin')).stat().st_size/1e6,2),'MB')
