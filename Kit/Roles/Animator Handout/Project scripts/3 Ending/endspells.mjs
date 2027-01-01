// spells.mjs : fx.mjs plus the spells of both mages, each in her own colours. fx.mjs stays as approved.
// Flying-fight effects from public Roblox meshes (scenes/web/fx3d), after thalazydog/roblox/ActionFX.luau.
// Everything is a function of the picture number: same picture, same effect. The clock stands still while a hit is held.
import {play} from '/play.mjs';
export async function makeFX({THREE,id,time,tall,perf,group,lit,glow,fume,depth,ground,U}){
 const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),Q=()=>new THREE.Quaternion(),UP=V(0,0,1);
 const N=time.T.length,clk=[];let run=time.clock0||0;for(let i=0;i<N;i++){if(i&&!time.hold[i])run+=1/30;clk.push(run)}
 const at=s=>{for(let i=0;i<N;i++)if(time.T[i]>=s-1e-6)return i;return N-1};
 const P={F:tall.F.map(a=>V(...a)),B:tall.B.map(a=>V(...a))};
 let seed=20261227;const rnd=(a=0,b=1)=>{seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return a+(b-a)*((t^t>>>14)>>>0)/4294967296};
 const unit=()=>{const z=rnd(-1,1),a=rnd(0,6.2832),k=Math.sqrt(1-z*z);return V(k*Math.cos(a),k*Math.sin(a),z)};
 const lin=(r,g,b)=>new THREE.Color().setRGB(r/255,g/255,b/255,THREE.SRGBColorSpace);
 const C={white:new THREE.Color(1.02,1.06,1.12),pale:lin(176,220,255),blue:lin(58,140,255),deep:lin(24,62,170),smoke:lin(158,166,188),dust:lin(166,180,206),rock:lin(122,117,114),dark:lin(80,76,76)};
 // colours: Frieren keeps her own; femme's come from her hair (233,130,163), light strands, black dress and grey stripes
 const S={F:{core:new THREE.Color(1.1,1.12,1.16),pale:lin(226,240,255),main:lin(150,194,255),deep:C.deep,coil:lin(226,240,255),light:lin(120,176,255),lo:[.012,.030,.13],hi:[.15,.34,.82]},
  B:{core:new THREE.Color(1.08,.93,.97),pale:lin(255,190,212),main:lin(240,74,136),deep:lin(110,16,56),coil:lin(24,19,26),light:lin(255,82,146),lo:[.05,.008,.03],hi:[.86,.17,.38]},
  fire:{core:new THREE.Color(1.15,1,.72),pale:lin(255,150,52),main:lin(236,52,14),deep:lin(92,8,10),coil:lin(255,150,52),light:lin(255,74,24),lo:[.06,.012,.004],hi:[.9,.3,.06]},
  volt:{core:new THREE.Color(1.08,1.0,1.16),pale:lin(206,176,255),main:lin(132,72,255),deep:lin(46,18,118),coil:lin(206,176,255),light:lin(140,84,255),lo:[.022,.008,.07],hi:[.40,.20,.92]},
  mana:{core:new THREE.Color(1.12,1.1,1.0),pale:lin(255,250,236),main:lin(255,232,180),deep:lin(150,104,40),coil:lin(255,244,214),light:lin(255,226,160),lo:[.05,.04,.02],hi:[.95,.8,.5]},
  dark:{core:new THREE.Color(1.15,.8,.42),pale:lin(255,176,84),main:lin(255,106,24),deep:lin(60,14,6),coil:lin(255,176,84),light:lin(255,122,40),lo:[.05,.02,.01],hi:[.95,.42,.1]}};
 C.ink=lin(24,19,26);C.leaf=lin(58,120,78);
 const clamp=u=>Math.min(1,Math.max(0,u)),out=u=>1-(1-u)**3,pop=u=>{if(u>=1)return 1;const w=u-1;return 1+2.7*w*w*w+1.7*w*w},sm=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
 // ---- meshes: Roblox axes to z-up, flat meshes face +z ------------------------------------
 const [J,bin]=await Promise.all([fetch('/fx3d.json').then(r=>r.json()),fetch('/fx3d.bin').then(r=>r.arrayBuffer())]);
 const geo={},ext={};
 function raw(k){const v=J[k],s=new Float32Array(bin,v.p[0],v.p[1]),p=new Float32Array(s.length);for(let i=0;i<s.length;i+=3){p[i]=s[i];p[i+1]=-s[i+2];p[i+2]=s[i+1]}return {p,t:new Uint32Array(bin,v.t[0],v.t[1])}}
 function keep(k,p,t,flat){let g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setIndex(new THREE.BufferAttribute(new Uint32Array(t),1));if(flat)g=g.toNonIndexed();g.computeVertexNormals();g.computeBoundingBox();geo[k]=g;ext[k]=g.boundingBox.getSize(V())}
 function mesh(k){if(!geo[k]){const m=raw(k);keep(k,m.p,m.t,/^[RS]\d/.test(k)||k==='11'||k==='52')}return k}
 function join(k,list){const p=[],t=[];for(const [key,m] of list){const s=typeof key==='string'?raw(key):key,b=p.length/3,q=V();for(let i=0;i<s.p.length;i+=3){q.set(s.p[i],s.p[i+1],s.p[i+2]).applyMatrix4(m);p.push(q.x,q.y,q.z)}for(const i of s.t)t.push(i+b)}keep(k,new Float32Array(p),t,false)}
 const M=(p,q,s)=>new THREE.Matrix4().compose(p,q||Q(),s),rz=a=>Q().setFromAxisAngle(UP,a);
 // spell circle: rings of torus meshes, a star of bars and a crown of teeth (unit diameter)
 {const torus=(d,w)=>{const g=new THREE.TorusGeometry(d/2,w,6,72);return[{p:g.attributes.position.array,t:g.index.array},new THREE.Matrix4()]},box=(x,y,a,l,w,h=.02)=>['BOX',M(V(x,y,0),rz(a),V(l,w,h))];
  const L=[torus(1,.013),torus(.8,.008),torus(.36,.01),torus(.3,.006)];
  for(let i=0;i<24;i++){const a=i/24*6.2832;L.push(box(Math.cos(a)*.45,Math.sin(a)*.45,a,i%2?.07:.045,.012))}
  for(let s=0;s<2;s++)for(let i=0;i<3;i++){const a=(i/3+s/6)*6.2832+.5236;L.push(box(Math.cos(a)*.2,Math.sin(a)*.2,a+1.5708,.69,.013))}
  join('MAG',L);
  // Frieren: a flower of six petals. femme: four-pointed gothic star and cross, thorns around it
  {const A=[torus(1,.013),torus(.84,.008),torus(.2,.01)];for(let i=0;i<6;i++){const a=i/6*6.2832,g=new THREE.TorusGeometry(.2,.011,6,40);A.push([{p:g.attributes.position.array,t:g.index.array},M(V(Math.cos(a)*.2,Math.sin(a)*.2,0),rz(a),V(1,.56,1))]);A.push(box(Math.cos(a)*.46,Math.sin(a)*.46,a,.07,.014))}
   for(let i=0;i<30;i++){const a=(i+.5)/30*6.2832;A.push(box(Math.cos(a)*.455,Math.sin(a)*.455,a,.035,.009))}join('MAGF',A);
   const G=[torus(1,.015),torus(.74,.009)];for(let i=0;i<4;i++){const a=i/4*6.2832,c=(i+.5)/4*6.2832,p0=[Math.cos(a)*.49,Math.sin(a)*.49],r=.17;for(const e of [-1,1]){const d=a+e*.7854,p1=[Math.cos(d)*r,Math.sin(d)*r],dx=p1[0]-p0[0],dy=p1[1]-p0[1];G.push(box((p0[0]+p1[0])/2,(p0[1]+p1[1])/2,Math.atan2(dy,dx),Math.hypot(dx,dy),.017))}G.push(box(Math.cos(c)*.3,Math.sin(c)*.3,c,.15,.012))}
   G.push(box(0,-.02,1.5708,.25,.034),box(0,.035,0,.15,.034));
   const sp=(x,y,a,l,w)=>{const c=Math.cos(a),q=Math.sin(a);return[{p:new Float32Array([x-q*w,y+c*w,.012,x+q*w,y-c*w,.012,x+c*l,y+q*l,0,x-q*w,y+c*w,-.012,x+q*w,y-c*w,-.012]),t:[0,1,2,4,3,2]},new THREE.Matrix4()]};
   for(let i=0;i<16;i++){const a=i/16*6.2832;G.push(sp(Math.cos(a)*.5,Math.sin(a)*.5,a+.5,i%2?.085:.05,.018))}join('MAGB',G)}
  join('HOOP',[torus(1,.012)]);join('HOOP2',[torus(1,.006)]);
  const L2=[torus(1,.012)];for(let i=0;i<12;i++){const a=i/12*6.2832;L2.push(box(Math.cos(a)*.53,Math.sin(a)*.53,a,.11,.03))}join('MAG2',L2)}
 // spike: foot at 0, tip at z = 1
 {const g=new Float32Array([-.5,-.2,0,.5,-.2,0,.5,.2,0,-.5,.2,0,0,0,1]);keep('SPK',g,[0,1,4,1,2,4,2,3,4,3,0,4,0,2,1,0,3,2],true)}
