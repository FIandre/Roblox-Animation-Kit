// kitspells.mjs : how each asset of the owner's Spell Kit v2 moves. The shapes and colours stay as built; only layers turn, grow, wipe or tear away.
import {kit} from '/kit.mjs';
export function spells(X){
 const {THREE,S,now,frame,V,UP,P,N,clk,at,rnd,unit,perf,shine,add}=X,Q=()=>new THREE.Quaternion(),M4=()=>new THREE.Matrix4();
 const BT=60/145,A=n=>at(n*BT),c=n=>clk[A(n)],clamp=(u,a=0,b=1)=>Math.min(b,Math.max(a,u)),out=u=>1-(1-u)**3,sm=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)},pop=u=>{if(u>=1)return 1;if(u<=0)return 0;const w=u-1;return 1+2.7*w*w*w+1.7*w*w},fr=u=>u-Math.floor(u),hash=k=>fr(Math.sin(k*127.1+3.7)*43758.5453);
 const rz=a=>Q().setFromAxisAngle(V(0,0,1),a),ry=a=>Q().setFromAxisAngle(V(0,1,0),a);
 let eyeP=V();const eye=()=>{const m=X.tall.frames[frame()].cam;return eyeP.set(m[12],m[13],m[14]).clone()};
 // local +Z along d, +Y towards up
 const orient=(d,up=UP)=>{const z=d.clone().normalize();let x=V().crossVectors(up,z);if(x.lengthSq()<1e-4)x.crossVectors(V(0,1,0),z);x.normalize();return Q().setFromRotationMatrix(M4().makeBasis(x,V().crossVectors(z,x),z))};
 const orientX=(d,side)=>{const z=d.clone().normalize(),x=side.clone().addScaledVector(z,-side.dot(z)).normalize();return Q().setFromRotationMatrix(M4().makeBasis(x,V().crossVectors(z,x),z))};
 const upright=d=>{const z=V(d.x,d.y,0);if(z.lengthSq()<1e-6)z.set(0,1,0);z.normalize();return Q().setFromRotationMatrix(M4().makeBasis(V().crossVectors(UP,z),UP.clone(),z))};
 const set=(k,p,q,x,y=x,z=x)=>{k.root.position.copy(p);k.root.quaternion.copy(q);k.root.scale.set(x,y,z);return k};
 const all=(k,n,v)=>{for(const i in k.L)k.L[i].u[n].value=v};
 const only=(k,...n)=>{for(const i in k.L)k.L[i].o.visible=n.includes(i)};
 const K={};
 // real time: keeps running while a hit is held
 const real=(n0,life,fn)=>{const f0=A(n0);add(clk[f0]-1e-5,life+.4,()=>{const a=(frame()-f0)/30;if(a>=0&&a<life)fn(a/life,a)})};
 K.real=real;
 // ---- cast circle ------------------------------------------------------------------------------
 K.dSeal=(w,p,d,size,age,life,{spin=1,draw=.32,end=.2,up=UP,hole=0}={})=>{const k=kit.use(w+'_Seal'),i=clamp(age/draw),e=1-clamp((life-age)/end),s=size/9.8*(.7+.3*pop(clamp(age/.2)))*(1+.25*e*e);
  set(k,p,orient(d,up),s,s,s*1.6);const L=k.L,la=(l,v,rot,z=1)=>{l.o.quaternion.copy(rz(rot));l.o.scale.setScalar(z);if(v<1)l.u.sweep.value=v;if(e>0){l.u.ero.value=e;l.u.eroK.value=1.6}};
  la(L.Outer_Dial,out(i),spin*(age*.5-(1-out(i))*1.4));la(L.Script,out(clamp((age-.07)/draw)),-spin*age*.8);
  const v=clamp((age-.10)/(draw*.8));la(L.Lace,1,spin*age*.3,.5+.5*pop(v));if(v<1)L.Lace.u.ero.value=1-v;la(L.Focus,1,-spin*age*1.3,Math.max(.01,pop(clamp((age-.04)/.16))));
  L.Penumbra.u.fade.value=i*(1-e)*.8;if(hole){for(const n of ['Lace','Penumbra','Script'])L[n].u.radA.value=hole;L.Focus.o.visible=false}return k};
 K.seal=(n,m,w,p,d,size,o={})=>{const t=c(n),life=c(m)-t,g=v=>typeof v==='function'?v:()=>v,P_=g(p),D_=g(d),Z=g(size);add(t,life,(u,age)=>K.dSeal(w,P_(),D_(),Z(u),age,life,o));shine(t,life*1.5,()=>P_(),(typeof size==='number'?size:9)*1.9,S[w].light,.8)};
 // ---- charge -----------------------------------------------------------------------------------
 K.dCharge=(w,p,size,age,u,fade=1)=>{const q=orient(eye().sub(p));for(let j=0;j<2;j++){const k=kit.use(w+'_Charge'),L=k.L,s=size/3*(.35+.65*u);set(k,p,q,s);const v=fr(age*2.3+j*.5),f=Math.sin(Math.PI*v)*fade;
   L.Inflow.o.scale.setScalar(2.5-1.9*v);L.Inflow.o.quaternion.copy(rz(-age*3.4-v*2.4+j*2));L.Inflow.u.fade.value=f;L.Sparks.o.scale.setScalar(3-2.4*v);L.Sparks.o.quaternion.copy(rz(-v*2.2+j*1.3));L.Sparks.u.fade.value=f;
   if(j){only(k,'Inflow','Sparks');continue}
   L.Nucleus.o.scale.setScalar((.8+.5*u)*(1+.08*Math.sin(age*37)));L.Torn_edges.o.quaternion.copy(rz(age*4.2));L.Torn_edges.o.scale.setScalar(.85+.18*Math.sin(age*13));L.Air.o.quaternion.copy(rz(-age*1.6));L.Air.o.scale.setScalar(1.15);L.Air.u.fade.value=.22*fade}};
 // splinters of light that rush in from far away
 K.dGather=(w,p,size,age,u,n=3)=>{const q=orient(eye().sub(p));for(let j=0;j<n;j++){const v=fr(age*1.55+j/n),k=kit.use(w+'_Impact');only(k,'Splinters');set(k,p,q.clone().multiply(rz(j*1.9+Math.floor(age*1.55+j/n)*2.1-v*1.3)),size/11);const l=k.L.Splinters,z=2.7-2.5*v*v;l.o.scale.set(z,z,z*.5);l.u.fade.value=clamp(v*4)*clamp((1-v)*5);l.u.radA.value=1.6;l.u.ero.value=.12}};
 K.charge=(n,m,w,p,size,{far=2.4}={})=>{const t=c(n),L=c(m)-t;add(t,L,(u,age)=>{const q=p();K.dCharge(w,q,size,age,u);if(far)K.dGather(w,q,size*far,age,u)});shine(t,L*1.6,()=>p(),size*6,S[w].light,1.5);shine(t+L*.5,L,()=>p(),size*8,S[w].light,1.4)};
 // ---- rays -------------------------------------------------------------------------------------
 K.dRay=(name,a,b,w,age,{hold=.12,grow=.05,fade=.16,seed=0,muzzle=1,side=null,core=1}={})=>{if(age<0||age>hold+fade)return null;const k=kit.use(name),sp=k.span,d=b.clone().sub(a),len=d.length();if(len<.5){k.root.visible=false;return null}
  const g=out(clamp((age+.012)/grow)),z=clamp((age-hold)/fade),bent=name==='F_Return',th=(1-.72*z**1.4)*(1+.06*Math.sin(age*71+seed))*(g<1?.7+.3*g:1),zs=len/sp;
  if(bent)set(k,a,orientX(d,side),zs*.92,w,zs);else set(k,a,orient(d),w,w,zs);
  const inv=w/zs;for(const n in k.L){const l=k.L[n],u=l.u;u.seed.value=seed;const own=n==='Release'||n==='Aperture'||n==='Speed_lines',tip=n==='Piercing_tip';
   if(own){l.o.scale.set(muzzle*(1+.25*z),muzzle*(1+.25*z),inv*muzzle*(1+.35*Math.sin(age*40)**2));if(!bent)l.o.quaternion.copy(rz(age*9));u.ero.value=z;continue}
   if(tip){l.o.scale.set(1.15,1.15,inv*1.3);l.o.position.z=sp*g-sp*inv*1.3*.999;l.o.visible=g<1||z<.2;u.ero.value=z;continue}
   if(g<1||z>0){u.soft.value=z>0?Math.max(Math.min(1.6,5/zs),sp*.13):Math.min(1.6,5/zs);u.cutB.value=g<1?sp*g:1e4;u.cutA.value=z>0?sp*(z**1.6)*1.05-u.soft.value:-1e4}
   if(!bent){if(core<1){u.flut.value=n==='Spine'?.16:.12;u.flutK.value=.5;u.flutW.value=24;u.gain.value=n==='Spine'?.62:1.12}u.thick.value=th*(n==='Spine'?core*(1+.12*Math.sin(age*57+seed)):n==='Scatter'?1+.35*z:1);if(n==='Filaments')l.o.quaternion.copy(rz(age*15+seed));if(n==='Scatter')l.o.quaternion.copy(rz(-age*8));if(n==='Filaments'||n==='Scatter'){u.flut.value=.10;u.flutK.value=.9;u.flutW.value=30}}
   if(n!=='Spine')u.ero.value=z*.9;if(n==='Sheath'||n==='Scatter')u.fade.value=1-z*.6}
  return k};
 K.ray=(t,name,a,b,w,o={})=>{const hold=o.hold??.12,fade=o.fade??.16,A_=typeof a==='function'?a:()=>a,B_=typeof b==='function'?b:()=>b;const col=S[name[0]].light;add(t,hold+fade,(u,age)=>K.dRay(name,A_(),B_(),w,age,o));shine(t,hold+fade,()=>A_(),13+w*3,col,1.1);shine(t+.03,hold+fade+.05,()=>B_(),18+w*6,col,1.7)};
 // ---- burst, launch wake -----------------------------------------------------------------------
 K.dImpact=(w,p,n,size,u,roll=0)=>{if(u<0||u>=1)return;const k=kit.use(w+'_Impact'),L=k.L,g=out(u);set(k,p,orient(n).multiply(rz(roll)),size/11);const s=(l,x,z,e,r=0,ra=0)=>{l.o.scale.set(x,x,z);l.u.ero.value=clamp(e);l.u.eroK.value=1.5;l.o.quaternion.copy(rz(r));if(ra>0)l.u.radA.value=ra};
  s(L.Pressure_lip,.3+1.25*g,1,(u-.3)/.5,u*.5);s(L.Pulse,.35+1.5*g,1,(u-.2)/.45,-u*.9);s(L.Splinters,.35+.95*g,.6+.7*g,(u-.55)/.45,.12*u,5.2*clamp((u-.28)/.72)**1.3);s(L.Ejecta,.3+1.15*g,.4+1.5*g,(u-.5)/.5,-.1*u,4.2*clamp((u-.35)/.65)**1.4);
  L.Light.o.scale.setScalar(.5+1.1*g);L.Light.u.fade.value=(1-u)**1.4;const wv=u<.12?.8+4*u:Math.max(0,1.28-(u-.12)*4.4);L.Whiteout.o.visible=wv>.02;L.Whiteout.o.scale.setScalar(Math.max(.01,wv))};
 K.impact=(t,w,p,n,size,life=.3)=>{const r=rnd(0,6.28);add(t,life,u=>K.dImpact(w,p,n,size,u,r));shine(t,life,p.clone().addScaledVector(n.clone().normalize(),1),size*1.9,S[w].light,1.9)};
 K.impactR=(n0,w,p,n,size,life=.4)=>{const r=rnd(0,6.28);real(n0,life,u=>K.dImpact(w,p,n,size,u,r));shine(c(n0),life,p.clone(),size*1.8,S[w].light,2.2)};
 K.dPressure=(w,p,d,size,u,roll=0)=>{if(u<0||u>=1)return;const k=kit.use(w+'_Pressure'),L=k.L,g=out(u);set(k,p.clone().addScaledVector(d,-size*.10*g),orient(d).multiply(rz(roll)),size/12);
  L.Front.o.scale.set(.35+.95*g,.35+.95*g,1);L.Front.u.radA.value=4.4*clamp((u-.25)/.7);L.Front.u.ero.value=clamp((u-.35)/.6);L.Wake.o.scale.set(.5+.75*g,.5+.75*g,.35+1.5*g);L.Wake.u.ero.value=clamp((u-.38)/.6);L.Wake.o.quaternion.copy(rz(u*.6));L.Vapour.o.scale.set(.6+.9*g,.6+.9*g,.6+1.1*g);L.Vapour.u.fade.value=(1-u);L.Vapour.u.ero.value=clamp((u-.25)/.7);L.Vapour.o.quaternion.copy(rz(-u*.4))};
 K.pressure=(t,w,p,d,size,life=.3)=>{const r=rnd(0,6.28),e=d.clone().normalize();add(t,life,u=>K.dPressure(w,p,e,size,u,r));shine(t,life,p,size*1.1,S[w].light,1)};
 // ---- guard ------------------------------------------------------------------------------------
 K.dWard=(w,p,d,size,age,left,hits,T0)=>{const k=kit.use(w+'_Ward'),L=k.L,s=size/(w==='F'?9.2:6.5),e=1-clamp(left/.14),tn=T0+age;set(k,p,orient(d),s);let fl=0,la=9;for(const h of hits){const a=tn-h;if(a>=0&&a<.3){fl=Math.max(fl,1-a/.3);la=Math.min(la,a)}}
  ['Key_pane','Extension_1','Extension_2','Extension_3'].forEach((n,i)=>{const l=L[n];if(!l)return;const v=clamp((age-i*.035)/.09);l.o.visible=v>0;l.o.scale.setScalar(.65+.35*pop(v)+.10*e);l.o.position.z=l.p.z-(1-v)*.6-(la<.2?.18*Math.exp(-la*18)*(i<2?1:.4):0);l.u.ero.value=Math.max(1-v,e);l.u.eroK.value=2;const f=la<9?clamp(1-Math.abs(la-i*.045)/.12):0;l.u.gain.value=1.1+1.1*f;l.u.fade.value=.80+.2*f});
  const f=L.First_contact;f.o.visible=fl>.02;f.u.fade.value=fl;f.o.scale.setScalar(.55+.6*(1-fl));f.u.gain.value=1.5;f.u.ero.value=clamp(.75-fl)};
 K.ward=(n,m,w,dir,size,{R=4.4,hits=[],brk=false,p=null}={})=>{const t=c(n),L=c(m)-t,D_=typeof dir==='function'?dir:()=>dir;add(t,L,(u,age)=>{const d=D_().clone().normalize();K.dWard(w,p||now(w).clone().addScaledVector(d,R),d,size,age,brk?9:L-age,hits,t)});shine(t,L,()=>now(w).clone().addScaledVector(D_(),R*.4),12,S[w].light,w==='F'?1.2:.5)};
 // the guard breaks: every pane leaves its own place
 K.dShatter=(w,p,d,size,a,life,vel=1)=>{const k=kit.use(w+'_Shatter'),q=orient(d);set(k,p,q,size/9.2);const u=a/life,gl=V(0,0,-1).applyQuaternion(q.clone().invert());let i=0;
  for(const [name,e] of k.nodes){const rc=e.o.userData.restCenter;if(!rc)continue;i++;const r=V(...rc),h=hash(i),h2=hash(i+50),fly=e.o.parent.name==='Flying_fragments'?1.5:1,o=V(r.x,r.y,0).multiplyScalar(.42).add(V(hash(i+9)-.5,hash(i+19)-.5,.9+1.7*h)).normalize(),dist=(1-Math.exp(-3.1*a))*(2.4+5.5*h2)*fly*vel;
   e.o.position.copy(r).lerp(e.p,clamp(a/.05)).addScaledVector(o,dist).addScaledVector(gl,3.4*a*a*vel);e.o.quaternion.copy(e.q).multiply(Q().setFromAxisAngle(V(h-.5,h2-.5,hash(i+77)-.5).normalize(),a*(3+6*h)));e.o.scale.copy(e.s).multiplyScalar(Math.max(.001,(1-sm(.45+.35*h,.8+.2*h,u))*1.12))}
  const l=k.L.Crystal_splinters,g=out(clamp(u*1.6));l.o.scale.set(.4+1.7*g*vel,.4+1.7*g*vel,.4+2.2*g*vel);l.u.radA.value=4.6*clamp((u-.12)/.6);l.u.ero.value=clamp((u-.3)/.45);all(k,'gain',1.25)};
 K.shatterR=(n0,w,p,d,size,life=.9,vel=1)=>real(n0,life,(u,a)=>K.dShatter(w,p,d,size,a,life,vel));
 // closed guard around the body
 K.dShell=(w,p,R,age,left,hits,T0)=>{const k=kit.use(w+'_Shell'),L=k.L,v=clamp(age/.3),e=1-clamp(left/.18),tn=T0+age;set(k,p,orient(eye().sub(p)),R/4.2*(.78+.22*pop(v))*(1+.3*e*e));let fl=0,hd=null;for(const [h,d] of hits){const a=tn-h;if(a>=0&&a<.22&&1-a/.22>fl){fl=1-a/.22;hd=d}}
  for(const n in L){const u=L[n].u;u.ero.value=Math.max(1-v,e);u.eroK.value=.7;u.gain.value=1.1+.55*fl;u.fade.value=n==='Dome_Front'?.72:.9}
  const l=L.Crescent;l.u.fade.value=.35+.65*fl;if(hd){const q=hd.clone().applyQuaternion(k.root.quaternion.clone().invert());l.o.quaternion.copy(rz(Math.atan2(q.y,q.x)-1.2))}else l.o.quaternion.copy(rz(age*.5))};
 K.shell=(n,m,w,R,{hits=[]}={})=>{const t=c(n),L=c(m)-t;add(t,L,(u,age)=>K.dShell(w,now(w).clone(),R,age,L-age,hits,t));shine(t,L*1.6,()=>now(w).clone().add(V(0,0,1)),R*3.6,S[w].light,.8)};
 // ---- auras and search -------------------------------------------------------------------------
 K.mana=(n,m,w,size=1,{low=0,rate=1}={})=>{const t=c(n),L=c(m)-t;add(t,L,(u,age)=>{const p=now(w).clone().add(V(0,0,low)),env=Math.min(sm(0,.45,age),sm(0,.5,L-age)),e=eye().sub(p),q=upright(e);
   for(let j=0;j<2;j++){const k=kit.use('F_Mana');set(k,p,q.clone().multiply(ry(j*2.1)),size*(j?1.18:1),size*(j?.86:1.05),size*(j?1.18:1));let i=0;for(const s in k.L){const l=k.L[s];l.u.up.value=1;if(!s.startsWith('Stream'))continue;i++;const h=hash(i+j*31),per=(.75+.55*h)/rate,v=fr(age/per+hash(i+7+j*13)),y=l.p.y;
      l.u.cutB.value=-2.6+10*clamp(v*2.4);l.u.soft.value=.5;l.u.ero.value=Math.max(clamp((v-.42)/.55),1-env);l.u.eroK.value=.9;l.o.position.y=y+2.6*v*v;l.o.scale.set(1+.12*v,(.7+.45*h)*(.6+.4*env),1+.12*v);l.u.flut.value=.055;l.u.flutK.value=1.1;l.u.flutW.value=7;l.u.seed.value=i*1.7;l.u.fade.value=.95}
     const r=k.L.Radiance,d=k.L.Airborne_dust;if(j){r.o.visible=false}else{r.u.fade.value=env*(.75+.15*Math.sin(age*8));r.o.scale.set(1+.05*Math.sin(age*5),1,1+.05*Math.sin(age*5))}
     const v=fr(age*.55+j*.5);d.o.position.y=d.p.y+3.4*v-.6;d.o.quaternion.copy(ry(age*.7+j));d.u.fade.value=Math.sin(Math.PI*v)*env}});shine(t,L*1.7,()=>now(w).clone().add(V(0,0,-1)),19*size,S.mana.light,1.25)};
 // one wave after the other runs out over the ground
 K.detect=(n,w,R,life=1.1,dz=0)=>{const t=c(n),p=P[w][A(n)].clone().add(V(0,0,dz));add(t,life,(u,age)=>{const k=kit.use('F_Detection'),L=k.L;set(k,p,Q(),1);[['Ripple_1',3.4,0],['Ripple_2',5.9,.10],['Ripple_3',9.2,.2]].forEach(([nm,r0,dl])=>{const l=L[nm],v=clamp((age-dl)/(life-dl-.02));l.o.visible=v>0;const z=Math.max(.02,R/r0*(1-(1-v)**2.4));l.o.scale.set(z,z,Math.min(2.2,.5+z*.35));l.u.ero.value=clamp((v-.45)/.55);l.u.eroK.value=2.4;l.u.fade.value=1-v*v;l.o.quaternion.copy(rz(v*.4))});
   const l=L.Residual_light;l.o.scale.set(R/9*u,R/9*u,1);l.u.ero.value=clamp((u-.3)/.6);l.u.fade.value=1-u});shine(t,life,p,R*.75,S.F.light,1)};
 // petals and torn edges that close around her and take her out of sight
 K.veil=(n,m,w,size=1,{burst=1,at_=null}={})=>{const t=c(n),L=c(m)-t;add(t,L,(u,age)=>{const p=at_||now(w).clone(),q=upright(eye().sub(p));for(let j=0;j<2;j++){const k=kit.use('B_Veil');set(k,p,q.clone().multiply(ry(j*2.4)),size*(1+.9*burst*u*u)*(j?1.25:1),size*(1+.35*burst*u*u),size*(1+.9*burst*u*u)*(j?1.25:1));const e0=sm(0,.18,age),e1=sm(.45,1,u);
    for(const s in k.L){const l=k.L[s];l.u.up.value=1;if(s.startsWith('Wisp')){const i=+s.slice(5),h=hash(i+j*17);l.o.quaternion.copy(ry(age*(2.2+1.4*h)));l.o.position.y=l.p.y+3.6*u*u*(.5+h)+.3*Math.sin(age*5+i);l.u.ero.value=Math.max(1-e0,clamp(e1*(.7+.6*h)));l.u.flut.value=.04;l.u.flutK.value=1.2;l.u.seed.value=i}
     else if(s==='Vanishing_edge'){l.o.visible=!j;l.o.quaternion.copy(ry(-age*1.4));l.u.ero.value=Math.max(1-e0,e1);l.o.position.y=l.p.y+5.2*u}
     else{l.o.quaternion.copy(ry((s==='Last_petals'?1.1:-.9)*age));l.o.position.y=l.p.y+(s==='Last_petals'?1.2:2.4)*u;l.o.scale.setScalar(1+.9*u);l.u.ero.value=clamp((u-.6)/.4);l.u.fade.value=e0}}}});shine(t,L,()=>(at_||now(w)).clone(),15*size,S.B.light,1.1)};
 // ---- elements ---------------------------------------------------------------------------------
 K.dBolt=(a,b,w,age,life,seed)=>{const d=b.clone().sub(a),len=d.length(),u=age/life,step=Math.floor(age/.0667),g=clamp((age+.02)/.05);for(let j=0;j<(age<.14?2:1);j++){const h=hash(seed+step*3+j*11),k=kit.use('F_Judradjim'),L=k.L,x=w*(j?.7:1)*(.8+.45*hash(seed+step+5))*(1-.8*clamp((u-.4)/.6));set(k,a,orient(d).multiply(rz(h*6.283)),h>.5?-x:x,x,len/24);
    if(g<1){all(k,'cutB',24*g);all(k,'soft',1)}const cut=.35*clamp((u-.5)/.5);all(k,'ero',cut);all(k,'eroK',.9);L.Leader.u.gain.value=1.7;L.Plasma_edge.o.visible=step%2===0||u<.3;L.Branching_arcs.o.visible=step%3!==1;L.Ion_splinters.u.ero.value=clamp(u*1.5);L.Violet_air.u.fade.value=(1-u)*.9;L.Leader.u.ero.value=.3*clamp((u-.72)/.28)}};
 K.bolt=(t,a,b,w,life=.34,quiet=false)=>{const s=rnd(0,99);add(t,life,(u,age)=>K.dBolt(a,b,w,age,life,s));if(quiet){shine(t,life,a,10,S.volt.light,.9);return}shine(t,life+.08,b,42,S.volt.light,4);shine(t,life,a.clone().lerp(b,.5),36,S.volt.light,1.8)};
 // hellfire: one standing body of fire, two more that race through it
 K.dFire=(a,b,w,age,end,flow=1)=>{const d=b.clone().sub(a),len=Math.max(2,d.length()),q=orient(d),g=clamp((age+.03)/.28),z=clamp(end/.22);d.normalize();const e=1-z;
  {const k=kit.use('F_Vollzanbel'),L=k.L;set(k,a,q.clone().multiply(rz(Math.sin(age*3.1)*.5)),w,w,len/24);for(const n in L){const u=L[n].u;u.cutB.value=g<1?25*out(g):1e4;u.soft.value=1.4;u.flut.value=.30;u.flutK.value=.55;u.flutW.value=17;u.ero.value=e;u.eroK.value=.6;u.seed.value=n.length;u.gain.value=1.15}L.Flying_cinders.o.quaternion.copy(rz(age*1.4));L.Crimson_flame_tongues.o.quaternion.copy(rz(-age*1.9));L.Hot_pockets.o.quaternion.copy(rz(age*2.6));L.Backlight.u.fade.value=.9*z}
  for(let j=0;j<2*flow;j++){const v=fr(age*1.75+j*.5),k=kit.use('F_Vollzanbel'),L=k.L,s0=len*v*.82*g,x=w*(.55+.6*v);only(k,'Coal_and_scarlet','Saffron_front','Crimson_flame_tongues','Flying_cinders');set(k,a.clone().addScaledVector(d,s0),q.clone().multiply(rz(j*2.2+Math.floor(age*1.75+j*.5)*1.9+age*2.4)),x,x,Math.max(.12,Math.min(len*.42,len-s0)/24));for(const n in L){const u=L[n].u;u.flut.value=.34;u.flutK.value=.8;u.flutW.value=20;u.eroK.value=.7;u.ero.value=Math.max(e,1-clamp(v*5),clamp((v-.7)/.3)*.8);u.seed.value=j*3+n.length;u.gain.value=1.2}}};
 // tongues that bend away from a guard
 K.dSplash=(p,d,R,w,age,n=13)=>{const q=orient(d);for(let j=0;j<n;j++){const a=j/n*6.283+Math.floor(age*3+j*.37)*1.3,v=fr(age*3+j*.37),o=V(Math.cos(a),Math.sin(a),-.62-.5*v).applyQuaternion(q),k=kit.use('F_Vollzanbel');only(k,'Saffron_front','Crimson_flame_tongues','Hot_pockets');const s=w*(.42+.5*v)*(.75+.5*hash(j+3));set(k,p.clone().addScaledVector(V(Math.cos(a),Math.sin(a),0).applyQuaternion(q),R*(.34+.12*v)),orient(o),s,s,R*(.62+.62*v)*(.8+.5*hash(j+31))/24);for(const m in k.L){const u=k.L[m].u;u.flut.value=.4;u.flutK.value=.7;u.flutW.value=20;u.ero.value=Math.max(1-clamp(v*4),clamp((v-.45)/.55));u.eroK.value=.7;u.gain.value=1.2}}};
 // ---- five-seal volley ---------------------------------------------------------------------------
 const EM=[null,[.18,-.48,0],[-5.25,2.16,2.73],[3.82,4.23,4.64],[-4.24,-4.37,5.8],[6.05,-3.26,.69]].map(a=>a&&V(...a));
 const frame0=(f,foe)=>{const p=P.B[f],d=P[foe][f].clone().sub(p).normalize();return{p:p.clone().addScaledVector(d,1.8),q:orient(d),d}};
 K.muzzle=(i,n,sc=.756)=>{const {p,q}=frame0(A(n),'F');return EM[i].clone().multiplyScalar(sc).applyQuaternion(q).add(p)};
 K.volley=(n,m,shots,sc=.756)=>{const t=c(n),L=c(m)-t;add(t,L,(u,age)=>{const f=frame(),{p,q}=frame0(f,'F'),k=kit.use('B_Barrage'),tn=t+age,qi=q.clone().invert(),loc=P.F[f].clone().sub(p).applyQuaternion(qi).multiplyScalar(1/sc),e=1-clamp((L-age)/.2);set(k,p,q,sc);
   for(let i=1;i<=5;i++){const o=k.nodes.get('Emitter_'+i).o,ag=age-i*.05,v=clamp(ag/.24);o.quaternion.setFromUnitVectors(V(0,0,1),loc.clone().sub(EM[i]).normalize());let r=9;for(const s of shots)if(s.i===i&&tn>=s.t)r=Math.min(r,tn-s.t);const kick=r<.2?1-r/.2:0;o.position.copy(EM[i]).addScaledVector(V(0,0,1).applyQuaternion(o.quaternion),-1.1*kick);o.visible=v>0;o.scale.setScalar(pop(v)*(1+.10*kick)*(1+.2*e));
     const l=x=>k.L[i+'.'+x],sg=i%2?1:-1;l('Outer_Dial').o.quaternion.copy(rz(sg*age*.9));l('Outer_Dial').u.sweep.value=v<1?out(v):1;l('Script').o.quaternion.copy(rz(-sg*age*1.3));l('Script').u.sweep.value=v<1?out(v):1;l('Lace').o.quaternion.copy(rz(sg*age*.5));l('Focus').o.quaternion.copy(rz(-sg*age*2));l('Focus').o.scale.setScalar(1+.45*kick);for(const x of ['Outer_Dial','Script','Lace','Focus','Penumbra']){l(x).u.ero.value=e;l(x).u.gain.value=1.15+.6*kick}l('Penumbra').u.fade.value=.8}});shine(t,L*1.6,()=>frame0(frame(),'F').p,20,S.B.light,.9)};
 return Object.assign(K,{BT,A,c,clamp,out,sm,pop,fr,hash,orient,upright,eye,rz});
}
