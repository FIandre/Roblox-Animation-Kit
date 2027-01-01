# outer.py : the repaired world around the castle (RenderLab/World/Set) as a light collision mesh for SP3.py: walls and houses as they are, every tree as its hull.
import json,sys,numpy as np
from pathlib import Path
from scipy.spatial import ConvexHull
here=Path(__file__).resolve().parent;src=here.parents[4]/'RenderLab'/'World'/'Set';V=[];F=[];n=0;R=520
def add(v,f):
    global n
    c=v[f];k=(np.abs(c[:,:,:2]).min(1)<R).all(1);f=f[k]
    if len(f):u,i=np.unique(f,return_inverse=True);V.append(v[u].astype('f4'));F.append((i.reshape(-1,3)+n).astype('i4'));n+=len(u)
for name in ('Outer','Stone'):
    raw=np.memmap(src/(name+'.bin'),dtype=np.uint8,mode='r')
    for e in json.load(open(src/(name+'.json'))):
        if e['kind']=='soil' or (e.get('a') or 1)<.6 or e['f']>200000:continue          # brick courses lie on walls that are here already
        v=np.frombuffer(raw,'f4',e['v']*11,e['p']).reshape(-1,11)[:,:3];f=np.frombuffer(raw,'u4',e['f']*3,e['p']+e['v']*44).reshape(-1,3)
        if e.get('tr'):
            h=ConvexHull(v,qhull_options='QJ');pts=v[h.vertices]
            if len(pts)>40:                                       # farthest points in 40 directions are enough for a crown
                g=np.arange(40)+.5;a=np.arccos(1-2*g/40);b=np.pi*(1+5**.5)*g;d=np.c_[np.cos(b)*np.sin(a),np.sin(b)*np.sin(a),np.cos(a)];pts=pts[np.unique((pts@d.T).argmax(0))]
            c=pts.mean(0);pts=c+(pts-c)*.86;h=ConvexHull(pts,qhull_options='QJ')
            for t in e['tr']:
                m=np.array(t[:12]).reshape(3,4);w=pts@m[:,:3].T+m[:,3]
                if np.abs(w[:,:2]).min(0).max()<R:add(w,h.simplices)
        else:add(v,f)
V=np.concatenate(V);F=np.concatenate(F);np.savez(here.parent/'Work'/'SP3-outer.npz',v=V,f=F);print(V.shape,F.shape,V.min(0),V.max(0))
