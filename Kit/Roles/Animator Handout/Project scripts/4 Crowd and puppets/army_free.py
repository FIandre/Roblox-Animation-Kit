# army_free.py : where a slime can stand on the castle road and the grass beside it -> Work/IN2-army-free.npz (x0,y0,step, dist = studs to the nearest thing standing there). Blender axes. From Work/IN2-outer.*
import json,numpy as np
from pathlib import Path
from scipy.ndimage import distance_transform_edt as E
W=Path(__file__).resolve().parents[1]/'Work';J=json.loads((W/'IN2-outer.json').read_text());b=np.memmap(W/'IN2-outer.bin','u1','r')
x0,x1,y0,y1,s=560.,740.,240.,375.,.5;nx,ny=int((x1-x0)/s),int((y1-y0)/s);solid=np.zeros((ny,nx),bool);floor=np.zeros((ny,nx),bool);low,high=-.75,8.;names={}
for d in J:
 v=np.frombuffer(b[d['p']:d['p']+d['v']*44].tobytes(),'<f4').reshape(-1,11)[:,:3].astype(float);o=d['p']+d['v']*44;t=np.frombuffer(b[o:o+d['f']*12].tobytes(),'<u4').reshape(-1,3).astype(int)
 T=np.array(d['tr'],float)[:,:12].reshape(-1,3,4) if d.get('tr') else np.eye(4)[None,:3];r=np.linalg.norm(v,axis=1).max() if d.get('tr') else 0
 if d.get('tr'):T=T[[abs(m[0,3]-650)<90+r*np.linalg.norm(m[:,0]) and abs(m[1,3]-307)<68+r*np.linalg.norm(m[:,0]) for m in T]]
 for m in T:
  p=(v@m[:,:3].T+m[:,3])[t];lo,hi=p.min(1),p.max(1);p=p[(hi[:,0]>x0)&(lo[:,0]<x1)&(hi[:,1]>y0)&(lo[:,1]<y1)&(hi[:,2]>-4)&(lo[:,2]<high)]
  if not len(p):continue
  e=np.maximum(np.linalg.norm(p[:,1]-p[:,0],axis=1),np.maximum(np.linalg.norm(p[:,2]-p[:,0],axis=1),np.linalg.norm(p[:,2]-p[:,1],axis=1)));n=np.clip(np.ceil(e/.35),1,500).astype(int)
  for q in np.unique(n):
   P=p[n==q];i,j=np.meshgrid(range(q+1),range(q+1));k=i+j<=q;u=np.stack([i[k],j[k]],1)/q
   for c in range(0,len(P),max(1,400000//len(u))):
    G=P[c:c+max(1,400000//len(u))];g=(G[:,None,0]+u[None,:,:1]*(G[:,1]-G[:,0])[:,None]+u[None,:,1:]*(G[:,2]-G[:,0])[:,None]).reshape(-1,3);a=((g[:,0]-x0)/s).astype(int);l=((g[:,1]-y0)/s).astype(int);w=(g[:,0]>=x0)&(g[:,1]>=y0)&(a<nx)&(l<ny);h=w&(g[:,2]>low)&(g[:,2]<high)
    if h.any():names[d['name']]=names.get(d['name'],0)+int(h.sum())
    solid[l[h],a[h]]=True;f=w&(g[:,2]<=low)&(g[:,2]>-3);floor[l[f],a[f]]=True
dist=E(~solid)*s;np.savez(W/'IN2-army-free.npz',x0=x0,y0=y0,step=s,dist=dist.astype('<f4'))
print('y   x',x0,'to',x1,'; one letter = 2 studs; . = nearer than 4.6')
for j in range(0,ny,6):print(int(y0+j*s),''.join('#' if solid[j,i] else '.' if dist[j,i]<4.6 else ' ' for i in range(0,nx,4)))
print(len(names),'names',sorted(names.items(),key=lambda q:-q[1])[:14])
