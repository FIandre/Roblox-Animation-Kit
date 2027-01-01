# check.py : facing, range, weapons through bodies, things in front of faces, camera and boxes
import pickle,math,json;from pathlib import Path;from mathutils import Matrix as M,Vector as V,Quaternion as Q
H=Path(__file__).resolve().parent;D=pickle.load(open(H.parent/'Work/ult.pkl','rb'));fr,cam,PR=D['frames'],D['cam'],D['props'];NF=len(fr)
def runs(l):
 o=[]
 for f in l:
  if o and f==o[-1][1]+1:o[-1][1]=f
  else:o.append([f,f])
 return o
def inb(f,part,a,b,h,lo=.0):
 i=M(fr[f][0][part]).inverted();return any(abs(x.x)<h[0] and abs(x.y)<h[1] and h[2]<x.z<h[3] for x in [i@(a+(b-a)*(u/30)) for u in range(31) if not .36<u/30<.5 or lo==0])
T=lambda f,k:V(fr[f][1][k])
print('STAFF IN HEAD',runs([f for f in range(NF) if inb(f,'Head',T(f,'B_butt'),T(f,'B_tip'),(.55,.55,.05,1.15))]))
print('STAFF IN CHEST',runs([f for f in range(NF) if inb(f,'UpperTorso',T(f,'B_butt'),T(f,'B_tip'),(.6,.38,0,1.4))]))
print('STAFF IN LEGS',runs([f for f in range(NF) if any(inb(f,p,T(f,'B_butt'),T(f,'B_tip'),(.33,.33,-.85,0)) for p in('RightUpperLeg','LeftUpperLeg','RightLowerLeg','LeftLowerLeg'))]))
print('SWORD IN HEAD',runs([f for f in range(NF) if inb(f,'Furina | Head',T(f,'A_grip'),T(f,'A_tip'),(.55,.55,.1,1.2))]),'CHEST',runs([f for f in range(NF) if inb(f,'Furina | Torso',T(f,'A_grip').lerp(T(f,'A_tip'),.2),T(f,'A_tip'),(.95,.45,-.95,.95))]))
R={'meteor':1,'rock':.8,'bigmeteor':1.1,'flame':.35,'burst':1,'column':1.2,'spire':.9}
for w,key,fw in(('femme','Head',None),('Furina','Furina | Head',None)):
 for n,(k,t) in PR.items():
  if k not in R:continue
  c=[]
  for f in range(NF):
   g,s=V(t[f][0]),max(t[f][2][:2])
   if s<.05:continue
   if k=='column':g.z=8
   P=V(cam[f][0]);h=M(fr[f][0][key])@V((0,0,.6));d=(h-P).normalized();a=(g-P).dot(d)
   if a<=0 or a>(h-P).length:continue
   if (g-P-d*a).length<R[k]*s:c.append(f)
  if c:print('IN FRONT OF FACE',n,'->',w,runs(c))
for n,(k,t) in PR.items():
 if k in R:
  m=min(((V(t[f][0])-V(cam[f][0])).length-R[k]*max(t[f][2][:2]),f) for f in range(NF) if max(t[f][2])>.05)
  if m[0]<2.5:print('close to lens',n,round(m[0],2),'at',m[1])
g=[];rg=[]
for f in range(NF):
 o=fr[f][0];a=M(o['LowerTorso']).translation;b=M(o['Furina | Torso']).translation;d=M(o['UpperTorso']).to_3x3()@V((0,1,0));v=b-a;ang=lambda d,v:math.degrees(V((d.x,d.y)).angle(V((v.x,v.y))))
 if f<=130 and ang(d,v)>50:g.append(f)
 if f in(0,48,58,95):rg.append((f,round(V((v.x,v.y)).length,1),round(V((v.x,v.y)).length*.28,2)))
print('femme more than 50 degrees off Furina before 130',runs(g),'range studs, m',rg)
B=json.load(open(H/'boxes.json'))
for lab,pts in(('camera',[c[0] for c in cam]),('femme',[[r[3] for r in o['LowerTorso'][:3]] for o,_ in fr]),('Furina',[[r[3] for r in o['Furina | Torso'][:3]] for o,_ in fr])):print(lab,'to box',min((round(math.hypot(max(0,abs(P[0]-x)-a/2),max(0,abs(P[1]-y)-b/2)),1),f) for f,P in enumerate(pts) for x,y,a,b,h in B if P[2]<h+1))
print('Furina end heights',[(f,[round(fr[f][0][k][2][3],2) for k in('Furina | Torso','Furina | Head','Furina | RightLeg','Furina | RightArm')],round(fr[f][1]['A_tip'][2],2)) for f in(111,126,130,147)])
j=[max((V([fr[f][0][k][i][3]-fr[f-1][0][k][i][3] for i in range(3)])).length for k in('Furina | Torso','LowerTorso')) for f in range(1,NF)];print('largest steps',sorted(((round(x,2),i+1) for i,x in enumerate(j) if x<100),reverse=True)[:5])

cs=[(V(cam[f][0])-V(cam[f-1][0])).length for f in range(1,NF)];print('CAMERA largest step',sorted(((round(x,2),i+1) for i,x in enumerate(cs)),reverse=True)[:4],'largest turn deg',sorted(((round(math.degrees(Q(cam[f][1]).rotation_difference(Q(cam[f-1][1])).angle),1),f) for f in range(1,NF)),reverse=True)[:4])
pj=[max((M(fr[f][0][k]).translation-M(fr[f-1][0][k]).translation).length for k in fr[0][0] if not k.startswith('Furina')) for f in range(1,130)];print('femme parts largest step before 130',sorted(((round(x,2),i+1) for i,x in enumerate(pj)),reverse=True)[:5])
