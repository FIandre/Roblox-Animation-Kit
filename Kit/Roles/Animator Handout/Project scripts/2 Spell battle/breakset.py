# breakset.py ID : which blocks of the castle break, and when. Reads Work/ID-sites.json (every spot where a spell or a body hits stone).
# The castle is cut into masonry cells of 1.5 x 1.5 x 1.25 studs; cells join to blocks. Output: Work/ID-break.npz for fall.py and blockset.py.
from pathlib import Path
import sys,json,numpy as np
root=Path(__file__).resolve().parents[1];work=root/'Work';mapw=root.parent/'Work';id=sys.argv[1]
src=json.loads((mapw/'Map.json').read_text());M=np.memmap(mapw/'Map.bin',mode='r',dtype=np.uint8)
sites=sorted(json.loads((work/(id+'-sites.json')).read_text()),key=lambda x:x['t']);(work/(id+'-sites.json')).write_text(json.dumps(sites))   # first hit first
rng=np.random.default_rng(7)
FL=45.2;SUB=3;C=np.array([1.5,1.5,1.25]);f=C/SUB
O=np.array([-133.5,-15.,FL-1.25*8]);NC=np.array([97,82,58]);NF=NC*SUB
part=np.full(NF,-1,np.int16)                      # which castle part fills a fine voxel
parts=[a for a in src if a['kind']=='castle' and not a.get('tr') and a['a']>=.74 and a['r']<400]
hi=O+NC*C;used=[]
def cols(lo,h):
 i0=np.maximum(np.ceil((lo-O)/f-.5).astype(int),0);i1=np.minimum(np.floor((h-O)/f-.5).astype(int),NF-1);return i0,i1
floor=next(i for i,a in enumerate(parts) if a['key']=='Castle4275')
cache=work/'castle-voxels.npy';ready=cache.exists() and cache.stat().st_mtime>(mapw/'Map.bin').stat().st_mtime       # the castle itself does not change between runs
if ready:part=np.load(cache)
for pi,a in enumerate([] if ready else parts):
 v=np.ndarray((a['v'],8),np.float32,M,a['p'])[:,:3];lo,h=v.min(0),v.max(0)
 if (lo>hi).any() or (h<O).any():continue
 tri=v[np.ndarray((a['f'],3),np.uint32,M,a['p']+a['v']*32)];used.append(pi)
 i0,i1=cols(lo,h);box=a['f']==12 and len(np.unique(np.round(v,2),axis=0))==8 and all(len(np.unique(np.round(v[:,k],2)))==2 for k in range(3))
 if box:
  # thin plates still fill one voxel
  for k in range(3):
   if i1[k]<i0[k]:i0[k]=i1[k]=min(max(int((lo[k]+h[k])/2/1 if False else ((lo[k]+h[k])/2-O[k])/f[k]),0),NF[k]-1)
  part[i0[0]:i1[0]+1,i0[1]:i1[1]+1,i0[2]:i1[2]+1]=pi;continue
 if (i1>=i0).all():                               # any closed mesh: crossings above each column
  X=O[0]+(np.arange(i0[0],i1[0]+1)+.5)*f[0]+1e-4;Y=O[1]+(np.arange(i0[1],i1[1]+1)+.5)*f[1]+1.3e-4;Z=O[2]+(np.arange(i0[2],i1[2]+1)+.5)*f[2]
  odd=np.zeros((len(X),len(Y),len(Z)),bool)
  for t in tri:
   A,B,D=t;den=(B[0]-A[0])*(D[1]-A[1])-(D[0]-A[0])*(B[1]-A[1])
   if abs(den)<1e-7:continue
   x0,x1=np.searchsorted(X,[t[:,0].min(),t[:,0].max()]);y0,y1=np.searchsorted(Y,[t[:,1].min(),t[:,1].max()])
   if x1<=x0 or y1<=y0:continue
   px,py=np.meshgrid(X[x0:x1],Y[y0:y1],indexing='ij');u=((px-A[0])*(D[1]-A[1])-(D[0]-A[0])*(py-A[1]))/den;w=((B[0]-A[0])*(py-A[1])-(px-A[0])*(B[1]-A[1]))/den
   ok=(u>=0)&(w>=0)&(u+w<=1);z=A[2]+u*(B[2]-A[2])+w*(D[2]-A[2]);odd[x0:x1,y0:y1]^=ok[...,None]&(Z[None,None]<z[...,None])
  if odd.mean()<.97 or a['f']>12:s=part[i0[0]:i1[0]+1,i0[1]:i1[1]+1,i0[2]:i1[2]+1];s[odd]=pi
 # skin: also shells and thin roofs
 e=np.linalg.norm(np.stack([tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]]),axis=2).max(0)
 for t,L in zip(tri,e):
  if (t.min(0)>hi).any() or (t.max(0)<O).any():continue
  n=min(int(L/.45)+1,260);u,w=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,n+1));k=u+w<=1.0001;q=t[0]+u[k][:,None]*(t[1]-t[0])+w[k][:,None]*(t[2]-t[0]);nn=np.cross(t[1]-t[0],t[2]-t[0]);l=np.linalg.norm(nn)
  if l<1e-6:continue
  q=q-nn/l*.12;g=np.floor((q-O)/f).astype(int);g=g[((g>=0)&(g<NF)).all(1)];o=part[g[:,0],g[:,1],g[:,2]]<0;g=g[o];part[g[:,0],g[:,1],g[:,2]]=pi
