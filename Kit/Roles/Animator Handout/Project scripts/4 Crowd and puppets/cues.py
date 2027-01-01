# python cues.py -> Work/IN2-cues.json : every spell, hit and landing with its picture and place (Studio axes, studs), measured from the baked motion
import json,numpy as np
from pathlib import Path
W=Path(__file__).resolve().parent.parent/'Work';I=json.loads((W/'IN2.json').read_text());b=np.fromfile(W/'IN2.bin','<f4');T=dict(wayfarer=3.32,tidebell=3.25,cinderlamp=2.86,nightthorn=3.55,birch=1.5);G=json.loads((W/'IN2-army.json').read_text())
A={a['id']:a for a in I['actors']}
def at(who,f,j='chest',up=0):
 a=A[who];J=len(a['joints']);k=min(max(f-a['f0'],0),a['n']-1);m=b[a['at']//4+(k*J+a['joints'].index(j))*12:][:12];return [round(float(x),2) for x in m[9:12]+m[3:6]*up]
tip=lambda who,f:at(who,f,'weapon',T[A[who]['weapon']])
R=[]
def cue(f,world,what,who=None,to=None,start=None,end=None):R.append(dict(frame=f,seconds=round(f/30,3),world=world,what=what,start=start if start is not None else f,end=end if end is not None else f,source=tip(who,f) if who else None,by=who,target=to))
m,c='mondstadt','moonrise'
cue(8,m,'water strike, first exchange','navy',at('copper',10),8,14);cue(19,m,'fire strike','copper',at('navy',21),19,25);cue(30,m,'water strike','navy',at('copper',32),30,36);cue(42,m,'fire strike','copper',at('navy',44),42,48)
cue(127,m,'CHARGE and RELEASE of water: gathers from the fountain, flows round the mage, carries the mage up','navy',at('copper',130),78,176)
cue(186,m,'HIT water slam on the ground','navy',at('copper',188),176,200)
cue(209,m,'fire mage has landed, sparks begin','copper',None,195,209)
cue(257,m,'CHARGE and RELEASE of fire: ring round the mage, then a column','copper',at('navy',262),209,262)
cue(305,m,'HIT clash of water and fire in the air','navy',at('copper',305),300,332)
cue(355,m,'both mages land on the terrace, bow 370 to 393','navy',None,355,393)
cue(596,m,'townsperson wakes the magic: five crates float','gold',None,596,680);cue(602,m,'small flame in the hand of t3b','t3b' if A['t3b'].get('weapon') else None,None,602,760)
cue(797,m,'small orb in the left hand; it fails with a pop at 835',None,None,797,835);R[-1].update(by='nixon',source=at('nixon',820,'armL'))
cue(855,m,'take-off','nixon',None,850,931);cue(931,m,'landing over the city','nixon',None,931,936)
cue(944,m,'HIT staff on the ground: four stone steps rise at 943, 952, 961, 970','nixon',None,944,980)
cue(1016,m,'CHARGE and RELEASE of the learnt demon spell over the city','nixon',[-40,0,-760],1000,1030);cue(1040,m,'flies off','nixon',None,1040,1058)
S=G['lands'];R.append(dict(frame=1059,seconds=35.3,world=c,what='Nine mages roam independently, five fire and E5 flashes the lantern. Eight slimes wander. See every footfall and slime landing is in IN2-army.json "lands" [frame, number of the enemy in "actors", x, y, z], Blender axes',start=1059,end=1309,source=None,by='army',target=None,count=len(S)))
import sys as _s,os as _o;_s.path.insert(0,_o.path.dirname(_o.path.abspath(__file__)));import roam
# Match army.mjs and spellsB.mjs. Each skin matrix acts on a rest-space bone origin.
rig=json.loads((W/'IN2-army-rig.json').read_text())['kinds']
rest=(W/'IN2-army-rig.bin').read_bytes()
poses=np.fromfile(W/'IN2-army.bin','<f4').reshape(G['n'],G['stride'])
def lantern(actor,f):
 a=next(a for a in G['actors'] if a['id']==actor)
 k=rig[a['kind']];j=next(i for i,b in enumerate(k['bones']) if b['name']=='Bone_deng_03')
 joint=np.frombuffer(rest,'<f4',12,k['rest']+48*j).reshape(3,4)[:,3]
 off=a['at']+12*j
 x,y,z=poses[f-G['f0'],off:off+12].reshape(3,4)@np.r_[joint,1.]
 return [round(float(v),4) for v in (x,z,-y)]
for B in sorted(roam.BLAST,key=lambda B:B['hit']):
 by,fire,hit,pt,what=(B[x] for x in('by','fire','hit','at','what'))
 kind='icy' if by[0]=='C' else 'electric';cue(hit,c,'HIT %s bolt of mage %s: %s (lantern charges from %d, bolt leaves at %d)'%(kind,by,what,fire-12,fire),None,[pt[0],pt[2],-pt[1]],fire-12,hit+40);R[-1].update(by=by,release=fire,source=lantern(by,fire))
cue(1181,c,'electro mage E5 flashes the lantern at the house; pyro slime P4 takes fright and leaps blindly',None,[592,23,-279.2],1172,1200);R[-1].update(by='E5',release=1181,source=lantern('E5',1181),reactor='P4')
cue(1200,c,'HIT pyro slime P4 comes down on the roof window',None,[592,23,-279.2],1200,1290);R[-1].update(by='P4');cue(1226,c,'HIT hydro slime H4 rams the wall, the house falls',None,[606,7.6,-281.6],1212,1290);R[-1].update(by='H4')
cue(1262,c,'pyro slime P4 lands on the road out of the ruins',None,[593.5,-1.45,-302.6],1245,1262);R[-1].update(by='P4');cue(1244,c,'hydro slime H4 drops off the wall onto the grass',None,[607.5,-1.6,-293.6],1232,1244);R[-1].update(by='H4')
for f,i,o in G['bumps']:
 if 1070<f<1200:
  # Closest surface samples on the two bodies at maximum compression, in Studio axes.
  def shell(actor):
   a=next(a for a in G['actors'] if a['id']==actor);k=rig[a['kind']]
   mats=poses[f-G['f0'],a['at']:a['at']+12*a['bones']].reshape(-1,3,4);out=[]
   for m0 in k['meshes']:
    def read(key,n,t='<f4'):return np.frombuffer(rest,t,m0['n']*n,m0[key]).reshape(-1,n)
    out.append(np.einsum('vk,vkij,vj->vi',read('w',4),mats[read('j',4,'<u4')],np.c_[read('v',3),np.ones(m0['n'])]))
   return np.concatenate(out)
  from scipy.spatial import cKDTree
  p,q=shell(i),shell(o);dist,idx=cKDTree(p).query(q);n=int(dist.argmin())
  assert dist[n]<.12,('missed bump',f,i,o,dist[n])
  x,y,z=(p[idx[n]]+q[n])*.5
  cue(f,c,'slime %s squashes against %s and both recoil'%(i,o),None,[round(v,3) for v in (x,z,-y)],f,f+4);R[-1].update(by=i)
cue(1250,c,'the queen sinks out of the sky; touches nothing, keeps drifting','femme',None,1250,1304);cue(1327,c,'command: the kneeling mages bow; the ring presses every slime flat as it passes (they do not obey, they wobble up again)','femme',None,1321,1346)
cue(1440,c,'RELEASE first shot at the tower','femme2',[-556.5,52,-177.8],1428,1474);cue(1474,c,'HIT tower, upper part breaks',None,[-556.5,52,-177.8],1474,1500)
cue(1497,c,'CHARGE of the slam, two seals','femme2',[-556,41,-171.5],1488,1500);cue(1500,c,'HIT slam, the tower collapses; Nixon is pushed back to 1507',None,[-556,41,-171.5],1500,1560)
cue(1524,c,'take-off','nixon2',None,1521,1546);cue(1546,c,'face to face in the air, both drift','nixon2',at('femme2',1550),1546,1560);cue(1560,c,'the queen dashes away, Nixon chases from 1563','femme2',None,1560,1589)
R.sort(key=lambda r:r['frame']);(W/'IN2-cues.json').write_text(json.dumps(dict(fps=30,axes='Roblox Studio, Y up, studs',cues=R),indent=1));print(len(R),[(r['frame'],r['source']) for r in R][::4])
