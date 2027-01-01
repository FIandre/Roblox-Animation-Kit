# golemcheck.py ID [from to step] : where the golem and the fighters are in the picture, who hides whom, how close the camera comes. Beats.
from pathlib import Path
import sys,json,numpy as np
w=Path(__file__).resolve().parents[1]/'Work';id=sys.argv[1];a,b,s=[float(x) for x in (sys.argv[2:5] or (60,79,.5))]
t=json.loads((w/(id+'-tall.json')).read_text());T=np.array(json.loads((w/(id+'-time.json')).read_text())['T']);g=np.load(w/(id+'-golem.npz'));J=json.loads((w/(id+'-golem.json')).read_text());AS=9/16
def R(q):x,y,z,k=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*k),2*(x*z+y*k)],[2*(x*y+z*k),1-2*(x*x+z*z),2*(y*z-x*k)],[2*(x*z-y*k),2*(y*z+x*k),1-2*(x*x+y*y)]])
def view(f):
 c=t['frames'][f];M=np.array(c['cam']).reshape(4,4).T;return M[:3,3],M[:3,:3],np.tan(np.radians(c['angle'])/2)
def proj(p,V):
 o,m,h=V;q=(np.asarray(p)-o)@m;z=np.maximum(-q[...,2],.01);return np.stack([q[...,0]/z/h/AS,q[...,1]/z/h],-1),-q[...,2]
def ray(o,p,f):                                    # does a golem box stand between camera and point
 n=0
 for k in range(len(g['bp'])):
  b_=g['bp'][k];r=R(g['rot'][f,b_]);A=(o-g['pos'][f,b_])@r;B=(p-g['pos'][f,b_])@r;d=B-A;d=np.where(np.abs(d)<1e-9,1e-9,d);u0=(g['lo'][k]-A)/d;u1=(g['hi'][k]-A)/d;lo=np.minimum(u0,u1).max();hi=np.maximum(u0,u1).min()
  if lo<hi and hi>0 and lo<.985:return True
 return False
def near(o,f):
 m=1e9
 for k in range(len(g['bp'])):
  b_=g['bp'][k];q=(o-g['pos'][f,b_])@R(g['rot'][f,b_]);m=min(m,np.linalg.norm(q-np.clip(q,g['lo'][k],g['hi'][k])))
 return m
hid={'F':[],'B':[]};tch={'F':[],'B':[]};clo=[]
born=np.searchsorted(T,64*60/145);dead=J['broke']
for f in range(born,dead):
 V=view(f)
 for k in 'FB':
  p=np.array(t[k][f]);pts=[p+[0,0,z] for z in(-1.6,0,1.6)]
  if sum(ray(V[0],q,f) for q in pts)>=2:hid[k].append(f)
  if near(p,f)<1.9:tch[k].append(f)
 d=near(V[0],f)
 if d<9:clo.append((f,round(d,1)))
run=lambda L:[(int(x[0]),int(x[-1])) for x in np.split(np.array(L),np.flatnonzero(np.diff(L)>1)+1)] if len(L) else []
bt=lambda f:round(T[f]/(60/145),1)
for k in 'FB':print(k,'behind the golem',[(x,y,bt(x)) for x,y in run(hid[k])],'touches it',[(x,y,bt(x)) for x,y in run(tch[k])])
print('camera close to it',[(clo[0],clo[-1])] if clo else [])
for n in np.arange(a,b+.01,s):
 f=int(np.searchsorted(T,n*60/145-1e-6));V=view(f);c=[]
 for k in range(len(g['bp'])):
  b_=g['bp'][k];q=np.array([[x,y,z] for x in(g['lo'][k][0],g['hi'][k][0]) for y in(g['lo'][k][1],g['hi'][k][1]) for z in(g['lo'][k][2],g['hi'][k][2])]);c.append(q@R(g['rot'][f,b_]).T+g['pos'][f,b_])
 P,z=proj(np.concatenate(c),V);e=[]
 for k in 'FB':q,zz=proj(np.array(t[k][f]),V);e.append('%s (%.2f,%.2f) %3.0f away, size %.2f'%(k,q[0],q[1],zz,5.4/zz/V[2]/2) if zz>0 else k+' behind the camera')
 print('%.1f #%d cam %s fov %.0f | golem x %.2f..%.2f y %.2f..%.2f | %s'%(n,f,V[0].round(0).tolist(),np.degrees(np.arctan(V[2]))*2,P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),' | '.join(e)) if z.min()>0 else '%.1f #%d golem behind the camera'%(n,f))
