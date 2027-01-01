// fx.mjs : flying-fight effects from public Roblox meshes (scenes/web/fx3d), after thalazydog/roblox/ActionFX.luau.
// Everything is a function of the picture number: same picture, same effect. The clock stands still while a hit is held.
import {play} from '/play.mjs';
export async function makeFX({THREE,id,time,tall,perf,group,lit,glow,depth,ground,U}){
 const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),Q=()=>new THREE.Quaternion(),UP=V(0,0,1);
 const N=time.T.length,clk=[];let run=0;for(let i=0;i<N;i++){if(i&&!time.hold[i])run+=1/30;clk.push(run)}
 const at=s=>{for(let i=0;i<N;i++)if(time.T[i]>=s-1e-6)return i;return N-1};
 const P={F:tall.F.map(a=>V(...a)),B:tall.B.map(a=>V(...a))};
 let seed=20261227;const rnd=(a=0,b=1)=>{seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return a+(b-a)*((t^t>>>14)>>>0)/4294967296};
 const unit=()=>{const z=rnd(-1,1),a=rnd(0,6.2832),k=Math.sqrt(1-z*z);return V(k*Math.cos(a),k*Math.sin(a),z)};
 const lin=(r,g,b)=>new THREE.Color().setRGB(r/255,g/255,b/255,THREE.SRGBColorSpace);
 const C={white:new THREE.Color(1.02,1.06,1.12),pale:lin(176,220,255),blue:lin(58,140,255),deep:lin(24,62,170),smoke:lin(158,166,188),dust:lin(166,180,206),rock:lin(122,117,114),dark:lin(80,76,76)};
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
  const L2=[torus(1,.012)];for(let i=0;i<12;i++){const a=i/12*6.2832;L2.push(box(Math.cos(a)*.53,Math.sin(a)*.53,a,.11,.03))}join('MAG2',L2)}
 // spike: foot at 0, tip at z = 1
 {const g=new Float32Array([-.5,-.2,0,.5,-.2,0,.5,.2,0,-.5,.2,0,0,0,1]);keep('SPK',g,[0,1,4,1,2,4,2,3,4,3,0,4,0,2,1,0,3,2],true)}
 const stones=Object.keys(J).filter(k=>/^S\d/.test(k));
 // ---- pools ---------------------------------------------------------------------------------
 const mats={rock:lit(null,'rock'),dust:lit(null,'dust'),solid:glow('solid'),glass:glow('glass'),ink:glow('ink')},pools=new Map();
 function pool(k,kind){const n=k+'|'+kind;let o=pools.get(n);if(!o){mesh(k);const max=k==='SPK'?900:k==='SPH'?200:240,g=geo[k].clone(),ia=new THREE.InstancedBufferAttribute(new Float32Array(max),1);g.setAttribute('ia',ia);
  o=new THREE.InstancedMesh(g,mats[kind],max);o.setColorAt(0,C.white);o.frustumCulled=false;o.matrixAutoUpdate=false;o.count=0;o.renderOrder={rock:0,dust:4.5,solid:5,glass:6,ink:9}[kind];o.userData={mat:mats[kind],depth:kind==='rock'?depth:null,ia,max};group.add(o);pools.set(n,o)}return o}
 const mt=new THREE.Matrix4();
 // size = wanted width, depth and height in studs
 function put(k,kind,p,q,x,y,z,col,a=1){if(a<=.01)return;const o=pool(k,kind);if(o.count>=o.userData.max)return;const e=ext[k],i=o.count++;mt.compose(p,q,V(Math.max(x,.02)/e.x,Math.max(y,.02)/e.y,Math.max(z,.02)/e.z));o.setMatrixAt(i,mt);o.setColorAt(i,col);o.userData.ia.array[i]=a}
 const items=[],add=(t,life,fn)=>items.push({t,life,fn}),facing=d=>Q().setFromUnitVectors(UP,d.clone().normalize());
 const spikeQ=(dir,view)=>{const y=V().crossVectors(dir,V().crossVectors(view,dir)).negate(),x=V().crossVectors(view,dir);if(x.lengthSq()<1e-4)x.set(1,0,0).cross(dir);x.normalize();y.crossVectors(dir,x);return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,y,dir))};
 const lights=[],shine=(t,life,p,rad,col,k)=>lights.push({t,life,p:typeof p==='function'?p:()=>p,rad,col,k});
 const F={};
 // LAUNCH DISC: solid, then torn into claws, then shreds. Stays where the fighter took off.
 F.disc=(t,p,dir,size=24)=>{const q=facing(dir),spin=rnd(0,6),d=dir.clone().normalize();
  add(t,.10,u=>{const s=size*(.35+.6*out(u));put('SPH','glass',p,q,s,s,.3,C.white,.92*(1-u*u*.75))});
  add(t+.02,.17,u=>{const s=size*(.5+.55*out(u));put('1',u<.6?'solid':'glass',p,q.clone().multiply(rz(spin+u*.5)),s,s,1.1*(1-u)+.12,C.white,u<.6?1:1-(u-.6)/.4)});
  add(t+.05,.24,u=>{const s=size*(.8+.55*out(u));put('27','glass',p,q.clone().multiply(rz(spin-u*1.4)),s,s,1.7*(1-u)+.12,C.pale,.95*(1-u*u))});
  for(let i=0;i<22;i++){const a=(i+rnd(-.35,.35))/22*6.2832,ray=V(Math.cos(a),Math.sin(a),0).applyQuaternion(q),L=rnd(.2,.42)*size,w=rnd(.04,.09)*size,qq=spikeQ(ray,d);
   add(t+.06,.2,u=>put('SPK','solid',p.clone().addScaledVector(ray,size*(.26+.32*out(u))).addScaledVector(d,-u*1.5),qq,w*(1-u),w*.35*(1-u),L*(1-.6*u),i%3?C.white:C.pale))}
  shine(t,.22,p,size*1.3,C.blue,1.5)};
 // SPELL CIRCLE and BEAM
 F.ring=(t,p,dir,size=9,life=.75)=>{const q=facing(dir),d=dir.clone().normalize();
  [['MAG',1,1.6,0,C.white,'solid',1],['MAG2',1.3,-1.1,-.5,C.blue,'solid',1],['MAG2',.6,-2.6,1.1,C.pale,'solid',1],['SPH',.86,0,-.2,C.blue,'glass',.2]].forEach(([k,s,w,off,col,kind,a],i)=>add(t+i*.03,life,(u,age)=>{
   mesh(k);const g=pop(clamp(age/.16))*(u>.8?1-((u-.8)/.2)**2:1),x=Math.max(size*s*g,.05);put(k,kind,p.clone().addScaledVector(d,off),q.clone().multiply(rz(age*w)),x*ext[k].x,x*ext[k].y,.16,col,a)}));
  shine(t,life,p,size*2.2,C.blue,1.1)};
 F.beam=(t,a,b,w=2,hold=.3)=>{const d=b.clone().sub(a),L=d.length(),q=facing(d);d.normalize();
  const env=age=>{const l=hold+.12,u=age/l;let k=age<.07?.22:.22+.78*pop(clamp((age-.07)/.06));return u>.72?k*(1-(u-.72)/.28):k};
  for(const [k,col,al,kind] of [[.5,C.white,1,'solid'],[.82,C.pale,.6,'glass'],[1.35,C.blue,.34,'glass']])for(const h of [0,1])add(t,hold+.12,(u,age)=>{const x=w*k*env(age);put('SPH',kind,a.clone().addScaledVector(d,L*(h?.62:.5)),q,x,x,L*(h?.74:1.03),col,al)});
  // turning coils and shock rings run along it
  for(let i=0;i<11;i++){const s=(i+.6)/11.4,w0=rnd(0,6);add(t+.05+s*.07,hold*.95,(u,age)=>{const x=w*(1.7+1.5*out(u))*(1-u*u),p=a.clone().addScaledVector(d,L*s+age*18);put(i%2?'27':'1','solid',p,q.clone().multiply(rz(w0+age*14)),x,x,w*.22*(1-u),i%2?C.pale:C.blue)})}
  shine(t,hold+.12,a,18,C.blue,1.6);shine(t+.04,hold+.2,b.clone().addScaledVector(d,-2),30,C.blue,3)};
 F.drop=(t,a,b,dur=.22,s=.6)=>{const d=b.clone().sub(a),side=V().crossVectors(d,UP).normalize().multiplyScalar(rnd(-1,1)*d.length()*.18).add(V(0,0,rnd(.03,.12)*d.length()));
  const pos=u=>a.clone().addScaledVector(d,u).addScaledVector(side,Math.sin(Math.PI*u)*(1-u*.4));
  add(t,dur,u=>{const p=pos(u),q=facing(pos(Math.min(1,u+.04)).sub(pos(Math.max(0,u-.04))));put('SPH','solid',p,q,s,s,s*3.6,C.white);put('SPH','glass',p,q,s*1.9,s*1.9,s*5.2,C.blue,.5);
   for(let i=1;i<5;i++){const v=u-i*.05;if(v>0)put('SPH','solid',pos(v),q,s*.55*(1-i/5),s*.55*(1-i/5),s*1.4*(1-i/6),C.blue)}});
  shine(t,dur,u=>pos(u),9,C.blue,1.1)};
 F.burst=(t,p,nrm,n,size,life=.18,col=C.blue)=>{for(let i=0;i<n;i++){const d=unit().addScaledVector(nrm,.7).normalize(),L=size*rnd(.5,1.2),w=size*rnd(.018,.06),q=spikeQ(d,nrm);add(t,life*rnd(.7,1.2),u=>put('SPK','solid',p.clone().addScaledVector(d,size*(.05+.6*out(u)*u)),q,w*(1-u),w*.35*(1-u),L*(.4+.6*out(u))*(1-u*u*.7),i%3?C.white:col))}};
 F.shock=(t,p,dir,size,life=.26)=>{const q=facing(dir),s0=rnd(0,6);[['1',1,C.white,'solid',0],['27',1.22,C.pale,'glass',.02],['27',.8,C.blue,'glass',.04]].forEach(([k,s,c,kind,l],i)=>add(t+l,life,u=>{const x=size*s*(.25+.85*out(u));put(k,u>.6?'glass':kind,p,q.clone().multiply(rz(s0+(i?-1:1)*u*1.2)),x,x,size*.07*(1-u)+.05,c.clone().lerp(C.blue,sm(.35,1,u)),(kind==='solid'?1:.85)*(u<.6?1:1-(u-.6)/.4))}))};
 // STONE AND DUST
 F.puffs=(t,p,n,size,spread,up,life,col=C.dust)=>{n=Math.round(n*1.5);for(let i=0;i<n;i++){const k='48',a=rnd(0,6.2832),off=V(Math.cos(a),Math.sin(a),0).multiplyScalar(spread*rnd(.2,1)),s=size*rnd(.6,1.3),q=Q().setFromEuler(new THREE.Euler(rnd(-.5,.5),rnd(-.5,.5),rnd(0,6))),rise=up*rnd(.3,1),c=col.clone().lerp(C.white,rnd(0,.18));mesh(k);const e=ext[k],m=Math.max(e.x,e.y,e.z);
   add(t+rnd(0,.05),life*rnd(.75,1.25),u=>{const x=Math.max(s*(.35+.8*out(clamp(u*1.6)))*(1+.25*u),.03)/m;put(k,'dust',p.clone().addScaledVector(off,.4+.9*out(u)).add(V(0,0,rise*out(u))),q.clone().multiply(rz(u*.8)),e.x*x,e.y*x,e.z*x,c,1-clamp((u-.35)/.65)**1.5)})}};
 const stone=(size)=>{const k=mesh(stones[Math.floor(rnd(0,stones.length))]),e=ext[k],m=Math.max(e.x,e.y,e.z);return {k,s:V(e.x,e.y,e.z).multiplyScalar(size/m),c:(rnd()<.4?C.dark:C.rock).clone().lerp(C.smoke,rnd(0,.3))}};
 F.debris=(t,p,dir,n,speed,size,spread=.7,floor=-1e3)=>{for(let i=0;i<n;i++){const r=stone(size*rnd(.4,1.4)),v=dir.clone().addScaledVector(unit(),spread).normalize().multiplyScalar(speed*rnd(.4,1.2)),ax=unit(),w=rnd(6,12);
  add(t,rnd(.9,1.7),(u,age)=>{const q=p.clone().addScaledVector(v,age);q.z-=45*age*age;let sp=age;if(q.z<floor+r.s.z*.3){q.z=floor+r.s.z*.3;sp=Math.min(age,(v.z+Math.sqrt(Math.max(0,v.z*v.z+180*(p.z-floor))))/90)}const k=u>.75?Math.max(1-(u-.75)*4,.02):1;put(r.k,'rock',q,Q().setFromAxisAngle(ax,sp*w),r.s.x*k,r.s.y*k,r.s.z*k,r.c)})}};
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
 for(const who of 'FB')for(const [wide,col,al,kind] of [[1.25,C.white,1,'solid'],[2.5,C.blue,.42,'glass']]){
  const g=new THREE.BufferGeometry();for(const [n,k] of [['position',3],['normal',3],['color',3],['ia',1]])g.setAttribute(n,new THREE.BufferAttribute(new Float32Array(MAXN*2*k),k));
  const ix=[];for(let i=0;i<MAXN-1;i++)ix.push(2*i,2*i+1,2*i+2,2*i+1,2*i+3,2*i+2);g.setIndex(ix);
  const m=glow('glass');m.vertexColors=true;const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.matrixAutoUpdate=false;o.renderOrder=kind==='solid'?4:3;o.userData={mat:m,depth:null};group.add(o);bands.push({who,wide,col,al,g,o})}
 function ribbons(k,cam){const c=V().setFromMatrixPosition(cam.matrixWorld);
  for(const b of bands){const p=path[b.who],{position:A,color:K,ia:I}=b.g.attributes;let n=0,len=0,prev=null;
   for(let j=0;j<MAXN;j++){const x=k-j/SUB;if(x<0)break;const i=Math.floor(x),u=x-i,g=t=>p[Math.min(p.length-1,Math.max(0,t))],a=g(i-1),q=g(i),r=g(i+1),s=g(i+2),pt=V();
    for(const e of 'xyz')pt[e]=.5*(2*q[e]+(r[e]-a[e])*u+(2*a[e]-5*q[e]+4*r[e]-s[e])*u*u+(3*q[e]-a[e]-3*r[e]+s[e])*u*u*u);
    if(i>=k&&u>0)break;const v=speed(p,i)*(1-u)+speed(p,i+1)*u,age=j/SUB/20,d=prev?pt.clone().sub(prev):p[Math.min(p.length-1,k)].clone().sub(p[Math.max(0,k-1)]);if(prev)len+=d.length();
    const w=b.wide*sm(38,95,v)*Math.max(0,1-age)**.85*(.35+.65*clamp(len/4))*sm(6,34,pt.distanceTo(c));
    const side=V().crossVectors(d,pt.clone().sub(c)).normalize().multiplyScalar(w/2);if(!prev&&d.lengthSq()<1e-6)side.set(0,0,0);
    A.setXYZ(2*n,pt.x+side.x,pt.y+side.y,pt.z+side.z);A.setXYZ(2*n+1,pt.x-side.x,pt.y-side.y,pt.z-side.z);
    for(const h of [0,1]){K.setXYZ(2*n+h,b.col.r,b.col.g,b.col.b);I.setX(2*n+h,w<.03?0:b.al)}n++;prev=pt}
   b.g.setDrawRange(0,Math.max(0,n-1)*6);A.needsUpdate=K.needsUpdate=I.needsUpdate=true}}
 // IMPACT FRAMES: solid needles halfway between lens and hit; order of pictures from the study
 const shots=[];F.impact=(f,p,order,th=.24)=>shots.push({f,p,order,th,seed:Math.floor(rnd(1,1e9))});
 function needles(cam,s,k,name){const c=V().setFromMatrixPosition(cam.matrixWorld),p=c.clone().lerp(s.p,.5),view=s.p.clone().sub(c).normalize(),half=p.distanceTo(c)*Math.tan(cam.fov*Math.PI/360),cu=V(0,1,0).applyQuaternion(Q().setFromRotationMatrix(cam.matrixWorld)),x=V().crossVectors(view,cu).normalize(),y=V().crossVectors(x,view),keepSeed=seed;seed=s.seed+k*977;
  const rays=(n,r0,r1,l0,l1,w,inward)=>{for(let i=0;i<n;i++){const a=(i+rnd(-.5,.5))/n*6.2832,d=x.clone().multiplyScalar(Math.cos(a)).addScaledVector(y,Math.sin(a)),from=p.clone().addScaledVector(d,half*rnd(r0,r1)),L=half*rnd(l0,l1),ww=half*w*rnd(.4,1.5);if(inward)d.negate();put('SPK','ink',from,spikeQ(d,view),ww,ww*.35,L,C.white)}};
  if(name==='dot')rays(60,.05,.09,.05,.2,.016);
  else if(name==='star'){rays(80,.15,.21,.06,.24,.018);rays(60,.15,.21,.03,.08,.018,true)}
  else if(name==='black'){const r=.2+(k-2)*.06;rays(120,r,r+.08,.25,1.7,.03);rays(80,r,r+.06,.04,.12,.026,true)}
  else if(name==='thin')rays(44,.5,1.05,.3,1.2,.006);
  seed=keepSeed}
 const X={THREE,V,UP,P,T:time.T,N,clk,at,C,F,rnd,unit,ground,shine,perf,time,add,put,facing};
 play(X);
 const L=items.length;
 function step(f,cam){const t=clk[f];for(const o of pools.values())o.count=0;
  for(const e of items){const a=t-e.t;if(a>=-1e-6&&a<e.life)e.fn(Math.max(0,a)/e.life,Math.max(0,a))}
  ribbons(Math.round(t*30),cam);
  const on=lights.map(l=>({l,a:t-l.t})).filter(e=>e.a>=0&&e.a<e.l.life).map(({l,a})=>{const u=a/l.life,k=l.k*(1-u)**1.3*Math.min(1,a/.03+.4);return{p:l.p(u),k,l}}).sort((a,b)=>b.k*b.l.rad-a.k*a.l.rad).slice(0,U.blue.value.length);
  on.forEach((e,i)=>{U.blue.value[i].set(e.p.x,e.p.y,e.p.z,e.l.rad);U.blueC.value[i].set(e.l.col.r*e.k,e.l.col.g*e.k,e.l.col.b*e.k)});
  let look={mode:0,th:.3};
  for(const s of shots){const k=f-s.f;if(k<0||k>=s.order.length)continue;const n=s.order[k];if(n==='-')continue;look={mode:n==='black'?2:n==='blue'?3:1,th:s.th};needles(cam,s,k,n)}
  for(const o of pools.values()){o.visible=o.count>0;if(o.count){o.instanceMatrix.needsUpdate=true;o.instanceColor.needsUpdate=true;o.userData.ia.needsUpdate=true}}
  return look}
 return {step,info:{items:L,shots:shots.length,pools:pools.size}};
}
