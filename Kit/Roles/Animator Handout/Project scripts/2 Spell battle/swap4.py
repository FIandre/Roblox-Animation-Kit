# swap4.py : SP3 v03 with Nixon as the hero and a staff in femme's hand -> Work/SP4.json, SP4.bin. The motion stays:
# clock, camera, grip, staff tip, eyes, feet and every body path come unchanged from SP3. Blender axes, hero faces +Y, right = +X.
import sys,json,numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
A=Path(__file__).resolve().parents[1];W=A/'Work';BT=12/29;FL=45.2
z=np.load(W/'SP4-joints.npz');M=z['M'];K={str(k):i for i,k in enumerate(z['ks'])};N=len(M)
J=json.loads((W/'SP3.json').read_text());raw=np.memmap(W/'SP3.bin',mode='r',dtype='u1');X=json.loads((W/'SP3-time.json').read_text());T=np.array(X['T'])/BT
C=json.loads((A/'Introduction 2/Work/cast.json').read_text());cr=np.memmap(A/'Introduction 2/Work/cast.bin',mode='r',dtype='u1')
P=lambda k:M[:,K[k],:3,3]
R=lambda k:M[:,K[k],:3,:3]
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def mul(m,v):return np.einsum('nij,j->ni',m,np.asarray(v,float)) if np.ndim(v)==1 else np.einsum('nij,nj->ni',m,v)
def turn(a,b):
    "smallest rotation that brings unit vectors a onto b"
    v=np.cross(a,b);c=(a*b).sum(-1);k=np.zeros((len(a),3,3));k[:,0,1]=-v[:,2];k[:,0,2]=v[:,1];k[:,1,0]=v[:,2];k[:,1,2]=-v[:,0];k[:,2,0]=-v[:,1];k[:,2,1]=v[:,0]
    return np.eye(3)+k+k@k/np.maximum(1+c,1e-6)[:,None,None]
def shifted(lift):
    "Nixon's joints: neck from the hero's shoulder, so the straight arm ends exactly on the grip"
    ch=R('F.chest');neck=P('F.armR')-mul(ch,(1,0,-.5))+lift;o={'head':(R('F.neck'),neck),'chest':(ch,neck-mul(ch,(0,0,2)))}
    G=P('F.grip');low=o['chest'][1]
    for s,k in(('R',1),('L',-1)):
        sh=neck+mul(ch,(k,0,-.5));f=R('F.arm'+s);goal=G if k==1 else P('F.armL')+mul(f,(-.582,.326,-1.203))-P('F.armL')+sh
        d=np.linalg.norm(goal-sh,axis=1);y=np.clip(np.sqrt(np.maximum(d*d-.25,0)),1,1.5) if k==1 else np.full(N,1.28);h=np.stack([np.full(N,.5*k),np.zeros(N),-y],1)
        o['arm'+s]=(turn(unit(mul(f,h)),unit(goal-sh))@f,sh)
        if k==1:gap=G-sh-mul(o['armR'][0],h);o['miss']=np.linalg.norm(gap,axis=1);o['reach']=y;o['armR']=(o['armR'][0],sh+gap)
        hip=low+mul(ch,(k,0,0));dn=unit(P('F.ankle'+s)-P('F.hip'+s));x=R('F.hip'+s)[:,:,0];zz=-dn;x=unit(x-zz*(x*zz).sum(1,keepdims=True));o['leg'+s]=(np.stack([x,np.cross(zz,x),zz],2),hip)
    return o
BOX={'chest':((-1,-.5,0),(1,.5,2)),'armR':((0,-.5,-1.5),(1,.5,.5)),'armL':((-1,-.5,-1.5),(0,.5,.5)),'legR':((-1,-.5,-2),(0,.5,0)),'legL':((0,-.5,-2),(1,.5,0))}
def lowest(o,s):r,p=o[s];return np.min([(p+mul(r,(x,y,h)))[:,2] for x,y,h in np.stack(np.meshgrid(*zip(*BOX[s])),-1).reshape(-1,3)],axis=0)
GND=[(59,70.3),(122.6,999)]
def hero():
    "on the yard floor the straight legs are a little longer than the hero's bent ones: the body stands that much higher, eased in and out"
    o=shifted(np.zeros((N,3)));on=np.any([(T>=a-1e-6)&(T<=b) for a,b in GND],axis=0)
    need=np.clip(FL+.02-np.min([lowest(o,s) for s in('chest','legL','legR','armL')],axis=0),0,None)*on
    L=gaussian_filter1d(maximum_filter1d(need,7),2.2);L=np.maximum(L,need*on);o=shifted(np.stack([0*L,0*L,L],1));o['lift']=L;o['on']=on;return o
