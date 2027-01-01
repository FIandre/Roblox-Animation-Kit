# The mages of the Demon King's army: nobody marches. Each one strays along a way of her own, stops where she likes and blasts something; when the queen has landed they turn to her from wherever they are.
#   python roam.py  : checks (speed, distances to each other, to walls, to the lens) and a map     Blender axes (X,-Z,Y), pictures of the film
import json,sys,math
from pathlib import Path
import numpy as np
def gauss(a,s,axis=-1,mode='reflect'):                                  # the same as scipy.ndimage.gaussian_filter1d, without scipy (Blender has none)
 r=int(4*s+.5);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();a=np.moveaxis(np.asarray(a,float),axis,0);p=[(r,r)]+[(0,0)]*(a.ndim-1)
 q=np.pad(a,p,mode={'reflect':'symmetric','nearest':'edge'}[mode]);return np.moveaxis(np.apply_along_axis(lambda x:np.convolve(x,k,'valid'),0,q),0,axis)
W=Path(__file__).resolve().parents[1]/'Work';CRASH,BLOW2,QUEEN,COMMAND=1200,1226,1250,1327;THRONE=(630.,308.)
def to(p,q):return math.degrees(math.atan2(-(q[0]-p[0]),q[1]-p[1]))                                              # heading from p to q (0 = +y, 90 = -x)
# id: size, first step, end place, way as (picture,x,y); the same place twice = she stands there
ROUTE=dict(
 E1=(3.75,3.,[(950,648,318),(1010,662,318),(1059,673,311),(1082,678.5,306.5),(1101,680,300.8),(1134,680,300.8),(1160,676,301.5),(1190,670.5,307.5),(1236,672,311),(1400,672,311)]),
 C1=(3.65,8.,[(950,652,309),(1010,655,317.5),(1059,664,319.5),(1077,669.5,317.5),(1124,669.5,317.5),(1150,675,311),(1182,682,307.5),(1212,686,303),(1240,684.5,307.5),(1400,684.5,307.5)]),
 E2=(3.6,0.,[(950,672,303),(1010,666,297),(1059,663,302.5),(1078,659,298.5),(1096,662.8,298),(1115,668,303.3),(1158,668,303.3),(1182,661,300),(1212,655,297),(1238,657,302),(1400,657,302)]),
 C2=(3.75,5.,[(950,634,318),(1010,643,327),(1059,650,326),(1085,656,331),(1110,663,328),(1127,661,323.5),(1139,658,321.5),(1173,658,321.5),(1196,662,327),(1222,668,328.5),(1244,667,324),(1400,667,324)]),
 E3=(3.7,10.,[(950,621,304),(1010,633,297),(1059,641,301),(1080,646.5,303.5),(1097,649.5,307.5),(1108,648.5,310.3),(1143,648.5,310.3),(1166,643,306),(1192,645,301),(1218,650,304),(1242,649,309),(1400,649,309)]),
 C3=(3.6,2.,[(950,632,297),(1010,638,303.5),(1059,632.5,310.5),(1085,627,304.5),(1110,625.5,297),(1135,628,291.5),(1160,627.5,293.5),(1190,633,299),(1228,640.5,302.5),(1400,640.5,302.5)]),
 E4=(3.7,7.,[(950,686,333),(1010,694,327),(1059,699,318),(1085,694,311.5),(1108,688.5,308),(1124,688.5,308),(1147,694,312),(1175,701.5,308),(1205,704,302.5),(1240,699,308.5),(1400,699,308.5)]),
 C4=(3.7,0.,[(950,621,307),(1010,629,315),(1059,626,322),(1085,618,320.5),(1108,622.5,325),(1126,622.5,325),(1152,630.5,326),(1184,639,323.5),(1212,648,317.5),(1242,656.5,319),(1400,656.5,319)]),
 E5=(3.8,6.,[(950,589,304),(1005,585.5,312),(1040,592.5,315.5),(1070,598.5,317),(1097,604,309),(1124,610.5,301.5),(1150,619.6,302.8),(1400,619.6,302.8)]))
