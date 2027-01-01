# python -I rigC.py : the four enemies of the Demon King's army (Enemies/<kind>/*.dae, the user's files) -> Work/IN2-army-rig.json/.bin
#  Blender axes, z up, front = +y, model units of the file (scale comes with the motion). Every corner: position, normal, uv, 4 bones, 4 weights.
import sys,json,struct,xml.etree.ElementTree as ET
sys.path.append('SITE_PACKAGES') # folder with the Python packages this script imports
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent.parent;W=R/'Work';HALF=np.diag([-1.,-1.,1.,1.]);UP=np.array([[1.,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]]);TURNS=dict(pyro=HALF,hydro=HALF,electro=HALF,cryo=HALF@UP)  # the files look along -y; the cryo mage's file is y up
KIND=dict(pyro='LargePyroSlime',hydro='LargeHydroSlime',cryo='Fatuus_Mage_Ice',electro='FatuiElectroCicinMage')
out=bytearray();res={'axes':'Blender, z up, front +y','kinds':{}}
def put(a,t='<f4'):
 at=len(out);out.extend(np.ascontiguousarray(a,t).tobytes());return at
def load(kind,name):
 r=ET.parse(R/'Enemies'/kind/(name+'.dae')).getroot();n=r.tag[:r.tag.index('}')+1];q=lambda e,s:e.findall('.//'+n+s);ids={e.get('id'):e for e in r.iter() if e.get('id')};at=lambda u:ids[u.lstrip('#')]
 fl=lambda e:np.array(e.text.split(),float)
 def source(u,k):
  s=at(u)
  if s.tag==n+'vertices':s=at(s.find(n+'input').get('source'))
  a=q(s,'float_array');return fl(a[0]).reshape(-1,k) if a else q(s,'Name_array')[0].text.split()
 # nodes
 bones=[];world={}
 def walk(e,par,M):
  for c in e.findall(n+'node'):
   L=np.eye(4)
   for t in c:
    if t.tag==n+'matrix':L=L@fl(t).reshape(4,4)
    elif t.tag==n+'translate':T=np.eye(4);T[:3,3]=fl(t);L=L@T
    elif t.tag==n+'scale':L=L@np.diag([*fl(t),1.])
    elif t.tag==n+'rotate':
     x,y,z,a=fl(t);a=np.radians(a);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);T=np.eye(4);T[:3,:3]=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K;L=L@T
   G=M@L;i=par
   if c.get('type')=='JOINT':
    bones.append(dict(name=c.get('name'),sid=c.get('sid') or c.get('name'),parent=par));i=len(bones)-1;world[i]=G
   walk(c,i,G)
 walk(q(r,'visual_scene')[0],-1,np.eye(4));sid={b['sid']:i for i,b in enumerate(bones)}
 image={}
 for m in q(r,'material'):
  fx=at(m.find(n+'instance_effect').get('url'));tx=q(fx,'init_from');image[m.get('id')]=[at(t.text).findall('.//'+n+'init_from')[0].text for t in tx if t.text in ids]
 binds={i.get('symbol'):i.get('target').lstrip('#') for i in q(r,'instance_material')}
 mesh=[];rest={}
 for c in q(r,'controller'):
  sk=c.find(n+'skin');g=at(sk.get('source'));B=fl(sk.find(n+'bind_shape_matrix')).reshape(4,4);jn=sk.find(n+'joints');ji={i.get('semantic'):i.get('source') for i in jn.findall(n+'input')}
  names=source(ji['JOINT'],1);inv=source(ji['INV_BIND_MATRIX'],16).reshape(-1,4,4);vw=sk.find(n+'vertex_weights');wi={i.get('semantic'):(int(i.get('offset')),i.get('source')) for i in vw.findall(n+'input')};wt=source(wi['WEIGHT'][1],1)[:,0]
  cnt=np.array(vw.find(n+'vcount').text.split(),int);v=np.array(vw.find(n+'v').text.split(),int).reshape(-1,2);J=np.zeros((len(cnt),4),int);Q=np.zeros((len(cnt),4));k=0;most=int(cnt.max())
  for i,m in enumerate(cnt):
   p=v[k:k+m];k+=m;o=np.argsort(-wt[p[:,wi['WEIGHT'][0]]])[:4]
   for a,b in enumerate(o):J[i,a]=sid[names[p[b,wi['JOINT'][0]]]];Q[i,a]=wt[p[b,wi['WEIGHT'][0]]]
  Q/=np.maximum(Q.sum(1,keepdims=True),1e-9)
  for a,b in enumerate(names):
   E=np.linalg.inv(inv[a]);i=sid[b]
   if i in rest and np.abs(rest[i]-E).max()>2e-3:print('  other bind',kind,b,np.abs(rest[i]-E).max().round(4))
   rest[i]=E
  M=g.find(n+'mesh')
  for t in M:
   if t.tag not in(n+'triangles',n+'polylist'):continue
   if t.tag==n+'polylist':assert set(t.find(n+'vcount').text.split())=={'3'}
   ip=[(i.get('semantic'),int(i.get('offset')),i.get('source')) for i in t.findall(n+'input')];st=max(o for _,o,_ in ip)+1;P=np.array(t.find(n+'p').text.split(),int).reshape(-1,st);col={s:(o,u) for s,o,u in reversed(ip)}
   vi=P[:,col['VERTEX'][0]];nv=source(col['NORMAL'][1],3)[P[:,col['NORMAL'][0]]];tv=source(col['TEXCOORD'][1],2)[P[:,col['TEXCOORD'][0]]];_,first,ix=np.unique(np.c_[vi,nv.round(3),tv.round(5)],axis=0,return_index=True,return_inverse=True);u=P[first][:,[col['VERTEX'][0],col['NORMAL'][0],col['TEXCOORD'][0]]];ix=ix.reshape(-1)
   po=source(col['VERTEX'][1],3)[u[:,0]];no=source(col['NORMAL'][1],3)[u[:,1]];uv=source(col['TEXCOORD'][1],2)[u[:,2]]
   mesh.append(dict(name=g.get('name'),mat=t.get('material'),img=image.get(binds.get(t.get('material'),t.get('material'))),p=(np.c_[po,np.ones(len(po))]@B.T)[:,:3],n=no@np.linalg.inv(B[:3,:3]),uv=uv,j=J[u[:,0]],w=Q[u[:,0]],ix=ix.reshape(-1),most=most))
 for i,b in enumerate(bones):
  b['node']=world[i];b['bind']=rest.get(i)
 return bones,mesh
