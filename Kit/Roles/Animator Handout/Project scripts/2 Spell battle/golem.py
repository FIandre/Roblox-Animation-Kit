# golem.py ID : the owner's golem (eight boxes, texture sheet, bones waist-chest-head-arms-legs) for the battle. Three axes: x, y, z up. Times in beats.
# Reads Golem/skin.json, Work/ID-time.json, Work/ID-tall.json. Writes Work/ID-golem.json/.bin (skin, blocks, movement, hits on the castle).
from pathlib import Path
import sys,json,numpy as np
root=Path(__file__).resolve().parents[1];work=root/'Work';id=sys.argv[1];rng=np.random.default_rng(5)
tm=json.loads((work/(id+'-time.json')).read_text());T=np.array(tm['T']);N=len(T);BT=60/145;tall=json.loads((work/(id+'-tall.json')).read_text());FB=np.array(tall['B']);FF=np.array(tall['F'])
S=.62;FL=45.2;_h=np.array(tm['hold'],bool);_h[0]=False;CLK=np.cumsum(~_h)/30-1/30
b=lambda n:float(np.interp(n*BT,T,CLK))                # beat -> film clock (stands still while a hit is held)
# ---- rotations as matrices
def rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def quat(M):
 t=np.trace(M)
 if t>0:s=np.sqrt(t+1)*2;q=[(M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s,s/4]
 else:
  i=int(np.argmax(np.diag(M)));j,k=(i+1)%3,(i+2)%3;s=np.sqrt(max(1e-9,1+M[i,i]-M[j,j]-M[k,k]))*2;q=[0,0,0,(M[k,j]-M[j,k])/s];q[i]=s/4;q[j]=(M[j,i]+M[i,j])/s;q[k]=(M[k,i]+M[i,k])/s
 q=np.array(q);return q/np.linalg.norm(q)
def mat(q):
 x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def slerp(a,c,u):
 d=a@c
 if d<0:c=-c;d=-d
 if d>.9995:q=a+(c-a)*u;return q/np.linalg.norm(q)
 h=np.arccos(d);return (np.sin((1-u)*h)*a+np.sin(u*h)*c)/np.sin(h)
def arm(az,el):
 # shortest turn from hanging down to the direction az (left +) / el, in the chest
 a,e=np.radians(az),np.radians(el);d=np.array([-np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)]);dn=np.array([0,0,-1.]);ax=np.cross(dn,d);s=np.linalg.norm(ax);g=np.arctan2(s,dn@d)
 ax=ax/s if s>1e-6 else np.array([1.,0,0]);return np.r_[ax*np.sin(g/2),np.cos(g/2)]
# ---- boxes in texels, right arm at +x, front at +y; joint of every part
PARTS=['legR','legL','waist','body','head','armR','armL'];J=dict(legR=(4.5,.5,13),legL=(-4.5,.5,13),waist=(0,0,16),body=(0,0,21),head=(0,2,31),armR=(11,0,31),armL=(-11,0,31))
BOX=[('legR','legR',(1.5,-2,0),(7.5,3,16)),('legL','legL',(-7.5,-2,0),(-1.5,3,16)),('waist','waist',(-4.5,-3,16),(4.5,3,21)),('body','body',(-9,-5,21),(9,6,33)),('head','head',(-4,-.5,33),(4,7.5,43)),('nose','head',(-1,7.5,32),(1,9.5,36)),('armR','armR',(9,-3,3.5),(13,3,33.5)),('armL','armL',(-13,-3,3.5),(-9,3,33.5))]
sk=json.loads((root/'Golem'/'skin.json').read_text())
raw=np.array(sk['armRraw']['cells']);raw[:,19]=raw[:,18];top=np.array(sk['armRtop']['cells'])[:,6:10]
sk['armR']=dict(size=[4,30,6],back=raw[:,0:4],right=raw[:,4:10],front=raw[:,10:14],left=raw[:,14:20],top=top,bottom=sk['armL']['bottom'])
lin=lambda c:np.where(np.asarray(c)/255<=.04045,np.asarray(c)/255/12.92,((np.asarray(c)/255+.055)/1.055)**2.4)
def split(n):
 if n<=2:return [n]
 k=max(1,round(n/3.2));e=np.round(np.linspace(0,n,k+1)).astype(int);return np.diff(e).tolist()
