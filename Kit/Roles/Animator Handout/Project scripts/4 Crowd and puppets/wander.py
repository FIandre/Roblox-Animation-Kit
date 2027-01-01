# wander.py : where the slimes hop. They have no brain: every hop has its own random length, direction and pause; nobody keeps a lane, nobody follows the mages, nobody listens.
# The only rules are the ones of the place: not through mages, slimes, houses, trees or rubble, not into the lens, not in front of the house attack. Same seed = same walk.   python wander.py : numbers and a map
import json,numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work';T0,T1=930,1440;N=T1-T0;R=4.35                 # R : half width of a slime at rest
F=np.load(W/'IN2-army-free.npz');free=F['dist'];fx,fy,fs=float(F['x0']),float(F['y0']),float(F['step'])
def room(x,y):i,j=(np.asarray(x)-fx)/fs,(np.asarray(y)-fy)/fs;ok=(i>=0)&(j>=0)&(i<free.shape[1])&(j<free.shape[0]);return np.where(ok,free[np.clip(j,0,free.shape[0]-1).astype(int),np.clip(i,0,free.shape[1]-1).astype(int)],0)
CAM=json.loads((W/'IN2.json').read_text())['cam'];EYE=np.array([[c[0][0],-c[0][2],c[0][1]] for c in CAM[T0:T1]],float)
def rubble():                                                             # low blocks of everything that breaks, every 5 pictures from 1120 on
 n=json.loads((W/'IN2-blocks.json').read_text());b=(W/'IN2-blocks.bin').read_bytes();L=[]
 for h in n['sets']:
  if h['name']!='tower':L.append((h['f0'],h['n'],np.frombuffer(b,'<f4',h['n']*h['blocks']*7,h['rt']).reshape(h['n'],h['blocks'],7),np.linalg.norm(np.frombuffer(b,'<f4',h['blocks']*3,h['half']).reshape(-1,3),axis=1)*.6))
 o={}
 for t in range(1120,T1,5):
  q=[];z=[]
  for f0,m,r,s in L:
   if t>=f0:a=r[min(t-f0,m-1)];k=a[:,2]<9;q.append(a[k][:,:2]);z.append(s[k])
  o[t]=(np.concatenate(q),np.concatenate(z)) if q else (np.zeros((0,2)),np.zeros(0))
 return o
