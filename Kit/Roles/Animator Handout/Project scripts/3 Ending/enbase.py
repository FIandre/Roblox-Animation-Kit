# enbase.py : joins the puppet rig (Introduction 2/Build/puppet.py) with the bodies of the spell battle (Work/SP4). Read only on both sides.
import sys,json,numpy as np
from pathlib import Path
A=Path(__file__).resolve().parents[1];sys.path.insert(0,str(A/'Introduction 2'/'Build'))
from puppet import *
SP=json.loads((A/'Work'/'SP4.json').read_text());SB=np.memmap(A/'Work'/'SP4.bin','u1','r')
X4=np.eye(4);X4[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]          # puppet (x, height, z) -> fight (x, -z, height)
fi=lambda p:np.array([p[0],-p[2],p[1]],float)                 # puppet -> fight
pu=lambda p:np.array([p[0],p[2],-p[1]],float)                 # fight -> puppet
def mat(f,i):return np.frombuffer(SB[SP['frames'][f]['p']+64*i:SP['frames'][f]['p']+64*i+64].tobytes(),'<f4').reshape(4,4).T.astype(float)
def verts(m):
 """corner points of every triangle, in the file's order"""
 p=m['p'];v=np.frombuffer(SB[p:p+12*m['count']].tobytes(),'<f4').reshape(-1,3).astype(float);p+=24*m['count'];ix=np.frombuffer(SB[p:p+4*m['num']].tobytes(),'<u4');p+=12*m['num'];t=np.frombuffer(SB[p:p+4*m['idx']].tobytes(),'<u4');return v[ix[t]]
def cast(m,n):v=np.frombuffer(BIN,'<f4',m['n']*3,m['v']).reshape(-1,3).astype(float);return v[np.frombuffer(BIN,'<u4',m['i'],m['ix'])]
FEM={'Head':'head','LeftFoot':'footL','LeftHand':'handL','LeftLowerArm':'foreL','LeftLowerLeg':'shinL','LeftUpperArm':'armL','LeftUpperLeg':'legL','LowerTorso':'lower','RightFoot':'footR','RightHand':'handR','RightLowerArm':'foreR','RightLowerLeg':'shinR','RightUpperArm':'armR','RightUpperLeg':'legR','UpperTorso':'chest'}
def fit(P,Q):
 """similarity P -> Q"""
 a,b=P.mean(0),Q.mean(0);p,q=P-a,Q-b;s=np.sqrt((q*q).sum()/(p*p).sum());u,_,v=np.linalg.svd(q.T@p);d=np.sign(np.linalg.det(u@v));R=u@np.diag([1,1,d])@v;M=np.eye(4);M[:3,:3]=s*R;M[:3,3]=b-s*R@a;return M,float(np.linalg.norm((P@(s*R).T+M[:3,3])-Q,axis=1).max()),float(s)
def part(av,j,n):return [cast(m,0) for m in CAST['avatars'][av]['parts'] if m['joint']==j and m['i']==n]
def binding():
 """per mesh of SP4: (figure, joint, matrix from the mesh's own axes to the joint's axes)"""
 o=[]
 for i,m in enumerate(SP['meshes']):
  k=m['key'].split('.');v=verts(m)
  if k[1]=='staff':
   w='wayfarer' if k[0]=='F' else 'nightthorn';q=cast(CAST['weapons'][w],0);M,e,s=fit(v,q);o.append([k[0],'weapon',M,e,s]);continue
  if k[0]=='F':j=k[2];c=part('nixon',j,m['idx'])
  elif k[1]=='Handle':o.append(['B','head',None,0,0]);continue
  else:j=FEM[k[1]];c=part('femme',j,m['idx'])
  best=min((fit(v,q) for q in c),key=lambda r:r[1]);o.append([k[0],j,best[0],best[1],best[2]])
 h=[i for i,m in enumerate(SP['meshes']) if m['key']=='B.Handle'][0];d=[i for i,m in enumerate(SP['meshes']) if m['key']=='B.Head'][0]
 o[h][2]=o[d][2]@np.linalg.inv(mat(0,d))@mat(0,h);return o   # the hair is fixed to the head
if __name__=='__main__':
 b=binding()
 for m,x in zip(SP['meshes'],b):print(m['key'],x[1],'err',round(x[3],4),'scale',round(x[4],4),end=' | ')
 for f in (0,1600,1638):
  for w,av in (('F','nixon'),('B','femme')):
   J={}
   for i,x in enumerate(b):
    if x[0]==w and x[1] not in J:J[x[1]]=np.linalg.inv(X4)@mat(f,i)@np.linalg.inv(x[2])
   print('\n',f,w,{j:np.round(M[:3,3],2).tolist() for j,M in J.items()},'scale',round(np.linalg.det(J['chest'][:3,:3])**(1/3),3))
 print({a:{k:np.round(v['p'],2).tolist() for k,v in CAST['avatars'][a]['joints'].items()} for a in('nixon','femme')})
