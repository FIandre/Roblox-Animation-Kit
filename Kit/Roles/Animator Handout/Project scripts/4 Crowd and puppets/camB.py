# camB.py : camera of the Moonrise shots (pictures 1059-1589) after the town of camA.py, and the packing of the whole film (Work/IN2.json, IN2.bin)
#   python camB.py [quick]     quick: pack only, no checks
import camA as C,pickle,sys,json,numpy as np
from camA import *
Y=pickle.load(open(W/'castleA.pkl','rb'));B={a['id']:a for a in Y['actors']}
def trackB(id,s=3.):
 a=B[id];p=gauss(a['path'],s,axis=0,mode='nearest');i=np.clip(np.arange(N)-a['f0'],0,a['n']-1);return p[i]
WHO.update(q=trackB('femme'),d=trackB('femme2'),w=trackB('nixon2'),wf=trackB('nixon2',8),df=trackB('femme2',8));WHO['m2']=(WHO['d']+WHO['w'])/2
# one smooth path carries each shot; the rows below are written as (who|None, offset) and turned into offsets from that path, so changing from a person to a place never bends the flight
F_=np.arange(N);hold=lambda p,a,b:p[np.clip(F_,a,b)]
WHO['qb']=hold(WHO['q'],1256,1345);WHO['wb']=hold(WHO['w'],1332,1561);WHO['ab']=np.where(F_[:,None]<=1561,WHO['w'],WHO['w'][1561]+WHO['m2']-WHO['m2'][1561])
def turn(rows,eb,ab):
 o=[]
 for f,an,e,a,fv in rows:
  an=an if isinstance(an,tuple) else (an,an);o.append((f,(eb,ab),tuple(WHO[an[0]][f]+e-WHO[eb][f]),tuple(WHO[an[1]][f]+a-WHO[ab][f]),fv))
 return o
# Independent routes through the siege. Widen to hold the roof, battlements and stones before diving toward P4.
shot(1059,1343,turn([
 (1059,None,(699,1.3,-299.5),(660,9,-308),62),(1084,None,(707,2.2,-299.5),(664,10,-308),62),(1106,None,(722,9,-302),(666,9,-307),63),(1124,None,(734,21,-304.5),(659,11,-305),67),(1140,None,(737,30,-306),(648,8,-305),67),(1152,None,(727,33,-306.5),(632,6,-299),65),
 (1164,None,(706,32,-308),(613,7,-295),62),(1178,None,(674,27,-316),(601,12,-289),60),(1188,None,(653,19,-322),(596,17,-286),62),(1199,None,(638,12,-326),(595,18,-284),63),(1214,None,(633,9.5,-325.5),(595,14,-284.5),62),(1230,None,(628,8,-323.5),(596,12,-285),61),(1243,None,(622,8.5,-320),(596,20,-289),60),
 (1250,(None,'q'),(640,30,-309),(0,-9,0),60),(1257,(None,'q'),(629,58,-307.5),(0,-.6,0),57),(1266,(None,'q'),(623.5,65,-306.5),(0,1.6,0),53),(1278,(None,'q'),(620.5,62,-305.5),(0,2.2,0),51),(1290,(None,'q'),(620,60,-304.5),(0,2.6,0),50),(1300,(None,'q'),(619,61.4,-301),(0,3.2,0),50),(1306,(None,'q'),(613,62.6,-290),(0,3.2,0),52),
 (1311,(None,'q'),(602,64,-284.5),(1,3,0),54),(1316,(None,'q'),(589,67,-294),(3,-1,-1),56),(1321,(None,'q'),(583,69,-304),(3.5,-5,-3),56),(1327,(None,'q'),(582,69,-309),(4.5,-7.5,-3),57),(1332,None,(593,56,-314.5),(637,13,-308),58),(1337,None,(607,38,-315.5),(648,5,-308),57),(1342,None,(616,28,-314),(654,3,-308),56)],None,'qb'),
 [(1262,1329,('femme',))],roll=.8)
# Nixon alone on the road, the flash, she breaks the gate, he goes up to her, both fly to the start of the fight
P0=np.array([-430.234,206.294,100.073]);D0=np.array([.82496,-.40664,-.39253]);V0=np.array([17.44,-9.39,-12.55])
back=lambda k,s=1.:tuple(P0-V0*k*s)
shot(1343,1590,turn([
 (1343,'w',(19,4.6,-5),(0,2.8,0),48),(1366,'w',(15,3.8,-9.5),(0,2.8,0),48),(1390,'w',(5,4.6,-15.5),(0,2.8,0),50),(1412,'w',(-8,6,-14),(1.5,3.2,.4),52),(1430,('w','w'),(-15,7,-8.5),(9,4,2),56),(1444,('w',None),(-17,7.4,-5),(-600,19,-187),61),(1459,('w',None),(-15.6,4.4,-1.2),(-590,30,-187),61),(1473,('w',None),(-13.6,3.1,2.8),(-586,36,-188),61),
 (1481,None,(-703,20,-208),(-572,48,-182),60),(1488,None,(-657,52,-218),(-572,52,-184),59),(1495,None,(-629,63.5,-217.5),(-574,52,-184),58),(1501,None,(-630,64,-217),(-570,46,-182),60),(1508,None,(-652,54,-219),(-556,43,-181),61),(1514,None,(-698,24,-210),(-556,34,-182),62),(1519,('w',None),(-14.5,8.6,-4.5),(-566,15,-184),62),(1524,('w',None),(-15,6.6,-1),(-592,9,-187),62),(1529,('w','w'),(-17,3.4,6),(2,4,0),62),(1536,('w','w'),(-16,3,1),(4,4,0),62),(1544,('w',None),(-16,4.2,-4.2),(-614,63.6,-205.6),60),(1552,('w',None),(-15.4,3.4,-4.4),(-613,64,-205.6),57),(1561,('w',None),(-16.4,3.8,-4.8),(-612,65,-205.6),56),
 (1566,(None,'m2'),(-646,84,-212),(0,3,0),62),(1571,(None,'m2'),(-612,130,-160),(0,2,0),64),(1575,(None,'m2'),(-604,185,-70),(0,2,0),64),(1579,None,(-578,230,42),(-330,150,-40),63),(1584,None,back(5),tuple(P0-V0*5+D0*250),62),(1589,None,back(1),tuple(P0-V0+D0*250),62)],'wb','ab'),
 [(1343,1562,('nixon2',)),(1478,1512,('femme2',)),(1544,1562,('nixon2','femme2'))],roll=1.)