def plan(mages,seed):
 """mages: {id:way [(picture,x,y,heading)]} -> {slime:[hop,...]}, a hop = dict(t0,t1,to,H,h1,crouch,flat,wait) ; the pictures of the two house jumps are left out (armyC.py puts them in)"""
 rg=np.random.default_rng(seed);t=np.arange(T0,T1);RUB=rubble();M={k:np.stack([np.interp(t,[q[0] for q in w],[q[i] for q in w]) for i in(1,2)],1) for k,w in mages.items()}
 reach={k:np.where((k=='E5')&(t>1164)&(t<1246),7.8,7.2) for k in M};S={};OUT={};BUMP=[]
 look=[('E5',1160,1236)];HOUSE={'P4':[(1170,1181,(595.9,303.4)),(1181,1200,(592,279.6)),(1203,1220,(592,273.6)),(1245,1262,(593.5,302.6))],'H4':[(1194,1212,(611.5,303.4)),(1212,1226,(606,283.1)),(1232,1244,(607.5,293.6))]}
 def rub(p,f):
  if f<1120:return 9.
  q,s=RUB[1120+min(int(f)-1120,(T1-1121)//5*5)//5*5];return float((np.hypot(*(q-p).T)-s).min()) if len(q) else 9.
 def track(p0,p1,a,b,hold):                                                # places in the pictures a..hold : hop from a to b, then standing
  f=np.arange(a,hold);u=np.clip((f-a)/max(b-a,1),0,1)[:,None];return f,p0+(p1-p0)*u
 def cost(id,p0,p1,a,b,hold,gap,back=False):
  if back:f=np.arange(hold,b+1);u=np.clip((f-a)/max(b-a,1),0,1)[:,None];q=p1+(p0-p1)*u
  else:f,q=track(p0,p1,a,b,hold)
  k=f-T0;w=(k>=0)&(k<N);f,q,k=f[w],q[w],k[w]
  if not len(k):return 0.
  if room(*q.T).min()<min(R+.55,float(room(*p0))-.05):return None
  for m,P in M.items():
   d=np.hypot(*(P[k]-q).T)-reach[m][k]-.7*(f>1322)
   if d.min()<0:return None
  for o,P in S.items():
   if o==id:continue
   d=np.hypot(*(P[k]-q).T)
   if np.nanmin(np.where(np.isnan(d),99,d)-1.5*(f>1322))<gap.get(o,10.4):return None
  for v in range(b,hold,5):                                                # rubble only counts where it lands: it hops over blocks
   if v>=1120 and not back and rub(p1,v)<min(R+.5,rub(p0,v)-.05):return None
  e=EYE[k];near=np.hypot(*(e[:,:2]-q).T);z=e[:,2]
  if ((near<np.where((k+T0>1062)&(k+T0<1114),25,15))&(z<34)).any():return None
  for n,t0,t1 in look+[('P4',1246,1262),('H4',1198,1250)]:                  # nobody stands in the line from the lens to the house attack
   if n==id or n not in {**M,**S}:continue
   c=(f>=t0)&(f<=t1)
   if c.any():
    G=(M.get(n) if n in M else S[n])[k[c]];v=G-e[c][:,:2];l=np.hypot(*v.T);s=np.clip(((q[c]-e[c][:,:2])*v).sum(1)/l**2,0,1);d=np.hypot(*(e[c][:,:2]+v*s[:,None]-q[c]).T);top=z[c]*(1-s)+3*s
    if ((d<R+1.0)&(s*l<l-6)&(top<8.5)).any():return None
  x,y=p1;return 1.3*max(0,599-x,x-700)/6+1.1*max(0,293-y,y-331)/4+.35*abs(y-311)/10
 last={}
 def oneway(trail,to):                                                      # how far it has now gone in one direction (turns under 55 degrees): it must never look as if it walks somewhere
  v=to-trail[-1];ref=v;n=0
  for i in range(len(trail)-1,0,-1):
   s_=trail[i]-trail[i-1]
   if (s_@ref)<.57*np.hypot(*s_)*np.hypot(*ref):break
   v=v+s_;ref=s_;n+=1
  return float(np.hypot(*v)) if n else 0.
 def hop(id,p,h,a,back=False,until=None,short=False,trail=()):                                  # one random hop that begins at picture a (back: that lands at a)
  best=[];others=[(o,P) for o,P in S.items() if o!=id and not np.isnan(P[a-T0]).any()]
  for n in range(200):
   g={};r=rg.random();d=(1.+3*rg.random()) if r<.22 else 4+4*rg.random() if r<.62 else 8+5*rg.random();way=rg.uniform(0,360);v=np.array([np.cos(np.radians(way)),np.sin(np.radians(way))]);to=p+v*d;bump=None
   if not back and others and a<1285 and rg.random()<.42:                              # it does not look where it goes: into another slime
    o,P=others[rg.integers(len(others))];w=P[a-T0]-p;l=np.hypot(*w)
    if 10.6<l<21:to=P[a-T0]-w/l*9.25;d=np.hypot(*(to-p));g={o:9.2};bump=o
   air=int(np.clip(round(8.6+.62*d+rg.uniform(-.8,1.6)),8,17));r=rg.random();rest=int(rg.uniform(5,9) if r<.46 else rg.uniform(10,18) if r<.84 else rg.uniform(22,38))
   if short:rest=int(rg.uniform(7,10))
   if until and a+air>until:continue
   if len(trail)>1 and oneway(trail,to)>12.:continue
   if bump and last.get(id,(0,0))[0]==bump and a-last[id][1]<55:continue
   if back:c=cost(id,p,to,a-air,a,a-air-rest-8,g,True)
   else:c=cost(id,p,to,a,a+air,a+air+rest+(10 if short else 24),g)
   if c is None:continue
   best.append((c-(1.5 if bump else 0)+rg.gumbel()*.55,to,air,rest,bump,d,way))
   if len(best)>=7:break
  return min(best,key=lambda q:q[0]) if best else None
 def shape(d,air):return dict(H=.0162*air*air*rg.uniform(.9,1.15),crouch=float(np.clip(.93-.013*air,.7,.85)),flat=float(np.clip(.92-.0155*air,.66,.82)),wait=float(rg.uniform(2.6,4.4)))
 def turn(h,way):                                                          # mostly it looks where it hops, often not
  r=rg.random();w=way-90+(rg.uniform(-25,25) if r<.62 else rg.uniform(-150,150));return h+(w-h+180)%360-180 if r<.9 else h+rg.uniform(-40,40)
 def fill(id,a,b,p,q=None):
  k=np.arange(max(a,T0),min(b,T1));u=np.clip((k-a)/max(b-a,1),0,1)[:,None];S[id][k-T0]=p if q is None else p+(q-p)*u
 # --- P4 and H4 before the house: walked backwards from the place they jump from
 for id in('P4','H4'):
  S[id]=np.full((N,2),np.nan);p=np.array(HOUSE[id][0][2]);a,b,_=HOUSE[id][0];fill(id,a,b+1,p);L=[];q0=p
  for a,b,to in HOUSE[id][1:]:fill(id,a,b,q0,np.array(to));q0=np.array(to);nx=[z[0] for z in HOUSE[id] if z[0]>=b];fill(id,b,(nx[0] if nx else b)+1,q0)
  a=HOUSE[id][0][0]
  while a>T0+14:
   c=hop(id,p,0.,a,True,trail=[l['to'] for l in L]+[p])
   if c is None:raise ValueError('stuck '+id+' '+str(a))
   _,to,air,rest,_,d,way=c;L.append(dict(t0=a-air,t1=a,to=p,d=d,way=way+180,air=air));fill(id,a-air,a,to,p);fill(id,a-air-rest,a-air,to);p=to;a-=air+rest
  fill(id,T0,max(a,T0)+1,p);h=rg.uniform(0,360);OUT[id]=dict(start=(p,h),hops=[]);
  for l in L[::-1]:h=turn(h,l['way']);OUT[id]['hops'].append(dict(t0=l['t0'],t1=l['t1'],to=l['to'],h1=h,**shape(l['d'],l['air'])))
 # --- everybody else, forward in time
 Q=[]
 for id in('P1','H1','P2','H2','P3','H3'):
  S[id]=np.full((N,2),np.nan)
  for n in range(4000):
   p=np.array([rg.uniform(622,700),rg.uniform(295,322)])
   if cost(id,p,p,T0,T0+1,T0+40,{}) is not None and all(np.isnan(P[0]).any() or np.hypot(*(P[0]-p))>17 for o,P in S.items() if o!=id):break
  else:raise ValueError('no start')
  a=T0+int(rg.uniform(3,14));fill(id,T0,a+1,p);h=rg.uniform(0,360);OUT[id]=dict(start=(p,h),hops=[]);Q.append([a,id,p,h])
 for id,a in(('P4',1262),('H4',1244)):Q.append([a+int(rg.uniform(8,14)),id,np.array(HOUSE[id][-1][2]),rg.uniform(0,360)]);fill(id,a,Q[-1][0]+1,Q[-1][2])
 past={q[1]:[] for q in Q};undo={}
 while Q:
  Q.sort(key=lambda q:q[0]);a,id,p,h=Q.pop(0)
  if a>T1-40:fill(id,a,T1,p);continue
  tr=[q[1] for q in past[id]]+[p];c=hop(id,p,h,a,trail=tr) or hop(id,p,h,a,short=True,trail=tr)
  if c is None:                                                            # hemmed in: take back the last hops and throw the dice again
   n=undo[id]=undo.get(id,0)+1
   if n>60:raise ValueError('stuck %s %d'%(id,a))
   for _ in range(min(len(past[id]),1+n%4)):a,p,h=past[id].pop();OUT[id]['hops'].pop()
   BUMP[:]=[q for q in BUMP if not(q[1]==id and q[0]>a) and not(q[2]==id and q[0]>a)];S[id][a-T0+1:]=np.nan;Q.append([a,id,p,h]);continue
  _,to,air,rest,bump,d,way=c;past[id].append((a,p,h))
  if bump:way=np.degrees(np.arctan2(*(to-p)[::-1]));last[id]=(bump,a);last[bump]=(id,a)
  h=turn(h,way);OUT[id]['hops'].append(dict(t0=a,t1=a+air,to=to,h1=h,**shape(d,air)));fill(id,a,a+air,p,to);fill(id,a+air,a+air+rest+1,to)
  if bump:BUMP.append((a+air,id,bump));rest=int(rg.uniform(8,13)) if rest>13 else rest
  Q.append([a+air+rest,id,to,h])
 if seed==33:
  # At the end of the hop H1 spreads into H3. Both recoil as H3 springs clear.
  # Three offscreen targets have moved by touchdown. Omit their failed contacts.
  BUMP=[(1121,'H1','H3')]
  for who,frame,offset in [('H1',1119,(.967,-.395)),('H3',1111,(-.967,.395))]:
   hops=OUT[who]['hops']
   j=next(i for i,h in enumerate(hops) if h['t1']==frame)
   prev,cur,nxt=hops[j-1:j+2];cur['to']=cur['to']+np.array(offset)
   fill(who,cur['t0'],frame,prev['to'],cur['to'])
   fill(who,frame,nxt['t0'],cur['to'])
   fill(who,nxt['t0'],nxt['t1'],cur['to'],nxt['to'])
 return OUT,BUMP,S,M
if __name__=='__main__':
 import armyC as A
 O,B,S,M=A.WALK;print('seed',A.SEED,'bumps',[(a,b,c) for a,b,c in B if 1034<=a<=1345])
 for k in sorted(S):
  H=[h for h in O[k]['hops'] if 1050<h['t1']<1343];P=S[k];g=lambda f:tuple(P[f-T0].round().astype(int));print(k,len(H),'hops',*[f'{f}:{g(f)}' for f in(1059,1100,1150,1200,1250,1300,1335)],'facing',round(O[k]['hops'][-1]['h1']%360))
