import pickle,math,json;from pathlib import Path;from mathutils import Vector as V,Quaternion as Q
W=Path(__file__).resolve().parent.parent/'Work';D=pickle.load(open(W/'ult.pkl','rb'));o={}
for f in(40,63):
 P,q,l,_=D['cam'][f];t=math.tan(math.radians(l)/2);o[f]=[]
 for n,(k,tr) in D['props'].items():
  if max(tr[f][2])<.05 or k in('stagefloor',):continue
  v=Q(q).inverted()@(V(tr[f][0])-V(P))
  if v.z<0:
   x,y=.5+v.x/-v.z/t/.5625/2,.5-v.y/-v.z/t/2
   if 0<x<1 and 0<y<1:o[f].append((n,k,x,y))
json.dump(o,open(W/'labels.json','w'))
