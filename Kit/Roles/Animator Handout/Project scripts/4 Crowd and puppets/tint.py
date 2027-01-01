# tint.py : other hair, scarf and shirt colours for the people of the town, as own copies in Work (the skin is not touched)
import numpy as np,json
from PIL import Image
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work'
def load(n):return np.array(Image.open(W/n).convert('RGBA')).astype(float)/255
def tint(a,col,k=1.,mask=None):
 l=a[...,:3]@[.3,.59,.11];m=np.ones(l.shape) if mask is None else mask;ref=np.percentile(l[(m>.5)&(a[...,3]>.5)],60);b=np.clip((l/ref)[...,None]*np.array(col),0,1);o=a.copy();o[...,:3]=a[...,:3]*(1-m[...,None]*k)+b*m[...,None]*k;return o
def sat(a):x=a[...,:3];return (x.max(-1)-x.min(-1))/np.maximum(x.max(-1),1e-3)
HAIR={'navy':'C-navy-Handle1diff.png','copper':'C-copper-Handle2diff.png','gold':'C-gold-Handle1diff.png'};SCARF={'copper':'C-copper-Handle1diff.png','gold':'C-gold-Handle2diff.png'};BODY={'navy':'C-navy-Baby1diff.png','copper':'C-copper-Mom2diff.png','gold':'C-gold-Mom21diff.png'}
# look: avatar, hair, scarf, shirt or jacket
LOOK={'t1':('gold',(.42,.25,.15),(.16,.45,.47),(.30,.36,.44)),'t2':('copper',(.16,.13,.13),(.35,.50,.28),(.27,.33,.22)),'t3':('navy',(.62,.42,.22),None,(.45,.15,.18)),'t4':('navy',(.52,.50,.50),None,(.33,.38,.22)),'t5':('copper',(.70,.52,.28),(.22,.33,.58),(.20,.26,.42)),'t6':('gold',(.50,.20,.12),(.72,.45,.20),(.48,.30,.20)),'gold':('gold',None,(.80,.30,.22),(.30,.42,.40))}
def cloth(av,a):
 x=a[...,:3];l=x@[.3,.59,.11];s=sat(a)
 if av=='navy':m=(x[...,2]>x[...,0]*1.12)
 else:m=(s>.22)&(l<.40)&(x[...,0]>x[...,2])
 return m.astype(float)
TX={}
for k,(av,h,sc,sh) in LOOK.items():
 d={}
 for part,col,src in (('hair',h,HAIR[av]),('scarf',sc,SCARF.get(av)),('body',sh,BODY[av])):
  if col is None or src is None:continue
  a=load(src);o=tint(a,col,mask=cloth(av,a) if part=='body' else None);n=f'T-{k}-{part}.png';Image.fromarray((o*255).round().astype('u1')).save(W/n);d[src]=n
 TX[k]=d
json.dump(TX,open(W/'tint.json','w'))
if __name__=='__main__':
 for av in BODY:a=load(BODY[av]);print(av,a.shape,'cloth share',cloth(av,a).mean().round(3))
