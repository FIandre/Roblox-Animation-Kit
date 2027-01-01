# The cast as rigid parts on joints. Studio axes: Y up, everyone at rest faces +Z, own left = +X, feet at 0, 1 = 1 stud.
# blender -b --factory-startup --python cast.py      ->  Work/cast.json, cast.bin, C-*.png
import bpy, json, sys, numpy as np
from pathlib import Path
from math import sin, cos, pi
here=Path(__file__).resolve().parent; work=here.parent/'Work'; motion=here.parents[2]
chars=motion.parents[2]/'characters'
R15={'LowerTorso':'lower','UpperTorso':'chest','Head':'head','LeftUpperArm':'armL','LeftLowerArm':'foreL','LeftHand':'handL','RightUpperArm':'armR','RightLowerArm':'foreR','RightHand':'handR',
     'LeftUpperLeg':'legL','LeftLowerLeg':'shinL','LeftFoot':'footL','RightUpperLeg':'legR','RightLowerLeg':'shinR','RightFoot':'footR'}
PAR={'lower':None,'chest':'lower','head':'chest','armL':'chest','foreL':'armL','handL':'foreL','armR':'chest','foreR':'armR','handR':'foreR','legL':'lower','shinL':'legL','footL':'shinL','legR':'lower','shinR':'legR','footR':'shinR'}
blob=bytearray(); out={'avatars':{},'weapons':{}}
def add(a):
    while len(blob)%4: blob.append(0)
    p=len(blob); blob.extend(a.tobytes()); return p
def put(P,N,U,C=None):
    """corner arrays -> welded, indexed"""
    row=np.round(np.hstack([P,N,U]+([C] if C is not None else [])),5).astype('f4')
    u,ix=np.unique(row,axis=0,return_inverse=True); ix=ix.reshape(-1).astype('<u4')
    r={'n':len(u),'i':len(ix),'v':add(u[:,:3].copy()),'nr':add(u[:,3:6].copy()),'uv':add(u[:,6:8].copy()),'ix':add(ix)}
    if C is not None: r['tone']=add(u[:,8:11].copy())
    return r
def mesh(o,M,flip):
    me=o.data; me.calc_loop_triangles(); nl=len(me.loops); nv=len(me.vertices)
    v=np.empty(nv*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    li=np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',li)
    cn=np.empty(nl*3,'f4'); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)
    uv=np.zeros(nl*2,'f4')
    if me.uv_layers.active: me.uv_layers.active.data.foreach_get('uv',uv)
    t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('loops',t)
    A=np.array(M); L=A[:3,:3]; w=v@L.T+A[:3,3]; nn=cn@np.linalg.inv(L); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    return axes(w,flip)[li][t],axes(nn,flip)[t],uv.reshape(-1,2)[t]
def axes(a,flip):
    x,y,z=a[:,0],a[:,1],a[:,2]
    return np.column_stack([-x,z,y] if flip else [x,z,-y])
def picture(o,tag):
    for m in o.data.materials:
        if not m or not m.node_tree: continue
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.image.size[0]:
                f='C-%s-%s.png'%(tag,''.join(c for c in n.image.name.split('.')[0] if c.isalnum())[:24])
                if not (work/f).exists():
                    n.image.filepath_raw=str(work/f); n.image.file_format='PNG'; n.image.save()
                return f
    return None
def avatar(name,joints,parts,flip,r6=False):
    low=min(p[0][:,1].min() for _,p,_ in parts)
    J={k:[float(q) for q in axes(np.array([v],'f8'),flip)[0]-np.array([0,low,0])] for k,v in joints.items()}
    d={'r6':r6,'joints':{k:{'p':J[k],'par':PAR[k]} for k in PAR if k in J},'parts':[]}
    for j,(P,N,U),tex in parts:
        r=put(P-np.array([0,low,0])-np.array(J[j]),N,U); r.update(joint=j,tex=tex); d['parts'].append(r)
    out['avatars'][name]=d; h=max(p[0][:,1].max() for _,p,_ in parts)-low
    print('AVATAR',name,'height %.2f'%h,'parts',len(parts),{k:[round(x,2) for x in v] for k,v in J.items()})
# ---- skinned R15 avatars
for name,f in (('navy','Baby'),('copper','Mom'),('gold','Mom2')):
    bpy.ops.wm.open_mainfile(filepath=str(chars/f/(f+'.blend')))
    arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
    J={R15[b.name]:list(arm.matrix_world@b.head_local) for b in arm.data.bones if b.name in R15}
    parts=[]
    for o in bpy.data.objects:
        if o.type=='MESH': parts.append((R15[o.vertex_groups[0].name],mesh(o,o.matrix_world,False),picture(o,name)))
    avatar(name,J,parts,False)