def weapon(w):
    m=C['weapons'][w];n=m['n'];v=np.ndarray((n,3),'f4',cr,m['v']).copy();return m,v
def inside(r,p,box,pts):
    "signed distance of points (n,k,3) to a turned box, negative = inside"
    q=np.einsum('nji,nkj->nki',r,pts-p[:,None]);a,b=np.array(box[0]),np.array(box[1]);d=np.abs(q-(a+b)/2)-(b-a)/2
    return np.linalg.norm(np.maximum(d,0),axis=2)+np.minimum(d.max(2),0)
HEAD=((-.62,-.62,-.05),(.62,.62,1.15))
def verts(m):return np.ndarray((m['count'],3),'f4',raw,m['p'])
def thin(v,n):return v[np.linspace(0,len(v)-1,min(n,len(v))).astype(int)]
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def win(a,b,i=.3,o=.3):"1 between beats a and b, eased in and out";return ease((T-a+i)/i)*ease((b+o-T)/o)
def roll_arm(o,top):
    "the block arm turns about the line shoulder-grip, so the staff never runs through it"
    G=P('F.grip');d=unit(top-G);r,p=o['armR'];ax=unit(G-p);S=np.radians(np.arange(-90,91,6));ys=np.r_[np.linspace(-2.17,-1,14),np.linspace(1,4.85,40)];rad=np.where((ys>3.2)&(ys<4.4),.5,.1);pts=G[:,None]+d[:,None]*ys[None,:,None]
    cost=np.zeros((N,len(S)));rs=[]
    for k,a in enumerate(S):
        x=np.cross(np.broadcast_to(np.eye(3),(N,3,3)).transpose(0,2,1),ax[:,None]).transpose(0,2,1);x=np.zeros((N,3,3));x[:,0,1]=-ax[:,2];x[:,0,2]=ax[:,1];x[:,1,0]=ax[:,2];x[:,1,2]=-ax[:,0];x[:,2,0]=-ax[:,1];x[:,2,1]=ax[:,0]
        q=(np.eye(3)+np.sin(a)*x+(1-np.cos(a))*x@x)@r;rs.append(q);c=np.array([(y,z,h) for y in(.02,.5,.98) for z in(-.48,0,.48) for h in(-.3,-.8,-1.3)])
        cost[:,k]=(a/1.2)**2+60*np.clip(.06-(inside(q,p,BOX['armR'],pts)-rad).min(1),0,None)+25*np.clip(-inside(*o['chest'],BOX['chest'],p[:,None]+np.einsum('nij,kj->nki',q,c)).min(1)-.06,0,None)
    k=path(cost,(S[:,None]-S[None])**2*14);a=gaussian_filter1d(S[k],1.2)
    x=np.zeros((N,3,3));x[:,0,1]=-ax[:,2];x[:,0,2]=ax[:,1];x[:,1,0]=ax[:,2];x[:,1,2]=-ax[:,0];x[:,2,0]=-ax[:,1];x[:,2,1]=ax[:,0]
    o['armR']=((np.eye(3)+np.sin(a)[:,None,None]*x+(1-np.cos(a))[:,None,None]*x@x)@r,p);o['roll']=np.degrees(a);return o
def path(cost,step,held=()):
    best=cost[0].copy();back=np.zeros(cost.shape,'i4')
    for i in range(1,len(cost)):
        c=best[:,None]+step*(50 if i in held else 1);back[i]=c.argmin(0);best=c[back[i],np.arange(c.shape[1])]+cost[i]
    k=np.zeros(len(cost),int);k[-1]=best.argmin()
    for i in range(len(cost)-1,0,-1):k[i-1]=back[i][k[i]]
    return k
