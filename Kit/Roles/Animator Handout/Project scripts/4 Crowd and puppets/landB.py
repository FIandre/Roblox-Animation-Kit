# landB.py : the castle world of the fight SP3 as triangles (ground heights, free-view checks). Blender axes = (X,-Z,Y) of Studio.
# python Build/landB.py -> Work/landB.npz
#  v,i,w    solid: ground, walls, houses, stones.   w = placed object (index into part/centre/radius below)
#  v2,i2,w2 plants: trunks, crowns, bushes (instances multiplied out)
#  part     key of the object in Motion/Work/Map.json (Castle.. = placed once, Tree.. = repeated model)
#  tex      its picture,  centre/radius  bounding sphere,  cut = 1 where the fight's own blocks (SP3-blocks) take cells of it away
# Only what the fight SP3 really loads (SP3-tall-set): objects of the full map that the fight cameras never see are not in the picture and not in here.
import json,sys,numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent;anim=here.parents[1];work=anim/'Work'
S=json.loads((work/'SP3-tall-set.json').read_text());buf=np.memmap(work/'SP3-tall-set.bin',mode='r',dtype='u1')
M=json.loads((anim.parent/'Work/Map.json').read_text());mb=np.memmap(anim.parent/'Work/Map.bin',mode='r',dtype='u1')
rocks='Tree0483q1_diff.png'
def stage():
    """every drawn piece as (name,kind,tex,vertices n*3,triangles,part of each triangle,colour)"""
    # the set joins the objects in map order, houses and towers (Tree00..) with their place baked in: find them again by their first and last corner
    once={}
    for k,a in enumerate(M):
        for t in a.get('tr',[None]):
            if t is not None and a['key'][:6]!='Tree00':continue
            q=np.array([np.frombuffer(mb,'f4',3,a['p']+32*j) for j in (0,a['v']//2,a['v']-1)],float)
            if t is not None:m=np.array(t[:12]).reshape(3,4);q=q@m[:,:3].T+m[:,3]
            once.setdefault((a['t'],round(a['a'],2)),[]).append((k,q))
    bykey={a['key']:k for k,a in enumerate(M)}
    for e in S:
        v=np.frombuffer(buf,'f4',e['v']*11,e['p']).reshape(-1,11);f=np.frombuffer(buf,'u4',e['f']*3,e['p']+e['v']*44).reshape(-1,3).astype('i4')
        if e.get('tr'):
            k=bykey[e['name']]
            for t in e['tr']:
                m=np.array(t[:12]).reshape(3,4);yield e,v[:,:3]@m[:,:3].T.astype('f4')+m[:,3].astype('f4'),f,k,None
            continue
        n=0;fo=0
        cand=once[(e['t'],round(e['a'],2))];j=0
        while n<e['v']:
            while True:
                if j>=len(cand):raise SystemExit('part not found '+e['name'])
                k,c=cand[j];a=M[k];j+=1
                if n+a['v']>e['v'] or fo+a['f']>e['f']:continue
                q=v[n:n+a['v'],:3]
                if np.abs(q[[0,a['v']//2,a['v']-1]]-c).max()<.02 and f[fo:fo+a['f']].min()>=n and f[fo:fo+a['f']].max()<n+a['v']:break
            yield e,q,f[fo:fo+a['f']]-n,k,a
            n+=a['v'];fo+=a['f']
        assert fo==e['f'],e['name']
def main():
    A=[[],[],[],0];B=[[],[],[],0];part=[];tex=[];C=[];R=[];soft=[]
    J=json.loads((work/'SP3-blocks.json').read_text());bb=np.memmap(work/'SP3-blocks.bin',mode='r',dtype='u1')
    nx,ny,nz=J['N'];g=np.frombuffer(bb,'f4',nx*ny*nz,J['grid']).reshape(nz,ny,nx);O=np.array(J['O']);D=np.array(J['C']);cut=[]
    for e,v,f,k,a in stage():
        plant=e['kind']=='plant' and rocks not in (e['t'] or '');P=B if plant else A
        P[0].append(np.asarray(v,'f4'));P[1].append(f+P[3]);P[2].append(np.full(len(f),len(part),'i4'));P[3]+=len(v)
        lo,hi=v.min(0),v.max(0);part.append(M[k]['key']);tex.append((e['t'] or '')[14:]);C.append((lo+hi)/2);R.append(np.linalg.norm(hi-lo)/2);soft.append(plant)
        t=9e9
        if not plant and e['kind']=='base':
            p=v[f].mean(1);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
            c=np.floor((np.concatenate([p,v])-np.concatenate([n*.12,v*0])-O)/D).astype(int);ok=((c>=0)&(c<[nx,ny,nz])).all(1);c=c[ok]
            if len(c):t=float(g[c[:,2],c[:,1],c[:,0]].min())
        cut.append(min(t,9e9))
    o=here.parent/'Work'
    np.savez(o/'landB.npz',v=np.vstack(A[0]),i=np.vstack(A[1]),w=np.concatenate(A[2]),v2=np.vstack(B[0]),i2=np.vstack(B[1]),w2=np.concatenate(B[2]),part=np.array(part),tex=np.array(tex),centre=np.array(C,'f4'),radius=np.array(R,'f4'),soft=np.array(soft),cut=np.array(cut,'f4'))
    z=np.load(o/'landB.npz');print('solid',len(z['i']),'plants',len(z['i2']),'objects',len(part),'cut by the fight',int((z['cut']<1e8).sum()),(o/'landB.npz').stat().st_size>>20,'MB')
if __name__=='__main__':main()
