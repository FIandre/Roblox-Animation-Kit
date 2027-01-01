# fitlight.py ID : light and stone colours so that frame 0 matches the approved lighting picture (haze curve in film.mjs)
import json,sys,re,numpy as np
from pathlib import Path
from PIL import Image
w=Path(__file__).resolve().parents[1];id=sys.argv[1]
L=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def im(p,s=None):
 x=Image.open(p).convert('RGB');x=x.resize(s,Image.LANCZOS) if s else x;return np.asarray(x,'f8')/255
d=[im(w/'Checks'/f'{id}-cal-d{k}-000.png') for k in (1,2,3)];h,wd=d[0].shape[:2]
names=json.loads(re.search(r'"names":(\[.*?\])',open(sys.argv[2],encoding='utf8').read())[1])
R=L(im(w.parents[1]/'Lighting/Frames'/f'{id}.png',(wd,h)))
alb=d[0]**2;sun,hemi,f=[d[1][...,i] for i in range(3)];lamp=d[2][...,0];cls=np.round(d[2][...,1]*4-.5).astype(int);tid=np.floor(d[2][...,2]*255).astype(int)
def edge(a):return np.abs(np.gradient(a,axis=0))+np.abs(np.gradient(a,axis=1))
flat=edge(sun)+edge(d[2][...,2])*20<.02
for _ in range(2):flat=flat&np.roll(flat,1,0)&np.roll(flat,-1,0)&np.roll(flat,1,1)&np.roll(flat,-1,1)
light=json.loads((w/'Work'/f'{id}-light.json').read_text())
fogc=np.array([.0053,.030,.18]);AMB=np.array([.025,.095,.52]);SUN=np.array([.60,1.70,3.5]);light['gain']={}
C=(R-f[...,None]*fogc)/(1-f[...,None])           # colour without haze
ref=[]
for i,nm in enumerate(names):
 m=flat&(tid==i)&(cls<2)&(lamp<.02)
 a,b=m&(sun>.25),m&(sun<.02);n=a.sum(),b.sum()
 if max(n)<400:continue
 g=[]
 for k,s in ((a,sun[a][:,None] if n[0] else 0),(b,0)):
  if k.sum()<400:continue
  g.append((np.median(np.maximum(C[k],0)/(AMB+SUN*s),0)/np.maximum(np.median(alb[k],0),.004),k.sum()))
 G=sum(x*c for x,c in g)/sum(c for _,c in g);
 if np.median(alb[m])<.002:continue
 l=G.mean();G=np.clip(l+(G-l)*.8,.12,2.55)
 if 'Castle3' in nm:G=np.array([2.0,1.98,1.9])
 light['gain'][nm]=[round(float(x),3) for x in G];ref.append((np.median(alb[m]),G.mean()));print(nm.split('/')[-1],n,'alb',np.median(alb[m],0).round(3),'gain',G.round(2),[x.round(2) for x,_ in g])
light['gain']['Motion/Source/Tree0494q1_diff.png']=[.5,.52,.5] # court floor, lies under a see-through layer
for nm in ('base','plant'):light[nm]=dict(amb=list(AMB),sun=list(SUN),hemi=[0,0,0],lamp=[.45,1.7,2.9],fog=list(fogc),lift=[0,0,0])
light['dust']=dict(amb=[.10,.17,.36],sun=[.42,.62,.95],hemi=[.03,.05,.09],lamp=[.2,.6,.9],fog=list(fogc),lift=[0,0,0])
light['castF']=dict(amb=[.235,.25,.44],sun=[.47,.56,.84],hemi=[0,0,0],lamp=[.10,.07,.05],fog=[0,0,0],lift=[0,0,0])
light['castB']=dict(amb=[.26,.25,.42],sun=[.54,.56,.80],hemi=[0,0,0],lamp=[.12,.07,.05],fog=[0,0,0],lift=[0,0,0])
(w/'Work'/f'{id}-light.json').write_text(json.dumps(light,indent=1))