def nixon(o):
    "his ten parts in rig axes: joint, vertices, normals, uv, triangles, picture"
    for p in C['avatars']['nixon']['parts']:
        g=lambda k,n,w=3:np.ndarray((n,w),'f4',cr,p[k]).astype('f4')
        v,nr=g('v',p['n']),g('nr',p['n']);yield {'chest':'chest','head':'head'}.get(p['joint'],p['joint']),np.stack([-v[:,0],v[:,2],v[:,1]],1),np.stack([-nr[:,0],nr[:,2],nr[:,1]],1),g('uv',p['n'],2),np.ndarray(p['i'],'u4',cr,p['ix']).copy(),p['tex']
# ---- femme's staff --------------------------------------------------------------------------------------------------------------
LOW,TIP,HIGH=-3.5,3.55,4.35
def series(n,gap,k,low_,end):
    o=[]
    while n<end:o.append(n);n+=gap;gap=max(low_,gap*k)
    return o
def wanted():
    "where her staff should point: along every shot while it leaves, at the hero while she commands, along the flight, else forward and up"
    tall=json.loads((W/'SP3-tall.json').read_text());F=np.array(tall['F']);B=np.array(tall['B']);h=palm();GJ=json.loads((W/'SP3-golem.json').read_text());gz=np.load(W/'SP3-golem.npz')
    at=lambda n:int(np.clip(np.searchsorted(T,n),0,N-1))
    v=gaussian_filter1d(np.gradient(P('B.root'),axis=0)*30,3,axis=0);sp=np.linalg.norm(v,axis=1);fwd=R('B.root')[:,:,1]
    w=unit(.8*fwd+.25*mul(R('B.RightHand'),(0,1,0))+np.array([0,0,.75]));vh=unit(v);c=np.maximum((vh*fwd).sum(1),(vh*R('B.root')[:,:,2]).sum(1));k=(ease((sp-18)/30)*ease(gaussian_filter1d(c,3)/.6))[:,None];w=unit(w*(1-k)+k*unit(unit(v)+np.array([0,0,.12])))
    to=unit(F-h);k=.85*np.maximum(win(8.75,19,.5,.5),win(61.85,66.3,.5,.4))[:,None]*(1-.6*k);w=unit(w*(1-k)+k*unit(to+np.array([0,0,.45])))
    must=np.zeros(N)
    def shot(a,b,d,i=.3,o=.3):
        nonlocal w,must
        k=win(a,b,i,o);must=np.maximum(must,k);d=np.broadcast_to(d,(N,3));w=unit(w*(1-k[:,None])+k[:,None]*d)
    for n in(27,27.7,28.1):shot(n-.18,n+.1,unit(F[at(n+.07)]-h),.2,.15)
    shot(50.9,56.85,unit(F[at(54)]-B[at(54)]),.6,.4);part={q:i for i,q in enumerate(GJ['parts'])}
    from scipy.spatial.transform import Rotation as Q
    for n,k,v3 in((68.05,'body',(4,-4,8)),(68.62,'head',(0,-2,8)),(69.12,'body',(-5,-4,9)),(69.55,'armR',(2,0,-5))):
        i=at(n+.1);j=part[{'body':'body'}.get(k,k)];q=gz['rot'][i,j];g=gz['pos'][i,j]+Q.from_quat([q[1],q[2],q[3],q[0]]).apply(np.array(v3)*.62);shot(n-.18,n+.1,unit(g-h),.2,.15)
    shot(74.95,77.05,np.array(GJ['beam']),.4,.25)
    for i,n in enumerate(series(89.5,.52,.92,.2,95.3)):
        if i%2==0:shot(n-.12,n+.06,unit(F[at(n+.07)]-h),.14,.12)
    shot(104,116.0,unit(F-B),.7,.2)
    on=win(122.7,999,.9)[:,None];w=unit(w*(1-on)+on*unit(np.array([0,0,1])+.22*R('B.root')[:,:,0]+.1*fwd))
    return w,must,h