# the yard is one thin plate: give it masonry below, so that a crater has a ground
i0,i1=cols(np.array([-112.4,.1,FL-9]),np.array([.4,71.9,FL-.9]));s=part[i0[0]:i1[0]+1,i0[1]:i1[1]+1,i0[2]:i1[2]+1];s[s<0]=floor
if not ready:np.save(cache,part)
R=part.reshape(NC[0],SUB,NC[1],SUB,NC[2],SUB).transpose(0,2,4,1,3,5).reshape(*NC,27);fill=(R>=0).sum(3);occ=fill>=3
# tight box and leading part of every cell
fx=np.stack(np.meshgrid(*[np.arange(3)]*3,indexing='ij'),-1).reshape(27,3)
Lo=np.zeros((*NC,3),np.float32);Hi=np.ones((*NC,3),np.float32)*3
sol=R>=0
for k in range(3):
 c=fx[:,k];Lo[...,k]=np.where(sol,c,9).min(3);Hi[...,k]=np.where(sol,c,-9).max(3)+1
lead=np.where(occ,R.max(3),-1)
cent=np.stack(np.meshgrid(*[O[k]+(np.arange(NC[k])+.5)*C[k] for k in range(3)],indexing='ij'),-1)
T=np.full(NC,1e9);who=np.full(NC,-1,np.int32);loose=np.zeros(NC,bool)
noise=rng.random(NC)
gj=work/(id+'-golem.json');keepout=np.zeros(NC,bool);born=1e9          # the golem never breaks the stone it stands on
if gj.exists():
 gj=json.loads(gj.read_text());born=gj['wake']
 for x,y in gj['stand']:keepout|=(np.abs(cent[...,0]-x)<2.7)&(np.abs(cent[...,1]-y)<2.7)&(cent[...,2]<FL+1)
for si,s in enumerate(sites):
 p,n,d=(np.array(s[k],float) for k in 'pnd');n/=np.linalg.norm(n);rad=s['rad'];kind=s['kind'];q=cent-p
 dep=-(q@n);lat=np.linalg.norm(q+dep[...,None]*n,axis=3);keep=keepout;free=occ&(T>1e8)&~keep
 if kind=='wave':
  lo,h=np.array(s['lo']),np.array(s['hi']);inb=((cent>lo)&(cent<h)).all(3)&free;g=np.floor(q/np.array([4.5,4.5,3.75])).astype(int);ch=np.sin(g[...,0]*12.9+g[...,1]*78.2+g[...,2]*37.7+si)*43758.5;ch-=np.floor(ch)
  top=np.zeros(NC,bool);above=np.cumsum(occ[:,:,::-1],axis=2)[:,:,::-1];top=above<=s.get('deep',5)
  sel=inb&top&(ch<s['share']);T[sel]=s['t']+np.linalg.norm(q,axis=3)[sel]/170+noise[sel]*.04;who[sel]=si;continue
 if kind=='stomp':                                  # a heavy step: the slabs around the foot jump up, the foot stands on whole stone
  sel=free&(dep>-1)&(dep<1.4)&(lat>2.7)&(lat<rad)&(noise<.62-.09*(lat-2.7));T[sel]=s['t']+.012*lat[sel]+.03*noise[sel];who[sel]=si;continue
 flat=n[2]>.6
 if kind=='shot':a,b=(rad*1.35,rad*.95) if flat else (rad*1.55,rad*1.2)
 elif kind=='bolt':a,b=rad*1.2,2.4
 elif kind=='fall':a,b=rad*1.0,2.6
 else:a,b=rad,s.get('deep',rad*.8)
 e=(lat/a)**2+(np.maximum(dep,0)/b)**2;near=(dep>-a*.9)&free
 sel=near&(e<1-.42*(noise-.3));T[sel]=s['t']+(.05*e+.03*noise)[sel];who[sel]=si
 free=occ&(T>1e8)&~keep;ring=free&(dep>-a)&(e<1.75)&(noise<(.30 if flat else .42))&(dep<b*.6)
 T[ring]=s['t']+.12+rng.random(ring.sum())*(.35 if flat else .9);who[ring]=si;loose[ring]=True
 if not flat:                                      # what hangs above the hole follows
  free=occ&(T>1e8);up=q[...,2];side=np.linalg.norm(np.cross(n,[0,0,1]));lx=np.abs(q@np.cross(n,[0,0,1]))/max(side,.01);H=a*1.75
  fallen=free&(up>0)&(up<H)&(lx<a*.95*(1-up/H*.75))&(dep<b*.95)&(dep>-3)&(noise<.86);T[fallen]=s['t']+.16+.085*up[fallen]+.12*noise[fallen];who[fallen]=si;loose[fallen]=True