# ---- the hero, classic six-part body
bpy.ops.wm.open_mainfile(filepath=str(chars/'Nixon Elf/Nixon Elf.blend'))
mp={'Torso':'chest','Head':'head','LeftArm':'armL','RightArm':'armR','LeftLeg':'legL','RightLeg':'legR'}
J={'lower':[0,0,2.0]};parts=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    if o.name in mp: J[mp[o.name]]=list(o.matrix_world.translation)
    top=o
    while top.name not in mp: top=top.parent
    parts.append((mp[top.name],mesh(o,o.matrix_world,True),picture(o,'nixon')))
J['chest']=[0,0,2.0]
avatar('nixon',J,parts,True,True)
# ---- the Demon Queen
with bpy.data.libraries.load(str(motion/'Takes/BG1-v03.blend')) as (s,d): d.scenes=['BG1']
sc=d.scenes[0]; bpy.context.window.scene=sc; sc.animation_data_clear()
B=[o for o in sc.objects if '.B.' in o.name]
for o in B: o.animation_data_clear(); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(1,0,0,0)
next(o for o in B if o.name.endswith('B.root')).location=(0,0,2.1177)
bpy.context.view_layer.update(); J={};parts=[]
for o in B:
    n=o.name.split('.B.')[1]
    if n in R15: J[R15[n]]=list(o.matrix_world.translation)
    if o.type=='MESH': parts.append((R15.get(n,'head'),mesh(o,o.matrix_world,True),picture(o,'femme')))