quads=[];cols=[];chunks=[];eye=[]
def texel(d,face,i,j):return np.array(d[face][j][i],float)
for name,part,lo,hi in BOX:
 d=sk[name];lo,hi=np.array(lo,float),np.array(hi,float);n=np.round(hi-lo).astype(int);jt=np.array(J[part],float)
 core=np.array([c for f in ('back','right','left') for r in d[f] for c in r],float);core=core[core.sum(1)>300]
 e=[np.r_[0,np.cumsum(split(k))] for k in n]
 for a in range(len(e[0])-1):
  for c in range(len(e[1])-1):
   for f in range(len(e[2])-1):
    A=np.array([e[0][a],e[1][c],e[2][f]]);B=np.array([e[0][a+1],e[1][c+1],e[2][f+1]]);mid=lo+(A+B)/2;ci=len(chunks)
    chunks.append(dict(part=PARTS.index(part),box=name,c=((mid-jt)*S).tolist(),h=((B-A)/2*S).tolist(),abs=mid.tolist()))
    for k in range(3):
     u,v=(k+1)%3,(k+2)%3
     for sd in (0,1):
      outer=(A[k]==0 if sd==0 else B[k]==n[k])
      for i in range(A[u],B[u]):
       for j in range(A[v],B[v]):
        p=np.zeros(3);p[k]=B[k] if sd else A[k];q=[]
        for du,dv in ((0,0),(1,0),(1,1),(0,1)):r=p.copy();r[u]=i+du;r[v]=j+dv;q.append((r-(A+B)/2)*S)
        if not sd:q=q[::-1]
        g=np.zeros(3);g[k]=1 if sd else -1;x,y,z=[(i if u==w else j if v==w else None) for w in range(3)]
        if outer:
         if k==1:face,ti=('front',n[0]-1-x) if sd else ('back',x)          # x to the golem's right; seen from the front the right arm is on the left
         elif k==0:face,ti=('right',y) if sd else ('left',n[1]-1-y)
         else:face,ti=('top' if sd else 'bottom',n[0]-1-x)
         tj=n[2]-1-z if k<2 else (y if sd==0 else n[1]-1-y)
         col=texel(d,face,ti,tj)
         if k==2 and sd and name in('waist',):col=core[rng.integers(len(core))]
         if name=='head' and k==1 and sd and col[0]>90 and col[1]<60:eye.append(len(quads))
        else:col=core[rng.integers(len(core))]*.80
        quads.append((q,g,ci));cols.append(lin(col))
print('quads',len(quads),'blocks',len(chunks),'eye texels',len(eye))
# ---- movement: feet first, everything else stands on them
D=np.radians
G0=np.array([-58.,46.]);PSI=-78.
fwd=lambda p:np.array([np.cos(D(p)),np.sin(D(p))]);rgt=lambda p:np.array([np.sin(D(p)),-np.cos(D(p))])
def stand(c,p,w=2.9):c=np.array(c,float);return {'R':(c+rgt(p)*w,p),'L':(c-rgt(p)*w,p)}
f0=stand(G0,PSI)
STEP=[(64.35,65.1,'L',tuple(f0['L'][0]+fwd(PSI)*3.4),PSI),                         # steps in front of Frieren
 (66.1,66.75,'R',tuple(f0['R'][0]+fwd(-96)*2.6+rgt(-96)*.6),-98.),
 (68.3,69.0,'L',tuple(f0['L'][0]+fwd(PSI)*1.6),-86.),
 (70.25,70.85,'R',tuple(f0['R'][0]+fwd(-100)*2.0),-100.),
 (72.35,72.95,'R',(-65.4,49.4),-160.),(73.0,73.55,'L',(-65.0,42.6),-176.),(73.6,74.3,'R',(-70.6,48.8),-186.),
 (75.35,75.95,'L',(-63.8,47.4),-124.),(76.0,76.6,'R',(-70.0,47.0),-92.)]
E=dict(s=lambda u:u*u*(3-2*u),i=lambda u:u**2.4,o=lambda u:1-(1-u)**2.6,l=lambda u:u)
def feet(n):
 F={k:[np.array(v[0]),v[1],0.] for k,v in f0.items()};sw=None
 for t0,t1,k,p,h in STEP:
  if n>=t1:F[k]=[np.array(p,float),h,0.]
  elif n>t0:u=(n-t0)/(t1-t0);e=E['s'](u);F[k]=[F[k][0]+(np.array(p)-F[k][0])*e,F[k][1]+(h-F[k][1])*e,np.sin(np.pi*u)];sw=k
 return F,sw