# join cells to blocks: same site, nearly the same moment
idx=np.argwhere(T<1e8);order=np.lexsort((idx[:,0]+idx[:,1]*.37,idx[:,2]));done=np.zeros(NC,bool)
def join(idx,test,horizontal):
 out=[];done=np.zeros(NC,bool)
 for i in idx[rng.permutation(len(idx))]:
  i=tuple(i)
  if done[i]:continue
  s=horizontal(i);r=rng.random();shape=[(1,1,1)]
  if r<.80:shape=[(2,1,1),(1,2,1)] if s==2 else [(2,1,1)] if s==1 else [(1,2,1)]
  if r<.26:shape=[(2,2,1)]+shape if s==2 else [(3,1,1),(2,1,1)] if s==1 else [(1,3,1),(1,2,1)]
  if len(shape)==2 and s==2 and r>.5:shape=shape[::-1]
  for sh in shape+[(1,1,1)]:
   e=tuple(i[k]+sh[k] for k in range(3))
   if any(e[k]>NC[k] for k in range(3)):continue
   sl=tuple(slice(i[k],e[k]) for k in range(3))
   if not done[sl].any() and test(i,sl):done[sl]=True;out.append((*i,*sh));break
 return np.array(out,int)
def wall(i):
 s=sites[who[i]] if who[i]>=0 else None
 if s is None:return 2
 n=np.abs(s['n']);return 2 if n[2]>.6 or s['kind']=='wave' else 1 if n[1]>n[0] else 0
B=join(idx,lambda i,sl:(who[sl]==who[i]).all() and (np.abs(T[sl]-T[i])<.25).all() and (lead[sl]==lead[i]).all(),wall)
for b in B:
 sl=tuple(slice(b[k],b[k]+b[k+3]) for k in range(3));T[sl]=T[sl].min()
broke=T<1e8;solid=occ&~broke
edge=np.zeros(NC,bool)
for k in range(3):
 for g in (-1,1):
  r=np.roll(broke,g,axis=k);ed=[slice(None)]*3;ed[k]=0 if g==1 else -1;r[tuple(ed)]=False;edge|=r
line=solid&edge;L=join(np.argwhere(line),lambda i,sl:line[sl].all() and (lead[sl]==lead[i]).all(),lambda i:int(rng.integers(0,3)))
def boxes(B):
 lo=np.empty((len(B),3));h=np.empty((len(B),3));p=np.empty(len(B),int)
 for j,b in enumerate(B):
  sl=tuple(slice(b[k],b[k]+b[k+3]) for k in range(3));g=np.stack(np.meshgrid(*[np.arange(b[k],b[k]+b[k+3]) for k in range(3)],indexing='ij'),-1);o=occ[sl]
  lo[j]=(O+(g+Lo[sl]/3)*C)[o].min(0);h[j]=(O+(g+Hi[sl]/3)*C)[o].max(0);p[j]=lead[tuple(b[:3])]
 return lo,h,p
bl,bh,bp=boxes(B);ll,lh,lp=boxes(L);bt=np.array([T[tuple(b[:3])] for b in B]);bw=np.array([who[tuple(b[:3])] for b in B]);bo=np.array([loose[tuple(b[:3])] for b in B])
keys=[a['key'] for a in parts]
np.savez(work/(id+'-break.npz'),O=O,C=C,NC=NC,T=T.astype('f4'),solid=solid,Lo=Lo,Hi=Hi,bl=bl,bh=bh,bp=bp,bt=bt,bw=bw,bo=bo,ll=ll,lh=lh,lp=lp,tex=np.array([a['t'] or 'none' for a in parts]),kd=np.array([a['kd'] for a in parts]),keys=np.array(keys))
print(id,'cells',int(broke.sum()),'blocks',len(B),'inner blocks',len(L));
for i,s in enumerate(sites):print(' ',s['kind'],'t %.2f'%s['t'],np.round(s['p'],0).tolist(),'blocks',int((bw==i).sum()),'loose',int(((bw==i)&bo).sum()))
