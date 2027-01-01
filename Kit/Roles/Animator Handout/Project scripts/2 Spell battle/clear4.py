# clear4.py [fix] : does femme's staff run through her own body? Uses a true inside/outside distance field of each of her meshes, not single vertices.
# fix = turns the staff aside where it does, eased in and out, every other picture stays exactly as it is -> Work/SP4-staff.npz (first version kept as SP4-staff0.npz)
import sys,shutil,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates,gaussian_filter1d
sys.argv,ARG=sys.argv[:1],sys.argv[1:]
from swap4 import *
F0=W/'SP4-staff0.npz'
if not F0.exists():shutil.copy2(W/'SP4-staff.npz',F0)
z0=np.load(F0);d0,sl=z0['d'],z0['slide'];must=z0['must'];h=palm();STEP=.07
def field(m):
    v=verts(m).astype(float);n=m['num'];vi=np.ndarray(n,'u4',raw,m['p']+24*m['count']);ix=np.ndarray(m['idx'],'u4',raw,m['p']+24*m['count']+12*n);t=v[vi[ix]].reshape(-1,3,3)
    lo=v.min(0)-.7;sz=np.ceil((v.max(0)+.7-lo)/STEP).astype(int)+1;g=np.stack(np.meshgrid(*[lo[i]+STEP*np.arange(sz[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3)
    k=8;ab=np.array([(i/k,j/k) for i in range(k+1) for j in range(k+1-i)]);s=(t[:,None,0]+ab[None,:,:1]*(t[:,None,1]-t[:,None,0])+ab[None,:,1:]*(t[:,None,2]-t[:,None,0])).reshape(-1,3);dist=cKDTree(s).query(g)[0]
    ins=np.all((g>v.min(0))&(g<v.max(0)),1);w=np.zeros(len(g));q=g[ins];o=np.zeros(len(q))
    for i in range(0,len(q),400):
        a,b,c=[t[None,:,j]-q[i:i+400,None] for j in range(3)];A_,B_,C_=[np.linalg.norm(x,axis=2) for x in(a,b,c)]
        o[i:i+400]=(2*np.arctan2((a*np.cross(b,c)).sum(2),A_*B_*C_+(a*b).sum(2)*C_+(b*c).sum(2)*A_+(c*a).sum(2)*B_)).sum(1)/(4*np.pi)
    w[ins]=np.abs(o);return m['key'],lo,np.where(w>.5,-dist,dist).reshape(sz).astype('f4'),len(t)
from concurrent.futures import ThreadPoolExecutor
MS=[m for m in J['meshes'] if m['key'][0]=='B' and m['key'] not in('B.RightHand','B.LeftHand')];FD=list(ThreadPoolExecutor(8).map(field,MS))
ts=np.arange(LOW,HIGH+.01,.09);ts=ts[None]+sl[:,None]                                      # points along the staff, from the hand
def clear(i,d):
    "smallest distance staff surface - body for directions d (n,3) in picture i, and per mesh"
    t=ts[i];t=t[np.abs(t)>.42];rad=np.where(t>2.4+sl[i],.62,.1);p=h[i]+d[:,None]*t[None,:,None];o=[]
    for k,lo,f,_ in FD:
        r,c=M[i,K[k],:3,:3],M[i,K[k],:3,3];q=((p-c)@r-lo)/STEP;s=map_coordinates(f,q.reshape(-1,3).T,order=1,cval=9).reshape(q.shape[:2]);o.append((s-rad).min(1))
    return np.stack(o)
def report(d,say=''):
    e=np.array([clear(i,d[i:i+1])[:,0] for i in range(N)]);a=e.min(1);j=np.where(a<-.1)[0]
    print(say,'axis inside a mesh:',len(j),'pictures, deepest',a.min().round(2));
    for k,(key,*_) in enumerate(FD):
        q=np.where(e[:,k]<-.1)[0]
        if len(q):print('  ',key,len(q),'deepest',e[:,k].min().round(2),q.tolist()[:60])
    return a,e
def fixed(e):
    a=e.min(1);skip=[k for k,(q,*_) in enumerate(FD) if q=='B.RightLowerArm'];b=np.delete(e,skip,1).min(1);bad=np.where(b<-.04)[0];runs=[]
    for i in bad:
        if runs and i-runs[-1][1]<=14:runs[-1][1]=int(i)
        else:runs.append([int(i),int(i)])
    n=5000;k=np.arange(n)+.5;ph=np.arccos(1-2*k/n);th=np.pi*(1+5**.5)*k;S=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1);RR=R('B.root');d=d0.copy();hold=set(i for a_,b_ in FROZEN for i in range(a_,b_+1))
    for a_,b_ in runs:
        if b[a_:b_+1].min()>-.1:continue
        lo,hi=max(0,a_-9),min(N-1,b_+9);w=np.arange(lo,hi+1);L0=np.einsum('nji,nj->ni',RR[w],d0[w]);C_=S[(S@L0.T).max(1)>np.cos(np.radians(75))];cost=[]
        for j,i in enumerate(w):
            c=clear(i,C_@RR[i].T);c=np.minimum(np.delete(c,skip,0).min(0),c[skip].min(0)+.1);dev=np.degrees(np.arccos(np.clip(C_@L0[j],-1,1)));cost.append(dev**2/500*(1+4*must[i])+np.where(c<.1,40*(.1-c)+2,0)+np.where(c<0,60,0))
        cost=np.array(cost);cost[0]=1e6;cost[0,(C_@L0[0]).argmax()]=0;cost[-1]=1e6;cost[-1,(C_@L0[-1]).argmax()]=0
        AA=np.degrees(np.arccos(np.clip(C_@C_.T,-1,1)));q=path(cost,AA**2/30,set(j for j,i in enumerate(w) if i in hold));v=C_[q];v[0],v[-1]=L0[0],L0[-1];r=v.copy()
        for _ in range(6):
            r=unit(gaussian_filter1d(r,1.1,axis=0,mode='nearest'));r[:2],r[-2:]=L0[:2],L0[-2:];c=np.array([np.delete(clear(i,(r[j]@RR[i].T)[None]),skip,0).min() for j,i in enumerate(w)]);m=(c<.0)&(np.arange(len(w))>1)&(np.arange(len(w))<len(w)-2);m=gaussian_filter1d(m.astype(float),1.)[:,None];m=np.clip(m*2,0,1);m[:2]=m[-2:]=0;r=unit(r*(1-m)+v*m)
        d[w]=np.einsum('nij,nj->ni',RR[w],r);dev=np.degrees(np.arccos(np.clip((d[w]*d0[w]).sum(1),-1,1)));st=lambda x:np.degrees(np.arccos(np.clip((x[1:]*x[:-1]).sum(1),-1,1))).max()
        print('window',lo,hi,'turned aside max',dev.max().round(0),'step per picture',st(L0).round(1),'->',st(r).round(1),'clear',c.min().round(2),'at',w[c.argmin()],'must',must[w].max().round(1),'held',[int(i) for i in w if i in hold][:3])
    return d
if __name__=='__main__':
    if 'fix' in ARG:
        e=np.load(W/'SP4-clear.npy');d=fixed(e);report(d,'fixed');np.savez(W/'SP4-staff.npz',d=d,slide=sl,must=must,want=z0['want']);c=np.where(np.abs(d-d0).max(1)>1e-9)[0];g=np.split(c,np.where(np.diff(c)>1)[0]+1);print('changed pictures',len(c),[(int(x[0]),int(x[-1])) for x in g])
    else:print([(k,n) for k,_,_,n in FD]);a,e=report(d0,'first version');np.save(W/'SP4-clear.npy',e)
