# BG4tall.py : 9:16 camera for the approved BG4 fight. Same paths, same poses, nothing is baked. Writes Work/BG4-tall.json only.
import sys,re
from pathlib import Path
here_=Path(sys.argv[sys.argv.index('--')+1]);sys.argv.append('--dry')
src=(here_/'BG4.py').read_text(encoding='utf8')
def rep(a,b,n=1):
 global src
 assert src.count(a)>=1,a
 src=src.replace(a,b)
rep("(here/f_).read_text(encoding='utf8')","(here/f_).read_text(encoding='utf8').replace('16/9','9/16').replace('while s<3 and','while s<4.5 and')")
rep('/th/(16/9)','/th/(9/16)')
i=src.index('VIEW=[');j=src.index('DT=1/30')
src=src[:i]+(here_/'BG4view.txt').read_text(encoding='utf8')+'\n'+src[j:]
# approved camera, turned so that both fighters sit in the upright picture
rep("AD=(AA-AP).normalized()","AD=(AA-AP).normalized();r_=AD.cross(V((0,1,0))).normalized();u_=r_.cross(AD);AD=(AD+math.tan(rad(AV)/2)*(16/9*(2*OPEN[0]-1)*r_+(1-2*OPEN[1])*u_)).normalized()")
rep("w=max(1-ease((t-.12)/.85),ease((t-11.35)/1.35))","w=max(1-ease((t-.12)/.85),ease((t-11.35)/1.35))")
rep("if '--dry' in sys.argv:sys.exit()","""
out=[]
for i,(cam,d,fov,bank) in enumerate(cams):
 a.frame(i);a.cam(xyz(cam),xyz(cam+d*30),fov,bank);c=a.sc.camera;q=c.rotation_quaternion.to_matrix().to_4x4();q.translation=c.location
 out.append(dict(cam=[round(float(x),8) for row in q.transposed() for x in row],angle=round(float(fov),5)))
(work/'BG4-tall.json').write_text(json.dumps(dict(T=T,frames=out,F=[list(xyz(p)) for p in HF],B=[list(xyz(p)) for p in HB])))
sys.exit()""")
# last pull-back while the camera returns to the approved view
rep("# ---- checks before the slow bake","""
def inside(i,back):
 cam,d,fov,b=cams[i];cam=cam-d*back;r=d.cross(V((0,1,0))).normalized();u=r.cross(d);th=math.tan(rad(fov)/2)
 for p in (HF[i],HB[i]):
  q=p-cam;z=q.dot(d);m=2.9/z/th
  if abs(q.dot(r))/z/th/(9/16)+m/(9/16)>.96 or abs(q.dot(u))/z/th+m>.93:return False
 return True
need=[0]*N
for i,t in enumerate(T):
 if t>11:
  while need[i]<40 and not inside(i,need[i]):need[i]+=.5
mx=[max(need[max(0,i-6):i+7]) for i in range(N)];gs=[math.exp(-(k/5)**2) for k in range(-10,11)]
back=[sum(mx[min(N-1,max(0,i+k-10))]*g for k,g in enumerate(gs))/sum(gs) for i in range(N)]
print('pull-back max %.1f, last %.2f'%(max(back),back[-1]))
cams=[(c-d*b_,d,f,k) for (c,d,f,k),b_ in zip(cams,back)]
# ---- checks before the slow bake""")
exec(compile(src,'BG4tall','exec'))
