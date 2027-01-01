# golemskin.py SHEET.rgba W H OUT.json : reads the texel colours of the golem's eight boxes from the owner's texture sheet (one texel = 8.43 pixels).
import sys,json,numpy as np
W,H=int(sys.argv[2]),int(sys.argv[3]);im=np.fromfile(sys.argv[1],np.uint8).reshape(H,W,4)[...,:3].astype(float)
def face(x0,x1,y0,y1,nx,ny):
 o=[]
 for j in range(ny):
  for i in range(nx):
   a,b=x0+(x1-x0)*(i+.28)/nx,x0+(x1-x0)*(i+.72)/nx;c,d=y0+(y1-y0)*(j+.28)/ny,y0+(y1-y0)*(j+.72)/ny
   s=im[max(0,round(c)):max(1,round(d)+1),max(0,min(W-2,round(a))):min(W,round(b)+1)].reshape(-1,3);o.append(np.median(s,axis=0))
 return np.array(o).reshape(ny,nx,3)
def row(x,y0,y1,w,h):
 r=[];
 for k,n in enumerate(w):r.append(face(x[k],x[k+1],y0,y1,n,h))
 return r
# sheet order of the side faces; every face is stored as seen from outside, first row on top
B={}
def box(name,size,sides,order,top,bottom):B[name]=dict(size=size,**{k:v for k,v in zip(order,sides)},top=top,bottom=bottom)
P=8.43
def cuts(x0,w,p=P):
 r=[x0]
 for n in w:r.append(r[-1]+n*p)
 return r
# image columns start: head 810.5, nose 810.5, body 591.5, waist 827.5, arms 405.5, legs 388.5 / 582.5
h=row(cuts(810.5,[8,8,8,8],8.42),68,152.4,[8,8,8,8],10);box('head',(8,10,8),h,('back','right','front','left'),face(945.5,1013,0,68,8,8),face(878,945.5,0,68,8,8))
n=row(cuts(810.5,[2,2,2,2],8.45),17.5,51.3,[2,2,2,2],4);box('nose',(2,4,2),n,('back','right','front','left'),face(844.4,861.3,.5,17.5,2,2),face(827.5,844.4,.5,17.5,2,2))
b=row(cuts(591.5,[18,11,18,11],8.42),431,532,[18,11,18,11],12);box('body',(18,12,11),b,('back','right','front','left'),face(836,987.6,338,431,18,11),face(684.5,836,338,431,18,11))
w=row([827.5,905.3,954,1030,1080],642,684.3,[9,6,9,6],5);box('waist',(9,5,6),w,('back','right','front','left'),face(954,1030,591.5,642,9,6),face(878,954,591.5,642,9,6))
a=row([405.5,440,490,523.5,574],228.6,481.6,[4,6,4,6],30);box('armL',(4,30,6),a,('back','right','front','left'),face(490,523.5,178.5,228.6,4,6),face(456.5,490,178.5,228.6,4,6))
a=row([405.5,447.5,489.5,523.5,574],540.6,793.4,[5,5,4,6],30)
a=row(cuts(405.5,[6,4,6,4],8.43),540.6,793.4,[6,4,6,4],30);armR=a
l=row(cuts(388.5,[6,5,6,5],8.43),42.5,177.6,[6,5,6,5],16);box('legR',(6,16,5),l,('back','right','front','left'),face(481.5,532,0,42.5,6,5),face(431.5,481.5,0,42.5,6,5))
l=row(cuts(582.5,[6,5,6,5],8.43),42.5,177.6,[6,5,6,5],16);box('legL',(6,16,5),l,('back','right','front','left'),face(675.5,726,0,42.5,6,5),face(625.5,675.5,0,42.5,6,5))
B['armRraw']=dict(cells=face(405.5,574,540.6,793.4,20,30))
B['armRtop']=dict(cells=face(439,524,490,540.6,10,6))
json.dump({k:{q:(v.round().astype(int).tolist() if isinstance(v,np.ndarray) else v) for q,v in d.items()} for k,d in B.items()},open(sys.argv[4],'w'))
# picture of what was read
from PIL import Image
tiles=[];X=0;S=14;can=np.full((1100,1900,3),40,np.uint8);y=10
for k,d in B.items():
 x=10;hh=0
 for q,v in d.items():
  if not isinstance(v,np.ndarray):continue
  t=np.kron(v.round().astype(np.uint8),np.ones((S,S,1),np.uint8))
  if x+t.shape[1]>1890:break
  if y+t.shape[0]>1095:break
  can[y:y+t.shape[0],x:x+t.shape[1]]=t;x+=t.shape[1]+8;hh=max(hh,t.shape[0])
 y+=hh+8 if k not in('armL',) else 0
 if k=='armL':break
Image.fromarray(can).save(sys.argv[4].replace('.json','-a.png'))
can=np.full((1000,1500,3),40,np.uint8);y=10
for k in('legR','legL','armRraw','armRtop'):
 x=10;hh=0
 for q,v in B[k].items():
  if not isinstance(v,np.ndarray):continue
  t=np.kron(v.round().astype(np.uint8),np.ones((S,S,1),np.uint8));t=t[:1000-y];can[y:y+t.shape[0],x:x+t.shape[1]]=t;x+=t.shape[1]+8;hh=max(hh,t.shape[0])
 y+=hh+8
 if y>950:break
Image.fromarray(can).save(sys.argv[4].replace('.json','-b.png'))