# last pictures: exactly the speed and heading of the fight's first picture; the head comes down out of the sky, where the two worlds change places
def pitch(f,deg):
 d=cam[f,3:6]-cam[f,:3];L=np.linalg.norm(d);h=np.array([d[0],0,d[2]])/np.hypot(d[0],d[2]);a=np.arctan2(d[1],np.hypot(d[0],d[2]))+deg*D;cam[f,3:6]=cam[f,:3]+L*(h*np.cos(a)+np.array([0,np.sin(a),0]))
for f in range(1584,1590):cam[f]=np.r_[P0-V0*(1590-f),P0-V0*(1590-f)+D0*250,62,0]
for f in range(1577,1584):pitch(f,64*((f-1576)/7.)**2)
for f in range(1584,1590):pitch(f,62*(1-(f-1584)/5.)**2.2 if f<1589 else 0)
spin(1059,1070,115,'out');spin(1338,1343,95,'in');spin(1343,1352,95,'out')
jolt((1200,1.3),(1226,1.6),(1327,.5),(1474,.8),(1500,2.),(1524,.7),(1563,.8))
blurs=lambda:[[0,390,5,.45],[391,404,64,.9],[589,601,64,.9],[602,945,5,.45],[946,992,7,.15],[993,1039,5,.45],[1040,1058,24,.85,1059],[1059,1069,32,.9,1059],[1070,1337,5,.45],[1338,1342,32,.9,1343],[1343,1351,32,.9,1343],[1352,1473,5,.45],[1474,1508,7,.6],[1509,1526,10,.8],[1527,1561,5,.45],[1562,1576,8,.7],[1577,1583,32,.9,1584],[1584,1589,32,.9,1584]]
C.blurs=blurs
HAZE={f:767+66*(1590-f) for f in range(1577,1590)}
RB=[(1059,1100),(1100,1140),(1140,1200),(1200,1262),(1262,1300),(1300,1343),(1343,1400),(1400,1474),(1474,1500),(1500,1544),(1544,1562),(1562,1578)]
def partB(k):
 import groundB as g
 a,b=RB[k];bad={};nr=[]
 for f in range(a,b,2):
  e=cam[f,:3]
  for id in sub.get(f,()):
   q=B[id]['path'][f-B[id]['f0']]
   for nm,h in (('feet',.8),('head',4.8)):
    t=q+[0,h,0];r,w=g.ray(e,t)
    if r<np.linalg.norm(t-e)-.8:bad.setdefault((id,nm,g.name(w) if w>=0 else 'outer'),[]).append(f)
  if f%6:continue
  m,p,w=g.near(e,3.)
  if m<2.5:nr.append((f,round(float(m),1),g.name(w) if w>=0 else 'outer'))
 return [f'{a}-{b} hidden {k} {v[0]}..{v[-1]} ({len(v)})' for k,v in bad.items()]+([f'{a}-{b} near lens {nr[:4]} ({len(nr)})'] if nr else [])
def reportB(RB=RB):
 from multiprocessing import Pool
 with Pool(4) as p:
  for L in p.imap(partB,[k for k,r in enumerate(globals()['RB']) if r in RB]):print(*L,sep='\n') if L else 0
 for a,b in RB:
  L=[]
  for f in range(a,b):
   for id in sub.get(f,()):q=B[id]['path'][f-B[id]['f0']];s,z=proj(f,np.array([q,q+[0,5.6,0]]));L.append((f,id,round(abs(s[1,1]-s[0,1])/2,3),round(float(np.abs(s).max()),2),float(z.min())))
  if L:print(a,b,'share',min(q[2] for q in L),max(q[2] for q in L),'edge',max(q[3] for q in L),'at',max(L,key=lambda q:q[3])[:2],'outside',len([1 for q in L if q[3]>1]),'dist',round(min(q[4] for q in L)),round(max(q[4] for q in L)))
 i=np.r_[1059:1589];v=np.linalg.norm(np.diff(cam[:,:3],axis=0),axis=-1);d=un(cam[:,3:6]-cam[:,:3]);w=np.arccos(np.clip((d[1:]*d[:-1]).sum(-1),-1,1))/D
 print('nearly still',round(float(((v[i]<.04)&(w[i]<.12)).mean()),3),'fastest',[(int(j),round(float(v[j]))) for j in i[np.argsort(-v[i])[:5]]],'turns',[(int(j),round(float(w[j]))) for j in i if w[j]>9])
if __name__=='__main__':
 C.pack(Y['actors']);J=json.load(open(W/'IN2.json'))
 for f,h in HAZE.items():J['cam'][f].append(round(h,1))
 J['blur']=blurs();(W/'IN2.json').write_text(json.dumps(J));print('packed',len(J['actors']),'people')
 if 'quick' not in sys.argv:reportB([r for r in RB if len(sys.argv)<2 or str(r[0]) in sys.argv[1:]])