# twist (left +), bend forward, lean of the whole body, arm right (az,el), arm left (az,el), head down
KEYS=[(0,(0,30,4,0,-86,0,-86,34),'s'),(64.05,(0,30,4,0,-86,0,-86,34),'s'),
 (64.75,(0,-9,-3,-64,-38,64,-38,-14),'o'),(65.15,(4,2,2,-30,-60,18,2,-4),'s'),(65.45,(14,6,3,-24,-68,2,12,0),'o'),(66.05,(16,7,3,-22,-70,0,14,0),'s'),      # rises, then the left arm is a shield
 (66.95,(-4,-20,-6,-8,104,8,104,6),'s'),(67.12,(-4,-22,-6,-8,106,8,106,8),'s'),(67.45,(-2,60,9,4,-22,-4,-22,-10),'i'),(68.1,(-2,58,9,4,-20,-4,-20,-10),'s'),   # both fists into the yard
 (69.1,(0,4,1,-16,-66,16,-66,-16),'s'),(70.1,(6,0,0,-14,-68,14,-68,-22),'s'),
 (70.85,(48,8,2,62,4,24,-50,-6),'s'),(71.2,(-12,-2,-2,-12,22,30,-44,-6),'i'),(71.55,(-52,-6,-3,-84,30,36,-40,-2),'o'),(72.3,(-40,-2,0,-60,-20,24,-60,0),'s'),      # backhand
 (73.2,(-14,4,2,-34,-46,20,-58,0),'s'),(74.12,(-46,-8,-4,-112,34,26,-20,-4),'s'),(74.5,(30,14,7,-4,38,34,-56,-4),'i'),(74.62,(32,16,8,-4,38,36,-58,-2),'o'),(75.3,(30,14,7,-3,36,30,-60,0),'s'),   # fist through the tower
 (76.1,(18,2,1,-24,-34,22,-40,-8),'s'),(76.85,(8,-12,-4,-10,96,18,70,-16),'s'),(77.0,(4,-10,-4,-10,98,18,72,-16),'l'),(200,(4,-10,-4,-10,98,18,72,-16),'l')]
def pose(n):
 for (a,p,_),(c,q,e) in zip(KEYS,KEYS[1:]):
  if a<=n<=c or c==200:
   u=E[e](min(1,(n-a)/(c-a)));v=[x+(y-x)*u for x,y in zip(p,q)]
   return v[0],v[1],v[2],slerp(arm(p[3],p[4]),arm(q[3],q[4]),u),slerp(arm(p[5],p[6]),arm(q[5],q[6]),u),v[7]
LB={k:np.array([[x,y,z] for x in (l[0],h[0]) for y in (l[1],h[1]) for z in (l[2],h[2])],float)-np.array(J[k]) for k,_,l,h in BOX if k.startswith('leg')}
def frame(n,look,B):
 F,sw=feet(n);tw,bend,lean,qr,ql,hd=pose(n);psi=(F['R'][1]+F['L'][1])/2;w={'R':.5,'L':.5}
 if sw:o='L' if sw=='R' else 'R';k=F[sw][2];w={sw:.5-.16*k,o:.5+.16*k}
 xy=F['R'][0]*w['R']+F['L'][0]*w['L'];roll=0 if not sw else (1 if sw=='R' else -1)*-D(9)*F[sw][2]
 Rp=rz(D(psi-90))@ry(roll)@rx(-D(lean));o=np.r_[xy,0];M={}
 hip={}
 for k in 'RL':
  hip[k]=o+Rp@((np.array(J['leg'+k])-[0,0,13])*S);q=np.r_[F[k][0],0]-hip[k];q[2]=0;d=min(np.linalg.norm(q),7.);q=q/max(np.linalg.norm(q),1e-6)*d;v=np.r_[q[:2],-np.sqrt((13*S)**2-d*d)];v/=np.linalg.norm(v)
  up=-v;f=np.r_[fwd(F[k][1]),0];f=f-(f@up)*up;f/=np.linalg.norm(f);M['leg'+k]=np.stack([np.cross(f,up),f,up],1)
 low={k:(LB['leg'+k]*S@M['leg'+k].T)[:,2].min()+hip[k][2] for k in 'RL'};z=FL-min(low[k] for k in 'RL' if k!=sw)
 if sw and low[sw]+z<FL+.25:z+=FL+.25-low[sw]-z
 o=o+[0,0,z];P={'leg'+k:hip[k]+[0,0,z] for k in 'RL'}
 Rw=Rp@rz(D(tw*.4))@rx(-D(bend*.4));P['waist']=o+Rp@(np.array([0,0,3])*S);M['waist']=Rw
 Rc=Rp@rz(D(tw))@rx(-D(bend));P['body']=P['waist']+Rw@(np.array([0,0,5])*S);M['body']=Rc
 at=lambda k:P['body']+Rc@((np.array(J[k])-J['body'])*S)
 P['head']=at('head');dl=Rc.T@(B-P['head']-[0,0,3]);yw=np.clip(np.degrees(np.arctan2(-dl[0],dl[1])),-62,62);el=np.degrees(np.arctan2(dl[2],np.hypot(dl[0],dl[1])));on=np.clip((n-64.1)/.5,0,1)
 look[0]+=(yw*on-look[0])*.16;look[1]+=(np.clip(-el,-34,22)*on*.7+hd*(1-.6*on)-look[1])*.2
 M['head']=Rc@rz(D(look[0]))@rx(-D(look[1]));P['armR']=at('armR');P['armL']=at('armL');M['armR']=Rc@mat(qr);M['armL']=Rc@mat(ql)
 return P,M
