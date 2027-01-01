# breakmap.py ID : breakset.py for the whole map: castle, walls, towers, houses, gates and market. Which blocks break, and when.
# Reads Work/ID-sites.json. Same cells (1.5 x 1.5 x 1.25 studs) and the same output Work/ID-break.npz; every site only looks at its own surroundings.
from pathlib import Path
import sys,json,time,numpy as np
from multiprocessing import Pool
root=Path(__file__).resolve().parents[1];work=root/'Work';mapw=root.parent/'Work';id=sys.argv[1];t0=time.time()
FL=45.2;SUB=3;C=np.array([1.5,1.5,1.25]);f=C/SUB
O=np.array([-270.,-40.5,-7.3]);NC=np.array([342,192,90]);NF=NC*SUB;hi=O+NC*C        # layers meet the yard floor (45.2) as before
src=json.loads((mapw/'Map.json').read_text());parts=[]
for a in src:
 if a['kind']=='castle' and not a.get('tr') and a['a']>=.74 and a['r']<400:parts.append(dict(a,at=None))
 if a.get('tr') and a['key'][:6]=='Tree00' and a['a']>=.74:
  for q in a['tr']:parts.append(dict(a,at=q[:12],kd=q[12:15],tr=None))
def cols(lo,h):
 i0=np.maximum(np.ceil((lo-O)/f-.5).astype(int),0);i1=np.minimum(np.floor((h-O)/f-.5).astype(int),NF-1);return i0,i1
def flat(g):return (g[:,0].astype(np.int64)*NF[1]+g[:,1])*NF[2]+g[:,2]
def voxel(js):                                    # solid voxels and skin voxels of some parts
 M=np.memmap(mapw/'Map.bin',mode='r',dtype=np.uint8);res=[]
 for pi in js:
  a=parts[pi];v=np.array(np.ndarray((a['v'],8),np.float32,M,a['p'])[:,:3],dtype=np.float64)
  if a['at']:m=np.array(a['at']).reshape(3,4);v=v@m[:,:3].T+m[:,3]
  lo,h=v.min(0),v.max(0)
  if (lo>hi).any() or (h<O).any() or (h-lo).max()>420:continue
  tri=v[np.ndarray((a['f'],3),np.uint32,M,a['p']+a['v']*32)];i0,i1=cols(lo,h);sol=skin=None
  box=a['f']==12 and len(np.unique(np.round(v,2),axis=0))==8 and all(len(np.unique(np.round(v[:,k],2)))==2 for k in range(3))
  if box:
   for k in range(3):
    if i1[k]<i0[k]:i0[k]=i1[k]=min(max(int(((lo[k]+h[k])/2-O[k])/f[k]),0),NF[k]-1)
   res.append((pi,1,i0,i1,None));continue
  if (i1>=i0).all():
   X=O[0]+(np.arange(i0[0],i1[0]+1)+.5)*f[0]+1e-4;Y=O[1]+(np.arange(i0[1],i1[1]+1)+.5)*f[1]+1.3e-4;Z=O[2]+(np.arange(i0[2],i1[2]+1)+.5)*f[2]
   odd=np.zeros((len(X),len(Y),len(Z)),bool)
   for A,B,D in tri:
    den=(B[0]-A[0])*(D[1]-A[1])-(D[0]-A[0])*(B[1]-A[1])
    if abs(den)<1e-7:continue
    x0,x1=np.searchsorted(X,[min(A[0],B[0],D[0]),max(A[0],B[0],D[0])]);y0,y1=np.searchsorted(Y,[min(A[1],B[1],D[1]),max(A[1],B[1],D[1])])
    if x1<=x0 or y1<=y0:continue
    px,py=X[x0:x1,None],Y[None,y0:y1];u=((px-A[0])*(D[1]-A[1])-(D[0]-A[0])*(py-A[1]))/den;w=((B[0]-A[0])*(py-A[1])-(px-A[0])*(B[1]-A[1]))/den
    ok=(u>=0)&(w>=0)&(u+w<=1);z=A[2]+u*(B[2]-A[2])+w*(D[2]-A[2]);odd[x0:x1,y0:y1]^=ok[...,None]&(Z[None,None]<z[...,None])
   if odd.any() and (odd.mean()<.97 or a['f']>12):res.append((pi,2,i0,i1,np.packbits(odd)))
  g_=[]
  e=np.linalg.norm(np.stack([tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]]),axis=2).max(0)
  for t,L in zip(tri,e):
   if (t.min(0)>hi).any() or (t.max(0)<O).any():continue
   n=min(int(L/.45)+1,260);u,w=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,n+1));k=u+w<=1.0001;q=t[0]+u[k][:,None]*(t[1]-t[0])+w[k][:,None]*(t[2]-t[0]);nn=np.cross(t[1]-t[0],t[2]-t[0]);l=np.linalg.norm(nn)
   if l<1e-6:continue
   g=np.floor((q-nn/l*.12-O)/f).astype(int);g=g[((g>=0)&(g<NF)).all(1)]
   if len(g):g_.append(np.unique(flat(g)))
  if g_:res.append((pi,3,None,None,np.unique(np.concatenate(g_))))
 return res
