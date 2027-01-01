# camA.py : the camera of the Mondstadt shots. python camA.py -> Work/IN2.json/.bin (town people + camera), prints what is near the lens or in the way
import pickle,json,sys,numpy as np
sys.path.insert(0,'.')
from puppet import spline,ss,un,gauss,D
from types import SimpleNamespace as NS
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'Work';X=pickle.load(open(W/'townA.pkl','rb'));A={a['id']:a for a in X['actors']};N=1590
def track(id,s=3.):
 a=A[id];p=gauss(a['path'],s,axis=0,mode='nearest');i=np.clip(np.arange(N)-a['f0'],0,a['n']-1);return p[i]
n,c,x=track('navy'),track('copper'),track('nixon');mid=(n+c)/2;O=np.zeros((N,3));WHO={'n':n,'c':c,'m':mid,'x':x,'nf':track('navy',9),'cf':track('copper',9),'xf':track('nixon',8),None:O}
cam=np.zeros((N,8));cam[:,6]=50;have=np.zeros(N,bool);sub={}
def shot(f0,f1,rows,who,roll=1.5,sway=1.,sm=2.):
 """rows (f, anchor, eye offset, aim offset, fov); between rows the anchors cross over and the offsets run on a smooth curve"""
 F=np.arange(f0,f1);q=[r[0] for r in rows];ea=np.zeros((len(F),3));aa=ea.copy()
 for j,r in enumerate(rows):
  w=np.ones(len(F))
  if j:w*=ss(q[j-1],q[j],F.astype(float))
  if j<len(rows)-1:w*=1-ss(q[j],q[j+1],F.astype(float))
  an=r[1] if isinstance(r[1],tuple) else (r[1],r[1]);ea+=w[:,None]*WHO[an[0]][F];aa+=w[:,None]*WHO[an[1]][F]
 for k in range(3):
  ea[:,k]+=spline([(r[0],r[2][k],None) for r in rows],F.astype(float),True);aa[:,k]+=spline([(r[0],r[3][k],None) for r in rows],F.astype(float),True)
 fv=spline([(r[0],r[4],None) for r in rows],F.astype(float),True)
 if sm:ea,aa,fv=gauss(ea,sm,axis=0,mode='nearest'),gauss(aa,sm,axis=0,mode='nearest'),gauss(fv,sm,mode='nearest')
 t=F/30.;ds=np.linalg.norm(aa-ea,axis=-1)[:,None];ea+=sway*np.minimum(ds,40)*.0032*np.stack([np.sin(t*1.7+.4),np.sin(t*2.3+1.1),np.sin(t*1.3)],-1);aa+=sway*np.minimum(ds,60)*.0030*np.stack([np.sin(t*1.9),np.sin(t*2.7+.5),np.sin(t*1.5+2)],-1)
 d=aa-ea;h=np.unwrap(np.arctan2(d[:,0],d[:,2]));ro=gauss(np.clip(np.gradient(h)/D*roll,-9,9),5,mode='nearest');cam[f0:f1]=np.c_[ea,aa,fv,ro];have[f0:f1]=True
 for a,b,ids in who:
  for f in range(a,b):sub[f]=ids
def jolt(*L):
 for f,k in L:
  for i in range(f,min(f+22,N)):
   u=i-f;a=np.exp(-u/4.5)*k;d=min(np.linalg.norm(cam[i,3:6]-cam[i,:3]),70)*.012*a;cam[i,:3]+=d*np.array([np.sin(u*2.4),np.cos(u*2.9),.4*np.sin(u*1.9)])*.55;cam[i,3:6]+=d*np.array([np.sin(u*2.1+1),np.cos(u*2.6),0]);cam[i,7]+=1.4*a*np.sin(u*1.8)