# what they destroy:  who, picture of the thrust, picture of the hit, place, how she swings the lantern, how long she holds it
BLAST=[dict(by='C1',fire=1090,hit=1097,at=(565.5,331.,75.5),swing='over',hold=17,what='north gate tower, battlements'),
 dict(by='E1',fire=1115,hit=1118,at=(648.5,283.,17.),swing='low',hold=12,what='second house, roof'),
 dict(by='E3',fire=1125,hit=1131,at=(566.,284.,75.),swing='over',hold=14,what='south gate tower, battlements'),
 dict(by='E2',fire=1138,hit=1140,at=(687.,319.,.6),swing='side',hold=10,what='stone slabs beside the road'),
 dict(by='C2',fire=1151,hit=1154,at=(661.,283.5,12.),swing='over',hold=11,what='second house, front wall')]
FACE={'E5':[(1150,-92.),(1153,-92.),(1170,-233.),(1238,-233.),(1254,-268.),(1400,-268.)]}
def place(P):
 """the way: even pace, soft corners, soft stops"""
 P=np.array(P,float);t=np.arange(880,1471.);X=gauss(np.stack([np.interp(t,P[:,0],P[:,k]) for k in(1,2)],1),6.,axis=0,mode='nearest')
 return lambda f:np.stack([np.interp(f,t,X[:,k]) for k in(0,1)],-1)
def way(id):
 """keys (picture,x,y,heading): she looks where she walks; standing she turns to what she destroys, at the end to the queen"""
 at=place(ROUTE[id][2]);T=np.arange(950,1401,4.);p=at(T);v=np.stack([at(f+1)-at(f-1) for f in T])/2;sp=np.hypot(*v.T);K=[];hold=[]
 for b in [b for b in BLAST if b['by']==id]:hold.append((b['fire']-13,b['fire']+b['hold'],to(at(b['fire']),b['at'])))
 end=ROUTE[id][2][-2]
 if id not in FACE:hold.append((end[0]+8,1400,to(end[1:],THRONE)))
 fc=FACE.get(id);lim=fc[0][0] if fc else 1e9
 for f,q,s in zip(T,v,sp):
  h=next((h for a,b,h in hold if a<=f<=b),None)
  if f>=lim:continue
  if h is not None:K.append((f,h))
  elif s>.09 and not any(a-9<f<b+9 for a,b,_ in hold):K.append((f,math.degrees(math.atan2(-q[0],q[1]))))
 K=K+(fc or []);K.sort();h=[K[0][1]]
 for _,x in K[1:]:h.append(h[-1]+(x-h[-1]+180)%360-180)
 H=np.interp(T,[k[0] for k in K],h);fix=np.array([any(b['by']==id and b['fire']-6<=f<=b['fire']+b['hold'] for b in BLAST) for f in T])
 # nobody spins faster than 5.5 degrees in a picture
 for _ in range(400):
  d=np.diff(H);o=np.abs(d)>22
  if not o.any():break
  for i in np.nonzero(o)[0]:e=(abs(d[i])-22)*.5*np.sign(d[i]);a,b=(0,1) if fix[i] else (1,0) if fix[i+1] else (.5,.5);H[i]+=e*a;H[i+1]-=e*b
 return [(float(f),float(a[0]),float(a[1]),float(x)) for f,a,x in zip(T,p,H)]
