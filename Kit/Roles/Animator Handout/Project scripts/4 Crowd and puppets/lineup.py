# lineup.py : test data, every actor in rest pose at one place. python lineup.py -> Work/lineup/IN2.json/.bin + views.json
import json,numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work';O=W/'lineup';O.mkdir(exist_ok=True);C=json.loads((W/'cast.json').read_text())
A=[];B=b'';base=np.array([0,71.43,-40.])
for k,(n,a,w) in enumerate([('gold','gold','birch'),('navy','navy','tidebell'),('nixon','nixon','wayfarer'),('femme','femme','nightthorn'),('copper','copper','cinderlamp')]):
 J=C['avatars'][a]['joints'];names=list(J)+['weapon'];M=np.zeros((1,len(names),12),'f4');off=base+[(k-2)*4.6,0,0]
 for i,j in enumerate(names):
  M[0,i,[0,4,8]]=1;p=np.array(J['handR' if j=='weapon' and 'handR' in J else 'armR' if j=='weapon' else j]['p'])
  M[0,i,9:]=off+p+([0,(-.3 if 'handR' in J else -1.6),.35] if j=='weapon' else [0,0,0])
 A.append(dict(id=n,avatar=a,weapon=w,joints=names,f0=0,n=1,at=len(B),world='town'));B+=M.tobytes()
(O/'IN2.json').write_text(json.dumps(dict(n=1,actors=A,cam=[[[0,76,-20],[0,74.5,-40],40,0]])));(O/'IN2.bin').write_bytes(B)
D=[('front',[0,77,-14],[0,74.4,-40],44),('back',[4,78,-66],[0,74.4,-40],44),('island',[212.5,439.3,-1087.5],[1.8,121.4,66.1],52),('approach',[241,150,-900],[0,150,0],60),('plaza',[0,96,20],[0,64,75],60),('cathedral',[-26,232,248],[0,256,551],60),('street',[0,62,-250],[0,72,-60],60)]
(O/'views.json').write_text(json.dumps([dict(id=n,f=0,eye=e,aim=a,fov=v) for n,e,a,v in D]))