def spin(f0,f1,deg,ease):
 """turn of the head on the spot, added to the shot"""
 for f in range(f0,f1):
  u=(f-f0)/(f1-1-f0);k=u**2.4 if ease=='in' else 1-(1-u)**2.4;a=(deg*k if ease=='in' else -deg*(1-k))*D;d=cam[f,3:6]-cam[f,:3];cam[f,3:6]=cam[f,:3]+[d[0]*np.cos(a)+d[2]*np.sin(a),d[1]*(1-.5*abs(a)/np.pi),-d[0]*np.sin(a)+d[2]*np.cos(a)]
# ---------------------------------------------------------------- A-D: one flight without a cut
shot(0,405,[
 (0,None,(212,439,-1087),(2,121,66),52),(14,None,(182,392,-880),(2,134,50),52),(30,None,(116,280,-440),(0,166,22),54),(42,None,(56,216,-150),(0,176,6),58),(51,None,(30,190,-66),(0,172,8),62),(59,None,(24,162,-18),(-2,152,40),62),
 (70,(None,'n'),(24,112,46),(0,4,0),60),(82,(None,'n'),(17,82,87),(0,3.4,0),55),(98,(None,'n'),(9.5,76.4,94),(0,3.6,0),52),(121,(None,'n'),(5.6,75.2,99.5),(0,4.4,0),50),
 (131,('c','c'),(3,8,-29),(1,-2,8),68),(136,('c','c'),(12,9,-26),(0,2,4),68),(142,('c','c'),(22,10,-22),(-3,2,6),66),(152,('c','c'),(22,9,-24),(-4,2,10),64),(163,('c','c'),(-20,9,-26),(6,2,10),66),(173,('c','c'),(-26,12,22),(8,3,0),66),(180,('c','c'),(-14,14,26),(3,5,0),66),
 (187,('n','m'),(-5,14,20),(0,2,0),66),(195,(None,'c'),(-9,118,88),(0,5,3),64),(202,(None,'c'),(5,82,66),(0,3,2),60),(211,(None,'c'),(10.5,66.6,48),(-.2,3.2,0),54),(222,(None,'c'),(15.6,65.6,41.5),(-.2,3.6,.4),51),(234,(None,'c'),(17.4,65,33),(-.4,4.2,1),50),(246,(None,'c'),(15,64.6,22.6),(-1,5,4),52),(257,(None,'c'),(10,64,17.6),(-3,8.6,12),56),
 (262,(None,'c'),(9,66,12),(-3.5,10,14),64),(268,(None,'m'),(9,76,3),(0,-9,0),68),(279,('m','m'),(9,-4,-34),(0,4,0),66),(291,('m','m'),(10,4,-33),(0,3,2),64),(303,('m','m'),(13.5,5,-33),(-.5,3.2,0),60),(315,('m','m'),(18,8,-43),(-2,3,0),66),(327,('m','m'),(14,13,-44),(0,2,0),64),
 (342,('m','m'),(2,-1,-46),(0,2,0),62),(355,(None,None),(3.4,80.5,80),(1.4,74.6,116),57),(374,(None,None),(3.0,77.6,82.4),(2.2,74.0,112),54),(404,(None,None),(2.4,75.8,86),(2.4,73.6,110),52)],
 [(44,62,('navy','copper')),(62,128,('navy',)),(128,134,('navy','copper')),(134,178,('copper',)),(178,190,('navy','copper')),(190,250,('copper',)),(250,268,('navy','copper')),(272,330,('navy','copper')),(350,392,('navy','copper','t1','t2'))])
