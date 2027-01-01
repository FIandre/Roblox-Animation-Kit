# Loads the existing Moonrise rig read-only and redirects every output into Motion/Animation.
import bpy, json, sys
from pathlib import Path
motion=Path(__file__).resolve().parents[2] if '__file__' in globals() else None
anim=motion/'Animation'
if not bpy.data.collections.get('MB • Source'):bpy.data.collections.new('MB • Source')
def load_rig(id,blend):
 for s in list(bpy.data.scenes):s.name='empty'
 with bpy.data.libraries.load(str(blend)) as (s,d):d.scenes=[id]
 bpy.context.window.scene=d.scenes[0]
 assert d.scenes[0].name==id,d.scenes[0].name
__file__=str(motion/'Build'/'rig1.py')
for n in ('rig1','rig2','rig3'):exec((motion/'Build'/(n+'.py')).read_text(encoding='utf8'))
work=anim/'Work';check=anim/'Checks'
for n_ in [0]:n=np
def finish(a,tag):
 a.write();res=bake(a.sc);bad=[]
 for f,p in enumerate(res['frames']):
  for i,row in enumerate('FB'):
   log=a.track[f][row]
   if log.get('air'):continue
   for j,pin in enumerate(log['plant']):
    if pin:
     e=(V(p['feet'][i*2+j])-V(log['target'][j])).length
     if e>.004:bad.append((f,row,j,round(e,3)))
 print('PLANT ERRORS',len(bad),bad[:8])
 raw=np.memmap(work/(a.id+'.bin'),mode='r',dtype=np.uint8);ms=res['meshes']
 def offs(key):
  o=0
  for m in ms:
   if m['key']==key:return m,o
   o+=64+(m['count']*24 if m['live'] else 0)
 def low(key):
  m,o=offs(key);v=np.ndarray((m['count'],3),'f4',raw,m['p']);r=[]
  for p in res['frames']:
   k=np.ndarray((4,4),'f4',raw,p['p']+o)          # row-vector convention
   r.append(float((v@k[:3,2]+k[3,2]).min())-45.22)
  return r
 for key in ('F.staff9','B.LeftFoot','B.RightFoot'):
  l=low(key);print('LOW',key,'min %.3f @%d'%(min(l),l.index(min(l))),[round(x,2) for x in l[::30]])
 for key in ('F.root','B.root'):
  p=np.array([t[key[0]]['position'] for t in a.track]);ac=np.abs(np.diff(p,2,axis=0)).max(1);w=np.argsort(ac)[::-1][:4]
  print('JERK',key,[(int(x)+1,round(float(ac[x]),3)) for x in w])
 c=np.array([p['cam'][12:15] for p in res['frames']]);print('CAM speed max %.3f studs/frame, accel max %.4f'%(np.linalg.norm(np.diff(c,axis=0),axis=1).max(),np.abs(np.diff(c,2,axis=0)).max()))
 print('CLAMP',[(f,round(t['B']['lower'],3)) for f,t in enumerate(a.track) if t['B']['lower']>.01][:30])
 a.sc['Take']=tag;a.sc.frame_set(0)
 bpy.data.libraries.write(str(anim/'Takes'/(a.id+'-'+tag+'.blend')),{a.sc},fake_user=True,compress=True)
