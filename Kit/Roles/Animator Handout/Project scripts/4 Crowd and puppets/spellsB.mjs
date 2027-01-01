// Stand-in spells of the castle part (Moonrise): the user's spell kit, solid ribbons and beads. Only there to show timing and direction.
import {kit} from './kit.mjs';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)},hash=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export async function spells(T,w,cast,bone){
 const V=(x,y,z)=>new T.Vector3(x,y,z),lin=c=>new T.Color().setRGB(...c,T.LinearSRGBColorSpace),TOP={nixon2:3.32,femme:3.55,femme2:3.55},AC={};for(const a of cast.I.actors)if(TOP[a.id])AC[a.id]=[a.f0,a.f0+a.n-1];
 const J=(id,f,j,l)=>cast.at(id,clamp(f,...AC[id]),j,l),P=(id,f)=>J(id,f,'lower',[0,0,0]),tip=(id,f)=>J(id,f,'weapon',[0,TOP[id],0]);
 // ---- kit
 const U={ink:{value:0},clock:{value:0}},kg=new T.Group();w.glow.add(kg);await kit.init({U,group:kg,names:['F_Charge','F_Seal','B_Charge','B_Zoltraak','B_Longshot','B_Seal','B_Impact','B_Pressure']});
 const Zp=V(0,0,1),put=(name,p,s,dir,o={})=>{const i=kit.use(name);
  i.root.position.copy(p);if(typeof s==='number')i.root.scale.setScalar(Math.max(s,.001));else i.root.scale.copy(s);i.root.quaternion.setFromUnitVectors(Zp,(dir||Zp).clone().normalize());if(o.roll)i.root.quaternion.multiply(new T.Quaternion().setFromAxisAngle(Zp,o.roll));for(const k in i.L){const u=i.L[k].u;for(const q in o)if(u[q])q==='tint'?u.tint.value.set(...o.tint):u[q].value=o[q]}};
 const ray=(name,a,b,f,f0,f1,wd)=>{if(f<f0||f>f1)return;const d=b.clone().sub(a),g=clamp((f-f0+1)/3),e=1-ss(f1-6,f1,f);put(name,a,V(wd*(.35+.65*e),wd*(.35+.65*e),d.length()/24),d,{cutB:g*24,soft:.6,fade:e})};
 const seal=(p,d,s,a,b,f1,t,name='F_Seal')=>{if(f1<a)return;put(name,p,s*(.55+.45*ss(a,b,t.f)),d,{sweep:Math.max(.001,ss(a,b,t.f)),roll:t.t*1.3,fade:1-ss(f1-9,f1,t.f),ero:ss(f1-9,f1,t.f)*.9})};
 // ---- ribbons
 const RS=96,RC=8;function ribbon(col,hot,al){const g=new T.BufferGeometry(),A=new Float32Array((RS+1)*RC*3),Q=new Float32Array((RS+1)*RC*3),X=[];for(let i=0;i<RS;i++)for(let k=0;k<RC;k++){const a=i*RC+k,b=i*RC+(k+1)%RC;X.push(a,b,a+RC,b,b+RC,a+RC)}g.setAttribute('position',new T.BufferAttribute(A,3));g.setAttribute('normal',new T.BufferAttribute(Q,3));g.setIndex(X);
  const m=new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:true,uniforms:{a:{value:al},c0:{value:lin(col)},c1:{value:lin(hot)}},vertexShader:'varying vec3 n,e;void main(){n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);e=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',fragmentShader:'uniform float a;uniform vec3 c0,c1;varying vec3 n,e;void main(){float r=1.-abs(dot(normalize(n),e));vec3 u=normalize(n);gl_FragColor=vec4(mix(c0,c1,clamp(r*r*.9+.35*max(0.,u.y),0.,1.)),a);}'});
  const o=new T.Mesh(g,m);o.frustumCulled=false;o.visible=false;w.glow.add(o);
  return {o,set(path,rad){const p=[...Array(RS+1)].map((_,i)=>path(i/RS)),up=V(0,1,0),t=V(0,0,0),a=V(0,0,0),b=V(0,0,0);for(let i=0;i<=RS;i++){t.copy(p[Math.min(RS,i+1)]).sub(p[Math.max(0,i-1)]);if(t.lengthSq()<1e-9)t.set(0,0,1);t.normalize();a.crossVectors(t,up);if(a.lengthSq()<1e-4)a.set(1,0,0);a.normalize();b.crossVectors(a,t);const r=rad(i/RS);for(let k=0;k<RC;k++){const h=k/RC*Math.PI*2,x=Math.cos(h),y=Math.sin(h),n=(i*RC+k)*3;for(const [j,q] of ['x','y','z'].entries()){const nn=a[q]*x+b[q]*y;A[n+j]=p[i][q]+nn*r;Q[n+j]=nn}}}g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=true;o.visible=true}}}
 const pool=(n,mk)=>{const l=[...Array(n)].map((_,i)=>mk(i));let k=0;return {next:()=>l[k++%n],begin(){k=0;for(const r of l)r.o.visible=false}}};
 const dusk=pool(12,i=>ribbon(i%2?[.50,.10,.34]:[.72,.16,.42],[1.,.62,.78],.8)),light=pool(6,()=>ribbon([.50,.76,1.],[.97,.99,1.],.9));
 const body=u=>Math.sin(Math.PI*clamp(u*.96+.02))**.55,comet=u=>u**.7*Math.sqrt(Math.max(0,1-u**8));
 /** ribbon along the way a point has gone; it drains after f1 */
 const trail=(set,pt,f,f0,f1,len,rad,shape=comet,off)=>{const a=Math.max(f0,f-len),e=Math.min(f,f1);if(f<f0||e-a<.4)return;set.next().set(u=>{const g=a+(e-a)*u,p=pt(g);if(off)p.add(off(u,g));return p},u=>rad*shape(u)+.004)};
 const ring=(set,c,n,r,rad)=>{const x=V(0,0,0).crossVectors(n,Math.abs(n.y)>.9?V(1,0,0):V(0,1,0)).normalize(),y=V(0,0,0).crossVectors(n,x);set.next().set(u=>c.clone().addScaledVector(x,Math.cos(u*6.2832)*r).addScaledVector(y,Math.sin(u*6.2832)*r),()=>rad)};
 // ---- beads
 const beads=(n,col,geo)=>{const m=new T.InstancedMesh(geo,new T.MeshBasicMaterial({color:lin(col)}),n),M=new T.Matrix4(),q=new T.Quaternion();let k=0;m.frustumCulled=false;w.glow.add(m);return {m,begin(){k=0},one(p,s){if(k<n&&s>.004)m.setMatrixAt(k++,M.compose(p,q,V(s,s,s)))},end(){m.count=k;m.visible=k>0;m.instanceMatrix.needsUpdate=true}}};
 const motes=beads(260,[1.,.52,.70],new T.OctahedronGeometry(1)),lights=beads(220,[.72,.88,1.],new T.IcosahedronGeometry(1,1));
 const burst=(set,f,f0,p,n,v,s,life=22,g=26)=>{const u=(f-f0)/30;if(f<f0||f>f0+life)return;for(let i=0;i<n;i++){const h=hash(i+f0)*6.283,y=hash(i*3+f0)*2-1,r=Math.sqrt(1-y*y),k=v*(.35+.65*hash(i*7+f0));set.one(V(p.x+Math.cos(h)*r*k*u,p.y+(y*.8+.35)*k*u-g*.5*u*u,p.z+Math.sin(h)*r*k*u),s*(.35+.65*hash(i*11))*(1-ss(f0+life*.45,f0+life,f)))}};
 // ---- the castle's events
 const TOWER=V(-549,42,-176),HIGH=V(-549,56,-176),ARMY=V(690,-.6,-308),UP=V(0,1,0),to=(a,b)=>b.clone().sub(a).normalize(),grow=(a,b,f)=>1-(1-clamp((f-a)/(b-a)))**2.4;
 const gather=(c,f,a,b,R,n)=>{if(f<a||f>b+3)return;for(let i=0;i<n;i++){const h=hash(i+a),q=((f-a)/16+h)%1,s=hash(i*3+a)*6.283,y=hash(i*7+a)*2-1,r=R*(1-q)**1.4,k=Math.sqrt(1-y*y);motes.one(V(c.x+Math.cos(s+q*2)*k*r,c.y+y*r,c.z+Math.sin(s+q*2)*k*r),.10*Math.sin(Math.PI*q)*(1-ss(b,b+3,f)))}};
 function queen(f,t){
  const q={f,t:t},m=tip('femme',f);
  // the command: light gathers at the raised staff, then a wave runs over the ground through the army
  gather(m,f,1311,1326,5.5,70);
  if(f>=1311&&f<1346)put('B_Charge',m,.12+.40*ss(1311,1326,f)-.22*ss(1328,1338,f),null,{fade:.75*(1-ss(1334,1345,f))});
  if(f>=1327)for(let k=0;k<2;k++){const u=grow(1327+k*4,1352+k*4,f);if(u>0)ring(dusk,ARMY.clone().add(V(-60,1.2,0)),UP,4+110*u,.55*(1-u)+.05)}
 }
 function gate(f,t){
  const q={f,t:t},m=tip('femme2',f),d=to(m,TOWER);
  // first flash, seen from the road
  gather(m,f,1430,1439,4,40);
  if(f>=1430&&f<1452)put('B_Charge',m,.10+.34*ss(1430,1439,f),null,{fade:1-ss(1441,1451,f)});
  ray('B_Zoltraak',tip('femme2',1441),HIGH,f,1440,1454,2.2);if(f>=1442&&f<1462)put('B_Impact',HIGH,3.6+.25*(f-1442),d.clone().negate(),{fade:.85*(1-ss(1444,1454,f))});
  // the first hit on the tower
  gather(m,f,1460,1473,5,60);
  if(f>=1460&&f<1486)put('B_Charge',m,.12+.42*ss(1460,1473,f),null,{fade:1-ss(1475,1485,f)});
  ray('B_Zoltraak',tip('femme2',1475),TOWER,f,1474,1487,3.);if(f>=1476&&f<1494)put('B_Impact',TOWER,5.5+.35*(f-1476),d.clone().negate(),{fade:.85*(1-ss(1478,1488,f))});
  // the big one: seals open in front of her, everything goes into the staff, then the tower breaks
  if(f>=1484&&f<1512){const c=P('femme2',f).add(V(0,2.2,0)),e=to(c,TOWER);seal(c.clone().addScaledVector(e,4.6),e,.9,1484,1494,1511,q,'B_Seal');seal(c.clone().addScaledVector(e,7.4),e,.55,1488,1496,1511,q,'B_Seal')}
  gather(m,f,1485,1498,8,120);
  if(f>=1486&&f<1510)put('B_Charge',m,.15+.75*ss(1486,1498,f),null,{fade:1-ss(1501,1509,f)});
  ray('B_Zoltraak',tip('femme2',1501),TOWER,f,1500,1514,5.2);if(f>=1501&&f<1516)put('B_Impact',TOWER,6+.4*(f-1501),d.clone().negate(),{fade:.8*(1-ss(1503,1515,f))});
  // the wave that reaches the road
  if(f>=1500&&f<1522){const u=grow(1500,1522,f);ring(dusk,V(-549,1.,-190),UP,10+180*u,.9*(1-u)+.05)}
  // she turns, draws again, both leave
  gather(m,f,1548,1560,5,50);trail(dusk,g=>P('femme2',g).add(V(0,-.6,0)),f,1559,1589,7,.22);
  if(f>=1550&&f<1572)put('B_Charge',m,.10+.32*ss(1550,1560,f),null,{fade:1-ss(1562,1571,f)});
 }
 function hero(f,t){
  const m=tip('nixon2',f);
  trail(light,g=>P('nixon2',g).add(V(0,-.8,0)),f,1526,1546,4,.13);trail(light,g=>P('nixon2',g).add(V(0,-.8,0)),f,1561,1589,5,.16);
  if(f>=1525&&f<1540){const u=grow(1525,1540,f);ring(light,V(-711,-.9,-195),UP,1+13*u,.4*(1-u)+.03)}
  if(f>=1521&&f<1548)put('F_Charge',m,.08+.22*ss(1521,1526,f),null,{fade:1-ss(1538,1547,f)});
  if(f>=1552&&f<1574)put('F_Charge',m,.10+.30*ss(1552,1561,f),null,{fade:1-ss(1564,1573,f)});
 }
 // the mages: light gathers in the lantern, a small bolt leaves it and hits. [mage, leaves, hits, target in Studio axes] = BLAST in roam.py
 const BOLT=[['C1',1090,1097,V(565.5,75.5,-331)],['E1',1115,1118,V(648.5,17,-283)],['E3',1125,1131,V(566,75,-284)],['E2',1138,1140,V(687,.6,-319)],['C2',1151,1154,V(661,12,-283.5)]];
 function army(f,t){
  const lamp=(id,g)=>bone(g,id,'Bone_deng_03');
  for(const [id,a,b,p] of BOLT){if(f<a-13||f>b+24)continue;
   const ice=id[0]==='C',set=ice?light:dusk,bead=ice?lights:motes,kit=ice?'F_Charge':'B_Charge',from=lamp(id,a),far=from.distanceTo(p),way=g=>from.clone().lerp(p,clamp((g-a)/(b-a))).add(V(0,Math.sin(Math.PI*clamp((g-a)/(b-a)))*far*.03,0));
   if(f<a+7)put(kit,lamp(id,f),(ice?.05:.07)+.15*ss(a-12,a-1,f),null,{fade:.85*(1-ss(a,a+6,f))});
   if(f<=a)for(let i=0;i<14;i++){const h=hash(i+a),q=((f-a+13)/11+h)%1,s=hash(i*3+a)*6.283,y=hash(i*7+a)*2-1,k=Math.sqrt(1-y*y),r=2.4*(1-q)**1.4,c=lamp(id,f);bead.one(V(c.x+Math.cos(s+q*2)*k*r,c.y+y*r,c.z+Math.sin(s+q*2)*k*r),.07*Math.sin(Math.PI*q)*ss(a-13,a-8,f))}
   trail(set,way,f,a,b,Math.max(2.2,(b-a)*.45),far>40?.42:.26);if(f>=a&&f<b)bead.one(way(f),far>40?.55:.34);
   if(f>=b&&f<b+9){const u=grow(b,b+9,f);ring(set,p,to(p,from),.6+(far>40?6.5:3.2)*u,.30*(1-u)+.03)}
   burst(bead,f,b,p,far>40?22:14,far>40?24:15,far>40?.26:.17,20)}
  // the lantern flash that frightens slime P4 and H4
  if(f>=1172&&f<1192)put('B_Charge',lamp('E5',f),.08+.30*ss(1172,1181,f),null,{fade:.9*(1-ss(1182,1191,f))});
  if(f>=1181&&f<1190){const u=grow(1181,1190,f),c=lamp('E5',f);ring(dusk,c,UP,.5+5*u,.16*(1-u)+.02)}
 }
 const sets=[dusk,light],bd=[motes,lights];
 const at=f=>{const t=f/30;U.clock.value=t;kit.begin();for(const s of sets)s.begin();for(const b of bd)b.begin();
  if(f>=1070&&f<1200)army(f,t);if(f>=1250&&f<=1346)queen(f,t);if(f>=1428)gate(f,t);if(f>=1500)hero(f,t);
  // what the big light does to stone and people nearby
  const L=[],add=(p,a,b,c,s,col)=>{const g=ss(a,b,f)*(1-ss(b,c,f));if(g>.01)L.push({at:[p.x,p.y,p.z],reach:s*(.5+.5*g),colour:col.map(x=>x*g)})};
  if(f>=1428){add(HIGH,1440,1443,1458,46,[.7,.16,.36]);add(TOWER,1474,1477,1494,60,[.8,.18,.40]);add(TOWER,1499,1503,1528,95,[.7,.17,.36]);add(tip('femme2',f),1484,1499,1512,34,[.7,.16,.36])}
  if(f<1200)for(const [id,a,b,p] of BOLT)if(f>a-12&&f<b+14){const c=id[0]==='C'?[.22,.34,.50]:[.42,.12,.24];add(bone(f,id,'Bone_deng_03'),a-10,a,a+8,11,c);add(p,b-1,b+1,b+13,20,c)}
  if(f>=1310&&f<=1346)add(tip('femme',f),1311,1327,1345,40,[.6,.14,.32]);
  w.lights(L.slice(0,8));kit.end();for(const b of bd)b.end()};
 return {at,off(){kit.begin();kit.end();for(const s of sets)s.begin();for(const b of bd){b.begin();b.end()}w.lights([])}};
}