jolt((8,.4),(19,.4),(30,.5),(42,.5),(127,1.),(150,.5),(186,1.3),(196,1.5),(262,1.3),(286,.6),(305,1.4),(311,1.8))
# ---------------------------------------------------------------- F-H: from the square to the roof of the cathedral, down again and away
shot(589,1059,[
 (589,None,(-13,77.8,94),(4,75.4,118),52),(606,None,(-12,77,95),(3.4,75.4,117),50),(622,None,(-7.4,76.6,96.4),(-.4,75.4,117),50),(638,None,(-3.4,76.2,97.4),(-1.4,76.6,117),51),(654,None,(3,81,92),(-1.6,78,120),56),(672,None,(-6,104,92),(0,86,134),60),(690,None,(-30,152,168),(0,118,250),60),(708,None,(-30,220,300),(0,222,440),58),
 (724,(None,'x'),(-15,281,440),(0,2,0),50),(742,(None,'x'),(-12.5,275,469),(0,2.8,0),50),(751,(None,'x'),(-15.5,271,488),(1,2.6,-3),53),(762,(None,'x'),(-16,269,506),(2.4,2,-8),56),(782,(None,None),(-7,265.5,520),(1.2,246,450),58),(797,(None,'x'),(-13,263,508),(0,2.8,-3),52),
 (812,(None,'x'),(-15.6,260,494),(0,3.2,-1),48),(829,(None,'x'),(-14.6,259.4,486),(-.2,3.4,-1),46),(842,(None,'x'),(-14.4,261,494),(0,3.0,-.6),50),(854,('xf','x'),(-11,10,23),(0,1.6,-6),60),
 (872,('xf','x'),(-9,11,25),(0,0,-8),64),(892,('xf','x'),(6,13,25),(0,0,-8),64),(908,('xf','x'),(11,14,22),(-2,1,-6),64),(922,('xf','x'),(18,11,14),(-4,1,-2),62),(936,(None,'x'),(17,128,243),(0,2.6,-1),58),(946,(None,'x'),(19,129,245),(-1,3,-4),58),
 (962,('xf','x'),(15,9,25),(-1,2,-4),62),(976,('xf','x'),(12,8,25),(0,2.5,-3),62),(986,('x','x'),(4,3,25),(0,4,0),62),(992,('xf','x'),(-14,3,18),(0,3,0),60),(1004,('x','x'),(-15.5,1.5,-3),(0,3.4,0),52),(1011,('x','x'),(-22,3.4,3),(0,2.6,-4.6),60),(1018,('x','x'),(-14.5,5,13),(0,2.6,-3),60),(1026,('x','x'),(-9,8.5,24),(1.6,0,-22),66),(1036,('x','x'),(4,9,27),(0,0,-22),64),(1047,('x','x'),(9,6,28),(-1,2,-4),62),(1058,('x','x'),(16,2,33),(-3,2,-4),62)],
 [(600,660,('gold','t1b','t3b')),(724,762,('nixon',)),(796,1056,('nixon',))])
jolt((834,.5),(859,.5),(944,1.1),(953,.6),(962,.6),(971,.6),(980,.8),(986,1.),(1016,1.5))
spin(391,405,180,'in');spin(589,600,180,'out')
for f in range(405,589):cam[f]=cam[404 if f<500 else 589]
# the neighbours of the clip keep turning, so the open shutter of 404 and 589 sees a moving picture
for f,g,h in((405,404,403),(588,589,590)):
 y=lambda k:np.arctan2(cam[k,3]-cam[k,0],cam[k,5]-cam[k,2])
 t=(y(g)-y(h)+np.pi)%(2*np.pi)-np.pi;v=cam[g,3:6]-cam[g,:3];c,q=np.cos(t),np.sin(t);cam[f,3:6]=cam[f,:3]+[v[0]*c+v[2]*q,v[1],v[2]*c-v[0]*q]
for f in range(1059,N):cam[f]=cam[1058]
def proj(f,p):
 e,a=cam[f,:3],cam[f,3:6];z=un(a-e);r=un(np.cross(z,[0,1.,0]));u=np.cross(r,z);d=np.asarray(p,float)-e;k=1/np.tan(cam[f,6]*D/2);q=d@z;return np.stack([(d@r)/q*k*16/9,(d@u)/q*k],-1),q
def blurs():
 """motion blur everywhere the camera really turns or moves fast; the two turns of 180 degrees join over the cut"""
 return [[0,390,5,.45],[391,404,12,.9],[589,601,12,.9],[602,1039,5,.45],[1040,1058,10,.85]]
