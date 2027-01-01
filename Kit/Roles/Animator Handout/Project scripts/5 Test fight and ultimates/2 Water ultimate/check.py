# check.py : lens distance, weapons through the body, floor, and things in front of the fighters
import pickle,math;from pathlib import Path;from mathutils import Matrix as M,Vector as V,Quaternion as Q
D=pickle.load(open(Path(__file__).resolve().parent.parent/'Work/ult.pkl','rb'));fr,cam,PR=D['frames'],D['cam'],D['props'];NF=len(fr);print('frames',NF)
near={}
def runs(l):
 o=[]
 for f in l:
  if o and f==o[-1][1]+1:o[-1][1]=f
  else:o.append([f,f])
 return o
for n,(k,t) in PR.items():
 if k in('bubble','cone','stagefloor','fish'):continue
 rad={'octopus':.6,'seahorse':.6,'crab':.8}.get(k)
 if not rad:continue
 for w,key in(('Furina','Furina | Head'),('femme','Head')):
  c=[]
  for f in range(NF):
   o=fr[f][0];P=V(cam[f][0]);h=M(o[key])@V((0,0,.6));g=V(t[f][0]);s=max(t[f][2])
   if s<.05 or (g-P).length>(h-P).length:continue
   d=(h-P).normalized();off=(g-P-d*(g-P).dot(d)).length/(g-P).length*(h-P).length
   if (g-P).dot(d)>0 and off<rad*s*.8*(h-P).length/(g-P).length:c.append(f)
  if c:print('IN FRONT OF FACE',n,'->',w,runs(c))
 m=min(((V(t[f][0])-V(cam[f][0])).length-rad*max(t[f][2]),f) for f in range(NF) if max(t[f][2])>.05);print('nearest to lens',n,round(m[0],2),'at',m[1])
b=[f for f in range(NF) if (lambda T,a,c:min((abs(x.x)<.95 and abs(x.y)<.45 and -.95<x.z<.95) and 1 or 0 for x in [T@(a+(c-a)*u) for u in (.35,.5,.65,.8,1)]) or any(abs(x.x)<.95 and abs(x.y)<.45 and -.95<x.z<.95 for x in [T@(a+(c-a)*u) for u in (.2,.35,.5,.65,.8,1)]))(M(fr[f][0]['Furina | Torso']).inverted(),V(fr[f][1]['A_grip']),V(fr[f][1]['A_tip']))];print('SWORD IN BODY',runs(b))
b=[f for f in range(NF) if any(abs(x.x)<.55 and abs(x.y)<.55 and .1<x.z<1.2 for x in [M(fr[f][0]['Furina | Head']).inverted()@(V(fr[f][1]['A_grip']).lerp(V(fr[f][1]['A_tip']),u/12)) for u in range(1,13)])];print('SWORD IN HEAD',runs(b))
print('tip to lens',min(((V(p['A_tip'])-V(cam[f][0])).length,f) for f,(_,p) in enumerate(fr)))
j=[max((V(fr[f][0][k][i][3] for i in range(3))-V(fr[f-1][0][k][i][3] for i in range(3))).length for k in ('Furina | Torso','LowerTorso')) for f in range(1,NF)];print('largest steps outside the changes of place',sorted(((round(x,2),i+1) for i,x in enumerate(j) if x<100),reverse=True)[:5])

import json;B=json.load(open(Path(__file__).resolve().parent/'boxes.json'));print('camera to box',min((math.hypot(max(0,abs(P[0]-x)-a/2),max(0,abs(P[1]-y)-b/2)) if P[2]<h+1 else 99,f) for f,(P,_,_,_) in enumerate(cam) for x,y,a,b,h in B))
g=[];F=V((8.2,78,0))
for f in range(0,142):
 T=M(fr[f][0]['Furina | Torso']);d=T.to_3x3()@V((0,1,0));e=F-T.translation;g.append((round(math.degrees(V((d.x,d.y)).angle(V((e.x,e.y))))),f))
print('chest more than 50 degrees off femme',runs([f for a,f in g if a>50]))

cs=[(V(cam[f][0])-V(cam[f-1][0])).length for f in range(1,NF)];print('CAMERA largest step',sorted(((round(x,2),i+1) for i,x in enumerate(cs)),reverse=True)[:5],'largest turn deg',sorted(((round(math.degrees(Q(cam[f][1]).rotation_difference(Q(cam[f-1][1])).angle),1),f) for f in range(1,NF)),reverse=True)[:5])
pj=[max((M(fr[f][0][k]).translation-M(fr[f-1][0][k]).translation).length for k in fr[0][0] if k.startswith('Furina')) for f in range(1,NF)];print('Furina parts largest step',sorted(((round(x,2),i+1) for i,x in enumerate(pj)),reverse=True)[:6])
o=[]
for n,(k,t) in PR.items():
 if k in('bubble','cone'):continue
 for f in range(1,NF):
  a,b=t[f-1],t[f];sa,sb=max(a[2]),max(b[2])
  if sa>.05 and sb>.05 and (V(a[0])-V(b[0])).length>4 or abs(sa-sb)>.9 and k in('octopus','seahorse','crab','fish','arch','wheel','ledge'):o.append((n,f,round((V(a[0])-V(b[0])).length,1),round(sa,2),round(sb,2)))
print('PROP JUMPS',o[:14])
F0=V((3.8,25.2,0));print('Furina to box',min((round(math.hypot(max(0,abs(F0[0]-x)-a/2),max(0,abs(F0[1]-y)-b/2)),1)) for x,y,a,b,h in B))