def acts(id,kind,ts,tk,cmd,carry,left=(-.30,.02,1.0)):
 """pose of a roaming mage: she looks about, swings the lantern, blasts, starts at the crash of the house, falls to a knee before the queen"""
 rg=np.random.default_rng([ord(id[0]),int(id[1]),5]);c=np.array(carry);rh=[];tw=[];le=[];hy=[];hp=[];lh=[];W_=dict((round(k[0]),k) for k in way(id));B=[b for b in BLAST if b['by']==id];busy=[(b['fire']-14,b['fire']+b['hold']+14) for b in B]
 f=1030+rg.uniform(0,14)                                                 # looks about while she strays
 while f<ts-6:
  if not any(a-3<f<b+3 for a,b in busy):
   s=rg.uniform(-1,1);hy.append((f,float(s*38)));hp.append((f,float(rg.uniform(-3,9))));q=c+np.array([rg.uniform(-.02,.06),rg.uniform(-.10,.07),rg.uniform(-.05,.09)]);rh.append((f,tuple(q)));tw.append((f,float(-s*5)));le.append((f,float(rg.uniform(-3,1))));lh.append((f,tuple(np.array(left)+[rg.uniform(-.05,.03),rg.uniform(-.05,.10),rg.uniform(-.03,.08)])))
  f+=rg.uniform(13,25)
 for b in B:
  t,h=b['fire'],b['hold'];p=place(ROUTE[id][2])(t);e=math.atan2(b['at'][2]-5.2,math.hypot(b['at'][0]-p[0],b['at'][1]-p[1]));E=math.degrees(e);out=(.16,.42*math.cos(e),1.38+.42*math.sin(e))
  up,tu,lu={'over':((.25,.07,1.76),-14.,6.),'low':((.36,-.05,1.02),-22.,2.),'side':((.50,.05,1.42),-26.,3.)}[b['swing']]
  rh+=[(t-13,tuple(c)),(t-6,up),(t-3,tuple(np.array(up)+[0,-.02,.01])),(t+1,out),(t+4,tuple(np.array(out)-[0,.07,-.03])),(t+h,tuple(np.array(out)-[0,.02,0])),(t+h+13,tuple(c))]
  lh+=[(t-13,left),(t-4,(-.24,.24,1.15)),(t+1,(-.36,-.12,1.06)),(t+h,(-.34,-.08,1.04)),(t+h+13,left)]
  tw+=[(t-13,0.),(t-4,tu),(t+1,17.),(t+h,12.),(t+h+13,0.)];le+=[(t-13,0.),(t-4,lu),(t+1,-9.+E*.28),(t+4,-3.+E*.28),(t+h,-5.+E*.2),(t+h+13,0.)]
  hy+=[(t-13,0.),(t-4,-tu*.7),(t+1,-14.),(t+h,-9.),(t+h+13,0.)];hp+=[(t-13,2.),(t-4,E*.7),(t+h+3,E*.75),(t+h+14,2.)]
 a=to(place(ROUTE[id][2])(ts),(598,278))-W_[min(W_,key=lambda k:abs(k-ts))][3];a=float(np.clip((a+180)%360-180,-58,58))
 rh+=[(ts-2,tuple(c)),(ts+6,tuple(c+[.03,.02,.08])),(ts+26,tuple(c))];lh+=[(ts-2,left),(ts+7,tuple(np.array(left)+[.02,.08,.12])),(ts+26,left)]
 hy+=[(ts-2,0.),(ts+6,a),(ts+17,a*.6),(ts+34,0.)];tw+=[(ts-2,0.),(ts+7,a*.35),(ts+26,a*.08),(ts+38,0.)];hp+=[(ts-2,0.),(ts+7,7.)];le+=[(ts-2,0.),(ts+5,4.),(ts+17,0.)]
 low=c+[-.05,.05,.24];k=cmd
 rh+=[(tk,tuple(c)),(tk+16,tuple(low)),(k-12,tuple(low)),(k,(.17,.27,1.50))];lh+=[(tk,left),(tk+16,(-.20,.27,1.02)),(k-12,(-.20,.27,1.02)),(k,(-.06,.31,1.12))]
 q=QUEEN+4+(ts-CRASH)*.4;hp+=[(q,21.)]+([(tk+1,19.)] if tk+1>q+5 else [])+[(tk+17,-17.),(k-13,-15.),(k-1,-31.)];le+=[(tk,0.),(tk+16,-7.),(k-13,-7.),(k,-21.)]
 for L in(rh,lh,tw,le,hy,hp):L.sort(key=lambda x:x[0])
 for L in(rh,lh,tw,le,hy,hp):
  i=1
  while i<len(L):
   if L[i][0]-L[i-1][0]<2.5 and L[i][0]<1240:L.pop(i)
   else:i+=1
 return dict(rh=rh,lh=lh,twist=tw,lean=le,hy=hy,hp=hp,kneel=[(tk,0.),(tk+17,1.)])