RANGES=[(44,62),(62,128),(128,178),(178,190),(190,268),(272,330),(350,392),(600,660),(724,762),(796,850),(850,946),(946,1000),(1000,1056)]
def part(k):
 """sight lines and near things of one stretch of the film"""
 from landA import Near
 a0,b0=RANGES[k];pts=[(f,id,A[id]['path'][f-A[id]['f0']]) for f in range(a0,b0) for id in sub.get(f,())];P=np.array([p[2] for p in pts]);E=cam[a0:b0,:3];near=Near(np.r_[P[::4],E[::4]],r=70);bad={};cl={}
 for f,id,q in pts[::1]:
  e=cam[f,:3]
  for nm,h in (('feet',.7),('head',4.9)):
   r=near.ray(e,q+[0,h,0],.4)
   if r and r[0]<np.linalg.norm(q+[0,h,0]-e)-.8:bad.setdefault((id,nm,r[1][:46]),[]).append(f)
 for f in range(a0,b0,2):
  e=cam[f,:3];z=un(cam[f,3:6]-e);r=near.ray(e,e+z*9,.0)
  if r and r[0]<9:cl.setdefault(r[1][:46],[]).append((f,round(r[0],1)))
 return [f'hidden {k} {len(v)} {v[0]}-{v[-1]}' for k,v in bad.items()]+[f'near the lens {k} {v[0]} {v[-1]} {len(v)}' for k,v in cl.items()]
def report():
 from multiprocessing import Pool
 with Pool(5) as p:
  for L in p.imap(part,range(len(RANGES))):print(*L,sep='\n') if L else 0
 big=[]
 for f in sorted(sub):
  for id in sub[f]:q=A[id]['path'][f-A[id]['f0']];s,z=proj(f,np.array([q,q+[0,5.6,0]]));big.append((f,id,round(abs(s[1,1]-s[0,1])/2,3),round(float(np.abs(s).max()),2),round(float(z.min()),1)))
 for a,b in RANGES:
  L=[q for q in big if a<=q[0]<b];print(a,b,'share',min(q[2] for q in L),max(q[2] for q in L),'edge',max(q[3] for q in L),'at',max(L,key=lambda q:q[3])[:2],'outside',len([1 for q in L if q[3]>1]),'dist',min(q[4] for q in L),max(q[4] for q in L))
 i=np.r_[0:404,589:1057];v=np.linalg.norm(np.diff(cam[:,:3],axis=0),axis=-1);d=un(cam[:,3:6]-cam[:,:3]);w=np.arccos(np.clip((d[1:]*d[:-1]).sum(-1),-1,1))/D;print('nearly still',round(float(((v[i]<.04)&(w[i]<.12)).mean()),3),'fastest',round(float(v[i].max()),1),'at',int(i[np.argmax(v[i])]),'turn without the whips',[(int(j),round(float(w[j]),1)) for j in sorted([j for j in i if w[j]>9 and not(388<j<405 or 588<j<601)])])
def pack(extra=()):
 b=bytearray();L=[]
 for a in list(X['actors'])+list(extra):
  d=dict(id=a['id'],avatar=a['avatar'],weapon=a['weapon'],joints=a['names'],f0=a['f0'],n=a['n'],at=len(b),off=a['off'],world=a['world'])
  if a.get('tex'):d['tex']=a['tex']
  L.append(d);b+=a['M'].astype('f4').tobytes()
 th=[dict(id=t['id'],kind=t['kind'],size=t['size'],f0=t['f0'],show=t['show'],p=np.round(t['p'],4).tolist()) for t in X['things']]
 (W/'IN2.bin').write_bytes(b);(W/'IN2.json').write_text(json.dumps(dict(n=N,actors=L,cam=[[q[:3].round(4).tolist(),q[3:6].round(4).tolist(),round(float(q[6]),3),round(float(q[7]),3)] for q in cam],blur=blurs(),things=th)))
if __name__=='__main__':
 pack()
 if 'quick' not in sys.argv:report()