PALM=(.07,.10,-.29)                                                          # where the props of the delivered cast sit in her right hand, in the hand's own axes
def palm():return P('B.RightHand')+np.einsum('nij,j->ni',R('B.RightHand'),np.array(PALM))
def femme_staff(o):
    from concurrent.futures import ThreadPoolExecutor
    w,must,h=wanted();n=900;k=np.arange(n)+.5;ph=np.arccos(1-2*k/n);th=np.pi*(1+5**.5)*k;D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1).astype('f4');RR=R('B.root').astype('f4')
    slide=1+.8*np.maximum.reduce([win(50.9,57,.8,.8),win(74.95,77.05,.5,.6),win(89.4,95.4,.6,.6),win(104,116,.8,.8)])          # she holds it below the middle, lower still for the long shots
    own=[(m['key'],thin(verts(m),260 if m['key']=='B.Handle' else 80)) for m in J['meshes'] if m['key'][0]=='B' and m['key'] not in('B.RightHand','B.LeftHand')]     # the left hand may lie on the shaft
    foe=[(j,thin(v,60)) for j,v,*_ in nixon(o)];Gh=P('F.grip');floor=np.where((T>41.5)&(T<45.6),1.25,np.where(T>122,FL,-1e9));hold=set(i for a,b in FROZEN for i in range(a,b+1))
    pool=ThreadPoolExecutor(8)
    def points(i):
        q=[v@M[i,K[k],:3,:3].T+M[i,K[k],:3,3]-h[i] for k,v in own]
        if np.linalg.norm(Gh[i]-h[i])<11:q+=[v@o[j][0][i].T+o[j][1][i]-h[i] for j,v in foe]
        q=np.concatenate(q);return q[np.linalg.norm(q,axis=1)<6].astype('f4')
    PT=list(pool.map(points,range(N)))
    def depth(i,dirs,more=0.):
        q=PT[i];lo,hi=LOW+slide[i],HIGH+slide[i];s_=dirs.astype('f4')@q.T;t=np.clip(s_,lo,hi);d=np.sqrt(np.maximum((q*q).sum(1)-2*t*s_+t*t,0));d[np.abs(t)<.42]=9;a=np.clip(np.where(t>2.4+slide[i],.62,.13)+more-d,0,None).max(1)
        return np.maximum(a,np.clip(floor[i]+more/2-(h[i,2]+np.minimum(lo*dirs[:,2],hi*dirs[:,2])),0,None))
    def costs(i):
        E_=D@RR[i].T;ang=np.degrees(np.arccos(np.clip(E_@w[i],-1,1)));a=depth(i,E_,.14);return ang**2/900*(1+26*must[i])+np.where(a>0,3+20*a,0)+np.where(a>.14,8+60*a,0)
    cost=np.stack(list(pool.map(costs,range(N)))).astype('f4');AA=np.degrees(np.arccos(np.clip(D@D.T,-1,1)));k=path(cost,(AA**2/42).astype('f4'),hold)
    each=lambda d:np.array(list(pool.map(lambda i:depth(i,d[i:i+1])[0],range(N))));raw_d=np.einsum('nij,nj->ni',RR,D[k]);loc=lambda d:np.einsum('nji,nj->ni',RR,d);wor=lambda d:unit(np.einsum('nij,nj->ni',RR,d))
    d=wor(gaussian_filter1d(D[k],1.7,axis=0));a0=each(raw_d)
    for r in range(4):                                                       # settle: smooth where free, the found path where not
        a=each(d);bad=gaussian_filter1d((a>.02).astype(float),1.2);bad=np.clip(bad*2,0,1)[:,None];d=unit(d*(1-bad)+raw_d*bad)
        g=np.degrees(np.arccos(np.clip((d*w).sum(1),-1,1)));k_=(gaussian_filter1d(np.where((g<30)&(each(w)<=0),1.,0),2)*(.35+.65*must))[:,None];e=unit(d*(1-k_)+w*k_);b=each(e);d=np.where((b<=np.maximum(a,.02))[:,None],e,d)
        if r<3:d=wor(gaussian_filter1d(loc(d),.8,axis=0))
    return d,w,must,slide,h,each(d)
def flat(d,h):
    "the flat side of the blades faces her body"
    c=unit(P('B.UpperTorso')-h);z=np.zeros((N,3));p=c[0]
    for i in range(N):
        g=c[i]-d[i]*(c[i]@d[i]);p=p-d[i]*(p@d[i]);p=p/np.linalg.norm(p);p=p*.88+.12*g/max(np.linalg.norm(g),.2);p=p-d[i]*(p@d[i]);p=p/np.linalg.norm(p);z[i]=p
    return z
