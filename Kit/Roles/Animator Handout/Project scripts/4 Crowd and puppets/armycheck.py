# armycheck.py : numbers about Work/IN2-army.* : ground, distance between the bodies, sliding feet, house walls.   python armycheck.py [house.npy]
import sys,json,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
W=Path(__file__).resolve().parents[1]/'Work'
J=json.loads((W/'IN2-army.json').read_text());R=json.loads((W/'IN2-army-rig.json').read_text());rb=(W/'IN2-army-rig.bin').read_bytes()
B=np.fromfile(W/'IN2-army.bin','<f4').reshape(J['n'],J['stride'])
def rig(k):
 V=[];JJ=[];WW=[];N=[]
 for m in R['kinds'][k]['meshes']:
  n=m['n'];v=np.frombuffer(rb,'<f4',n*3,m['v']).reshape(-1,3);j=np.frombuffer(rb,'<u4',n*4,m['j']).reshape(-1,4);w=np.frombuffer(rb,'<f4',n*4,m['w']).reshape(-1,4)
  s=max(1,n//900);V.append(v[::s]);JJ.append(j[::s]);WW.append(w[::s])
 return np.concatenate(V),np.concatenate(JJ),np.concatenate(WW)
K={k:rig(k) for k in R['kinds']}
def pts(a,f):
 v,j,w=K[a['kind']];m=B[f-J['f0'],a['at']:a['at']+a['bones']*12].reshape(-1,3,4);h=np.c_[v,np.ones(len(v))];return np.einsum('vk,vkij,vj->vi',w,m[j],h)
gz=lambda p:np.where((p[:,1]>298.9)&(p[:,1]<317.1),-1.45,-1.61)
A=J['actors'];low={};pairs={}
for f in range(J['f0'],J['f0']+J['n'],3):
 P=[pts(a,f) for a in A]
 for a,p in zip(A,P):
  d=float((p[:,2]-gz(p)).min());low.setdefault(a['id'],[9,0]);
  if d<low[a['id']][0]:low[a['id']]=[round(d,2),f]
 c=[(p.min(0),p.max(0)) for p in P];T=[None]*len(P)
 for i in range(len(P)):
  for k in range(i+1,len(P)):
   if (np.maximum(c[i][0],c[k][0])-np.minimum(c[i][1],c[k][1])).max()>1.:continue
   T[i]=T[i] or cKDTree(P[i]);d,_=T[i].query(P[k]);e=A[i]['id']+'-'+A[k]['id'];m=float(d.min())
   if m<pairs.get(e,(9,0))[0]:pairs[e]=(round(m,2),f)
   # inside a slime: ellipsoid test
   for s,o in((i,k),(k,i)):
    if A[s]['id'][0] in 'PH':
     lo,hi=c[s];ce=(lo+hi)/2;ra=(hi-lo)/2*.93;n=int((((P[o]-ce)/ra)**2).sum(1).__lt__(1).sum())
     if n>pairs.get(e+' inside '+A[s]['id'],(0,0))[0]:pairs[e+' inside '+A[s]['id']]=(n,f)
print('lowest corner over the ground (stud, picture):',low);print('nearest pairs:');[print('  ',e,v) for e,v in sorted(pairs.items(),key=lambda x:x[0]) if 'inside' in e or v[0]<.9]
if len(sys.argv)>1:
 H=np.load(sys.argv[1]);lo,hi=H.min((0,1)),H.max((0,1))
 for a in A:
  if a['id'] not in('P4','H4','E5'):continue
  for f in range(1160,1353,2):
   p=pts(a,f);n=int(((p>lo+[0,0,3])&(p<hi-[0,1.9,9])).all(1).sum())
   if n and f<1200:print('  in the house box before the hit',a['id'],f,n)
 a=[x for x in A if x['id']=='P4'][0];p=pts(a,1200);print('P4 at 1200: centre',((p.min(0)+p.max(0))/2).round(2),'bottom',p[:,2].min().round(2));a=[x for x in A if x['id']=='H4'][0];p=pts(a,1226);print('H4 at 1226: y from',p[:,1].min().round(2),'z',p[:,2].min().round(2),p[:,2].max().round(2),'x',p[:,0].min().round(1),p[:,0].max().round(1))
