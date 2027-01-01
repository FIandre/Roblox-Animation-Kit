# landA.py : the new Mondstadt (Roblox edition, read only) as triangles in studs, Studio axes: ground heights, free sight lines.
# python landA.py -> Work/landA.npz (v,i,w,part) + Work/topA.npz.   import landA: under(x,z,top,every), Near(points,r).ray(o,e)
import json,struct,sys,numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work';GLB=Path(__file__).resolve().parents[6]/'World Builder/Mondstadt/Roblox/Mondstadt.glb';STUD=1/.28
def build():
 f=open(GLB,'rb');f.read(12);n,_=struct.unpack('<II',f.read(8));J=json.loads(f.read(n));f.read(8);B=f.read()
 ty={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};nc={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
 def acc(k):
  a=J['accessors'][k];v=J['bufferViews'][a['bufferView']];t=np.dtype(ty[a['componentType']]);c=nc[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride',0) or t.itemsize*c
  if s==t.itemsize*c:r=np.frombuffer(B,t,a['count']*c,o).reshape(-1,c)
  else:r=np.lib.stride_tricks.as_strided(np.frombuffer(B,'u1',s*(a['count']-1)+t.itemsize*c,o),(a['count'],t.itemsize*c),(s,1)).copy().view(t).reshape(-1,c)
  if a.get('normalized'):r=r.astype('f4')/np.iinfo(t).max
  return r
 def local(x):
  if 'matrix' in x:return np.array(x['matrix'],float).reshape(4,4).T
  m=np.eye(4);a,b,c,d=x.get('rotation',[0,0,0,1]);R=np.array([[1-2*(b*b+c*c),2*(a*b-c*d),2*(a*c+b*d)],[2*(a*b+c*d),1-2*(a*a+c*c),2*(b*c-a*d)],[2*(a*c-b*d),2*(b*c+a*d),1-2*(a*a+b*b)]]);m[:3,:3]=R*np.array(x.get('scale',[1,1,1]));m[:3,3]=x.get('translation',[0,0,0]);return m
 mesh={};V=[];I=[];K=[];part=[];off=0
 def walk(i,M,top):
  nonlocal off
  x=J['nodes'][i];M=M@local(x);hor=(x.get('extras') or {}).get('kind')=='horizon'
  if hor:return
  if 'mesh' in x:
   if x['mesh'] not in mesh:mesh[x['mesh']]=[(acc(p['attributes']['POSITION']).astype(float),acc(p['indices']).reshape(-1,3).astype('i4'),J['materials'][p['material']]['name']) for p in J['meshes'][x['mesh']]['primitives']]
   for v,t,mt in mesh[x['mesh']]:
    w=(v@M[:3,:3].T+M[:3,3])*STUD;V.append(w.astype('f4'));I.append(t+off);off+=len(w);part.append([x['name'],mt]);K.append(np.full(len(t),len(part)-1,'i4'))
  for c in x.get('children',[]):walk(c,M,top)
 for r in J['scenes'][0]['nodes']:walk(r,np.eye(4),r)
 V=np.concatenate(V);I=np.concatenate(I);K=np.concatenate(K);np.savez(W/'landA.npz',v=V,i=I,w=K,part=np.array([p[0]+' | '+p[1] for p in part]));print('triangles',len(I),'low',V.min(0),'high',V.max(0))
if not (W/'landA.npz').exists():build()
Z=np.load(W/'landA.npz');V=Z['v'];I=Z['i'];w=Z['w'];part=Z['part']
A,B,C=V[I[:,0]],V[I[:,1]],V[I[:,2]];lo=np.minimum(np.minimum(A,B),C);hi=np.maximum(np.maximum(A,B),C)
def under(x,z,top=1e9,every=False,name=False):
 """height of the highest surface below top at x,z"""
 k=np.nonzero((lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,2]<=z)&(hi[:,2]>=z)&(lo[:,1]<=top))[0];a,b,c=A[k],B[k],C[k]
 d=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]);ok=np.abs(d)>1e-9;d=np.where(ok,d,1)
 u=((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(z-c[:,2]))/d;v=((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(z-c[:,2]))/d;t=1-u-v
 ok&=(u>-1e-4)&(v>-1e-4)&(t>-1e-4);y=u*a[:,1]+v*b[:,1]+t*c[:,1];ok&=y<=top
 if name:return sorted({(round(float(q),2),str(part[w[j]])) for q,j in zip(y[ok],k[ok])},reverse=True)
 if every:return sorted({round(float(q),2) for q in y[ok]},reverse=True)
 return float(y[ok].max()) if ok.any() else 0.
class Near:
 """triangles close to a set of points, for many rays"""
 def __init__(s,P,r=60,skip=()):
  P=np.asarray(P,float);m,M=P.min(0)-r,P.max(0)+r;k=((lo<=M)&(hi>=m)).all(1)
  for q in skip:k&=~np.char.find(part,q)[w]>=0 if False else k
  s.a,s.b,s.c,s.w,s.lo,s.hi=A[k],B[k],C[k],w[k],lo[k],hi[k]
 def ray(s,o,e,cut=.2):
  o=np.asarray(o,float);e=np.asarray(e,float);l=np.linalg.norm(e-o);d=(e-o)/l;m,M=np.minimum(o,e),np.maximum(o,e)
  k=np.nonzero(((s.lo<=M)&(s.hi>=m)).all(1))[0];a=s.a[k];p=s.b[k]-a;q=s.c[k]-a;h=np.cross(d,q);f=(p*h).sum(1);ok=np.abs(f)>1e-9;f=np.where(ok,f,1);r=o-a;u=(r*h).sum(1)/f;g=np.cross(r,p);v=(g@d)/f;t=(q*g).sum(1)/f
  ok&=(u>=0)&(v>=0)&(u+v<=1)&(t>.02)&(t<l-cut)
  if not ok.any():return None
  j=np.argmin(np.where(ok,t,1e9));return float(t[j]),str(part[s.w[k[j]]])
if __name__=='__main__':
 X0,Z0,NX,NZ=-560,-620,1120,1560;H=np.full((NZ,NX),-9.,np.float32)
 k=(hi[:,0]>X0)&(lo[:,0]<X0+NX)&(hi[:,2]>Z0)&(lo[:,2]<Z0+NZ);a,b,c=A[k],B[k],C[k];n=np.ceil((np.maximum(hi[k]-lo[k],0)[:,[0,2]]).max(1)*1.5).astype(int).clip(1,1200)
 for m in np.unique(n):
  j=np.nonzero(n==m)[0];g=np.arange(m+1)/m;u,v=np.meshgrid(g,g);q=u+v<=1.0001;u,v=u[q],v[q]
  for s in range(0,len(j),max(1,4000000//len(u))):
   i=j[s:s+max(1,4000000//len(u))];p=a[i][:,None]*(1-u-v)[None,:,None]+b[i][:,None]*u[None,:,None]+c[i][:,None]*v[None,:,None];p=p.reshape(-1,3)
   x=np.floor(p[:,0]-X0).astype(int);z=np.floor(p[:,2]-Z0).astype(int);o=(x>=0)&(x<NX)&(z>=0)&(z<NZ);np.maximum.at(H,(z[o],x[o]),p[o,1])
 np.savez_compressed(W/'topA.npz',H=H,x0=X0,z0=Z0)
 for t,(x,z) in {'gate':(0,-330),'street n':(0,-280),'street mid':(0,-180),'street s':(0,-100),'low square':(0,-40),'fountain':(0,60),'fountain side':(0,85),'stairs':(0,110),'upper sq':(0,200),'cath front':(0,471),'nave roof':(0,620),'lake':(300,-900)}.items():print(t,(x,z),under(x,z,every=True)[:7])
 import collections
 cath=[i for i,p in enumerate(part) if str(p).startswith('M02-01')];k=np.isin(w,cath);v=np.concatenate([A[k],B[k],C[k]]);t=v[v[:,1]>v[:,1].max()-130]
 for x0 in range(-90,91,15):
  s=v[(np.abs(v[:,0]-x0)<7.5)];print('cathedral x',x0,'top',s[s[:,1].argmax()].round(1) if len(s) else None)
