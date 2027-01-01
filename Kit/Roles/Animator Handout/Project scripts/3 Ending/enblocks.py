# enblocks.py : the fight's stone + what the ending breaks -> Work/EN1-blocks.json/.bin (SP4's files are read only)
import json,numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work';h=json.loads((W/'SP4-blocks.json').read_text());b=np.memmap(W/'SP4-blocks.bin','u1','r');F=lambda o,n:np.frombuffer(b[o:o+n*4].tobytes(),'f4').copy()
e=np.load(W/'EN1-break.npz');f=np.load(W/'EN1-fall.npz');d=np.load(W/'SP4-break.npz');n,l,N=h['blocks'],h['lining'],h['N'];tm=json.loads((W/'EN1-time.json').read_text())
grid=F(h['grid'],N[0]*N[1]*N[2]).reshape(N[2],N[1],N[0]);sel=e['sel'].transpose(2,1,0);T=e['T'].transpose(2,1,0);assert (grid[sel]>1e8).all();grid[sel]=(np.ceil(T[sel]*30-1e-3)/30).astype('f4')
A=F(h['a'],n*10).reshape(-1,10);L=F(h['l'],l*10).reshape(-1,10);ls=F(h['ls'],l);k0,le,of=(F(h[k],n) for k in('k0','len','off'));tr=F(h['track'],h['samples']*8).reshape(-1,8);g={k:F(h['g'][k],(h['g']['k0']-h['g']['len'])//4) for k in('off','len','k0')}
m=int(f['m']);ft,fl,fo=f['track'],f['len'],f['off'];ti={t:i for i,t in enumerate(h['tex'])};rng=np.random.default_rng(3);kd,tex=d['kd'],d['tex']
def rec(lo,hi,p,s):
 return np.concatenate([(lo+hi)/2,(hi-lo)/2-.02,kd[p]*(s*(.88+.24*rng.random(len(p))))[:,None],np.array([ti.get(t,ti[h['tex'][0]]) for t in tex[p]],float)[:,None]],1).astype('f4')
miss=sorted({str(t) for t in tex[np.r_[e['bp'],e['lp']]]}-set(h['tex']))
new=[ft[fo[i]:fo[i]+fl[i]] for i in range(len(fl))];add=[];pos=len(tr);nk,nl,no=[],[],[]
for i in range(m):add.append(new[i]);nk.append(new[i][0,0]);nl.append(fl[i]);no.append(pos);pos+=fl[i]
for j,(r,isg) in enumerate(zip(f['wake'],f['wakeg'])):      # rubble of the fight that is thrown again: old path, then the new one
 o_,l_=(g['off'],g['len']) if isg else (of,le);q=np.concatenate([tr[int(o_[r]):int(o_[r]+l_[r])],new[m+j]]);assert (np.diff(q[:,0])>0).all();add.append(q);o_[r]=pos;l_[r]=len(q);pos+=len(q)
cut=1587+round((tm['T'][748]-52.9)*30) if tm['T'][0]>50 else 1587+round(tm['T'][748]*30)
q=np.concatenate([tr[int(of[12558]):int(of[12558]+le[12558])],[[cut,0,0,-500,0,0,0,1]]]).astype('f4');add.append(q);of[12558]=pos;le[12558]=len(q);pos+=len(q)   # one block that hung in the sky
tr=np.concatenate([tr]+add).astype('f4');lo,hi=e['ll'],e['lh'];ok=((hi-lo).min(1)>.3)&(e['ls']<1e8);dep=45.2-(lo+hi)[:,2]/2
A=np.concatenate([A,rec(e['bl'],e['bh'],e['bp'],np.ones(m))]);L=np.concatenate([L,rec(lo[ok],hi[ok],e['lp'][ok],np.clip(.72-.06*np.maximum(dep[ok],0),.34,.72))]);ls=np.r_[ls,(np.ceil(e['ls'][ok]*30-1e-3)/30)]
buf=[];p_=0
def put(x):
 global p_
 x=np.ascontiguousarray(x,dtype='f4');q=p_;buf.append(x.tobytes());p_+=x.nbytes;return q
J={'O':h['O'],'C':h['C'],'N':N,'tex':h['tex'],'blocks':len(A),'lining':len(L),'grid':put(grid),'a':put(A),'l':put(L),'ls':put(ls),'k0':put(np.r_[k0,nk]),'len':put(np.r_[le,nl]),'off':put(np.r_[of,no]),'track':put(tr),'samples':len(tr)}
J['g']={'track':J['track'],'samples':J['samples'],**{k:put(g[k]) for k in('off','len','k0')}};(W/'EN1-blocks.bin').write_bytes(b''.join(buf));(W/'EN1-blocks.json').write_text(json.dumps(J));print('blocks',len(A),'inner',len(L),'MB',round(p_/1e6,1),'textures missing',miss,'hung block gone at',cut)
# checks
la=np.array([q[-1] for q in new]);sp=np.array([0 if len(q)<2 or q[-1,0]<2590 else np.linalg.norm(q[-1,1:4]-q[-2,1:4])*30 for q in new]);z=la[:,3]
print('final height: yard',int((z>43).sum()),'slope',int(((z<=43)&(z>4)).sum()),'meadow',int(((z<=4)&(z>-100)).sum()),'| faster than 1 at the end',int((sp>1).sum()),'max',round(float(sp.max()),2))
v=[np.linalg.norm(np.diff(q[:,1:4],axis=0),axis=1).max()*30 for q in new if len(q)>2];print('fastest',round(float(max(v)),1),'jump per picture',round(float(max(v))/30,2))