def boxsel(x0,x1):                                # cells of a box in studs
 a=np.clip(np.floor((np.array(x0)-O)/C).astype(int),0,NC);b=np.clip(np.ceil((np.array(x1)-O)/C).astype(int),0,NC);return tuple(slice(i,j) for i,j in zip(a,b))
def main():
 cache=work/'map-voxels.npy'
 if cache.exists() and cache.stat().st_mtime>(mapw/'Map.bin').stat().st_mtime:part=np.load(cache)
 else:
  part=np.full(NF,-1,np.int16);order=np.argsort([-a['f'] for a in parts]);lots=[order[i::60].tolist() for i in range(60)]
  with Pool(9) as p:res=[x for r in p.imap_unordered(voxel,lots) for x in r]
  res.sort(key=lambda x:(x[1]==3,x[0]))
  for pi,kind,i0,i1,d in res:
   if kind==3:
    o=part.reshape(-1);d=d[o[d]<0];o[d]=pi;continue
   s=part[i0[0]:i1[0]+1,i0[1]:i1[1]+1,i0[2]:i1[2]+1]
   if kind==1:s[...]=pi
   else:s[np.unpackbits(d,count=s.size).reshape(s.shape).astype(bool)]=pi
  # thin floors get masonry below, so that a crater has a ground: the yard, then the plates of town and streets
  key={a['key']:i for i,a in enumerate(parts)}
  i0,i1=cols(np.array([-112.4,.1,FL-9]),np.array([.4,71.9,FL-.9]));s=part[i0[0]:i1[0]+1,i0[1]:i1[1]+1,i0[2]:i1[2]+1];s[s<0]=key['Castle4275']
  i0,i1=cols(np.array([-269,5.,O[2]]),np.array([242,246.,1.3]));s=part[i0[0]:i1[0]+1,i0[1]:i1[1]+1,i0[2]:i1[2]+1];near=np.where(s>=0,s,-1).max(2);near[near<0]=key['Castle4317']
  s[:]=np.where(s<0,near[...,None],s);np.save(cache,part)
 print('voxels',round(time.time()-t0,1),'s, parts',len(np.unique(part))-1,flush=True)
 R=part.reshape(NC[0],SUB,NC[1],SUB,NC[2],SUB).transpose(0,2,4,1,3,5).reshape(*NC,27);del part
 sol=R>=0;occ=sol.sum(3)>=3
 fx=np.stack(np.meshgrid(*[np.arange(3)]*3,indexing='ij'),-1).reshape(27,3);Lo=np.zeros((*NC,3),np.int8);Hi=np.full((*NC,3),3,np.int8)
 for k in range(3):c=fx[:,k].astype(np.int8);Lo[...,k]=np.where(sol,c,9).min(3);Hi[...,k]=np.where(sol,c,-9).max(3)+1
 lead=np.where(occ,R.max(3),-1);del R,sol
 rng=np.random.default_rng(7);T=np.full(NC,1e9);who=np.full(NC,-1,np.int32);loose=np.zeros(NC,bool);noise=rng.random(NC);ax=[O[k]+(np.arange(NC[k])+.5)*C[k] for k in range(3)]
 def cen(sl):return np.stack(np.meshgrid(*[ax[k][sl[k]] for k in range(3)],indexing='ij'),-1)
 sites=sorted(json.loads((work/(id+'-sites.json')).read_text()),key=lambda x:x['t']);(work/(id+'-sites.json')).write_text(json.dumps(sites))
 keep=np.zeros(NC,bool);tall=json.loads((work/(id+'-tall.json')).read_text())
 spots=[(x,y,z,6.5) for x,y,z in tall.get('keep',[])]
 gj=work/(id+'-golem.json')
 if gj.exists():spots+=[(x,y,FL,2.7) for x,y in json.loads(gj.read_text())['stand']]
 for x,y,z,r_ in spots:sl=boxsel((x-r_,y-r_,z-8),(x+r_,y+r_,z+1));keep[sl]=True
 above=np.cumsum(occ[:,:,::-1],axis=2,dtype=np.int16)[:,:,::-1]
 for si,s in enumerate(sites):
  p,n,d=(np.array(s[k],float) for k in 'pnd');n/=np.linalg.norm(n);rad=s['rad'];kind=s['kind']
  if kind=='wave':
   sl=boxsel(s['lo'],s['hi']);cc=cen(sl);q=cc-p;D=np.linalg.norm(q,axis=3);free=occ[sl]&(T[sl]>1e8)&~keep[sl]
   g=np.floor(q/np.array([4.5,4.5,3.75])).astype(int);ch=np.sin(g[...,0]*12.9+g[...,1]*78.2+g[...,2]*37.7+si)*43758.5;ch-=np.floor(ch)
   if s.get('map'):
    # tops of everything that stands crumble, most near the blast; flat ground only cracks here and there
    yard=(cc[...,0]>-113)&(cc[...,0]<1)&(cc[...,1]>0)&(cc[...,1]<72);ground=np.where(yard,46.4,2.4);stands=cc[...,2]>ground;share=np.where(stands,s['share']*np.interp(D,[60,140,300],[1.25,1.,.72]),.045);deep=np.where(stands,s['deep'],2)
   else:share,deep=s['share'],s.get('deep',5)
   sel=free&(above[sl]<=deep)&(ch<share);a_=T[sl];a_[sel]=s['t']+D[sel]/170+noise[sl][sel]*.04;w_=who[sl];w_[sel]=si;continue
  R_=rad*3.2+4;sl=boxsel(p-R_,p+R_);cc=cen(sl);q=cc-p;dep=-(q@n);lat=np.linalg.norm(q+dep[...,None]*n,axis=3);o=occ[sl];Tl=T[sl];wl=who[sl];ll=loose[sl];kp=keep[sl];ns=noise[sl];free=o&(Tl>1e8)&~kp
  if kind=='stomp':
   sel=free&(dep>-1)&(dep<1.4)&(lat>2.7)&(lat<rad)&(ns<.62-.09*(lat-2.7));Tl[sel]=s['t']+.012*lat[sel]+.03*ns[sel];wl[sel]=si;continue
  up_=n[2]>.6
  if kind=='shot':a,b=(rad*1.35,rad*.95) if up_ else (rad*1.55,rad*1.2)
  elif kind=='bolt':a,b=rad*1.2,s.get('deep',2.4)
  elif kind=='fall':a,b=rad*1.0,2.6
  else:a,b=rad,s.get('deep',rad*.8)
  e=(lat/a)**2+(np.maximum(dep,0)/b)**2;near=(dep>-a*.9)&free
  sel=near&(e<1-.42*(ns-.3));Tl[sel]=s['t']+(.05*e+.03*ns)[sel];wl[sel]=si
  free=o&(Tl>1e8)&~kp;ring=free&(dep>-a)&(e<1.75)&(ns<(.30 if up_ else .42))&(dep<b*.6)
  Tl[ring]=s['t']+.12+rng.random(ring.sum())*(.35 if up_ else .9);wl[ring]=si;ll[ring]=True
  if not up_:
   free=o&(Tl>1e8);up=q[...,2];side=np.linalg.norm(np.cross(n,[0,0,1]));lx=np.abs(q@np.cross(n,[0,0,1]))/max(side,.01);H=a*1.75
   fallen=free&(up>0)&(up<H)&(lx<a*.95*(1-up/H*.75))&(dep<b*.95)&(dep>-3)&(ns<.86);Tl[fallen]=s['t']+.16+.085*up[fallen]+.12*ns[fallen];wl[fallen]=si;ll[fallen]=True
 print('sites',len(sites),round(time.time()-t0,1),'s, cells',int((T<1e8).sum()),flush=True)
 tx=np.unique([a['t'] or 'none' for a in parts],return_inverse=True)[1].astype(np.int16);look=np.where(lead>=0,tx[lead],-1)      # blocks of one texture
 def join(idx,test,horizontal):
  out=[];done=np.zeros(NC,bool)
  od=rng.permutation(len(idx))
  if test is same:                                 # the chunks of the last clash are packed from their low corner
   lt=np.array([bool(s.get('map') or s.get('big')) for s in sites])[who[tuple(idx.T)]];od=np.r_[od[~lt[od]],np.flatnonzero(lt)]
  for i in idx[od]:
   i=tuple(i)
   if done[i]:continue
   s=horizontal(i);r=rng.random();shape=[(1,1,1)]
   if r<.80:shape=[(2,1,1),(1,2,1)] if s==2 else [(2,1,1)] if s==1 else [(1,2,1)]
   if r<.26:shape=[(2,2,1)]+shape if s==2 else [(3,1,1),(2,1,1)] if s==1 else [(1,3,1),(1,2,1)]
   if len(shape)==2 and s==2 and r>.5:shape=shape[::-1]
   if test is same and who[i]>=0:
    k_=sites[who[i]];late=k_.get('big') or k_.get('map')
    if late:shape=[(3,3,2),(3,2,3),(2,3,3),(3,2,2),(2,3,2),(2,2,3),(2,2,2)][int(r*50)%5:]+[(2,2,1),(2,1,2),(1,2,2),(2,1,1),(1,2,1),(1,1,2)]
    elif k_['kind'] in('crush','bolt','shot','punch') and r<.72:shape=[(2,2,1),(2,1,2),(1,2,2),(2,2,2)][int(r*40)%4:][:2]+[(2,2,1),(2,1,1),(1,2,1),(1,1,2)]
   elif r<.55:shape=[(2,2,1),(2,1,2),(1,2,2)][int(r*30)%3:]+shape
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
 def same(i,sl):
  k_=sites[who[i]];late=k_.get('map') or k_.get('big');o=occ[sl];w_=who[sl]
  if late:n_=o.sum();return bool(n_*2>=o.size and (w_[o]==who[i]).all() and (np.abs(T[sl][o]-T[i])<.6).all())
  return bool((w_==who[i]).all() and (np.abs(T[sl]-T[i])<.3).all() and (look[sl]==look[i]).all())
 B=join(np.argwhere(T<1e8),same,wall)
 for b in B:
  sl=tuple(slice(b[k],b[k]+b[k+3]) for k in range(3));T[sl]=np.where(T[sl]<1e8,T[sl].min(),T[sl])
 broke=T<1e8;solid=occ&~broke;edge=np.zeros(NC,bool)
 for k in range(3):
  for g in (-1,1):
   r=np.roll(broke,g,axis=k);ed=[slice(None)]*3;ed[k]=0 if g==1 else -1;r[tuple(ed)]=False;edge|=r
 line=solid&edge;L=join(np.argwhere(line),lambda i,sl:line[sl].all() and (look[sl]==look[i]).all(),lambda i:int(rng.integers(0,3)))
 def boxes(B):
  lo=np.empty((len(B),3));h=np.empty((len(B),3));p=np.empty(len(B),int)
  for j,b in enumerate(B):
   sl=tuple(slice(b[k],b[k]+b[k+3]) for k in range(3));g=np.stack(np.meshgrid(*[np.arange(b[k],b[k]+b[k+3]) for k in range(3)],indexing='ij'),-1);o=occ[sl]
   lo[j]=(O+(g+Lo[sl]/3)*C)[o].min(0);h[j]=(O+(g+Hi[sl]/3)*C)[o].max(0);p[j]=lead[tuple(b[:3])]
  return lo,h,p
 bl,bh,bp=boxes(B);ll,lh,lp=boxes(L);bt=np.array([T[tuple(b[:3])] for b in B]);bw=np.array([who[tuple(b[:3])] for b in B]);bo=np.array([loose[tuple(b[:3])] for b in B])
 np.savez(work/(id+'-break.npz'),O=O,C=C,NC=NC,T=T.astype('f4'),solid=solid,Lo=Lo,Hi=Hi,bl=bl,bh=bh,bp=bp,bt=bt,bw=bw,bo=bo,ll=ll,lh=lh,lp=lp,tex=np.array([a['t'] or 'none' for a in parts]),kd=np.array([a['kd'] for a in parts]),keys=np.array([a['key'] for a in parts]))
 print(id,'cells',int(broke.sum()),'blocks',len(B),'inner blocks',len(L),'share of all stone above ground',round(float(broke[:,:,8:].sum()/occ[:,:,8:].sum()),3),round(time.time()-t0,1),'s')
 k=np.array([s['kind'] for s in sites])[bw]
 print({q:int((k==q).sum()) for q in np.unique(k)});mx=(bl+bh)/2
 late=np.array([bool(s.get('map') or s.get('big')) for s in sites])[bw];print('before the last clash',int((~late).sum()),'at the last clash',int(late.sum()))
 print('blocks by part of the map (x bands -270,-165,-88,-30,45,242; south | north of y 115)',[[int(((mx[:,0]>=a)&(mx[:,0]<b)&((mx[:,1]<115)==u)).sum()) for a,b in zip([-270,-165,-88,-30,45],[-165,-88,-30,45,242])] for u in (True,False)])
if __name__=='__main__':main()
