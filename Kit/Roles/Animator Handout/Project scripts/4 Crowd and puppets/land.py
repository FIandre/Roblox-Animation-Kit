# Heights and lines of sight in Windmere, from the triangles the last introduction saved (Blender axes). Studio axes in and out.
import numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work';Z=np.load(W.parents[1]/'Introduction/Work/land.npz')
S=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1).astype(np.float32)
V=S(Z['v']);I=Z['i'];w=Z['w'];V2=S(Z['v2']);I2=Z['i2'];w2=Z['w2']
A,B,C=V[I[:,0]],V[I[:,1]],V[I[:,2]];lo=np.minimum(np.minimum(A,B),C);hi=np.maximum(np.maximum(A,B),C)
def under(x,z,top=1e9,every=False):
 """height of the highest surface below top at x,z"""
 k=np.nonzero((lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,2]<=z)&(hi[:,2]>=z)&(lo[:,1]<=top))[0];a,b,c=A[k],B[k],C[k]
 d=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]);ok=np.abs(d)>1e-9;d=np.where(ok,d,1)
 u=((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(z-c[:,2]))/d;v=((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(z-c[:,2]))/d;t=1-u-v
 ok&=(u>-1e-4)&(v>-1e-4)&(t>-1e-4);y=u*a[:,1]+v*b[:,1]+t*c[:,1];ok&=y<=top
 if every:return sorted({round(float(q),2) for q in y[ok]},reverse=True)
 return float(y[ok].max()) if ok.any() else 0.
class Near:
 """triangles close to a set of points, for many rays"""
 def __init__(s,P,r=60,soft=True):
  P=np.asarray(P);cell=set()
  for p in P[::3]:
   x,z=int(p[0]//20),int(p[2]//20);n=int(r//20)+1;cell|={(x+i)*10000+z+j for i in range(-n,n+1) for j in range(-n,n+1)}
  c=((lo[:,0]+hi[:,0])/40).astype(int);key=np.floor((lo[:,0]+hi[:,0])/40).astype(int)*10000+np.floor((lo[:,2]+hi[:,2])/40).astype(int);big=(hi-lo).max(1)>20
  k=np.isin(key,list(cell))|big;s.a,s.b,s.c,s.w=A[k],B[k],C[k],w[k]
  if soft:
   a,b,c=V2[I2[:,0]],V2[I2[:,1]],V2[I2[:,2]];key=np.floor(a[:,0]/20).astype(int)*10000+np.floor(a[:,2]/20).astype(int);k=np.isin(key,list(cell));s.a=np.concatenate([s.a,a[k]]);s.b=np.concatenate([s.b,b[k]]);s.c=np.concatenate([s.c,c[k]]);s.w=np.concatenate([s.w,w2[k]])
  s.lo=np.minimum(np.minimum(s.a,s.b),s.c);s.hi=np.maximum(np.maximum(s.a,s.b),s.c)
 def ray(s,o,e,cut=.2):
  """first thing between o and e: (distance, part) or None"""
  o=np.asarray(o,float);e=np.asarray(e,float);l=np.linalg.norm(e-o);d=(e-o)/l;m,M=np.minimum(o,e),np.maximum(o,e)
  k=np.nonzero(((s.lo<=M)&(s.hi>=m)).all(1))[0];a=s.a[k];p=s.b[k]-a;q=s.c[k]-a;h=np.cross(d,q);f=(p*h).sum(1);ok=np.abs(f)>1e-9;f=np.where(ok,f,1);r=o-a;u=(r*h).sum(1)/f;g=np.cross(r,p);v=(g@d)/f;t=(q*g).sum(1)/f
  ok&=(u>=0)&(v>=0)&(u+v<=1)&(t>.02)&(t<l-cut)
  if not ok.any():return None
  j=np.argmin(np.where(ok,t,1e9));return float(t[j]),int(s.w[k[j]])
if __name__=='__main__':
 # top height map, one cell per stud, for planning and for the flights
 X0,Z0,NX,NZ=-300,-460,600,760;H=np.full((NZ,NX),-9.,np.float32)
 k=(hi[:,0]>X0)&(lo[:,0]<X0+NX)&(hi[:,2]>Z0)&(lo[:,2]<Z0+NZ);a,b,c=A[k],B[k],C[k];n=np.ceil((np.maximum(hi[k]-lo[k],0)[:,[0,2]]).max(1)*1.5).astype(int).clip(1,900)
 for m in np.unique(n):
  j=np.nonzero(n==m)[0];g=np.arange(m+1)/m;u,v=np.meshgrid(g,g);q=u+v<=1.0001;u,v=u[q],v[q]
  for s in range(0,len(j),max(1,4000000//len(u))):
   i=j[s:s+max(1,4000000//len(u))];p=a[i][:,None]*(1-u-v)[None,:,None]+b[i][:,None]*u[None,:,None]+c[i][:,None]*v[None,:,None];p=p.reshape(-1,3)
   x=np.floor(p[:,0]-X0).astype(int);z=np.floor(p[:,2]-Z0).astype(int);o=(x>=0)&(x<NX)&(z>=0)&(z<NZ);np.maximum.at(H,(z[o],x[o]),p[o,1])
 np.savez_compressed(W/'top.npz',H=H,x0=X0,z0=Z0)
 for x,z in ((0,0),(0,6),(0,12),(0,16),(0,20),(0,34),(30,30),(-30,30),(0,80),(0,-44),(0,-64),(0,-82),(0,-100),(0,-140),(0,-183),(-9,-205),(-9,-212)):print((x,z),under(x,z,every=True)[:6])
 for n,(x,z) in {'mid tower':(-9,-238),'left spire':(-51,-225),'right spire':(36,-225),'nave':(-9,-280),'front':(-9,-218)}.items():print(n,under(x,z,every=True)[:5])