avatar('femme',J,parts,True)
# ---- original weapons: axis +Y, origin = the middle of the grip, front +Z. Solid coloured meshes, no textures.
class W:
    def __init__(s): s.P=[];s.C=[]
    def tri(s,a,b,c,col): s.P+=[a,b,c]; s.C+=[col]*3
    def quad(s,a,b,c,d,col): s.tri(a,b,c,col); s.tri(a,c,d,col)
    def lathe(s,prof,col,n=12,ctr=(0,0,0),tilt=None):
        T=np.eye(3) if tilt is None else tilt; ctr=np.array(ctr,float)
        ring=lambda y,r:[T@np.array([r*sin(2*pi*k/n),y,r*cos(2*pi*k/n)])+ctr for k in range(n)]
        for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
            a,b=ring(y0,r0),ring(y1,r1)
            for k in range(n): s.quad(a[k],a[(k+1)%n],b[(k+1)%n],b[k],col)
    def tube(s,path,rad,col,n=8,up=(0,0,1)):
        p=np.array(path,float); m=len(p); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); R=[]
        for i in range(m):
            a=np.cross(t[i],up); a/=np.linalg.norm(a)+1e-9; b=np.cross(a,t[i]); r=rad(i/(m-1)) if callable(rad) else rad
            R.append([p[i]+r*(cos(2*pi*k/n)*a+sin(2*pi*k/n)*b) for k in range(n)])
        for i in range(m-1):
            for k in range(n): s.quad(R[i][k],R[i][(k+1)%n],R[i+1][(k+1)%n],R[i+1][k],col)
    def gem(s,c,h,r,col,n=6,low=None):
        c=np.array(c,float); a=c+[0,h,0]; b=c-[0,low or h,0]; e=[c+[r*sin(2*pi*k/n),0,r*cos(2*pi*k/n)] for k in range(n)]
        for k in range(n): s.tri(e[k],e[(k+1)%n],a,col); s.tri(e[(k+1)%n],e[k],b,col)
    def plate(s,pts,t,col):
        """flat outline in the XY plane, bevelled to an edge"""
        q=np.array([[x,y,0] for x,y in pts],float); c=q.mean(0); f=c+[0,0,t]; g=c-[0,0,t]
        for k in range(len(q)): s.tri(q[k],q[(k+1)%len(q)],f,col); s.tri(q[(k+1)%len(q)],q[k],g,col)
    def save(s,name,top):
        P=np.array(s.P,'f4'); C=np.array(s.C,'f4'); n=np.cross(P[1::3]-P[::3],P[2::3]-P[::3]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
        r=put(P,np.repeat(n,3,0),np.zeros((len(P),2),'f4'),C); r['top']=top; r['low']=float(P[:,1].min()); r['high']=float(P[:,1].max()); out['weapons'][name]=r
        print('WEAPON',name,'from %.2f to %.2f'%(r['low'],r['high']),len(P)//3,'triangles')
arc=lambda c,r,a0,a1,n=24:[(c[0]+r*sin(a),c[1]+r*cos(a),c[2] if len(c)>2 else 0) for a in np.linspace(a0,a1,n)]
wood=(.30,.19,.13);dark=(.13,.10,.12);brass=(.78,.58,.28);pale=(.74,.70,.62);navy=(.12,.20,.38)
# Wayfarer: the hero's staff. Walnut, an open brass hexagon with a teal prism hanging in it, seven thin memory rings.
w=W(); w.lathe([(-2.7,.02),(-2.62,.10),(-2.3,.085),(2.5,.075),(2.62,.13),(2.72,.05)],wood)
for k in range(7): w.lathe([(1.25+k*.16,.09),(1.28+k*.16,.115),(1.32+k*.16,.115),(1.35+k*.16,.09)],brass if k%2==0 else (.16,.52,.50))
hx=[(.62*sin(k*pi/3),3.32+.70*cos(k*pi/3),0) for k in range(7)]
for a,b in zip(hx,hx[1:]): w.tube([a,b],.07,brass,6)
w.gem((0,3.32,0),.42,.19,(.30,.95,.88)); w.gem((0,4.16,0),.20,.08,brass); w.save('wayfarer',3.32)
# Tidebell: the water mage. Pale driftwood, a silver bell-shaped cup with a glass drop, two small sail fins.
w=W(); w.lathe([(-2.4,.02),(-2.3,.09),(0,.075),(2.35,.07)],pale)
w.lathe([(2.3,.07),(2.45,.26),(2.7,.34),(3.0,.33),(3.0,.27),(2.72,.27),(2.5,.18)],(.70,.76,.84)); w.gem((0,3.25,0),.62,.24,(.42,.78,1.),8,.36)
for q in (1,-1): w.plate([(q*.12,2.35),(q*.62,2.85),(q*.78,3.55),(q*.42,3.05),(q*.30,2.5)],.05,navy)
w.lathe([(-.45,.085),(-.42,.105),(.42,.105),(.45,.085)],navy); w.save('tidebell',3.25)
# Cinderlamp: the fire mage. Black iron, a four-bar lamp cage around an ember, a hooked crown.
w=W(); w.lathe([(-2.3,.02),(-2.2,.10),(0,.08),(2.2,.08),(2.3,.30),(2.4,.30),(2.42,.10)],dark)
for k in range(4):
    a=k*pi/2+pi/4; w.tube([(sin(a)*r,y,cos(a)*r) for y,r in ((2.38,.26),(2.7,.40),(3.05,.40),(3.35,.24),(3.5,.05))],.045,dark,6,(sin(a+1.57),0,cos(a+1.57)))
w.gem((0,2.86,0),.36,.22,(1.35,.62,.20),7); w.lathe([(3.42,.02),(3.44,.16),(3.52,.16),(3.72,.02)],(.62,.24,.12))
w.lathe([(-.45,.09),(-.42,.115),(.42,.115),(.45,.09)],(.55,.20,.10)); w.save('cinderlamp',2.86)
# Nightthorn: the Demon Queen. Black shaft, two horns that curve up around a violet shard, a thorn at the foot.
w=W(); w.lathe([(-3.5,.0),(-3.0,.12),(-2.9,.07),(2.4,.08),(2.5,.17),(2.62,.17),(2.7,.09)],dark)
for q in (1,-1): w.tube([(q*x,y,0) for x,y in ((.05,2.6),(.55,2.75),(.86,3.2),(.84,3.8),(.52,4.35))],lambda u:.12*(1-u)**.7+.004,(.20,.13,.20),7)
w.gem((0,3.55,0),.66,.17,(.72,.30,1.05),5,.5); w.lathe([(-.5,.085),(-.47,.11),(.47,.11),(.5,.085)],(.42,.12,.26)); w.save('nightthorn',3.55)
# Birchwand: townspeople. A short stick with a leaf.
w=W(); w.lathe([(-.35,.02),(-.3,.075),(1.35,.035),(1.5,.0)],(.86,.80,.70)); w.plate([(.03,.9),(.26,1.1),(.32,1.42),(.10,1.2)],.03,(.42,.66,.30)); w.save('birch',1.5)
(work/'cast.bin').write_bytes(bytes(blob)); (work/'cast.json').write_text(json.dumps(out)); print('BYTES',len(blob))
