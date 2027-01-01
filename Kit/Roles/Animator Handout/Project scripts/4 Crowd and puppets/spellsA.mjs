// Stand-in spells of the Mondstadt part: solid ribbons, beads, stone and the user's spell kit. Only there to show timing and direction.
import {kit} from './kit.mjs';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)},hash=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export async function spells(T,w,cast){
 const V=(x,y,z)=>new T.Vector3(x,y,z),lin=c=>new T.Color().setRGB(...c,T.SRGBColorSpace),TOP={navy:3.25,copper:2.86,nixon:3.32,gold:1.5},LAST={navy:404,copper:404,nixon:1058,gold:759,t3b:759},FIRST={navy:0,copper:0,nixon:690,gold:580,t3b:580};
 const J=(id,f,j,l)=>cast.at(id,clamp(f,FIRST[id],LAST[id]),j,l),P=(id,f)=>J(id,f,'lower',[0,0,0]),tip=(id,f)=>J(id,f,'weapon',[0,TOP[id],0]);
 // ---- kit
 const U={ink:{value:0},clock:{value:0}},kg=new T.Group();w.glow.add(kg);await kit.init({U,group:kg,names:['F_Charge','F_Zoltraak','F_Seal','F_Impact','F_Shatter','F_Ward']});
 const Zp=V(0,0,1),put=(name,p,s,dir,o={})=>{const i=kit.use(name);if(!i.lin){i.lin=true;i.root.traverse(m=>{if(m.isMesh)m.material.uniforms.col.value.convertSRGBToLinear()})}
  i.root.position.copy(p);if(typeof s==='number')i.root.scale.setScalar(Math.max(s,.001));else i.root.scale.copy(s);i.root.quaternion.setFromUnitVectors(Zp,(dir||Zp).clone().normalize());if(o.roll)i.root.quaternion.multiply(new T.Quaternion().setFromAxisAngle(Zp,o.roll));for(const k in i.L){const u=i.L[k].u;for(const q in o)if(u[q])q==='tint'?u.tint.value.set(...o.tint):u[q].value=o[q]}};
 const ray=(name,a,b,f,f0,f1,wd)=>{if(f<f0||f>f1)return;const d=b.clone().sub(a),g=clamp((f-f0+1)/3),e=1-ss(f1-6,f1,f);put(name,a,V(wd*(.35+.65*e),wd*(.35+.65*e),d.length()/24),d,{cutB:g*24,soft:.6,fade:e})};
 const seal=(p,d,s,a,b,f1,t)=>{if(f1<a)return;put('F_Seal',p,s*(.55+.45*ss(a,b,t.f)),d,{sweep:Math.max(.001,ss(a,b,t.f)),roll:t.t*1.3,fade:1-ss(f1-9,f1,t.f),ero:ss(f1-9,f1,t.f)*.9})};
 // ---- ribbons
 const RS=96,RC=8;function ribbon(col,hot,al){const g=new T.BufferGeometry(),A=new Float32Array((RS+1)*RC*3),Q=new Float32Array((RS+1)*RC*3),X=[];for(let i=0;i<RS;i++)for(let k=0;k<RC;k++){const a=i*RC+k,b=i*RC+(k+1)%RC;X.push(a,b,a+RC,b,b+RC,a+RC)}g.setAttribute('position',new T.BufferAttribute(A,3));g.setAttribute('normal',new T.BufferAttribute(Q,3));g.setIndex(X);
  const m=new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:true,uniforms:{a:{value:al},c0:{value:lin(col)},c1:{value:lin(hot)}},vertexShader:'varying vec3 n,e;void main(){n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);e=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',fragmentShader:'uniform float a;uniform vec3 c0,c1;varying vec3 n,e;void main(){float r=1.-abs(dot(normalize(n),e));vec3 u=normalize(n);gl_FragColor=vec4(mix(c0,c1,clamp(r*r*.9+.35*max(0.,u.y),0.,1.)),a);}'});
  const o=new T.Mesh(g,m);o.frustumCulled=false;o.visible=false;w.glow.add(o);
  return {o,set(path,rad){const p=[...Array(RS+1)].map((_,i)=>path(i/RS)),up=V(0,1,0),t=V(0,0,0),a=V(0,0,0),b=V(0,0,0);for(let i=0;i<=RS;i++){t.copy(p[Math.min(RS,i+1)]).sub(p[Math.max(0,i-1)]);if(t.lengthSq()<1e-9)t.set(0,0,1);t.normalize();a.crossVectors(t,up);if(a.lengthSq()<1e-4)a.set(1,0,0);a.normalize();b.crossVectors(a,t);const r=rad(i/RS);for(let k=0;k<RC;k++){const h=k/RC*Math.PI*2,x=Math.cos(h),y=Math.sin(h),n=(i*RC+k)*3;for(const [j,q] of ['x','y','z'].entries()){const nn=a[q]*x+b[q]*y;A[n+j]=p[i][q]+nn*r;Q[n+j]=nn}}}g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=true;o.visible=true}}}
 const pool=(n,mk)=>{const l=[...Array(n)].map((_,i)=>mk(i));let k=0;return {next:()=>l[k++%n],begin(){k=0;for(const r of l)r.o.visible=false}}};
 const water=pool(14,()=>ribbon([.20,.52,.86],[.86,.97,1.],.86)),fire=pool(16,i=>ribbon(i%2?[1.,.42,.10]:[1.,.62,.18],[1.,.93,.62],.95)),light=pool(6,()=>ribbon([.50,.76,1.],[.97,.99,1.],.9));
 const body=u=>Math.sin(Math.PI*clamp(u*.96+.02))**.55,comet=u=>u**.7*Math.sqrt(Math.max(0,1-u**8));
 /** ribbon along the way a point has gone; it drains after f1 */
 const trail=(set,pt,f,f0,f1,len,rad,shape=comet,off)=>{const a=Math.max(f0,f-len),e=Math.min(f,f1);if(f<f0||e-a<.4)return;set.next().set(u=>{const g=a+(e-a)*u,p=pt(g);if(off)p.add(off(u,g));return p},u=>rad*shape(u)+.004)};
 const ring=(set,c,n,r,rad)=>{const x=V(0,0,0).crossVectors(n,Math.abs(n.y)>.9?V(1,0,0):V(0,1,0)).normalize(),y=V(0,0,0).crossVectors(n,x);set.next().set(u=>c.clone().addScaledVector(x,Math.cos(u*6.2832)*r).addScaledVector(y,Math.sin(u*6.2832)*r),()=>rad)};
 // ---- beads
 const beads=(n,col,geo)=>{const m=new T.InstancedMesh(geo,new T.MeshBasicMaterial({color:lin(col)}),n),M=new T.Matrix4(),q=new T.Quaternion();let k=0;m.frustumCulled=false;w.glow.add(m);return {m,begin(){k=0},one(p,s){if(k<n&&s>.004)m.setMatrixAt(k++,M.compose(p,q,V(s,s,s)))},end(){m.count=k;m.visible=k>0;m.instanceMatrix.needsUpdate=true}}};
 const drops=beads(420,[.62,.86,1.],new T.IcosahedronGeometry(1,1)),ember=beads(420,[1.,.66,.24],new T.OctahedronGeometry(1)),lights=beads(220,[.72,.88,1.],new T.IcosahedronGeometry(1,1));
 const burst=(set,f,f0,p,n,v,s,life=22,g=26)=>{const u=(f-f0)/30;if(f<f0||f>f0+life)return;for(let i=0;i<n;i++){const h=hash(i+f0)*6.283,y=hash(i*3+f0)*2-1,r=Math.sqrt(1-y*y),k=v*(.35+.65*hash(i*7+f0));set.one(V(p.x+Math.cos(h)*r*k*u,p.y+(y*.8+.35)*k*u-g*.5*u*u,p.z+Math.sin(h)*r*k*u),s*(.35+.65*hash(i*11))*(1-ss(f0+life*.45,f0+life,f)))}};
 // ---- stone and wood, lit by the town
 const solid=list=>{const p=[],n=[],t=[];for(const [s,c,k] of list){const g=new T.BoxGeometry(...s).toNonIndexed();g.translate(...c);p.push(...g.attributes.position.array);n.push(...g.attributes.normal.array);for(let i=0;i<g.attributes.position.count;i++)t.push(...k)}const g=new T.BufferGeometry();for(const [k,a] of [['position',p],['normal',n],['tone',t]])g.setAttribute(k,new T.Float32BufferAttribute(a,3));return g};
 const lit=w.castMaterial(null,null,true),mesh=g=>{const o=new T.Mesh(g,lit);o.visible=false;o.frustumCulled=false;o.castShadow=o.receiveShadow=true;w.scene.add(o);return o};
 const st=[.62,.59,.55],sd=[.47,.44,.41],wd=[.55,.38,.22],we=[.38,.25,.14],B=1.35;
 const SLAB=solid([[[7.5,.7,6.5],[0,.45,0],st],[[6.2,.9,5.2],[.3,-.3,-.2],sd],[[3.9,1.3,3.3],[-.5,-1.2,.3],sd],[[1.9,1.2,1.7],[.3,-2.2,-.2],st]]),CRATE=solid([[[B*.94,B*.94,B*.94],[0,0,0],wd],...[-1,1].flatMap(a=>[-1,1].flatMap(b=>[[[B,.16,.16],[0,a*.6,b*.6],we],[[.16,B,.16],[a*.6,0,b*.6],we],[[.16,.16,B],[a*.6,b*.6,0],we]]))]);
 const things=(cast.I.things||[]).map(t=>({t,o:mesh(t.kind==='slab'?SLAB:CRATE)})),chipG=solid([[[1,1,1],[0,0,0],st]]),chips=[...Array(150)].map(()=>mesh(chipG));
 const thing=(t,f)=>{const n=t.p.length,g=clamp(f-t.f0,0,n-1),i=Math.floor(g),u=g-i,a=t.p[i],b=t.p[Math.min(n-1,i+1)];return a.map((x,k)=>x*(1-u)+b[k]*u)};
 const slabs=things.filter(x=>x.t.kind==='slab').map(x=>x.t),CH=[[944,V(3,118,226),34,1.,117.9],[195,V(-1,61,38),26,1.1,60.8],...slabs.map(t=>{const q=t.p[Math.max(0,t.show[0]-t.f0)];return [t.show[0]+1,V(q[0],q[1]+3,q[2]),24,1.5,q[1]+2.6]})];
 function chip(f){let i=0;for(const [f0,p,n,s,y0] of CH){const u=(f-f0)/30;if(u<0||u>1.4)continue;for(let k=0;k<n&&i<chips.length;k++){const o=chips[i++],h=hash(k+f0)*6.283,e=hash(k*3+f0+1),v=(5+13*hash(k*7+f0))*s**.6,z=(.12+.4*hash(k*11+f0))*s*clamp((.7+.7*hash(k*5+f0)-u)*3);o.visible=z>.01;o.position.set(p.x+Math.cos(h)*v*u,Math.max(y0,p.y+(4+14*e)*u-30*u*u),p.z+Math.sin(h)*v*u);o.rotation.set(u*9*e,u*7+k,u*5);o.scale.setScalar(Math.max(z,.001))}}for(;i<chips.length;i++)chips[i].visible=false}
 // ---- where the big water and the big fire are
 const chest=(id,f)=>P(id,f).add(V(0,1.2,0)),lerp=(a,b,u)=>a.clone().lerp(b,u);
 const headW=f=>{if(f<137)return lerp(tip('navy',127),chest('copper',f-3),ss(127,137,f));let p=chest('copper',f-3);if(f>172)p=lerp(p,tip('navy',Math.min(f,187)),ss(172,184,f));if(f>186)p=lerp(tip('navy',187),chest('copper',f-.5).add(V(0,1.5,0)),ss(186,191,f));return p};
 const headF=f=>lerp(tip('copper',Math.min(f,262)),chest('navy',f-3).add(V(0,-1.5,0)),ss(257,269,f));
 const strikes=[[8,'navy','copper',water,drops],[30,'navy','copper',water,drops],[19,'copper','navy',fire,ember],[42,'copper','navy',fire,ember]];
 function duel(f,t){
  // everybody who flies draws a tail
  for(const [a,b] of [[0,66],[130,190],[262,330]])trail(water,g=>P('navy',g-1.2).add(V(0,-1,0)),f,a,b,8,.36);
  for(const [a,b] of [[0,74],[131,192],[262,332]])trail(fire,g=>P('copper',g-1.2).add(V(0,-1,0)),f,a,b,8,.36);
  // first exchange, seen from far away
  for(const [f0,a,b,set,bd] of strikes){const A=tip(a,f0),d=chest(b,f0+7).sub(A),B1=A.clone().addScaledVector(d,1-3/d.length());for(let k=0;k<2;k++)trail(set,g=>lerp(A,B1,(g-f0)/7),f,f0,f0+7,5,.75-.25*k,comet,(u,g)=>V(Math.sin(u*9+k*3.1)*.7,Math.cos(u*9+k*3.1)*.7,0));burst(bd,f,f0+7,B1,46,26,.34,18,14)}
  // water: out of the fountain, round the mage, let go
  if(f>=80&&f<142)for(let k=0;k<6;k++){const g=ss(80+k*2,108+k*2,f),rel=ss(124,136,f),c=P('navy',f).add(V(0,.6,0)),side=k%2?1:-1,sx=side*(3+2.6*(k>>1));
   water.next().set(u=>{const s=u*g,q=clamp(s/.42),a=side*((s-.42)*6.4+t*2.6)+k*1.047,R=(3.3+.24*k+.35*Math.sin(s*9+t*3))*(1+.8*rel),rg=V(Math.sin(a)*R,-1.4+(s-.3)*(4.4+.4*k)+.3*Math.sin(s*14-t*7),Math.cos(a)*R).add(c),sp=V(sx,73.6,134+2*(k>>1)),md=V(sx*1.5,83+1.5*k,124);return sp.multiplyScalar((1-q)*(1-q)).addScaledVector(md,2*q*(1-q)).addScaledVector(rg,q*q)},u=>(.26-.02*k)*body(u)*(1+.28*Math.sin(u*22-t*11))*(1-ss(128,141,f))*ss(80,88,f)+.004)}
  if(f>=84&&f<142)for(let i=0;i<110;i++){const h=hash(i),a=h*40+t*(1.6+h),R=(4.2+2.2*hash(i*3))*(1+1.2*ss(124,140,f)),c=P('navy',f);drops.one(V(c.x+Math.sin(a)*R,c.y-1.2+6*hash(i*5)+.4*Math.sin(t*3+i),c.z+Math.cos(a)*R),(.04+.10*hash(i*9))*ss(84+26*h,98+26*h,f)*(1-ss(128,141,f)))}
  for(let k=0;k<5;k++)trail(water,headW,f,127,196,k?13:17,k?.62:1.05,body,(u,g)=>{const a=k*1.571+g*.5,R=k?1.5*Math.sin(Math.PI*clamp(u))+.2:0;return V(Math.cos(a)*R,Math.sin(a)*R,Math.sin(a*.7)*R)});
  if(f>127&&f<200)for(let i=0;i<90;i++){const g=f-1-15*hash(i);if(g<128||g>196)continue;const p=headW(g),q=(f-g)/30;drops.one(p.add(V((hash(i*3)-.5)*7,(hash(i*5)-.4)*6-16*q*q,(hash(i*7)-.5)*7)),(.10+.22*hash(i*9))*(1-(f-g)/17))}
  if(f>=195&&f<215){const c=V(-1,61.1,38),u=(f-195)/20;for(let k=0;k<2;k++)ring(water,c.clone().add(V(0,.3+1.6*Math.sin(Math.PI*u)*(1-k),0)),V(0,1,0),2+(16-5*k)*(1-(1-u)**2.4),(.75-.25*k)*(1-u)+.004)}burst(drops,f,194,V(-1,62,38),110,34,.42,26,40);
  // fire: a spark at the staff, a ring round the mage, then up after the other one
  if(f>=207&&f<268)for(let k=0;k<7;k++){const g=ss(209+k*2,236+k*2,f),up=ss(254,267,f),c=P('copper',Math.min(f,262)).add(V(0,-2,0));fire.next().set(u=>{const s=u*g,a=k*.898+s*5.4-t*5.2,R=(3.5+.17*k+.55*Math.sin(s*7+t*6+k))*(1-.75*up),y=.4+s*(4.4+k*.3)+.35*Math.sin(s*17-t*13+k)+up*(4+14*s);return V(Math.sin(a)*R,y,Math.cos(a)*R).add(c)},u=>(.27-.018*k)*body(u)*(1+.4*Math.sin(u*31-t*19+k*2))*ss(207,216,f)*(1-ss(259,267,f))+.004)}
  if(f>=204&&f<268)for(let i=0;i<110;i++){const h=hash(i+50),q=(t*(.5+h)+hash(i*3))%1,a=h*30+t*2,R=2.8+3.2*hash(i*7),c=P('copper',f),p=V(c.x+Math.sin(a)*R,c.y-2+q*(8+16*ss(252,266,f)),c.z+Math.cos(a)*R);if(f<216)p.lerp(tip('copper',f),1-ss(205,216,f));ember.one(p,(.05+.10*hash(i*9))*(1-q)*ss(204,212,f)*(1-ss(258,268,f)))}
  for(let k=0;k<5;k++)trail(fire,headF,f,257,296,k?12:16,k?.62:1.05,body,(u,g)=>{const a=k*1.571-g*.55,R=k?1.5*Math.sin(Math.PI*clamp(u))+.2:0;return V(Math.cos(a)*R,Math.sin(a*.7)*R,Math.sin(a)*R)});
  if(f>257&&f<304)for(let i=0;i<90;i++){const g=f-1-15*hash(i);if(g<258||g>296)continue;const q=(f-g)/30;ember.one(headF(g).add(V((hash(i*3)-.5)*7,(hash(i*5)-.5)*6+3*q,(hash(i*7)-.5)*7)),(.08+.18*hash(i*9))*(1-(f-g)/17))}
  // both meet high over the cathedral
  if(f>=299&&f<318){const a=tip('navy',f),b=tip('copper',f),m=lerp(a,b,.5),g=ss(299,304,f),e=1-ss(312,318,f),up=V(0,1,0);for(const [A,set] of [[a,water],[b,fire]])for(let k=0;k<3;k++)set.next().set(u=>lerp(A,m,u*g).add(V(Math.sin(u*8+k*2.1-t*14),Math.cos(u*8+k*2.1-t*14),Math.sin(u*6+k)*.5).multiplyScalar(.45*(k?1:0)*Math.sin(Math.PI*u))),u=>(k?.2:.42)*(.4+1.3*u*g)*e+.004)}
  const mid=lerp(tip('navy',306),tip('copper',306),.5),nn=tip('navy',306).sub(tip('copper',306)).normalize();if(f>=305&&f<323){const u=(f-305)/18,R=1.5+22*(1-(1-u)**2.6);ring(water,mid,nn,R,.55*(1-u)+.004);ring(fire,mid,nn.clone().add(V(.25,.5,.1)).normalize(),R*.82,.5*(1-u)+.004)}burst(drops,f,305,mid,130,46,.42,30,22);burst(ember,f,305,mid,130,46,.40,30,12);
 }
 function town(f,t){
  // a wand draws light, lets it go over the square
  trail(light,g=>tip('gold',g),f,600,639,11,.085,comet);
  if(f>=636&&f<768){const c=tip('gold',638);for(let i=0;i<110;i++){const h=hash(i*3+1),a=hash(i)*6.283,k=ss(637+10*h,676+14*h,f),R=(5+26*h)*k,p=V(c.x+Math.cos(a+t*.25)*R,c.y+(4+15*hash(i*7))*k+.4*Math.sin(t*1.7+i*2),c.z-8*k+Math.sin(a+t*.25)*R*.8);lights.one(p,(.06+.12*hash(i*23))*ss(637+8*h,644+8*h,f)*(1-ss(735,768,f)))}}
  // a flame over an open hand
  if(f>=602&&f<760){const h=J('t3b',f,'handL',[0,-.35,0]),g=ss(602,618,f)*(1+.7*ss(638,652,f));for(let k=0;k<3;k++)fire.next().set(u=>h.clone().add(V(Math.sin(u*5-t*9+k*2.1)*.16*u+.12*Math.cos(k*2.1)*(1-u),.25+u*(1.25-.25*k)*g,Math.cos(u*6-t*8+k*2.1)*.16*u+.12*Math.sin(k*2.1)*(1-u))),u=>.2*g*Math.sin(Math.PI*clamp(.25+u*.75))**.8+.003);for(let i=0;i<14;i++){const q=(t*(.6+hash(i))+hash(i*5))%1;ember.one(h.clone().add(V((hash(i*3)-.5)*.7,.5+q*2.4*g,(hash(i*7)-.5)*.7)),.045*(1-q))}}
  // goods in the air
  if(f>=604&&f<700)things.filter(x=>x.t.kind==='crate').forEach(({t:q},n)=>{const p=thing(q,f),e=ss(606+4*n,614+4*n,f)*(1-ss(660+3*n,668+3*n,f));for(let i=0;i<9;i++){const a=i*.698+t*3+n;lights.one(V(p[0]+Math.cos(a)*1.25,p[1]+.5*Math.sin(a*2+t*2),p[2]+Math.sin(a)*1.25),.06*e)}});
 }
 function hero(f,t){
  // a small spell that will not hold
  const hand=g=>J('nixon',g,'armL',[0,-1.75,0]).add(V(0,.75,0));
  if(f>=798&&f<835)put('F_Charge',hand(f),.52*ss(798,820,f)*(1+.2*Math.sin(f*1.9)*ss(812,830,f)),null,{});
  if(f>=834&&f<850)put('F_Shatter',hand(834),.17+.014*(f-834),V(0,1,0),{fade:1-ss(838,850,f),ero:ss(838,850,f)});burst(lights,f,834,hand(834),40,9,.09,20,10);
  // wind under his feet
  for(const [a,b,l] of [[855,932,11],[984,1000,8],[1036,1058,11]])for(let k=0;k<2;k++)trail(light,g=>P('nixon',g-1.2).add(V(0,-1,0)),f,a,b,l,.2,comet,(u,g)=>V(Math.cos(g*.6+k*3.14)*.8*(1-u),Math.sin(g*.6+k*3.14)*.8*(1-u),0));
  if(f>=855&&f<871){const u=(f-855)/16;ring(light,V(0,254.6,490),V(0,1,0),1+9*(1-(1-u)**2.4),.22*(1-u)+.004)}
  // stone: the staff wakes the terrace
  if(f>=944&&f<962){const u=(f-944)/18;ring(light,V(3,118.2,226),V(0,1,0),1+17*(1-(1-u)**2.4),.32*(1-u)+.004)}
  for(const [n,s] of slabs.entries()){const f0=[953,962,971,980][n],q=thing(s,f0);if(f>=f0&&f<f0+12){const u=(f-f0)/12;ring(light,V(q[0],q[1]+1,q[2]),V(0,1,0),1+6*(1-(1-u)**2.2),.14*(1-u)+.004)}}
  // light: learnt from demons
  if(f>=1001&&f<1040){const LK=V(-40,0,-760),d=LK.clone().sub(P('nixon',1016)).normalize(),m=P('nixon',f).add(V(0,1.4,0)).addScaledVector(d,6.2),x=V(0,0,0).crossVectors(d,V(0,1,0)).normalize(),y=V(0,0,0).crossVectors(x,d),q={f,t};
   seal(m,d,.95,1002,1012,1038,q);if(f<1017)put('F_Charge',m,.2+.75*ss(1004,1015,f),null,{fade:1-ss(1014,1017,f)});ray('F_Zoltraak',m,LK,f,1016,1034,2.6);
   for(let k=0;k<4;k++){const a=.785+k*1.571,c=m.clone().addScaledVector(x,Math.cos(a)*6.4).addScaledVector(y,Math.sin(a)*5.2+.6),f0=1004+k*2;if(f<f0)continue;seal(c,d,.42,f0,f0+8,1038,q);ray('F_Zoltraak',c,LK.clone().addScaledVector(x,Math.cos(a)*50),f,1018+k,1034,1.15)}
   if(f>=1018)put('F_Impact',LK,9+.8*(f-1018),d.clone().negate(),{fade:1-ss(1024,1038,f)})}
 }
 const sets=[water,fire,light],bd=[drops,ember,lights];
 const at=f=>{const t=f/30;U.clock.value=t;kit.begin();for(const s of sets)s.begin();for(const b of bd)b.begin();
  for(const {t:q,o} of things){o.visible=f>=q.show[0]&&f<=q.show[1];if(o.visible){const p=thing(q,f),D=Math.PI/180;o.position.set(p[0],p[1],p[2]);o.rotation.set(p[4]*D,p[3]*D,p[5]*D,'YXZ')}}
  chip(f);if(f<405)duel(f,t);else if(f>=580&&f<790)town(f,t);else if(f>=790&&f<1059)hero(f,t);
  kit.end();for(const b of bd)b.end()};
 return {at,off(){kit.begin();kit.end();for(const s of sets)s.begin();for(const b of bd){b.begin();b.end()}for(const {o} of things)o.visible=false;for(const o of chips)o.visible=false}};
}