FROZEN=X['hold'] if X['hold'] and isinstance(X['hold'][0],(list,tuple)) else [(i,i) for i in X['hold']]
def look(o,top,fs):
    G=P('F.grip');d=unit(top-G);ys=np.r_[np.linspace(-2.17,-1.1,14),np.linspace(1.1,4.85,40)];rad=np.where((ys>3.2)&(ys<4.4),.5,.1);pts=G[:,None]+d[:,None]*ys[None,:,None]
    for k,b in list(BOX.items())+[('head',HEAD)]:
        e=(inside(*o[k],b,pts)-rad).min(1);j=np.where(e<-.02)[0];print('HERO STAFF',k,'frames',len(j),'deepest',e.min().round(2),j[:20].tolist())
    print('HERO miss',o['miss'].max().round(3),'reach',o['reach'].min().round(2),o['reach'].max().round(2),'lift',o['lift'].max().round(2),'roll',np.abs(o['roll']).max().round(0),'roll step',np.abs(np.diff(o['roll'])).max().round(1))
    if fs:
        dd,w,must,sl,h,a=fs;g=np.degrees(np.arccos(np.clip((dd*w).sum(1),-1,1)));l=np.einsum('nji,nj->ni',R('B.root'),dd);st=np.degrees(np.arccos(np.clip((l[1:]*l[:-1]).sum(1),-1,1)));j=np.where(a>.03)[0]
        print('FEMME STAFF touching frames',len(j),'deepest',a.max().round(2),[(int(i),round(float(a[i]),2)) for i in j[::max(1,len(j)//25)]]);q=must>.98;print('while a shot leaves: angle to it max',g[q].max().round(1),'mean',g[q].mean().round(1),'worst',np.where(q&(g>12))[0].tolist()[:40]);print('step per picture max',st.max().round(1),np.argsort(st)[-12:].tolist(),'99%',np.percentile(st,99).round(1))
if __name__=='__main__' and 'touch' in sys.argv:
    top=np.array([f['top'] for f in J['frames']]);o=roll_arm(hero(),top);fs=femme_staff(o) if 'femme' in sys.argv else None;look(o,top,fs)
    if fs:np.savez(W/'SP4-staff.npz',d=fs[0],slide=fs[3],must=fs[2],want=fs[1])
# ---- the new files --------------------------------------------------------------------------------------------------------------
def palette(w):
    "the plain colours of a staff as a small picture, one field each, and which of them glow"
    from PIL import Image
    m,v=weapon(w);n=m['n'];g=lambda k,c:np.ndarray((n,c),'f4',cr,m[k]).copy();t=g('tone',3);cs,at=np.unique(t.round(3),axis=0,return_inverse=True);at=at.reshape(-1);im=np.zeros((16,16*len(cs),3),'u1');em=im.copy()
    for i,c in enumerate(cs):im[:,16*i:16*i+16]=np.clip(c*255,0,255);em[:,16*i:16*i+16]=np.clip(c*255*(.55 if max(c)>.9 else 0),0,255)
    a,b='T-'+w+'.png','T-'+w+'-glow.png';Image.fromarray(im).save(W/a);Image.fromarray(em).save(W/b);uv=np.stack([(at+.5)/len(cs),np.full(n,.5)],1).astype('f4')
    nr=g('nr',3);ix=np.ndarray(m['i'],'u4',cr,m['ix']).copy();ax=lambda q:np.stack([q[:,0],-q[:,2],q[:,1]],1).astype('f4');return ax(v),ax(nr),uv,ix,a,b      # shaft along +Z like the grip
def build():
    import shutil,os
    top=np.array([f['top'] for f in J['frames']]);o=roll_arm(hero(),top);z=np.load(W/'SP4-staff.npz');dd,sl=z['d'],z['slide'];h=palm();look(o,top,None)
    G=P('F.grip');dF=unit(top-G);x=R('F.grip')[:,:,0];x=unit(x-dF*(x*dF).sum(1,keepdims=True));RF=np.stack([x,np.cross(dF,x),dF],2);zf=flat(dd,h);RB=np.stack([np.cross(zf,dd),zf,dd],2)
    out=open(W/'SP4.bin','wb');meshes=[];pose=[]
    def put(key,v,nr,uv,ix,vi,file,e,r,p):
        meshes.append({'key':key,'count':len(v),'num':len(vi),'idx':len(ix),'p':out.tell(),'file':file,'e':e,'live':False})
        for a,t in((v,'<f4'),(nr,'<f4'),(vi,'<u4'),(uv,'<f4'),(ix,'<u4')):out.write(np.ascontiguousarray(a,t).tobytes())
        q=np.zeros((N,4,4),'f4');q[:,:3,:3]=r;q[:,:3,3]=p;q[:,3,3]=1;pose.append(q.transpose(0,2,1))
    for m in J['meshes']:
        if m['key'][0]!='B':continue
        a=m['p'];get=lambda n,t:None
        c,n=m['count'],m['num'];v=np.ndarray((c,3),'f4',raw,a);nr=np.ndarray((c,3),'f4',raw,a+12*c);vi=np.ndarray(n,'u4',raw,a+24*c);uv=np.ndarray((n,2),'f4',raw,a+24*c+4*n);ix=np.ndarray(m['idx'],'u4',raw,a+24*c+12*n);put(m['key'],v,nr,uv,ix,vi,m['file'],m['e'],R(m['key']),P(m['key']))
    for i,(j,v,nr,uv,ix,tex) in enumerate(nixon(o)):
        f='T-Nixon-'+Path(tex).stem.split('-')[-1]+'.png'
        if not (W/f).exists():shutil.copy(A/'Introduction 2/Work'/tex,W/f)
        put(f'F.Nixon.{j}.{i}',v,nr,uv,ix,np.arange(len(v)),f,'',*o[j])
    v,nr,uv,ix,a,b=palette('wayfarer');put('F.staff',v,nr,uv,ix,np.arange(len(v)),a,b,RF,G+dF*(3.85-3.32))
    v,nr,uv,ix,a,b=palette('nightthorn');put('B.staff',v,nr,uv,ix,np.arange(len(v)),a,b,RB,h+dd*sl[:,None])
    pose=np.stack(pose,1);frames=[]
    for i,f in enumerate(J['frames']):f=dict(f);f['p']=out.tell();out.write(np.ascontiguousarray(pose[i],'<f4').tobytes());f['castB']=(h[i]+dd[i]*(TIP+sl[i]-1)).round(5).tolist();f['tipB']=(h[i]+dd[i]*(TIP+sl[i])).round(5).tolist();f['staffB']=dd[i].round(5).tolist();f['gripB']=round(float(sl[i]),4);frames.append(f)
    out.close();(W/'SP4.json').write_text(json.dumps({**{k:v for k,v in J.items() if k not in('meshes','frames','id')},'id':'SP4','from':'SP3 v03','glow':[.3,.95,.88],'meshes':meshes,'frames':frames}))
    t=(A/'Build/SP3fx.mjs').read_text(encoding='utf8');n=t.count('.hands[1]');HA='handAt=n=>V(...perf.frames[A(n)].castB)';assert n==2 and t.count('[28.1,0]]){const o=handAt(n)')==1;(A/'Build/SP4fx.mjs').write_text('// made by swap4.py from SP3fx.mjs: the same spells, femme\'s leave the tip of her staff (castB) and not her palm\n'+t.replace('.hands[1]','.castB').replace(HA,HA+',palmAt=n=>V(...perf.frames[A(n)].hands[1])').replace('[28.1,0]]){const o=handAt(n)','[28.1,0]]){const o=palmAt(n)'),encoding='utf8')
    # the two spells that leave the middle of a seal in front of her (beam at the golem, last clash) keep the old place, else a gap opens between seal and beam
    q=A/'Build/SP4fx.mjs';x=q.read_text(encoding='utf8')
    for u,w in(("o=()=>hand().addScaledVector(L,1.4)","o=()=>V(...perf.frames[frame()].hands[1]).addScaledVector(L,1.4)"),("const a=handAt(76.95)","const a=palmAt(76.95)"),("oB=()=>hand().addScaledVector(e(),2.4)","oB=()=>V(...perf.frames[frame()].hands[1]).addScaledVector(e(),2.4)")):assert x.count(u)==1,u;x=x.replace(u,w)
    q.write_text(x,encoding='utf8')
    for f in W.glob('SP3-*'):
        if f.suffix in('.json','.bin','.npz') and f.name!='SP3-staff.json':
            g=W/f.name.replace('SP3-','SP4-')
            if g.exists():
                if os.path.samefile(f,g):continue
                g.unlink()
            os.link(f,g) if f.stat().st_size>5e6 else shutil.copy2(f,g)          # big files share one copy on disk: never write to the SP4 ones
    print('SP4',len(meshes),'meshes',round((W/'SP4.bin').stat().st_size/1e6),'MB')
if __name__=='__main__' and 'build' in sys.argv:build()
