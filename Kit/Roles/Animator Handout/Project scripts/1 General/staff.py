# staff.py ID : keeps the staff clear of Frieren's body. Smoothest path through free directions, closest to the intended pose.
import sys,json,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
c=Path(__file__).resolve().parents[1];id=sys.argv[1];J=json.loads((c/'Work'/(id+'.json')).read_text());raw=np.memmap(c/'Work'/(id+'.bin'),mode='r',dtype=np.uint8)
X=json.loads((c/'Work'/(id+'-time.json')).read_text());N=len(J['frames'])
n=700;i=np.arange(n)+.5;ph=np.arccos(1-2*i/n);th=np.pi*(1+5**.5)*i;D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1)
s=np.concatenate([np.arange(-2.85,-.55,.13),np.arange(.55,3.85,.13)]);need=np.where(s>1.9,.62,.21)
if id=='SP3':need=np.where(abs(s)<.9,.02,need)      # right behind the fist the staff may lie against her own sleeve
def rot(q):
    w,x,y,z=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
tri={}
for m in J['meshes']:
    if m['key'][0]!='F' or 'staff' in m['key'] or m['key'] in('F.HandR','F.CuffR'):continue
    p=m['p']+m['count']*24;vi=np.ndarray(m['num'],'u4',raw,p);ix=np.ndarray(m['idx'],'u4',raw,p+m['num']*12);tri[m['key']]=vi[ix].reshape(-1,3)
YARD=id in('SP2','SP3')
want=np.array(X['staff']);want/=np.linalg.norm(want,axis=1)[:,None]
def one(f):
    o=J['frames'][f]['p'];P=[]
    for m in J['meshes']:
        if m['key'] in tri:
            k=np.ndarray((4,4),'f4',raw,o);v=np.ndarray((m['count'],3),'f4',raw,o+64) if m['live'] else np.ndarray((m['count'],3),'f4',raw,m['p'])
            v=v@k[:3,:3]+k[3,:3];t=tri[m['key']];P+=[v,v[t].mean(1),(v[t[:,0]]+v[t[:,1]])/2,(v[t[:,1]]+v[t[:,2]])/2]
        o+=64+(m['count']*24 if m['live'] else 0)
    P=np.concatenate(P);g=np.array(J['frames'][f]['hands'][0]);P=(P-g)@rot(X['root'][f]);P=P[(P**2).sum(1)<20];T=cKDTree(P)
    A=np.concatenate([D,want[f:f+1]])[:,None]*s[None,:,None];d=T.query(A.reshape(-1,3),distance_upper_bound=1.2)[0].reshape(n+1,-1);d=np.minimum(d,1.2)-need
    bad=np.clip(-d,0,None).max(1);u=(np.concatenate([D,want[f:f+1]])@rot(X['root'][f]).T)[:,2]     # both ends stay above the yard floor
    if YARD and -112<g[0]<.5 and 0<g[1]<72 and g[2]<50:low=np.clip(45.24-(g[2]+np.minimum(-2.85*u,3.95*u)),0,None);bad=np.maximum(bad,low[:len(bad)]);d[-1]-=low[-1]
    return float(d[-1].min()),np.degrees(np.arccos(np.clip(D@want[f],-1,1)))**2/900+np.where(bad[:n]>0,6+bad[:n]*60,0)
from multiprocessing import Pool
def main():
  with Pool(7) as p:r=p.map(one,range(N),16)
  gap0=[x[0] for x in r];cost=np.array([x[1] for x in r])
  ang=np.degrees(np.arccos(np.clip(D@D.T,-1,1)))**2/260
  best=cost[0].copy();back=np.zeros((N,n),int)
  for f in range(1,N):
      m=best[:,None]+ang*(1 if not X['hold'][f] else 50);back[f]=m.argmin(0);best=m.min(0)+cost[f]
  k=[int(best.argmin())]
  for f in range(N-1,0,-1):k.append(int(back[f][k[-1]]))
  k=k[::-1];R=D[k];free=np.array(gap0)>0
  # use the intended direction where it is already free, then smooth
  w=gaussian_filter1d(np.array([1. if free[max(0,f-3):f+4].all() else 0. for f in range(N)]),1.2)[:,None]
  R=gaussian_filter1d(R,1.1,axis=0);R/=np.linalg.norm(R,axis=1)[:,None];R=R*(1-w)+want*w;R/=np.linalg.norm(R,axis=1)[:,None]
  (c/'Work'/(id+'-staff.json')).write_text(json.dumps(R.tolist()))
  print('staff frames that needed help',int((~free).sum()),'largest turn %.0f deg'%np.degrees(np.arccos(np.clip((R*want).sum(1),-1,1))).max())
if __name__=='__main__':main()
