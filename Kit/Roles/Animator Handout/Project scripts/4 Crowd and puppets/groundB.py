# groundB.py : heights and free lines in the castle world (Work/landB.npz). Studio axes in and out (x, y up, z).
#   from groundB import ground,ray,clear,near
#   y,n,w = ground([[x,z],..], ceiling=1e9, plants=False, outer=False)  highest surface below ceiling (one number or one per point); nan where there is none; n = normal, w = object
#   d,w   = ray(eye,aim,plants=True,outer=True)            distance to the first surface on the straight line eye -> aim (inf = free) and its object
#   clear(eye,aim)                                         True when nothing solid and no plant stands between
#   d,p,w = near(point,reach=6,plants=True,outer=True)     nearest surface around a point (d = inf when nothing is within reach)
#   outer: also test against the second ring of walls, town and trees (SP3-outer.npz), which the fight film itself does not draw (w = -2)
#   name(w), cutby(w)                                      name of an object; time in seconds at which the fight breaks it (9e9 = never)
import numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work';Z=np.load(W/'landB.npz')
S=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1).astype(np.float32)
V=S(Z['v']);I=Z['i'];w1=Z['w'];part=Z['part'];tex=Z['tex'];centre=S(Z['centre']);radius=Z['radius'];soft=Z['soft'];cut=Z['cut']
def _box(V,I):
    a=V[I[:,0]];b=V[I[:,1]];c=V[I[:,2]];return np.minimum(np.minimum(a,b),c),np.maximum(np.maximum(a,b),c)
lo,hi=_box(V,I);_p={}
def leaves():
    if not _p:
        v=S(Z['v2']);i=Z['i2'];l,h=_box(v,i);_p.update(v=v,i=i,w=Z['w2'],lo=l,hi=h)
    return _p
_o={}
def outside():
    # the repaired world around the castle (town, second ring of walls, more trees). The fight film does not draw it, the fight's own collision test and the later final picture know it.
    if not _o:
        z=np.load(W.parents[1]/'Work/SP3-outer.npz');v=S(z['v']);i=z['f'];l,h=_box(v,i);_o.update(v=v,i=i,w=np.full(len(i),-2),lo=l,hi=h)
    return _o
def _sets(plants,outer=False):
    yield V,I,w1,lo,hi
    if plants:
        p=leaves();yield p['v'],p['i'],p['w'],p['lo'],p['hi']
    if outer:
        p=outside();yield p['v'],p['i'],p['w'],p['lo'],p['hi']
