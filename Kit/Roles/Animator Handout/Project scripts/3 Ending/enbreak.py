# enbreak.py : what the ending breaks. Only stone that still stands when the fight is over. SP4's files are read, never written.
#  -> Work/EN1-break.npz  new vanish times, new loose blocks, new inner blocks
import json,sys,time
from pathlib import Path
import numpy as np
t0=time.time();W=Path(__file__).resolve().parents[1]/'Work'
d=np.load(W/'SP4-break.npz');O,C,NC,solid,Lo,Hi=(d[k] for k in ('O','C','NC','solid','Lo','Hi'));NC=tuple(int(q) for q in NC);T=d['T'].copy();C0=52.9
S=json.loads((W/'EN1-sites.json').read_text());rng=np.random.default_rng(21);ns=rng.random(NC).astype('f4')
stand0=(solid|(T>C0))&(Hi>Lo).all(3);stand=stand0&(T>1e8);new=np.full(NC,1e9,'f4');why=np.full(NC,-1,np.int16);loose=np.zeros(NC,bool)
ij=np.indices(NC).transpose(1,2,3,0);cc=O+(ij+.5)*C
# feet and staff points that must keep their floor: (x,y,radius,until)
KEEP=[(-46.1,16.9,1.7),(-61.8,3.7,2.4),(-58.3,6.7,2.0),(-37.6,24.2,3.2),(-43.4,19.6,3.4),(-47.6,11.9,.9)]
keep=np.zeros(NC,bool)
for x,y,r in KEEP:keep|=((cc[...,0]-x)**2+(cc[...,1]-y)**2<r*r)&(cc[...,2]<45.3)
def put(m,t,i,l=False):
 m=m&stand&~keep&(new>1e8);new[m]=(t[m] if isinstance(t,np.ndarray) else t);why[m]=i;loose[m]=l;return int(m.sum())
for i,s in enumerate(S):
 p=np.array(s['p'],float);n=np.array(s['n'],float);n/=np.linalg.norm(n);t=s['t'];q=cc-p;dep=-(q@n);lat=np.linalg.norm(q+dep[...,None]*n,axis=-1)
 if s['kind']=='trench':
  e_=np.array(s['to'],float);v=(e_-p)[:2];L=np.linalg.norm(v);v/=L;al=q[...,:2]@v;si=np.abs(q[...,0]*-v[1]+q[...,1]*v[0]);w=1.6+1.7*np.clip(al/L,0,1)
  dz=45.2-cc[...,2];a=(al>-1)&(al<L+2)&(si<w*(.75+.5*ns))&(dz<1.3+1.2*np.clip(al/L,0,1))&(dz>-6);k=put(a,t+.004*al.astype('f4')+.03*ns,i);print('trench cells',k);continue
 r=s['rad'];deep=s.get('deep',.8*r);e=(lat/r)**2+(np.maximum(dep,0)/deep)**2
 a=(dep>-r*.8)&(e<1-.42*(ns-.3));k=put(a,(t+.05*e+.03*ns).astype('f4'),i)
 up=n[2]>.6;ring=(dep>-r*.8)&(e<1.6)&(ns<(.26 if up else .38))&(dep<deep*.6);k2=put(ring,(t+.12+.45*rng.random(NC)).astype('f4'),i,True) if r>2 else 0
 # stone above the hole comes down
 k3=0
 if r>5:
  H=1.75*r;ab=(np.hypot(q[...,0],q[...,1])<r*.95)&(q[...,2]>0)&(q[...,2]<H)&(ns<.96);k3=put(ab,(t+.16+.085*np.maximum(q[...,2],0)+.12*ns).astype('f4'),i,True)
 print(s['kind'],'rad',r,'cells',k,'ring',k2,'above',k3)
# nothing may hang: standing cells that lost every way down to the ground fall too
ground=np.zeros(NC,bool);st=stand0&(new>1e8);bad=np.zeros(NC,bool)
bx=[slice(max(0,int((lo-O[a])/C[a])),min(NC[a],int((hi-O[a])/C[a])+1)) for a,(lo,hi) in enumerate(((-110,-10),(-45,60),(-7,95)))];sub=tuple(bx);X=st[sub];before=stand0[sub]
def reach(m):
 r=np.zeros_like(m);r[:,:,0]=m[:,:,0];r[0]|=m[0];r[-1]|=m[-1];r[:,0]|=m[:,0];r[:,-1]|=m[:,-1]
 while 1:
  g=r.copy()
  for a in range(3):
   for s_ in(1,-1):
    k=np.roll(r,s_,a);z=[slice(None)]*3;z[a]=0 if s_>0 else -1;k[tuple(z)]=False;g|=k
  g&=m
  if (g==r).all():return r
  r=g
hang=X&~reach(X)&reach(before)
if hang.any():
 idx=np.argwhere(hang)+[b.start for b in bx];p=cc[tuple(idx.T)];P=np.array([s['p'] for s in S]);j=np.argmin(np.linalg.norm(p[:,None]-P[None],axis=2)+np.array([20 if s['rad']<5 else 0 for s in S]),1)
 for c_,s_ in zip(idx,j):
  c_=tuple(c_)
  if stand[c_]:new[c_]=S[s_]['t']+.35+.03*(c_[2]%20)+.2*ns[c_];why[c_]=s_;loose[c_]=True
