# frame.py : which fighters are whole in the picture, per frame
import bpy,pickle,math;from pathlib import Path;from mathutils import Vector as V,Matrix as M,Quaternion as Q
here=Path(__file__).resolve().parent;fr=pickle.load(open(here.parent/'Work/fight.pkl','rb'));cam=pickle.load(open(here.parent/'Work/cam.pkl','rb'));box={}
with bpy.data.libraries.load(str(here.parent.parent/'characters/Trio/Trio.blend')) as (s,d):d.objects=list(s.objects)
for o in d.objects:
 if o and o.name in fr[0][0]:box[o.name]=[V(v) for v in o.bound_box]
A=[n for n in box if n.startswith('Furina')]+['Splendor of Tranquil Waters'];bad={'A':[],'B':[]}
for f,((o,_,_),(p,q,l,_)) in enumerate(zip(fr,cam)):
 c=(M.Translation(V(p))@Q(q).to_matrix().to_4x4()).inverted();t=math.tan(math.radians(l)/2);e={'A':0,'B':0}
 for n,b in box.items():
  for v in b:
   x=c@(M(o[n])@v);z=-x.z;k='A' if n in A else 'B';e[k]=max(e[k],9 if z<.3 else max(abs(x.x)/(z*t*9/16),abs(x.y)/(z*t)))
 for k in e:
  if e[k]>1:bad[k].append((f,round(e[k],2)))
for k,v in bad.items():
 r=[]
 for f,x in v:
  if r and f==r[-1][1]+1:r[-1][1]=f;r[-1][2]=max(r[-1][2],x)
  else:r.append([f,f,x])
 print(k,'not whole: first, last, how far (1 = edge)',r)