look=[0,34];pos=np.zeros((N,7,3));rot=np.zeros((N,7,4));mats=[]
for i,t in enumerate(T):
 n=t/BT;P,M=frame(n,look,FB[i]);mats.append(M)
 for k,p in enumerate(PARTS):
  pos[i,k]=P[p];q=quat(M[p]);rot[i,k]=q if i==0 or q@rot[i-1,k]>=0 else -q
fr=lambda n:int(np.searchsorted(T,n*BT-1e-6))
tip=lambda n,k:pos[fr(n),PARTS.index(k)]+mats[fr(n)][k]@(np.array([0,0,-26.])*S)
for n,k in ((65.6,'armL'),(67.45,'armR'),(67.45,'armL'),(71.2,'armR'),(74.5,'armR'),(76.9,'armR')):print('fist',n,k,tip(n,k).round(1))
for n in (64,67.45,71.2,74.5,77):i=fr(n);print('beat',n,'chest',pos[i,3].round(1),'head',pos[i,4].round(1),'femme',FB[i].round(1),'Frieren',FF[i].round(1))
# ---- blocks: assembly out of the seal, chips, the end
C=np.array([c['c'] for c in chunks]);pt=np.array([c['part'] for c in chunks]);nc=len(chunks);AB=np.array([c['abs'] for c in chunks])
start={'legR':61.75,'legL':61.85,'waist':62.45,'body':62.65,'armR':63.0,'armL':63.1,'head':63.55,'nose':63.8};q_=lambda:(lambda v:v/np.linalg.norm(v))(rng.normal(size=4))
ta0=np.zeros(nc);ta1=np.zeros(nc);sp=np.zeros((nc,3));sq=np.zeros((nc,4))
for i,c in enumerate(chunks):
 ta1[i]=b(start[c['box']]+.42*(AB[i][2]-{'legR':0,'legL':0,'waist':16,'body':21,'armR':3.5,'armL':3.5,'head':33,'nose':32}[c['box']])/12+.12*rng.random());ta0[i]=ta1[i]-b(.95+.35*rng.random())
 a=rng.random()*6.283;r=3+9*np.sqrt(rng.random());sp[i]=[G0[0]+r*np.cos(a),G0[1]+min(7,r*np.sin(a)),FL-1.6];sq[i]=q_()
world=lambda i,f:pos[f,pt[i]]+mats[f][PARTS[pt[i]]]@C[i]
kb=np.full(nc,-1,int);vel=np.zeros((nc,3));om=np.zeros((nc,3));chips=[]
face=[i for i in range(nc) if (chunks[i]['box']=='armL' and abs(AB[i][0]+11)<3 and 5<AB[i][2]<26) or (chunks[i]['box']=='body' and AB[i][1]>3 and AB[i][0]>-1)]
for n in np.arange(65.35,66.75,.155):
 i=face.pop(int(rng.integers(len(face))));f=fr(n);kb[i]=f;v=FB[f]-world(i,f);v/=np.linalg.norm(v);vel[i]=v*(13+8*rng.random())+[0,0,5]+rng.normal(size=3)*4;om[i]=rng.normal(size=3)*6;chips.append([float(b(n)),int(i)])