// honeycomb cell: frame and pane; flower and loose petal
 const cell=(r0,r1,h)=>{const p=[],t=[];for(let i=0;i<6;i++){const a=i/6*6.2832,c=Math.cos(a),q=Math.sin(a);p.push(c*r1,q*r1,h,c*r0,q*r0,h,c*r1,q*r1,-h,c*r0,q*r0,-h)}for(let i=0;i<6;i++){const a=i*4,b=(i+1)%6*4;t.push(a,b,a+1,b,b+1,a+1,a+2,a+3,b+2,b+2,a+3,b+3,a,a+2,b,b,a+2,b+2,a+1,b+1,a+3,b+1,b+3,a+3)}return{p:new Float32Array(p),t}};
 {const c=cell(.86,1,.05);keep('HEXR',c.p,c.t,true);const d=cell(.001,.9,.02);keep('HEXF',d.p,d.t,true);
  const petal=new THREE.SphereGeometry(.5,8,6),pp={p:petal.attributes.position.array,t:petal.index.array},L=[];
  for(let i=0;i<5;i++){const a=i/5*6.2832,m=new THREE.Matrix4().makeRotationZ(a).multiply(new THREE.Matrix4().makeRotationY(-.5)).multiply(M(V(.36,0,0),null,V(.62,.4,.09)));L.push([pp,m])}
  join('FLW',L);join('PTL',[[pp,M(V(),null,V(1,.62,.1))]])}
 {const g=new THREE.SphereGeometry(.5,8,6).rotateX(Math.PI/2);keep('SEG',g.attributes.position.array,g.index.array)}
 const stones=Object.keys(J).filter(k=>/^S\d/.test(k)),blocks=Object.keys(J).filter(k=>/^R\d/.test(k));
 // ---- pools ---------------------------------------------------------------------------------
 const mats={rock:lit(null,'rock'),dust:lit(null,'dust'),petal:lit(null,'petal'),solid:glow('solid'),glass:glow('glass'),fire:fume('fire'),lava:fume('lava'),mist:fume('mist'),ink:glow('ink')},pools=new Map();
 function pool(k,kind){const n=k+'|'+kind;let o=pools.get(n);if(!o){mesh(k);const max=kind==='petal'?3200:k==='SPK'||k==='SEG'?2600:k==='SPH'?1400:k==='48'?1500:/^HEX/.test(k)?700:260,g=geo[k].clone(),ia=new THREE.InstancedBufferAttribute(new Float32Array(max),1);g.setAttribute('ia',ia);
  o=new THREE.InstancedMesh(g,mats[kind],max);o.setColorAt(0,C.white);o.frustumCulled=false;o.matrixAutoUpdate=false;o.count=0;o.renderOrder={rock:0,petal:0,mist:3.6,dust:4.5,solid:5,fire:5.5,lava:5.4,glass:6,ink:9}[kind];o.userData={mat:mats[kind],depth:kind==='rock'||kind==='petal'?depth:null,ia,max};group.add(o);pools.set(n,o)}return o}
 const mt=new THREE.Matrix4();
 // size = wanted width, depth and height in studs
 function put(k,kind,p,q,x,y,z,col,a=1){if(a<=.01)return;const o=pool(k,kind);if(o.count>=o.userData.max)return;const e=ext[k],i=o.count++;mt.compose(p,q,V(Math.max(x,.02)/e.x,Math.max(y,.02)/e.y,Math.max(z,.02)/e.z));o.setMatrixAt(i,mt);o.setColorAt(i,col);o.userData.ia.array[i]=a}
 const items=[],add=(t,life,fn)=>items.push({t,life,fn}),facing=d=>Q().setFromUnitVectors(UP,d.clone().normalize());
 const spikeQ=(dir,view)=>{const y=V().crossVectors(dir,V().crossVectors(view,dir)).negate(),x=V().crossVectors(view,dir);if(x.lengthSq()<1e-4)x.set(1,0,0).cross(dir);x.normalize();y.crossVectors(dir,x);return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,y,dir))};
 const lights=[],shine=(t,life,p,rad,col,k,env)=>lights.push({t,life,p:typeof p==='function'?p:()=>p,rad,col,k,env});
 const F={};
 // where the camera stands now, seen from a point
 const eye=()=>{const c=tall.frames[cur].cam;return V(c[12],c[13],c[14])};
 // BIG WAVE: thin rings with splinters on the rim, no filled plate
 F.wave=(t,p,dir,size,life=.4,S_=S.F)=>{const q=facing(dir),d=dir.clone().normalize();for(const [k,s,c,l] of [['HOOP',1,S_.core,0],['HOOP2',.86,S_.main,.05]])add(t+l,life,u=>{const x=size*s*(.10+.9*out(u));put(k,u<.45?'solid':'glass',p,q,x,x,x*.02*(1-u)+.04,c,u<.45?1:1-(u-.45)/.55)});
  for(let i=0;i<64;i++){const a=(i+rnd(-.4,.4))/64*6.2832,ray=V(Math.cos(a),Math.sin(a),0).applyQuaternion(q),L=size*rnd(.05,.13),w=size*rnd(.006,.014),qq=spikeQ(ray,d),h=rnd(-.03,.05)*size;add(t+.02,life*rnd(.6,1),u=>put('SPK','solid',p.clone().addScaledVector(ray,size*.5*(.12+.88*out(u))).addScaledVector(d,h*u),qq,w*(1-u),w*(1-u),L*(1-.5*u),i%3?S_.core:S_.main))}
  shine(t,life,p,size*.7,S_.light,1.6)};
 // LAUNCH DISC: solid, then torn into claws, then shreds. Stays where the fighter took off.
 F.disc=(t,p,dir,size=24,s=S.F)=>{const C={white:s.core,pale:s.pale,blue:s.main};const q=facing(dir),spin=rnd(0,6),d=dir.clone().normalize();
  add(t,.10,u=>{const x=size*(.35+.6*out(u));put('SPH','glass',p,q,x,x,.3,C.white,.92*(1-u*u*.75))});
  add(t+.02,.17,u=>{const x=size*(.5+.55*out(u));put('1',u<.6?'solid':'glass',p,q.clone().multiply(rz(spin+u*.5)),x,x,1.1*(1-u)+.12,C.white,u<.6?1:1-(u-.6)/.4)});
  add(t+.05,.24,u=>{const x=size*(.8+.55*out(u));put('27','glass',p,q.clone().multiply(rz(spin-u*1.4)),x,x,1.7*(1-u)+.12,C.pale,.95*(1-u*u))});
  for(let i=0;i<22;i++){const a=(i+rnd(-.35,.35))/22*6.2832,ray=V(Math.cos(a),Math.sin(a),0).applyQuaternion(q),L=rnd(.2,.42)*size,w=rnd(.04,.09)*size,qq=spikeQ(ray,d);
   add(t+.06,.2,u=>put('SPK','solid',p.clone().addScaledVector(ray,size*(.26+.32*out(u))).addScaledVector(d,-u*1.5),qq,w*(1-u),w*.35*(1-u),L*(1-.6*u),i%3?C.white:C.pale))}
  shine(t,.22,p,size*1.3,s.light,1.5)};
 // SPELL CIRCLE and BEAM
 // p may move: give a function of the age instead of a point
 F.ring=(t,p,dir,size=9,life=.75,S_=S.F,k_=1,pane=.13)=>{const C={white:S_.core,blue:S_!==S.B?S_.main:S_.coil,pale:S_!==S.B?S_.pale:S_.main},P_=typeof p==='function'?p:()=>p,q=facing(dir),d=dir.clone().normalize();
  [[S_===S.B?'MAGB':'MAGF',1,1.6,0,C.white,'solid',1],['MAG2',1.3,-1.1,-.5,C.blue,'solid',1],['MAG2',.6,-2.6,1.1,C.pale,'solid',1],['SPH',.86,0,-.2,S_.main,'glass',pane]].forEach(([k,s,w,off,col,kind,a],i)=>add(t+i*.03,life,(u,age)=>{
   mesh(k);const g=pop(clamp(age/.16))*(u>.8?1-((u-.8)/.2)**2:1),x=Math.max(size*s*g,.05);put(k,kind,P_(age).clone().addScaledVector(d,off),q.clone().multiply(rz(age*w)),x*ext[k].x,x*ext[k].y,.16,col,a)}));
  shine(t,life,u=>P_(u*life),size*2.2,S_.light,1.1*k_)};
 F.beam=(t,a,b,w=2,hold=.3,S_=S.F,n=11)=>{const C={white:S_.core,pale:S_.pale,blue:S_.main};const d=b.clone().sub(a),L=d.length(),q=facing(d);d.normalize();
  const env=age=>{const l=hold+.12,u=age/l;let k=age<.07?.22:.22+.78*pop(clamp((age-.07)/.06));return u>.72?k*(1-(u-.72)/.28):k};
  for(const [k,col,al,kind] of [[.5,C.white,1,'solid'],[.82,C.pale,.6,'glass'],[1.35,C.blue,.34,'glass']])for(const h of [0,1])add(t,hold+.12,(u,age)=>{const x=w*k*env(age);put('SPH',kind,a.clone().addScaledVector(d,L*(h?.62:.5)),q,x,x,L*(h?.74:1.03),col,al)});
  // turning coils and shock rings run along it
  for(let i=0;i<n;i++){const s=(i+.6)/(n+.4),w0=rnd(0,6);add(t+.05+s*.07,hold*.95,(u,age)=>{const x=w*(1.7+1.5*out(u))*(1-u*u),p=a.clone().addScaledVector(d,L*s+age*18);put(i%2?'27':'1','solid',p,q.clone().multiply(rz(w0+age*14)),x,x,w*.22*(1-u),i%2?S_.coil:C.blue)})}
  shine(t,hold+.12,a,18,S_.light,1.6);shine(t+.04,hold+.2,b.clone().addScaledVector(d,-2),30,S_.light,3)};
 F.drop=(t,a,b,dur=.22,s=.6,S_=S.F,bow=.18)=>{const C={white:S_.core,blue:S_.main};const d=b.clone().sub(a),side=V().crossVectors(d,UP).normalize().multiplyScalar(rnd(-1,1)*d.length()*bow).add(V(0,0,rnd(.03,.12)*d.length()));
  const pos=u=>a.clone().addScaledVector(d,u).addScaledVector(side,Math.sin(Math.PI*u)*(1-u*.4));
  add(t,dur,u=>{const p=pos(u),q=facing(pos(Math.min(1,u+.04)).sub(pos(Math.max(0,u-.04))));put('SPH','solid',p,q,s,s,s*3.6,C.white);put('SPH','glass',p,q,s*1.9,s*1.9,s*5.2,C.blue,.5);
   for(let i=1;i<5;i++){const v=u-i*.05;if(v>0)put('SPH','solid',pos(v),q,s*.55*(1-i/5),s*.55*(1-i/5),s*1.4*(1-i/6),C.blue)}});
  shine(t,dur,u=>pos(u),9,S_.light,1.1)};
 F.burst=(t,p,nrm,n,size,life=.18,S_=S.F)=>{const col=S_.main;for(let i=0;i<n;i++){const d=unit().addScaledVector(nrm,.7).normalize(),L=size*rnd(.5,1.2),w=size*rnd(.018,.06),q=spikeQ(d,nrm);add(t,life*rnd(.7,1.2),u=>put('SPK','solid',p.clone().addScaledVector(d,size*(.05+.6*out(u)*u)),q,w*(1-u),w*.35*(1-u),L*(.4+.6*out(u))*(1-u*u*.7),i%3?S_.core:col))}};
 F.shock=(t,p,dir,size,life=.26,S_=S.F)=>{if(size>27)return F.wave(t,p,dir,size,life,S_);const C={white:S_.core,pale:S_!==S.B?S_.pale:S_.coil,blue:S_.main};const q=facing(dir),s0=rnd(0,6);[['1',1,C.white,'solid',0],['27',1.22,C.pale,'glass',.02],['27',.8,C.blue,'glass',.04]].forEach(([k,s,c,kind,l],i)=>add(t+l,life,u=>{const x=size*s*(.25+.85*out(u));put(k,u>.6?'glass':kind,p,q.clone().multiply(rz(s0+(i?-1:1)*u*1.2)),x,x,size*.07*(1-u)+.05,c.clone().lerp(C.blue,sm(.35,1,u)),(kind==='solid'?1:.85)*(u<.6?1:1-(u-.6)/.4))}))};
 // STONE AND DUST
 F.puffs=(t,p,n,size,spread,up,life,col=C.dust)=>{n=Math.round(n*1.5);for(let i=0;i<n;i++){const k='48',a=rnd(0,6.2832),off=V(Math.cos(a),Math.sin(a),0).multiplyScalar(spread*rnd(.2,1)),s=size*rnd(.6,1.3),q=Q().setFromEuler(new THREE.Euler(rnd(-.5,.5),rnd(-.5,.5),rnd(0,6))),rise=up*rnd(.3,1),c=col.clone().lerp(C.white,rnd(0,.18));mesh(k);const e=ext[k],m=Math.max(e.x,e.y,e.z);
   add(t+rnd(0,.05),life*rnd(.75,1.25),u=>{const x=Math.max(s*(.35+.8*out(clamp(u*1.6)))*(1+.25*u),.03)/m;put(k,'dust',p.clone().addScaledVector(off,.4+.9*out(u)).add(V(0,0,rise*out(u))),q.clone().multiply(rz(u*.8)),e.x*x,e.y*x,e.z*x,c,1-clamp((u-.35)/.65)**1.5)})}};
 const stone=(size)=>{const k=mesh(stones[Math.floor(rnd(0,stones.length))]),e=ext[k],m=Math.max(e.x,e.y,e.z);return {k,s:V(e.x,e.y,e.z).multiplyScalar(size/m),c:(rnd()<.4?C.dark:C.rock).clone().lerp(C.smoke,rnd(0,.3))}};
 F.debris=(t,p,dir,n,speed,size,spread=.7,floor=-1e3,skip=null)=>{for(let i=0;i<n;i++){const r=stone(size*rnd(.4,1.4)),v=dir.clone().addScaledVector(unit(),spread).normalize().multiplyScalar(speed*rnd(.4,1.2)),ax=unit(),w=rnd(6,12);
  add(t,rnd(.9,1.7),(u,age)=>{const q=p.clone().addScaledVector(v,age);q.z-=45*age*age;let sp=age;if(q.z<floor+r.s.z*.3){q.z=floor+r.s.z*.3;sp=Math.min(age,(v.z+Math.sqrt(Math.max(0,v.z*v.z+180*(p.z-floor))))/90)}if(skip&&skip(q,r.s.length()*.5))return;const k=u>.75?Math.max(1-(u-.75)*4,.02):1;put(r.k,'rock',q,Q().setFromAxisAngle(ax,sp*w),r.s.x*k,r.s.y*k,r.s.z*k,r.c)})}};
 F.crater=(t,p,rad,life=2.6)=>{for(const [k,s,h,a] of [['11',2,.34,1.3],['52',1.3,.5,2.6]]){mesh(k);const e=ext[k],m=Math.max(e.x,e.y);add(t,life,(u,age)=>{const g=pop(clamp(age/.12)),sink=u>.8?(u-.8)*5:0,x=rad*s*(.6+.4*g),z=rad*h*g+.01;put(k,'rock',p.clone().add(V(0,0,z*(.26-sink))),rz(a),e.x/m*x,e.y/m*x,z,C.rock)})}
  for(let i=0;i<17;i++){const a=i/17*6.2832+rnd(-.15,.15),r=stone(rad*rnd(.22,.46)),o=V(Math.cos(a),Math.sin(a),0),tilt=Q().setFromAxisAngle(V(-o.y,o.x,0),rnd(.4,1)).multiply(rz(rnd(0,6))),R=rad*rnd(.85,1.2);add(t,life*rnd(.85,1),(u,age)=>{const g=pop(clamp(age/.1)),k=u>.85?1-(u-.85)/.15:1;put(r.k,'rock',p.clone().addScaledVector(o,R*(.5+.5*g)).add(V(0,0,r.s.z*.28*g+1.4*Math.sin(Math.min(age/.3,1)*Math.PI))),tilt,r.s.x*g*k,r.s.y*g*k,r.s.z*g*k,r.c)})}
  F.puffs(t+.066,p.clone().add(V(0,0,.6)),18,rad*.5,rad*1.5,rad*.3,1.1);F.debris(t,p.clone().add(V(0,0,1)),UP,18,rad*6,rad*.15,.9,p.z)};
 F.skid=(who,f0,f1,floor)=>{let last=P[who][f0].clone(),n=0;for(let f=f0+1;f<=f1;f++){const m=P[who][f].clone().sub(last);m.z=0;const L=m.length();if(L<1.2)continue;const d=m.clone().normalize(),side=V(-d.y,d.x,0);for(let k=0;k<Math.floor(L/1.2);k++){const p0=last.clone().addScaledVector(d,k*1.2);p0.z=floor;n++;for(const sg of [-1,1]){const r=stone(rnd(.6,1.9)),spot=p0.clone().addScaledVector(side,sg*rnd(.6,1.9)),q=Q().setFromEuler(new THREE.Euler(rnd(0,6),rnd(0,6),0)),hop=rnd(.4,2.6);
     add(clk[f],rnd(1.6,2.4),(u,t)=>{const g=pop(clamp(t/.1))*(u>.8?1-(u-.8)*5:1);put(r.k,'rock',spot.clone().addScaledVector(side,sg*t*.6).add(V(0,0,Math.max(0,hop*Math.sin(Math.min(t/.32,1)*Math.PI))+r.s.z*.25)),q,r.s.x*g,r.s.y*g,r.s.z*g,r.c)})}
    if(n%3===0)F.puffs(clk[f],p0.clone().add(V(0,0,.8)),2,2.6,1.6,2.2,.9)}last=P[who][f].clone()}};
 // RIBBONS: wide flat band behind a fast fighter, ends in a point; drawn behind the bodies
 const path={};for(const w of 'FB'){const p=[];for(let i=0;i<N;i++)if(!i||!time.hold[i])p.push(P[w][i]);path[w]=p}
 const speed=(p,k)=>{const a=p[Math.max(0,k-1)],b=p[Math.min(p.length-1,k+1)];return a.distanceTo(b)*15};
 const SUB=5,MAXN=20*SUB+2,bands=[];
 for(const who of 'FB')for(const [wide,col,al,kind] of who==='F'?[[1.25,C.white,1,'solid'],[2.5,C.blue,.42,'glass']]:[[1.0,S.B.core,1,'solid'],[1.75,S.B.coil,.92,'glass'],[2.9,S.B.main,.5,'glass']]){
  const g=new THREE.BufferGeometry();for(const [n,k] of [['position',3],['normal',3],['color',3],['ia',1]])g.setAttribute(n,new THREE.BufferAttribute(new Float32Array(MAXN*2*k),k));
  const ix=[];for(let i=0;i<MAXN-1;i++)ix.push(2*i,2*i+1,2*i+2,2*i+1,2*i+3,2*i+2);g.setIndex(ix);
  const m=glow('glass');m.vertexColors=true;const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.matrixAutoUpdate=false;o.renderOrder=kind==='solid'?4:wide<2?3.3:3;o.userData={mat:m,depth:null};group.add(o);bands.push({who,wide,col,al,g,o})}
 function ribbons(k,cam){const c=V().setFromMatrixPosition(cam.matrixWorld);
  const tk=clk[k];for(const b of bands){if(quiet.some(q=>q[0]===b.who&&tk>=q[1]&&tk<q[2])){b.g.setDrawRange(0,0);continue}const p=path[b.who],{position:A,color:K,ia:I}=b.g.attributes;let n=0,len=0,prev=null;
   for(let j=0;j<MAXN;j++){const x=k-j/SUB;if(x<0)break;const i=Math.floor(x),u=x-i,g=t=>p[Math.min(p.length-1,Math.max(0,t))],a=g(i-1),q=g(i),r=g(i+1),s=g(i+2),pt=V();
    for(const e of 'xyz')pt[e]=.5*(2*q[e]+(r[e]-a[e])*u+(2*a[e]-5*q[e]+4*r[e]-s[e])*u*u+(3*q[e]-a[e]-3*r[e]+s[e])*u*u*u);
    if(i>=k&&u>0)break;const v=speed(p,i)*(1-u)+speed(p,i+1)*u,age=j/SUB/20,d=prev?pt.clone().sub(prev):p[Math.min(p.length-1,k)].clone().sub(p[Math.max(0,k-1)]);if(prev)len+=d.length();
    const w=b.wide*sm(38,95,v)*Math.max(0,1-age)**.85*(.35+.65*clamp(len/4))*sm(6,34,pt.distanceTo(c));
    const side=V().crossVectors(d,pt.clone().sub(c)).normalize().multiplyScalar(w/2);if(!prev&&d.lengthSq()<1e-6)side.set(0,0,0);
    A.setXYZ(2*n,pt.x+side.x,pt.y+side.y,pt.z+side.z);A.setXYZ(2*n+1,pt.x-side.x,pt.y-side.y,pt.z-side.z);
    for(const h of [0,1]){K.setXYZ(2*n+h,b.col.r,b.col.g,b.col.b);I.setX(2*n+h,w<.03?0:b.al)}n++;prev=pt}
   b.g.setDrawRange(0,Math.max(0,n-1)*6);A.needsUpdate=K.needsUpdate=I.needsUpdate=true}}
 // IMPACT FRAMES: solid needles halfway between lens and hit; order of pictures from the study
 const shots=[];F.impact=(f,p,order,S_=S.F,th=.24)=>shots.push({f,p,order,th,S_,seed:Math.floor(rnd(1,1e9))});
 function needles(cam,s,k,name){const c=V().setFromMatrixPosition(cam.matrixWorld),p=c.clone().lerp(s.p,.5),view=s.p.clone().sub(c).normalize(),half=p.distanceTo(c)*Math.tan(cam.fov*Math.PI/360),cu=V(0,1,0).applyQuaternion(Q().setFromRotationMatrix(cam.matrixWorld)),x=V().crossVectors(view,cu).normalize(),y=V().crossVectors(x,view),keepSeed=seed;seed=s.seed+k*977;
  const rays=(n,r0,r1,l0,l1,w,inward)=>{for(let i=0;i<n;i++){const a=(i+rnd(-.5,.5))/n*6.2832,d=x.clone().multiplyScalar(Math.cos(a)).addScaledVector(y,Math.sin(a)),from=p.clone().addScaledVector(d,half*rnd(r0,r1)),L=half*rnd(l0,l1),ww=half*w*rnd(.4,1.5);if(inward)d.negate();put('SPK','ink',from,spikeQ(d,view),ww,ww*.35,L,C.white)}};
  if(name==='dot')rays(60,.05,.09,.05,.2,.016);
  else if(name==='star'){rays(80,.15,.21,.06,.24,.018);rays(60,.15,.21,.03,.08,.018,true)}
  else if(name==='black'){const r=.2+(k-2)*.06;rays(120,r,r+.08,.25,1.7,.03);rays(80,r,r+.06,.04,.12,.026,true)}
  else if(name==='thin')rays(44,.5,1.05,.3,1.2,.006);
  seed=keepSeed}
 
 // ===== SPELLS ================================================================================
 let cur=0;const now=who=>P[who][cur],basis=d=>{const z=d.clone().normalize(),x=V().crossVectors(Math.abs(z.z)>.95?V(1,0,0):UP,z).normalize();return[x,V().crossVectors(z,x),z]};
 const flashes=[],dims=[];
 F.flash=(t,life,col,k)=>flashes.push({t,life,col,k});
 F.dim=(t0,t1,level,a=.4,b=.6)=>dims.push({t0,t1,level,a,b});
 // DEFENSIVE MAGIC: honeycomb patch on a sphere around the defender. hits = [[time, point]], brk = time of breaking
 F.hex=(t,who,dir,{n=3,cell:a=1.05,R=4.6,life=1,s=S.F,hits=[],brk=0,off=V(),fix=false}={})=>{const [x,y,z]=basis(dir),c0=fix?P[who][at2(t)].clone().add(off):null,C_=()=>(c0||now(who).clone().add(off));
  const cells=[];for(let q=-n;q<=n;q++)for(let r=-n;r<=n;r++){if(Math.abs(q+r)>n)continue;const u=1.5*q*a,v=Math.sqrt(3)*(r+q/2)*a,d=z.clone().multiplyScalar(R).addScaledVector(x,u).addScaledVector(y,v).normalize();cells.push({d,q:Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x.clone().addScaledVector(d,-x.dot(d)).normalize(),V().crossVectors(d,x.clone().addScaledVector(d,-x.dot(d)).normalize()),d)),l:Math.hypot(u,v),w:unit(),k:rnd(.5,1.3)})}
  const e0=ext.HEXR,e1=ext.HEXF;
  for(const g of cells)add(t+g.l*.012,(brk?brk-t+.7:life)-g.l*.012,(u,age)=>{const T_=t+g.l*.012+age,p=C_().addScaledVector(g.d,R);let k=pop(clamp(age/.09)),al=.13,hot=0;
    for(const [th,hp] of hits){const da=T_-th;if(da<0||da>.42)continue;const L=p.distanceTo(hp),w=1-Math.abs(L-da*26)/3.2,m=Math.max(L<2.3?1-da/.3:0,w>0?w*(1-da/.42):0);hot=Math.max(hot,m)}
    if(brk&&T_>brk){const b=(T_-brk)/.7,f=out(b);p.addScaledVector(g.d,-R*.55*f*g.k).addScaledVector(g.w,5*f*g.k);p.z-=5*b*b;k*=1-b;const q=g.q.clone().premultiply(Q().setFromAxisAngle(g.w,b*7*g.k));put('HEXR','solid',p,q,e0.x*a*k,e0.y*a*k,.1,s.pale);put('HEXF','glass',p,q,e1.x*a*k,e1.y*a*k,.04,s.main,.45*(1-b));return}
    if(!brk&&u>.8)k*=1-((u-.8)/.2)**2;
    put('HEXR','solid',p,g.q,e0.x*a*k*.97,e0.y*a*k*.97,.09,hot>.25?s.core:s.pale);put('HEXF','glass',p,g.q,e1.x*a*k,e1.y*a*k,.04,hot>.05?s.main.clone().lerp(s.core,hot):s.main,Math.min(.95,al+hot*.85))});
  if(brk){const p=P[who][at2(brk)].clone().add(off).addScaledVector(z,R);F.burst(brk,p,z.clone().negate(),44,16,.34,s);F.shock(brk,p,z,18,.3,s)}
  shine(t,brk?brk-t:life,()=>C_().addScaledVector(z,R*.6),13,s.light,.55)};
 const at2=t=>{for(let i=0;i<N;i++)if(clk[i]>=t-1e-6)return i;return N-1};
 // FULL SPHERE: 92 cells around the body, glows where heat() says so
 const globe=(()=>{const g=(1+Math.sqrt(5))/2,v=[[-1,g,0],[1,g,0],[-1,-g,0],[1,-g,0],[0,-1,g],[0,1,g],[0,-1,-g],[0,1,-g],[g,0,-1],[g,0,1],[-g,0,-1],[-g,0,1]].map(a=>V(...a)),t=[[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]],L=[];
  for(const [a,b,c] of t)for(let i=0;i<=3;i++)for(let j=0;j<=3-i;j++){const p=v[a].clone().multiplyScalar(3-i-j).addScaledVector(v[b],i).addScaledVector(v[c],j).normalize();if(!L.some(q=>q.distanceTo(p)<.05))L.push(p)}
  return L.map(d=>{const n=L.filter(q=>q!==d).sort((x,y)=>x.distanceTo(d)-y.distanceTo(d))[0],x=n.clone().sub(d);x.addScaledVector(d,-x.dot(d)).normalize().applyAxisAngle(d,Math.PI/6);return{d,a:n.distanceTo(d)/Math.sqrt(3)*1.03,q:Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,V().crossVectors(d,x),d)),w:unit(),k:rnd(.5,1.3),r:rnd(0,.16),f:rnd(0,6)}})})();
 F.sphere=(t,brk,who,{R=4,s=S.F,heat=()=>0}={})=>{const e0=ext.HEXR,e1=ext.HEXF;for(const g of globe)add(t+g.r,brk-t-g.r+.7,(u,age)=>{const T_=t+g.r+age,p=now(who).clone().addScaledVector(g.d,R),a=g.a*R;let k=pop(clamp(age/.1));
   if(T_>brk){const b=(T_-brk)/.7,f=out(b);p.addScaledVector(g.d,R*1.6*f*g.k).addScaledVector(g.w,3*f);p.z-=5*b*b;k*=1-b;const q=g.q.clone().premultiply(Q().setFromAxisAngle(g.w,b*7*g.k));put('HEXR','solid',p,q,e0.x*a*k,e0.y*a*k,.1,s.pale);put('HEXF','glass',p,q,e1.x*a*k,e1.y*a*k,.04,s.main,.4*(1-b));return}
   const h=clamp(heat(g.d,T_)*(.75+.35*Math.sin(T_*23+g.f)));put('HEXR','solid',p,g.q,e0.x*a*k*.97,e0.y*a*k*.97,.08,h>.45?s.core:s.pale);put('HEXF','glass',p,g.q,e1.x*a*k,e1.y*a*k,.04,s.main.clone().lerp(s.core,h*.7),.10+h*.55)});
  shine(t,brk-t,()=>now(who).clone(),14,s.light,.7)};
 // BEAM CLASH: two beams push against each other, ball between them
 F.clash=(t0,t1,pF,pB,mix,w=3.4)=>{const L=t1-t0,M_=t=>pF().clone().lerp(pB(),mix(t));
  add(t0,L,(u,age)=>{const t=t0+age,m=M_(t),grow=.5+.5*clamp(age/.12);for(const [s,o] of [[S.F,pF()],[S.B,pB()]]){const d=m.clone().sub(o),l=d.length(),q=facing(d),x=w*grow*(1+.10*Math.sin(age*47)+.35*u),p=o.clone().addScaledVector(d,.5);d.normalize();put('SPH','solid',o,Q(),x*.9,x*.9,x*.9,s.core);
     for(const h of [.5,.66]){const z=h===.5?1.03:.7;put('SPH','solid',o.clone().addScaledVector(d,l*h),q,x*.46,x*.46,l*z,s.core);put('SPH','glass',o.clone().addScaledVector(d,l*h),q,x*.8,x*.8,l*z,s.pale,.55);put('SPH','glass',o.clone().addScaledVector(d,l*h),q,x*1.4,x*1.4,l*z,s.main,.34)}
     for(let i=0;i<9;i++){const v=(i/9+age*1.9)%1,z=x*(1.5+1.6*v*v);put(i%2?'27':'1','solid',o.clone().addScaledVector(d,l*v),q.clone().multiply(rz(age*(i%2?11:-9)+i)),z,z,x*.2,i%2?s.coil:s.main)}}
   const x=(3.2+7.5*u*u)*(1+.08*Math.sin(age*53));put('SPH','solid',m,Q(),x*.75,x*.75,x*.75,C.white);put('SPH','glass',m,Q(),x*1.1,x*1.1,x*1.1,S.F.pale,.45);put('SPH','mist',m,rz(age*4),x*2.1,x*2.1,x*2.1,S.B.main,1);const q=facing(pB().clone().sub(pF()));put('27','solid',m,q.clone().multiply(rz(age*13)),x*2.5,x*2.5,.4,S.F.pale);put('1','solid',m,q.clone().multiply(rz(-age*10)),x*2.0,x*2.0,.5,S.B.main);put('27','solid',m,q.clone().multiply(rz(-age*7)),x*3,x*3,.25,S.B.coil)});
  for(let t=t0+.05;t<t1;t+=.028){const d=unit(),l=rnd(.25,.5),v=rnd(18,46),s=rnd()<.5?S.F:S.B,x=rnd(.2,.5),q=facing(d);add(t,l,(u,age)=>{const m=M_(t);put('SEG','solid',m.addScaledVector(d,3+v*age),q,x*(1-u),x*(1-u),x*7*(1-u*.6),s.core)})}
  for(let t=t0+.2;t<t1-.1;t+=.414){const d=pB().clone();add(t,.34,u=>{const m=M_(t),q=facing(pB().clone().sub(pF())),x=30*(.2+.9*out(u));put('HOOP','glass',m,q,x,x,x*.02,C.white,1-u)})}
  shine(t0,L*3,()=>M_(Math.min(t1,clk[cur])),64,S.F.light,2.4);shine(t0,L*3,()=>M_(Math.min(t1,clk[cur])).add(V(0,0,-4)),56,S.B.light,2.6)};
 // LIGHTNING: broken line with side arms, struck again every two pictures
 const jag=(a,b,j,n)=>{let L=[a.clone(),b.clone()];for(let i=0;i<n;i++){const o=[L[0]];for(let k=1;k<L.length;k++){const m=L[k-1].clone().lerp(L[k],.5),d=L[k].distanceTo(L[k-1]);o.push(m.addScaledVector(unit(),d*j),L[k])}L=o}return L};
 F.bolt=(t,a,b,{w=.9,life=.34,j=.2,n=5,arms=6,s=S.volt,quiet=false}={})=>{const sets=[];for(let v=0;v<3;v++){const main=jag(a,b,j,n),L=[[main,1]];for(let i=0;i<arms;i++){const k=Math.floor(rnd(.12,.85)*main.length),p=main[k],d=b.clone().sub(a),m=d.length();L.push([jag(p,p.clone().addScaledVector(d,rnd(.1,.24)).addScaledVector(unit(),m*rnd(.08,.2)),.24,3),.42])}sets.push(L)}
  const draw=(L,W,al)=>{for(let i=1;i<L.length;i++){const d=L[i].clone().sub(L[i-1]),l=d.length(),p=L[i].clone().add(L[i-1]).multiplyScalar(.5),q=facing(d);put('SEG','solid',p,q,W*.62,W*.62,l*1.35,s.core);put('SEG','glass',p,q,W*2,W*2,l*1.45,s.main,.42*al)}};
  add(t,life,(u,age)=>{const v=Math.min(2,Math.floor(age/.07)),k=(v===0?1:v===1?.7:.85)*(1-u*u);for(const [L,m] of sets[v])draw(L,w*m*k+.03,1)});
  if(quiet){shine(t,life,b,10,s.light,1);return}F.flash(t,.09,s.pale,1.5);F.flash(t+.14,.12,s.pale,.8);shine(t,life+.1,b,46,s.light,4.5);shine(t,life,a.clone().lerp(b,.5),40,s.light,2)};
 // BENT BEAM: runs along a bow
 F.bent=(t,a,b,side,w=1.6,dur=.3,S_=S.F)=>{const m=a.clone().lerp(b,.5).add(side),pt=u=>a.clone().multiplyScalar((1-u)**2).addScaledVector(m,2*u*(1-u)).addScaledVector(b,u*u),n=26;
  for(let i=0;i<n;i++){const u0=i/n,p=pt(u0+.5/n),d=pt((i+1)/n).sub(pt(u0)),L=d.length(),q=facing(d);add(t+u0*dur*.6,dur,u=>{const x=w*pop(clamp(u*6))*(u>.6?1-(u-.6)/.4:1);put('SPH','solid',p,q,x*.5,x*.5,L*1.5,S_.core);put('SPH','glass',p,q,x,x,L*1.6,S_.main,.45)})}
  shine(t,dur*1.5,u=>pt(clamp(u*1.4)),24,S_.light,2)};
 // STONE GIANT: rubble flies together, arms follow a target, bursts at the end
 F.golem=({t0,t1,at:G,brk,push,armL,armR,sway=()=>0,chest=[],K=1.2})=>{
  const H=[],TONE=[lin(176,170,166),lin(150,146,146),lin(196,190,184),lin(134,130,134)],piece=(bone,x,y,z,[a,b,c],j=.07,big=true)=>{const key=mesh(big?blocks[Math.floor(rnd(0,blocks.length))]:stones[Math.floor(rnd(0,stones.length))]),an=rnd(0,6.283),r=rnd(12,34);
   H.push({bone,o:V(x,y,z).multiplyScalar(K),k:key,s:V(a,b,c).multiplyScalar(K),q:Q().setFromEuler(new THREE.Euler(rnd(-j,j),rnd(-j,j),rnd(-j,j))),c:TONE[Math.floor(rnd(0,4))].clone(),from:V(G.x+Math.cos(an)*r+6,G.y+Math.sin(an)*r*.7,G.z+c*.3),d:rnd(0,.16),ax:unit(),w:rnd(2,6),v:unit(),up:rnd(4,14)})};
  for(const y of [-6.4,6.4]){piece('b',1.6,y*1.04,2.5,[11.5,9.4,5.4]);piece('b',0,y,8.6,[7.4,7.6,8]);piece('b',3.6,y,12.8,[4,7.4,5]);piece('b',0,y*.96,16.6,[9.2,8.6,8.4])}
  piece('t',0,0,21.6,[10,18,5.6]);piece('t',.4,0,26,[8.6,12.5,5.4]);for(const y of [-6.3,6.3]){piece('t',0,y,33.4,[12.4,12.4,12],.05);piece('t',4.6,y*1.02,37.4,[5,10,4.6]);piece('t',.4,y*2.5,37.4,[11.6,10.4,10.4],.12);piece('t',-.6,y*2.45,43,[7,7,3.6],.2)}
  piece('t',-6,0,33,[5,17,14]);piece('t',-.6,0,40.6,[10.4,19,4.6]);piece('t',1.8,0,47,[8,7.8,8],.05);piece('t',3.8,0,43,[6,6.4,3]);piece('t',5.4,0,49.4,[3,8.6,2.2]);
  for(let i=0;i<22;i++){const y=rnd(-11,11);piece('t',rnd(4.8,6.8)*(i%3?1:-1.2),Math.abs(y)<3.4?y+Math.sign(y||1)*3.4:y,rnd(22,38),[rnd(2,3.4),rnd(2,4),rnd(2,4)],.6,false)}
  for(const b of 'LR'){piece(b,5.4,0,0,[9.4,7,7]);piece(b,11.8,0,0,[6.6,8.2,8.2],.2);piece(b,18,0,0,[9.6,8.4,8.4]);piece(b,23.6,0,0,[4.4,9.8,9.8],.12);piece(b,29,0,0,[9,10.8,10.4]);for(const y of [-3.9,-1.3,1.3,3.9])piece(b,34,y,.8,[3.2,2.5,4.4],.1);piece(b,31,b==='L'?-5.6:5.6,2.4,[5,3,3.6],.2);for(let i=0;i<6;i++)piece(b,rnd(5,22),rnd(-3.6,3.6),(i%2?1:-1)*rnd(3,4),[rnd(2,3.4),rnd(2,3),rnd(1.6,2.6)],.6,false)}
  const sh={L:V(2,16,37.4).multiplyScalar(K),R:V(2,-16,37.4).multiplyScalar(K)},rest={L:V(12,24,3),R:V(12,-24,3)};
  const bone=(b,t)=>{const y=sway(t),q=rz(y);if(b==='b')return[G.clone(),Q()];if(b==='t')return[G.clone(),q];const s=sh[b].clone().applyQuaternion(q).add(G),tg=(b==='L'?armL:armR)(t),aim=tg?tg:rest[b].clone().add(G);return[s,Q().setFromUnitVectors(V(1,0,0),aim.clone().sub(s).normalize())]};
  F.fist=(b,t)=>{const [s,q]=bone(b,t);return s.clone().add(V(30*K,0,0).applyQuaternion(q))};
  const T1=t1-t0,sorted=H.map(h=>h.bone==='b'?h.o.z:h.bone==='t'?h.o.z:40+h.o.x*.3),mx=Math.max(...sorted);
  H.forEach((h,i)=>{const s=t0+(sorted[i]/mx)*T1*.62+h.d,fl=T1*.34,L=brk-s+2.2;add(s-.35,L+.35,(u,age0)=>{const t=s-.35+age0,age=age0-.35;
    if(t<brk){const [o,q]=bone(h.bone,t),home=h.o.clone().applyQuaternion(q).add(o),qq=q.clone().multiply(h.q);if(age<0){const k=age0/.35;put(h.k,'rock',h.from.clone().add(V(0,0,1.2*k*k)),h.q,h.s.x*k,h.s.y*k,h.s.z*k,h.c);return}
      const v=clamp(age/fl),e=v*v*(3-2*v),p=h.from.clone().add(V(0,0,1.2)).lerp(home,e).add(V(0,0,h.up*Math.sin(Math.PI*e)));if(v<1)qq.multiply(Q().setFromAxisAngle(h.ax,(1-e)*h.w));put(h.k,'rock',p,qq,h.s.x,h.s.y,h.s.z,h.c);return}
    const a=t-brk,[o,q]=bone(h.bone,brk),p=h.o.clone().applyQuaternion(q).add(o),out_=p.clone().sub(push.at).normalize(),v=out_.multiplyScalar(24).addScaledVector(push.dir,26).addScaledVector(h.v,14);p.addScaledVector(v,a);p.z-=22*a*a;if(p.z<G.z+h.s.z*.3)p.z=G.z+h.s.z*.3;const k=u>.86?Math.max(.02,1-(u-.86)/.14):1;put(h.k,'rock',p,q.clone().multiply(h.q).multiply(Q().setFromAxisAngle(h.ax,Math.min(a,1.5)*h.w)),h.s.x*k,h.s.y*k,h.s.z*k,h.c)})});
  // light in the chest, the eyes and the joints
  add(t0+T1*.7,brk-t0-T1*.7,(u,age)=>{const t=t0+T1*.7+age,[o,q]=bone('t',t),at_=(x,y,z)=>V(x,y,z).multiplyScalar(K).applyQuaternion(q).add(o);let k=.8+.1*Math.sin(age*9);for(const c of chest)if(t>c-.35&&t<c+.2)k+=.8*(1-Math.abs(t-c)/.35);k*=Math.min(1,age/.3);const p=at_(6.4,0,32.6),z=5*k;
   put('SPH','solid',p,q,z*.62,z*.62,z*.62,S.volt.core);put('SPH','glass',p,q,z,z,z,S.volt.main,.5);put('SPH','mist',p,q,z*2.2,z*2.2,z*2.2,S.volt.main,.9);
   for(const y of [-2,2])put('SPH','solid',at_(6.1,y,47.2),q,1.1*k,1.9*k,1.2*k,S.volt.core);
   const f=.8*Math.min(1,age/.3);for(const [x,y,z] of [[0,-11.6,36],[0,11.6,36],[1,0,23.6],[1.5,0,29.2]])put('SPH','glass',at_(x,y,z),q,4.4*f*K,4.4*f*K,4.4*f*K,S.volt.main,.55);
   for(const b of 'LR'){const [s,r]=bone(b,t);for(const x of [8.6,14.6,21])put('SPH','glass',s.clone().add(V(x*K,0,0).applyQuaternion(r)),r,3*f*K,7.4*f*K,7.4*f*K,S.volt.main,.5)}});
  shine(t0+T1*.4,brk-t0-T1*.4,()=>G.clone().add(V(16,0,34)),46,S.volt.light,1.5);
  F.puffs(t0,G.clone().add(V(0,0,1)),26,8,20,4,1.5);F.puffs(t1-.1,G.clone().add(V(0,0,1)),20,8,12,3,1.2)};
 // no ribbon while a fighter hides
 const quiet=[];F.noRibbon=(who,a,b)=>quiet.push([who,a,b]);
 // STORM above the target: dark cloud volumes that glow from inside
 F.storm=(t,p,rad,life,s=S.volt)=>{const col=lin(74,70,116);for(let i=0;i<70;i++){const a=rnd(0,6.283),r=rad*Math.sqrt(rnd()),o=V(Math.cos(a)*r,Math.sin(a)*r,rnd(-.14,.2)*rad),x=rad*rnd(.28,.55),q=Q().setFromEuler(new THREE.Euler(0,0,rnd(0,6))),d0=.5*r/rad;
   add(t+d0*.5,life-d0*.5,(u,age)=>{const g=out(clamp(age/.6))*(u>.82?1-(u-.82)/.18:1);put('48','dust',p.clone().add(o).applyAxisAngle(UP,0),q.clone().multiply(rz(age*.35)),x*g,x*g,x*.55*g,col,.95*g)})}
  for(let i=0;i<9;i++){const o=V(rnd(-.6,.6)*rad,rnd(-.6,.6)*rad,-.05*rad),t1=rnd(.2,life*.8);shine(t+t1,.16,p.clone().add(o),rad*.9,s.light,2.6)}};
 // FIRE: volumes that shine by themselves
 F.flame=(t,p,n,size,spread,up,life,s=S.fire)=>{for(let i=0;i<n;i++){const o=unit().multiplyScalar(spread*rnd(.1,1)),x=size*rnd(.6,1.35),q=Q().setFromEuler(new THREE.Euler(rnd(0,6),rnd(0,6),0)),rise=up*rnd(.5,1.2),c=s.main.clone().lerp(s.pale,rnd(0,.35)),l=life*rnd(.7,1.2);add(t+rnd(0,.08),l,u=>{const g=(.3+.9*out(clamp(u*2)))*(1-.55*u*u);put('48',s===S.fire?'lava':'fire',p.clone().addScaledVector(o,.5+.7*out(u)).add(V(0,0,rise*u)),q.clone().multiply(rz(u*1.5)),x*g,x*g,x*g*1.15,c.clone().lerp(s.deep,u*u*.8),1-u**2.2)})}shine(t,life,p,size*6,s.light,2.6)};
 // stream from a moving mouth to a point: turning ropes of fire
 F.stream=(t0,t1,from,to,w,dur=.4,s=S.fire,around=null)=>{for(let t=t0,i=0;t<t1;t+=.011,i++){const a0=i*.55,x=w*rnd(.6,1.2),q=Q().setFromEuler(new THREE.Euler(rnd(0,6),rnd(0,6),0)),r=rnd(.3,.8),c=s.main.clone().lerp(s.pale,rnd(0,.22)).multiplyScalar(rnd(.7,1)),fr=from(t),en=to(t+dur*.8),d=en.clone().sub(fr),[bx,by]=basis(d);
  add(t,dur*rnd(1,1.25),u=>{const v=Math.min(1,u*1.15),a=a0+u*5,k=w*r*(.25+1.1*v),p=fr.clone().addScaledVector(d,v).addScaledVector(bx,Math.cos(a)*k).addScaledVector(by,Math.sin(a)*k);let z=x*(.4+1.4*v);
   if(around){const c0=now(around),o=p.clone().sub(c0),l=o.length(),R=8.5;if(l<R){o.multiplyScalar(R/Math.max(l,.01));p.copy(c0).add(o)}const e=eye().sub(c0).normalize(),f=p.clone().sub(c0),h=f.dot(e),side=f.addScaledVector(e,-h).length();if(h>0&&side<7.5)return}
   put('48',s===S.fire?'lava':'fire',p,q.clone().multiply(rz(u*3)),z,z,z,c.clone().lerp(s.deep,u*u*.8),u<.85?1:1-(u-.85)/.15)})}
  shine(t0,t1-t0+dur,u=>from(t0).clone().lerp(to(t0+dur),clamp(u*1.4)),46,s.light,3)};
 // MANA around a body: shell of mist, tongues that rise, sparks
 F.aura=(t0,t1,who,s,size=1,{rise=1,tongues=26,shell=.8}={})=>{const L=t1-t0,env=age=>Math.min(1,Math.max(0,age)/.3)*Math.min(1,Math.max(0,L-age)/.35);
  const back=b=>{const c=now(who),e=eye().sub(c),a=Math.atan2(-e.y,-e.x)+b;return V(Math.cos(a),Math.sin(a),0)};
  for(const [h,w,o,al] of [[30,5.2,4.6,.55],[21,7.6,4.2,.42]])add(t0,L,(u,age)=>{const e=env(age),g=size*(.35+.65*out(clamp(age/.5)));put('SPH','fire',now(who).clone().addScaledVector(back(0),o*size).add(V(0,0,(h*.36-3)*g)),rz(age*.6),w*size*e,w*size*e,h*g,s.main,al*shell*e)});
  for(let i=0;i<tongues*L;i++){const b=rnd(-1.75,1.75),r=rnd(1.9,3.8)*size,x=size*rnd(1,2.1),H=size*rnd(6,14)*(1-.32*Math.abs(b)/1.75),t=t0+rnd(0,Math.max(.05,L-.5)),l=rnd(.4,.7),z0=rnd(-4,-2.4)*size,w=rnd(-2,2),c=s.main.clone().lerp(s.pale,rnd(0,.6));
   add(t,l,(u,age)=>{const g=Math.sin(Math.PI*clamp(u))**.6*env(t-t0+age);put('SPH','fire',now(who).clone().addScaledVector(back(b),r*(1-.3*u)).add(V(0,0,z0+H*.42+rise*6*u*size)),rz(w+u*2),x*g*(1-.35*u),x*g*(1-.35*u),H*(.5+.5*g),c,.8*g)});
   if(i%2===0){const t=t0+rnd(0,Math.max(.05,L-.8)),b=rnd(-3.1,3.1),r=rnd(2,5)*size,v=rnd(8,18)*rise,z=rnd(.12,.3);add(t,rnd(.5,.9),(u,age)=>put('SEG','solid',now(who).clone().addScaledVector(back(b),r).add(V(0,0,-3*size+v*age)),Q(),z*(1-u),z*(1-u),z*5*(1-u),s.core))}}
  shine(t0,L,()=>now(who).clone(),17*size,s.light,1.3)};
 // GATHER: motes and splinters run in to one point, a ball grows there
 F.gather=(t0,t1,p,s,size=1,n=90,far=17)=>{const L=t1-t0;for(let i=0;i<n;i++){const l=rnd(.38,.62),t=t0+rnd(0,1)**.8*Math.max(.01,L-l),d=unit(),r=far*size*rnd(.5,1),ax=unit(),w=rnd(1.4,3)*(i%2?1:-1),x=size*rnd(.16,.4),c=i%4?s.core:s.main;add(t,l,u=>{const v=u*u*(2-u),pt=k=>d.clone().applyAxisAngle(ax,w*k).multiplyScalar(r*(1-k)),a=pt(v),b=pt(Math.min(1,v+.05)),q=b.clone().sub(a),z=Math.max(.3,q.length()*1.9);put('SEG','solid',p().clone().add(a),facing(q.lengthSq()>1e-6?q:UP),x*(1-.4*u),x*(1-.4*u),z,c)})}
  add(t0,L,(u,age)=>{const x=size*3.1*(.12+.88*u*u)*(1+.07*Math.sin(age*31));put('SPH','solid',p(),Q(),x*.62,x*.62,x*.62,s.core);put('SPH','glass',p(),Q(),x,x,x,s.pale,.5);put('SPH','mist',p(),rz(age*3),x*2.6,x*2.6,x*2.6,s.main,.9)});
  shine(t0,L,()=>p().clone(),26*size,s.light,2.2);shine(t0+L*.5,L*.5,()=>p().clone(),34*size,s.light,2.4)};
 // MANA SEARCH: thin wave over the whole place
 F.ping=(t,p,s,R=90,life=.9)=>{for(const [d,k,a] of [[0,1,.9],[.1,.86,.6],[.2,.7,.35]])add(t+d,life,u=>{const x=2*R*k*out(u);put('HOOP2','glass',p,Q(),x,x,x*.006,s.pale,a*(1-u*u))});add(t,life*.7,u=>{const x=24*out(u);put('SPH','mist',p,Q(),x,x,x*.8,s.main,.5*(1-u))});shine(t,life*.7,p,R*.8,s.light,1.2)};
 // PULL: dark ball that swallows light and stone
 F.hole=(t0,t1,p,size,s=S.dark,num=190,wide=6)=>{const L=t1-t0,k=age=>pop(clamp(age/.3))*(age>L-.16?Math.max(0,(L-age)/.16):1);
  add(t0,L,(u,age)=>{const x=size*k(age),c=p();put('SPH','solid',c,Q(),x,x,x,C.ink.clone().multiplyScalar(.16));const e=eye().sub(c).normalize(),b=c.clone().addScaledVector(e,-.42*x);put('SPH','fire',b,rz(age*2),x*1.62,x*1.62,x*1.62,s.pale,1);put('SPH','fire',b.clone().addScaledVector(e,-.3*x),rz(-age*1.4),x*2.25,x*2.25,x*2.25,s.main,.75)});
  // burning belt: lumps of fire race around the ball on a tilted path
  {const q=facing(V(.30,-.42,1));for(let i=0;i<54;i++){const a=rnd(0,6.283),r=rnd(.72,1.35),w=rnd(5,8)/r,z=rnd(.2,.42),h=rnd(-.05,.05),c0=(i%3?s.main:s.pale).clone();add(t0+.12+i*.012,L-.2-i*.012,(u,age)=>{const x=size*k(age+.12),A=a+w*age,o=V(Math.cos(A)*r,Math.sin(A)*r,h).multiplyScalar(x).applyQuaternion(q),d=V(-Math.sin(A),Math.cos(A),0).applyQuaternion(q);put('SPH','fire',p().clone().add(o),facing(d),x*z*.5,x*z*.5,x*z*2.1,c0,.95)})}}
  for(let i=0;i<num;i++){const l=rnd(.45,1.1),t=t0+rnd(.05,Math.max(.06,L-l)),r=size*rnd(2.2,wide),a=rnd(0,6.283),z=rnd(-.5,.5)*size,w=rnd(3,6),big=i%3===0,st=big?stone(size*rnd(.1,.34)):null,ax=unit();add(t,l,u=>{const v=u**1.7,A=a+w*v,R=r*(1-v)+.2,c=p(),q=c.clone().add(V(Math.cos(A)*R,Math.sin(A)*R,z*(1-v)+R*.18)),d=V(-Math.sin(A),Math.cos(A),0);if(big)put(st.k,'rock',q,Q().setFromAxisAngle(ax,u*9),st.s.x*(1-.7*v),st.s.y*(1-.7*v),st.s.z*(1-.7*v),st.c);else put('SEG','solid',q,facing(d),.16,.16,1.1+R*.22,i%2?s.core:s.main)})}
  shine(t0,L,()=>p().clone(),size*8,s.light,1.6)};
 // FLOWER FIELD: grows in a ring from the caster; loose petals drift up
 const FCOL=[lin(150,188,255),lin(214,228,255),lin(238,242,255),lin(176,160,250)],RCOL=[lin(248,150,186),lin(255,206,222),lin(236,104,150)];
 F.flowers=(t,p,rad,n,speed=16,rose=null,until=99,flat=null)=>{let made=0;for(let i=0;i<n*2&&made<n;i++){const a=rnd(0,6.283),r=rad*Math.sqrt(rnd()),o=V(Math.cos(a)*r,Math.sin(a)*r,0),q0=p.clone().add(o),g=flat?(flat(q0)?{p:q0}:null):ground(q0.clone().add(V(0,0,2.5)),V(0,0,-1),6);if(!g)continue;made++;const b=g.p.clone(),h=rnd(.45,1.15),x=rnd(.6,1.05),R=rose&&rnd()<clamp(1.25-b.distanceTo(rose)/9),c=(R?RCOL:FCOL)[Math.floor(rnd(0,R?3:4))],lean=V(rnd(-.3,.3),rnd(-.3,.3),1).normalize(),q=facing(lean).multiply(rz(rnd(0,6))),w=rnd(0,6.28);
   add(t+r/speed+rnd(0,.16),until,(u,age)=>{const k=pop(clamp(age/.32)),sw=.10*Math.sin(age*2.1+w),l=lean.clone().add(V(sw,sw*.6,0)).normalize(),top=b.clone().addScaledVector(l,h*k);put('SPK','petal',b,facing(l),.12,.12,h*k*1.05,C.leaf);put('FLW','petal',top,Q().setFromUnitVectors(lean,l).multiply(q),x*k,x*k,x*.32*k,c);put('SPH','petal',top.clone().addScaledVector(l,.06*x),Q(),.24*x*k,.24*x*k,.16*x*k,S.fire.pale)})}
  for(let i=0;i<n*.22;i++){const a=rnd(0,6.283),r=rad*Math.sqrt(rnd()),t1=t+r/speed+rnd(0,2.6),o=p.clone().add(V(Math.cos(a)*r,Math.sin(a)*r,.4)),c=FCOL[i%4],w=rnd(0,6.3),v=rnd(1.4,3.2),x=rnd(.24,.42);add(t1,rnd(1.6,2.8),(u,age)=>{const q=Q().setFromEuler(new THREE.Euler(age*3+w,age*2.2,w)),k=Math.min(1,u*8)*Math.min(1,(1-u)*5);put('PTL','petal',o.clone().add(V(Math.sin(age*1.7+w)*1.2+age*.8,Math.cos(age*1.3+w)*1.1,v*age)),q,x*k,x*.62*k,x*.14*k,c)})}
  return made};
 // loose petals or feathers of light around a body (femme hides her mana in them)
 F.scatter=(t,p,n,size,life,cols,vel=6)=>{for(let i=0;i<n;i++){const d=unit(),w=rnd(0,6.28),x=size*rnd(.6,1.3),c=cols[i%cols.length],v=vel*rnd(.4,1.2);add(t+rnd(0,.12),life*rnd(.6,1.2),(u,age)=>{const q=Q().setFromEuler(new THREE.Euler(age*6+w,age*4.4,w)),k=Math.min(1,u*10)*Math.min(1,(1-u)*4);put('PTL','petal',p.clone().addScaledVector(d,.8+v*out(u)).add(V(Math.sin(age*3+w)*.6,0,-1.6*age*age)),q,x*k,x*.62*k,x*.14*k,c)})}};
 const X={tall,S,now,basis,frame:()=>cur,at2,RCOL,FCOL,THREE,V,UP,P,T:time.T,N,clk,at,C,F,rnd,unit,ground,shine,perf,time,add,put,facing};
 play(X);
 const L=items.length;
 function step(f,cam){const t=clk[f];cur=f;U.clock.value=t;
  let fl=V();for(const e of flashes){const u=(t-e.t)/e.life;if(u>=0&&u<1)fl.add(V(e.col.r,e.col.g,e.col.b).multiplyScalar(e.k*(1-u)**1.5))}U.flash.value.copy(fl);
  let dm=1;for(const e of dims)if(t>e.t0&&t<e.t1)dm=Math.min(dm,1+(e.level-1)*sm(0,e.a,t-e.t0)*sm(0,e.b,e.t1-t));U.dim.value=dm;
  for(const o of pools.values())o.count=0;
  for(const e of items){const a=t-e.t;if(a>=-1e-6&&a<e.life)e.fn(Math.max(0,a)/e.life,Math.max(0,a))}
  ribbons(Math.round((t-clk[0])*30),cam);
  const on=lights.map(l=>({l,a:t-l.t})).filter(e=>e.a>=0&&e.a<e.l.life).map(({l,a})=>{const u=a/l.life,k=l.k*(l.env?l.env(a,l.life):(1-u)**1.3*Math.min(1,a/.03+.4));return{p:l.p(u),k,l}}).sort((a,b)=>b.k*b.l.rad-a.k*a.l.rad).slice(0,U.blue.value.length);
  on.forEach((e,i)=>{U.blue.value[i].set(e.p.x,e.p.y,e.p.z,e.l.rad);U.blueC.value[i].set(e.l.col.r*e.k,e.l.col.g*e.k,e.l.col.b*e.k)});
  let look={mode:0,th:.3};
  for(const s of shots){const k=f-s.f;if(k<0||k>=s.order.length)continue;const n=s.order[k];if(n==='-')continue;const z=n==='rose'?S.B:n==='blue2'?S.F:s.S_;look={mode:n==='black'?2:/blue|rose/.test(n)?3:1,th:s.th,lo:z.lo,hi:z.hi};needles(cam,s,k,n)}
  for(const o of pools.values()){o.visible=o.count>0;if(o.count){o.instanceMatrix.needsUpdate=true;o.instanceColor.needsUpdate=true;o.userData.ia.needsUpdate=true}}
  return look}
 return {step,info:{items:L,shots:shots.length,pools:pools.size}};
}