if __name__=='__main__':
 import itertools
 F=np.load(W/'IN2-army-free.npz');D=F['dist'];x0,y0,st=float(F['x0']),float(F['y0']),float(F['step']);cam=json.loads((W/'IN2.json').read_text())['cam'];t=np.arange(1050,1346);A={k:place(v[2])(t) for k,v in ROUTE.items()}
 for k,p in A.items():
  sp=np.hypot(*np.gradient(p,axis=0).T);w=np.array(way(k));h=np.abs(np.diff(w[:,3])/4)[25:98];free=np.array([D[int((q[1]-y0)/st),int((q[0]-x0)/st)] for q in p]);eye=np.array([[cam[f][0][0],-cam[f][0][2],cam[f][0][1]] for f in t])
  l=np.sqrt(((p-eye[:,:2])**2).sum(1)+(np.maximum(0,eye[:,2]-7.4))**2);i=int(l.argmin());j=int(free.argmin());print(k,'fastest',round(float(sp.max()),2),'turn/pic',round(float(h.max()),1),'wall',round(float(free.min()),1),'at',t[j],'lens',round(float(l.min()),1),'at',t[i])
 for b in BLAST:
  w=np.array(way(b['by']));p=place(ROUTE[b['by']][2])(b['fire']);print('  aim off by',b['by'],[round(float(np.interp(f,w[:,0],w[:,3])-to(p,b['at'])+180)%360-180) for f in (b['fire']-6,b['fire'],b['fire']+b['hold'])])
 for a,b in itertools.combinations(A,2):
  d=np.hypot(*(A[a]-A[b]).T);i=int(d.argmin())
  if d[i]<8:print('  near',a,b,round(float(d[i]),1),'at',t[i],A[a][i].round(1),A[b][i].round(1))
 for b in BLAST:
  p=place(ROUTE[b['by']][2])(b['fire']);q=np.array(b['at'])
  for k in A:
   if k!=b['by']:
    m=A[k][b['fire']-1050];u=np.clip((m-p)@(q[:2]-p)/((q[:2]-p)@(q[:2]-p)),0,1);d=np.hypot(*(p+u*(q[:2]-p)-m));z=6+u*(q[2]-6)
    if d<4.5:print('  bolt of',b['by'],'passes',k,round(float(d),1),'at height',round(float(z),1))
 # picture of each mage in the film: angle from the centre / half width
 print('   seen (share of the half picture width, x height); | > 1 = outside');T=(1064,1075,1085,1097,1110,1118,1126,1140,1154,1162,1172,1184)
 print('      '+''.join('%7d'%f for f in T))
 V=dict(A);V.update({'*'+b['what'][:12]:np.tile(np.array(b['at'])[:2],(len(t),1)) for b in BLAST})
 Z={'*'+b['what'][:12]:b['at'][2] for b in BLAST}
 for k,p in V.items():
  o=''
  for f in T:
   c=cam[f];e=np.array([c[0][0],-c[0][2],c[0][1]]);a=np.array([c[1][0],-c[1][2],c[1][1]]);z=a-e;z/=np.linalg.norm(z);r=np.cross(z,(0,0,1));r/=np.linalg.norm(r);u=np.cross(r,z);q=np.r_[p[f-1050],Z.get(k,3.)]-e;g=math.tan(math.radians(c[2]/2));w=q@z;x,y=(q@r)/w/g/.5625,(q@u)/w/g
   o+='   .   ' if w<0 or abs(x)>1.15 or abs(y)>1.1 else '%4.1f%s%2.0f'%(x,'/',y*10)
  print('%-6s'%k[:14],o)
 if len(sys.argv)>1:
  from PIL import Image,ImageDraw
  s=9;im=Image.new('RGB',(150*s,75*s),(18,24,34));g=ImageDraw.Draw(im);X=lambda x,y:((x-590)*s,(350-y)*s)
  for i in range(0,150*2):
   for j in range(0,75*2):
    if D[int((275+j/2-y0)/st),int((590+i/2-x0)/st)]<=0:q=X(590+i/2,275+j/2+.5);g.rectangle([*q,q[0]+s/2,q[1]+s/2],fill=(80,80,90))
  g.rectangle([*X(590,317.1),*X(740,298.9)],outline=(70,80,100))
  for (k,p),c in zip(A.items(),['#d86bff','#7fd0ff','#ff6bb5','#4fa0ff','#b07bff','#9fe8ff','#ff8f8f','#5fd7c0','#ffd24f']):
   g.line([X(*q) for q in p],fill=c,width=2);[g.text(X(*p[f-1050]),str(f)[1:],fill=c) for f in range(1060,1250,30)];g.ellipse([X(*p[-1])[0]-5,X(*p[-1])[1]-5,X(*p[-1])[0]+5,X(*p[-1])[1]+5],fill=c);g.text((X(*p[-1])[0]+7,X(*p[-1])[1]-5),k,fill='white')
  im.save(sys.argv[1])
