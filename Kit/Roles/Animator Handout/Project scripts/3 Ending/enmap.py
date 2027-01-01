# enmap.py : what still stands and lies there when the ending begins (SP4 picture 1638) -> Work/EN1-ground.npz (O, C, occ: solid cells of 0.5 stud)
import sys,json,numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work';H=json.loads((W/'SP4-blocks.json').read_text());B=np.memmap(W/'SP4-blocks.bin','u1','r')
Z=np.load(W/'SP4-break.npz');T=Z['T'];S=Z['solid'];print('break',{k:Z[k].shape for k in ('O','C','T','solid')},Z['O'],Z['C'],T.dtype,S.dtype,float(np.nanmax(T[np.isfinite(T)])))
N=H['N'];g=np.frombuffer(B,'<f4',N[0]*N[1]*N[2],H['grid']).reshape(N[2],N[1],N[0]).transpose(2,1,0);print('grid',g.shape,np.unique(g)[-3:],{k:v for k,v in H.items() if not isinstance(v,(list,dict))})
end=json.loads((W/'SP4-time.json').read_text());hold=sum(1 for h in end['hold'] if h);te=(1638-hold)/30;print('clock at the end',te,'held',hold)
lo=np.array([-140.,-70,30]);hi=np.array([50.,100,110]);c=.5;n=((hi-lo)/c).astype(int);occ=np.zeros(n,bool);O=np.array(H['O']);C=np.array(H['C'])
sol=(S.astype(bool) if S.shape==g.shape else S.astype(bool).transpose(2,1,0))&(g>te)
ix=[np.floor((lo[a]+(np.arange(n[a])+.5)*c-O[a])/C[a]).astype(int) for a in range(3)];ok=[(i>=0)&(i<N[a]) for a,i in enumerate(ix)];ix=[np.clip(i,0,N[a]-1) for a,i in enumerate(ix)]
occ=sol[np.ix_(*ix)]&ok[0][:,None,None]&ok[1][None,:,None]&ok[2][None,None,:];fix=occ.copy()
nb=H['blocks'];a=np.frombuffer(B,'<f4',nb*10,H['a']).reshape(-1,10);k0,ln,off=[np.frombuffer(B,'<f4',nb,H[k]).astype(int) for k in('k0','len','off')];tr=np.frombuffer(B,'<f4',H['samples']*8,H['track']).reshape(-1,8);last=tr[off+ln-1];P=last[:,1:4];q=last[:,4:8];half=a[:,3:6]
sel=np.where(((P>lo-3)&(P<hi+3)).all(1))[0];print('fallen blocks near',len(sel))
x,y,z,w=q[sel].T;R=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(-1,3,3)
for r,i in zip(R,sel):
 h=half[i];m=[np.arange(-h[k]+.12,h[k]-.11,.24) if h[k]>.24 else np.array([0.]) for k in range(3)];p=np.stack(np.meshgrid(*m,indexing='ij'),-1).reshape(-1,3)@r.T+P[i];j=np.floor((p-lo)/c).astype(int);j=j[((j>=0)&(j<n)).all(1)];occ[j[:,0],j[:,1],j[:,2]]=True
np.savez_compressed(W/'EN1-ground.npz',O=lo,C=c,occ=occ,fix=fix)
top=lambda o:np.where(o.any(2),lo[2]+c*(n[2]-np.argmax(o[:,:,::-1],2)),0)
t=top(occ);tf=top(fix)
import PIL.Image as I
im=np.clip((t-40)/22,0,1)*230;im=np.stack([im,im,np.where(tf>=t-.01,im,im*.4)],-1).astype('u1')
for (px,py),col in(((-58,6.8),(0,255,120)),((-46,17),(255,60,120))):
 i,j=int((px-lo[0])/c),int((py-lo[1])/c);im[i-2:i+3,j-2:j+3]=col
im=im.transpose(1,0,2)[::-1];I.fromarray(im).resize((im.shape[1]*3,im.shape[0]*3),0).save(sys.argv[1]);print('x',lo[0],hi[0],'left to right; y',hi[1],lo[1],'top to bottom')