def ground(pts,ceiling=1e9,plants=False,outer=False,cell=6.):
    pts=np.atleast_2d(np.asarray(pts,float));n=len(pts);top=np.broadcast_to(np.asarray(ceiling,float),(n,));Y=np.full(n,-np.inf);N=np.zeros((n,3));O=np.full(n,-1)
    a0=pts.min(0);a1=pts.max(0)
    for v,i,w,l,h in _sets(plants,outer):
        k=np.nonzero((h[:,0]>=a0[0])&(l[:,0]<=a1[0])&(h[:,2]>=a0[1])&(l[:,2]<=a1[1]))[0]
        if not len(k):continue
        q=np.floor((pts-a0)/cell).astype(int);nx,nz=q.max(0)+1
        x0=np.clip(np.floor((l[k][:,[0,2]]-a0)/cell).astype(int),0,[nx-1,nz-1]);x1=np.clip(np.floor((h[k][:,[0,2]]-a0)/cell).astype(int),0,[nx-1,nz-1])
        sx=x1[:,0]-x0[:,0]+1;sz=x1[:,1]-x0[:,1]+1;m=sx*sz;r=np.repeat(np.arange(len(k)),m);o=np.arange(m.sum())-np.repeat(np.cumsum(m)-m,m)
        key=(x0[r,0]+o%sx[r])+nx*(x0[r,1]+o//sx[r]);s=np.argsort(key,kind='stable');key=key[s];tri=k[r[s]]
        qk=q[:,0]+nx*q[:,1];b=np.searchsorted(key,qk,'left');e=np.searchsorted(key,qk,'right')
        for j0 in range(0,n,4000):
            j=np.arange(j0,min(n,j0+4000));m=e[j]-b[j]
            if m.sum()==0:continue
            J=np.repeat(j,m);t=tri[np.repeat(b[j],m)+np.arange(m.sum())-np.repeat(np.cumsum(m)-m,m)]
            A,B,C=(v[i[t,c]].astype(float) for c in (0,1,2));x,z=pts[J].T
            d=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2]);ok=np.abs(d)>1e-9;d=np.where(ok,d,1)
            u=((B[:,2]-C[:,2])*(x-C[:,0])+(C[:,0]-B[:,0])*(z-C[:,2]))/d;f=((C[:,2]-A[:,2])*(x-C[:,0])+(A[:,0]-C[:,0])*(z-C[:,2]))/d;g=1-u-f
            y=u*A[:,1]+f*B[:,1]+g*C[:,1];ok&=(u>-1e-4)&(f>-1e-4)&(g>-1e-4)&(y<=top[J]);y=np.where(ok,y,-np.inf)
            s=np.lexsort((y,J));last=np.r_[J[s][1:]!=J[s][:-1],True];s=s[last];s=s[y[s]>Y[J[s]]]
            Y[J[s]]=y[s];nn=np.cross(B[s]-A[s],C[s]-A[s]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;N[J[s]]=nn*np.where(nn[:,1:2]<0,-1,1);O[J[s]]=w[t[s]]
    Y[~np.isfinite(Y)]=np.nan;return Y,N,O
def ray(a,b,plants=True,outer=True):
    a=np.asarray(a,float);b=np.asarray(b,float);D=b-a;L=np.linalg.norm(D);D=D/L;l0=np.minimum(a,b);h0=np.maximum(a,b);best=np.inf;who=-1
    for v,i,w,l,h in _sets(plants,outer):
        k=np.nonzero(((h>=l0)&(l<=h0)).all(1))[0]
        if not len(k):continue
        A,B,C=(v[i[k,c]].astype(float) for c in (0,1,2));e=B-A;f=C-A;p=np.cross(D,f);d=(e*p).sum(1);ok=np.abs(d)>1e-10;d=np.where(ok,d,1);s=a-A;u=(s*p).sum(1)/d;q=np.cross(s,e);g=(q@D)/d;t=(f*q).sum(1)/d
        ok&=(u>=0)&(g>=0)&(u+g<=1)&(t>1e-4)&(t<L);t=np.where(ok,t,np.inf);j=t.argmin()
        if t[j]<best:best=t[j];who=w[k[j]]
    return float(best),int(who)
def clear(a,b,plants=True,outer=True):return not np.isfinite(ray(a,b,plants,outer)[0])
def near(p,reach=6.,plants=True,outer=True):
    p=np.asarray(p,float);best=(np.inf,None,-1)
    for v,i,w,l,h in _sets(plants,outer):
        k=np.nonzero(((h>=p-reach)&(l<=p+reach)).all(1))[0]
        if not len(k):continue
        A,B,C=(v[i[k,c]].astype(float) for c in (0,1,2))
        def seg(P,Q):
            d=Q-P;t=np.clip(((p-P)*d).sum(1)/np.maximum((d*d).sum(1),1e-12),0,1);return P+d*t[:,None]
        n=np.cross(B-A,C-A);big=np.linalg.norm(n,axis=1);n/=big[:,None]+1e-12;q=p-((p-A)*n).sum(1)[:,None]*n
        ins=(big>1e-7)&np.all([(np.cross(Q-P,q-P)*n).sum(1)>=0 for P,Q in ((A,B),(B,C),(C,A))],0)
        c=np.stack([seg(A,B),seg(B,C),seg(C,A)],1);g=np.linalg.norm(c-p,axis=2);j=g.argmin(1);c=c[np.arange(len(k)),j];g=g.min(1);dq=np.linalg.norm(q-p,axis=1);g=np.where(ins,dq,g);c=np.where(ins[:,None],q,c)
        j=g.argmin()
        if g[j]<best[0]:best=(float(g[j]),c[j].round(2),int(w[k[j]]))
    return best if best[0]<=reach else (np.inf,None,-1)
def name(w):return str(part[w]) if w>=0 else ('outer' if w==-2 else '')
def cutby(w):return float(cut[w]) if w>=0 else 9e9
if __name__=='__main__':
    import time;t=time.time();y,n,w=ground([[-15,-60],[-3,127],[-176,-6],[121,-151]]);print(y,[name(k) for k in w],round(time.time()-t,2),'s')
    q=np.random.default_rng(1).uniform(-300,300,(20000,2));t=time.time();y,n,w=ground(q);print(np.isfinite(y).mean(),np.nanmin(y),np.nanmax(y),round(time.time()-t,2),'s')
    e=[];
    for p,h in zip(q[:60],y):
        d,_=ray([p[0],400,p[1]],[p[0],-50,p[1]],False,False);e.append(abs(400-d-h) if np.isfinite(d) else 0)
    print('largest difference height / ray',max(e));t=time.time();print(near([-176,84,-6],60),round(time.time()-t,2),'s')