for kind,name in KIND.items():
 TURN=TURNS[kind];bones,mesh=load(kind,name);d=[np.abs(b['node']-b['bind']).max() for b in bones if b['bind'] is not None]
 # the meshes are taken as they lie in bind pose; a bone without a weight keeps its place under its parent
 G=[]
 for b in bones:
  E=b['bind']
  if E is None:E=b['node'] if b['parent']<0 else G[b['parent']]@np.linalg.inv(bones[b['parent']]['node'])@b['node']
  G.append(E)
 allp=np.concatenate([m['p'] for m in mesh])@TURN[:3,:3].T;print(kind,'bones',len(bones),'bind vs node',round(max(d),4),'unweighted',sum(b['bind'] is None for b in bones),'box',allp.min(0).round(3),allp.max(0).round(3),[(m['name'],m['mat'],len(m['p']),len(m['ix'])//3,m['most'],m['img']) for m in mesh])
 K=dict(bones=[dict(name=b['name'],parent=b['parent']) for b in bones],rest=put(np.array([(HALF@g)[:3] for g in G]).reshape(-1,12)),meshes=[])   # the skeletons of all four are z up, only the corners of the cryo mage are not
 for m in mesh:
  f=Path(m['img'][0].replace('%20',' ')).name if m['img'] else None
  if 'Eye' in m['name']:m['p']=m['p']+m['n']*.0035                    # the eyes lie exactly in the skin of the slime: a hair in front of it
  K['meshes'].append(dict(name=m['name'],mat=m['mat'],tex=f'Enemies/{kind}/{f}' if f else None,n=len(m['p']),i=len(m['ix']),v=put(m['p']@TURN[:3,:3].T),nr=put(m['n']@TURN[:3,:3].T),uv=put(m['uv']),j=put(m['j'],'<u4'),w=put(m['w']),ix=put(m['ix'],'<u4')))
 res['kinds'][kind]=K
(W/'IN2-army-rig.bin').write_bytes(out);(W/'IN2-army-rig.json').write_text(json.dumps(res));print(len(out))