print('hanging cells sent down',int(hang.sum()))
# ---- blocks: cells of one site and nearly one moment, packed like the fight's
gone=np.argwhere(new<1e8);sel=new<1e8;tex=d['tex'];kd=d['kd']
part=np.full(len(gone),-1);la=d['ll'];lb=d['lh'];lp=d['lp'];mid=(la+lb)/2;pc=cc[tuple(gone.T)];
near=np.flatnonzero((mid[:,0]>-112)&(mid[:,0]<-5)&(mid[:,1]>-50)&(mid[:,1]<65));bm=(d['bl']+d['bh'])/2;nb=np.flatnonzero((bm[:,0]>-112)&(bm[:,0]<-5)&(bm[:,1]>-50)&(bm[:,1]<65))
SP_=np.r_[mid[near],bm[nb]];SQ=np.r_[lp[near],d['bp'][nb]]
for a in range(0,len(gone),400):
 q=pc[a:a+400];part[a:a+400]=SQ[np.argmin(((q[:,None]-SP_[None])*np.array([1,1,1.6])).__pow__(2).sum(2),1)]
pg=np.full(NC,-1);pg[tuple(gone.T)]=part
def pack(cells,test):
 used=np.zeros(NC,bool);out=[]
 for g in cells:
  g=tuple(g)
  if used[g]:continue
  best=(1,1,1);sizes=[(2,2,2),(2,2,1),(2,1,2),(1,2,2),(2,1,1),(1,2,1),(1,1,2),(1,1,1)]
  if rng.random()<.3:sizes=[(3,2,2),(2,3,2)]+sizes
  for z in sizes:
   sl=tuple(slice(g[k],g[k]+z[k]) for k in range(3))
   if any(g[k]+z[k]>NC[k] for k in range(3)):continue
   if not used[sl].any() and test(g,sl):best=z;break
  sl=tuple(slice(g[k],g[k]+best[k]) for k in range(3));used[sl]=True;out.append((g,best))
 return out
def box(g,z):
 sl=tuple(slice(g[k],g[k]+z[k]) for k in range(3));gi=np.indices(z).reshape(3,-1).T+g;ti=tuple(gi.T);return (O+(gi+Lo[ti]/3)*C).min(0),(O+(gi+Hi[ti]/3)*C).max(0)
full=(Lo==0).all(3)&(Hi==3).all(3)
def tb(g,sl):return sel[sl].all() and (why[sl]==why[g]).all() and np.ptp(new[sl])<.3 and (loose[sl]==loose[g]).all() and full[sl].all()
bk=pack(gone[np.lexsort((gone[:,0],gone[:,1],gone[:,2]))],tb)
bl,bh=(np.array(q) for q in zip(*[box(g,z) for g,z in bk]));bt=np.array([new[tuple(slice(g[k],g[k]+z[k]) for k in range(3))].min() for g,z in bk]);bw=np.array([why[g] for g,_ in bk]);bo=np.array([loose[g] for g,_ in bk]);bp=np.array([pg[g] for g,_ in bk])
for (g,z),t in zip(bk,bt):T[tuple(slice(g[k],g[k]+z[k]) for k in range(3))]=t
# ---- stone that shows once its neighbour is gone
st=stand0&~sel;ed=np.zeros(NC,bool)
for a in range(3):
 for s_ in(1,-1):ed|=np.roll(sel,s_,a)
ed&=st&full;ci=np.argwhere(ed);q=cc[tuple(ci.T)];pp=np.full(len(ci),-1)
for a in range(0,len(ci),400):pp[a:a+400]=SQ[np.argmin(((q[a:a+400,None]-SP_[None])**2).sum(2),1)]
ll,lh,ls=[],[],[]
for c_ in ci:
 lo,hi=O+c_*C,O+(c_+1)*C;show=1e9
 for a in range(3):
  for s_ in(-1,1):
   e=list(c_);e[a]+=s_
   if not 0<=e[a]<NC[a]:continue
   e=tuple(e)
   if sel[e]:show=min(show,T[e])
   elif not (stand0[e] and full[e]):
    if s_<0:lo[a]+=.27
    else:hi[a]-=.27
 ll.append(lo);lh.append(hi);ls.append(show)
np.savez(W/'EN1-break.npz',T=T,sel=sel,stand0=stand0,bl=bl,bh=bh,bt=bt,bw=bw,bo=bo,bp=bp,ll=np.array(ll),lh=np.array(lh),ls=np.array(ls),lp=pp)
print('blocks',len(bl),'inner',len(ll),'cells',int(sel.sum()),'by site',np.bincount(bw,minlength=len(S)).tolist(),'z',float(bl[:,2].min()),float(bh[:,2].max()),round(time.time()-t0,1),'s')