for i in range(nc):                                          # the fist loses its last blocks in the wall
 if chunks[i]['box']=='armR' and AB[i][2]<6.6 and rng.random()<.5 and kb[i]<0:kb[i]=fr(74.5)+1;vel[i]=[14,rng.normal()*7,8*rng.random()];om[i]=rng.normal(size=3)*6
f=fr(77);A=FB[f];heart=pos[f,3]+mats[f]['body']@(np.array([0,.5,6.5])*S);d=heart-A;d/=np.linalg.norm(d);late=dict(legR=.34,legL=.42,waist=.16,body=0,head=.10,nose=.10,armR=.12,armL=.16)
f1=f+next(k for k in range(1,30) if T[f+k]-T[f]>.02)
for i in range(nc):
 if kb[i]>=0:continue
 w=world(i,f)-heart;l=w-(w@d)*d;r=np.linalg.norm(l);tb=T[f1]+r/95+late[chunks[i]['box']]*(.8+.4*rng.random());kb[i]=int(np.searchsorted(T,tb));near=np.exp(-(r/5.2)**2);u=l/max(r,.4)
 vel[i]=d*(44*near+5*rng.random())+u*(24*near+7*np.exp(-r/9)*(chunks[i]['box']=='body'))+rng.normal(size=3)*(1.2+3*near)+[0,0,7*near];om[i]=rng.normal(size=3)*(.6+5*near)
# ---- what it breaks in the castle
def site(kind,n,p,nn,dd,rad,**k):return dict(kind=kind,t=float(b(n)),p=[float(x) for x in p],n=nn,d=dd,rad=rad,**k)
sites=[site('stomp',t1,(p[0],p[1],FL),[0,0,1],[0,0,-1],5.2) for t0,t1,k,p,h in STEP]
sl=(tip(67.45,'armR')+tip(67.45,'armL'))/2;sl[2]=FL;sl[1]-=1.6;sites.append(site('slam',67.45,sl,[0,0,1],[0,0,-1],7.8,deep=2.6))
pu=tip(74.5,'armR');pu[0]=-87.;sites.append(site('punch',74.5,pu,[1,0,0],[-1,0,0],10.5,deep=7.5))
print('slam',sl.round(1),'punch',pu.round(1),'beam through',heart.round(1),'direction',d.round(2))
buf=[];o=0
def put(x,t='f4'):
 global o
 x=np.ascontiguousarray(np.asarray(x,t));p=o;buf.append(x.tobytes());o+=x.nbytes;return p
V=np.array([q[0] for q in quads]);j=dict(parts=PARTS,n=N,chunks=nc,quads=len(quads),S=S,frames=put(np.concatenate([pos,rot],2)),v=put(V),nrm=put([q[1] for q in quads]),col=put(cols),ci=put([q[2] for q in quads]),part=put(pt),c=put(C),h=put([c['h'] for c in chunks]),
 ta0=put(ta0),ta1=put(ta1),sp=put(sp),sq=put(sq),kb=put(kb),eye=eye,sites=sites,chips=chips,seal=[G0[0],G0[1],FL],heart=heart.tolist(),beam=d.tolist(),steps=[[float(b(s[1])),*s[3]] for s in STEP],stand=[[float(x) for x in f0[k][0]] for k in 'RL']+[list(s[3]) for s in STEP],slam=sl.tolist(),punch=pu.tolist(),fist=[tip(n,'armR').tolist() for n in (71.2,74.5)],born=[float(b(61.0)),float(b(64.15))],dead=int(kb.max()),broke=int(f1),wake=float(b(64.0)))
(work/(id+'-golem.bin')).write_bytes(b''.join(buf));(work/(id+'-golem.json')).write_text(json.dumps(j))
wp=np.array([world(i,max(0,kb[i])) for i in range(nc)]);wq=np.array([rot[max(0,kb[i]),pt[i]] for i in range(nc)])
np.savez(work/(id+'-golem.npz'),pos=pos,rot=rot,kb=kb,p=wp,q=wq,h=np.array([c['h'] for c in chunks]),v=vel,w=om,lo=np.array([(np.array(l)-J[p])*S for _,p,l,h in BOX]),hi=np.array([(np.array(h)-J[p])*S for _,p,l,h in BOX]),bp=np.array([PARTS.index(p) for _,p,l,h in BOX]))
print('MB',round(o/1e6,2),'chips',len(chips),'break frames',int(kb[kb>=f1].min()),int(kb.max()))
