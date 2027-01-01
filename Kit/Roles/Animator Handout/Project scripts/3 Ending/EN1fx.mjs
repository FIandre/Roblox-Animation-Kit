// spells of the ending. f = picture of EN1; n(f) = the same moment in the kit's beats; t(f) = on the film clock (goes on from SP4, 52.9 s)
import {kit} from '/kit.mjs';
import {spells} from '/kitspells.mjs';
const DUST=await fetch('/Motion/Animation/Work/EN1-dust.json').then(r=>r.json());
export function play(X){
 const {V,UP,C,F,rnd,unit,ground,shine,perf,time,add,put,frame,THREE}=X,K=spells(X),BT=60/145;
 const FL=45.2,n=f=>(time.T[f]+1e-3)/BT,t=f=>X.clk[f],Q=THREE.Quaternion;
 const at=(w,k,f=null)=>{const x=perf.frames[f??frame()];return V(...(w==='B'?x[k]:x[w][k]))};
 const clamp=(u,a=0,b=1)=>Math.min(b,Math.max(a,u)),sm=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
 const sites=globalThis.sites=[],site=(kind,tt,p,nn,d,rad,o={})=>sites.push({kind,t:tt,p:p.toArray(),n:nn.toArray(),d:d.toArray(),rad,...o});
 F.noRibbon('F',0,9e3);F.noRibbon('B',0,9e3);
 const INK={F:{lo:[.012,.030,.13],hi:[.15,.34,.82]},B:{lo:[.05,.008,.03],hi:[.86,.17,.38]}},ink=(f,order,col,th=.24)=>kit.inks.push({f,order,th,...INK[col]});
 const lin=(r,g,b)=>new THREE.Color().setRGB(r/255,g/255,b/255,THREE.SRGBColorSpace),ROSE=[lin(238,120,158),lin(214,74,122),lin(250,186,206),lin(164,48,92)],TEAL=[lin(110,226,232),lin(58,160,206),lin(196,248,250),lin(40,96,170)],MIST=lin(226,150,178);
 // ---- a charge that grows in one go: one whirl that turns steadily, sparks and splinters that start one after the other ----
 const eye=()=>{const m=X.tall.frames[frame()].cam;return V(m[12],m[13],m[14])},rz=a=>new Q().setFromAxisAngle(V(0,0,1),a),fr=u=>u-Math.floor(u);
 const face=d=>{const z=d.clone().normalize(),x=V().crossVectors(UP,z).normalize();return new Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,V().crossVectors(z,x),z))};
 const near=(q,r)=>q.distanceTo(eye())<r,only=(k,...m)=>{for(const i in k.L)k.L[i].o.visible=m.includes(i)},place=(k,p,q,s)=>{k.root.position.copy(p);k.root.quaternion.copy(q);k.root.scale.setScalar(s)};
 const charge=(a,b,w,p,size,far)=>{const t0=t(a),life=t(b)-t0,g=typeof size==='function'?size:u=>size*(.35+.65*u);
  add(t0,life,(u,age)=>{const c=p(),q=face(eye().sub(c)),s=g(u),r=sm(0,.45,age),z=s/3;
   for(let j=0;j<2;j++){const k=kit.use(w+'_Charge'),L=k.L,x=age*1.25+j*.5,v=fr(x);place(k,c,q,z);L.Sparks.o.scale.setScalar(3-2.4*v);L.Sparks.o.quaternion.copy(rz(-v*2.2+j*1.3));L.Sparks.u.fade.value=Math.sin(Math.PI*v)**2*r;
    if(j){only(k,'Sparks');k.L.Sparks.o.visible=x>=1;continue}
    L.Inflow.o.scale.setScalar(1.5+.12*Math.sin(age*4));L.Inflow.o.quaternion.copy(rz(-age*5.2));L.Inflow.u.fade.value=.9*r;
    L.Nucleus.o.scale.setScalar((.8+.5*u)*(1+.05*Math.sin(age*31))*Math.max(.01,r));L.Torn_edges.o.quaternion.copy(rz(age*4.2));L.Torn_edges.o.scale.setScalar((.85+.10*Math.sin(age*9))*Math.max(.01,r));L.Air.o.quaternion.copy(rz(-age*1.6));L.Air.o.scale.setScalar(1.15);L.Air.u.fade.value=.22*r}
   for(let j=0;j<3;j++){const x=age*1.55+j/3,v=fr(x);if(j&&x<1)continue;const k=kit.use(w+'_Impact');only(k,'Splinters');place(k,c,q.clone().multiply(rz(j*1.9+Math.floor(x)*2.1-v*1.3)),s*far/11);const l=k.L.Splinters,y=2.7-2.5*v*v;l.o.scale.set(y,y,y*.5);l.u.fade.value=clamp(v*4)*clamp((1-v)*5);l.u.radA.value=1.6;l.u.ero.value=.12}});
  // the light grows with the charge from nothing and goes out within .3 s after it
  shine(t0,life+.3,()=>p(),w==='B'?30:12,X.S[w].light,w==='B'?.85:1.3,(a,l)=>sm(0,.9,a)*(.3+.7*(a/life)**1.4)*(1-sm(life,l,a)))};
 const shat0=K.dShatter;K.dShatter=(...a)=>{if(frame()<576||frame()>=728)shat0(...a)};   // no crystal of the clone hangs in front of the next shot's lens
 const tip=()=>at('B','tipB'),top=()=>at('real','top'),cl=at('double','chest',470),
  L=at('double','chest',460).sub(at('B','tipB',460)).normalize(),back=L.clone().negate();                 // line of femme's shot
 // softer seals: the circles of the second charge stack up and must stay rose instead of burning out to white
 const seal0=K.dSeal;K.dSeal=(w,p,d,size,age,life,o={})=>{const k=seal0(w,p,d,size,age,life,o);if(o.glow)for(const l of Object.values(k.L)){l.u.gain.value*=o.glow;if(w==='B')l.u.tint.value.set(1,.70,.82)}return k};
 const ward0=K.dWard;K.dWard=(w,p,d,size,...r)=>ward0(w,p,d,typeof size==='function'?size():size,...r);   // a ward may grow while it stands
 const wardP=()=>at('double','chest').addScaledVector(back,4.3);

 // ---- 1. SHE TRIES AGAIN: strikes the floor, the ground seal opens ---------------------------------------------------------------
 {const p=at('B','castB',192);p.z=FL+.25;const b=V(-46.1,16.9,FL+.2);
  K.veil(n(172),n(232),'B',1.2,{burst:.8});
  K.impactR(n(192),'B',p.clone().add(V(0,0,.3)),UP,19,.55);K.pressure(t(193),'B',p.clone().add(V(0,0,.6)),UP,34,.5);F.flash(t(193),.12,ROSE[2],.10);
  F.puffs(t(192),p,16,3.4,8,2.2,1.3);F.debris(t(192),p.clone().add(V(0,0,.5)),UP,14,26,.8,.9,FL);site('crush',t(192),p,UP,V(0,0,-1),3.2,{deep:1.6});
  K.seal(n(193),n(455),'B',b,UP,u=>17+15*sm(0,.62,u),{glow:0.72,draw:.55,spin:.45,end:.5});
  K.veil(n(238),n(449),'B',1.35,{burst:.5})}
 // ---- 2. THE BIGGER SPELL: staff over the head, three seals open behind her one after the other, the last one fills the yard ------
 {const mid=f=>at('B','chestB',f),hub=V(-46.2,17,FL+6);
  charge(262,450,'B',tip,u=>frame()<349?3.4*(.35+.65*(frame()-262)/87):3.4+2.4*sm(349,440,frame()),3.9);
  K.seal(n(300),n(490),'B',()=>hub.clone().addScaledVector(back,5.5),L,u=>19+3*u,{glow:0.44,draw:.5,spin:.9,end:.35});
  K.seal(n(348),n(462),'B',()=>hub.clone().addScaledVector(back,9.5).add(V(0,0,2)),L,u=>37+5*u,{glow:0.32,draw:.6,spin:-.6,end:.4});
  K.seal(n(392),n(455),'B',()=>hub.clone().addScaledVector(back,14).add(V(0,0,4)),L,u=>66+12*u,{glow:0.25,draw:.75,spin:.35,end:.45});
  K.seal(n(420),n(456),'B',()=>tip().addScaledVector(L,2.6),L,3.6,{glow:0.45,draw:.4,spin:2.2,end:.25});
  K.pressure(t(348),'B',V(-46.1,16.9,FL+1),UP,46,.55);K.impactR(n(348),'B',at('B','tipB',350),back,13,.36);F.puffs(t(347),V(-46.1,16.9,FL),26,3.6,15,2.6,1.6);
  K.pressure(t(392),'B',at('B','tipB',394),back,60,.5);
  F.dim(t(300),t(449),.74,1.4,.12);
  // loose stones and rose shards lift off the floor and are drawn to the staff
  for(let i=0;i<150;i++){const f=262+Math.floor(rnd(0,168)),a=rnd(0,6.283),r=rnd(4,17),p=V(-46.1+Math.cos(a)*r,16.9+Math.sin(a)*r,FL+.2),lf=rnd(1.1,2.0),w=rnd(-3,3),ax=unit(),s=rnd(.14,.42),stone=i%3===0;
   add(t(f),lf,u=>{if(frame()>449)return;const g=u*u*u,q=p.clone().add(V(Math.cos(a+w*u)*1.2*u,Math.sin(a+w*u)*1.2*u,5.2*u)).lerp(tip(),g),z=s*clamp(u*6)*(1-.7*g);put(stone?'11':'SPK',stone?'rock':'petal',q,new Q().setFromAxisAngle(ax,w*u*3),z,z,stone?z:z*2.6,stone?C.rock:ROSE[i%4])})}}
 // ---- 3. THE CLONE'S GUARD AND THE SHOT ------------------------------------------------------------------------------------------
 {const hits=[];for(let f=451;f<497;f+=7)hits.push(t(f));
  K.ward(n(214),n(497),'F',()=>back,()=>8.4+3.1*sm(434,452,frame()),{R:4.3,hits,brk:true});
  const far=ground(at('double','chest',500).addScaledVector(L,6),L,260,t(449)),end=far?far.p:cl.clone().addScaledVector(L,60);globalThis.EN={far:end.toArray(),L:L.toArray()};
  const b=()=>frame()<497?wardP():at('double','chest').lerp(end,clamp((frame()-496)/3));
  K.ray(t(496),'B_Longshot',()=>tip().addScaledVector(L,1.2),b,.8,{hold:(526-496)/30,grow:.05,fade:.27,muzzle:.7,core:.5});
  K.ray(t(450),'B_Longshot',()=>tip().addScaledVector(L,.4),b,.72,{hold:(496-450)/30,grow:.06,fade:.05,muzzle:.36,seed:2,core:.55});
  K.ray(t(450),'B_Zoltraak',()=>tip().addScaledVector(L,.6),b,1.6,{hold:(524-450)/30,grow:.14,fade:.3,muzzle:1.3,seed:3,core:.45});
  K.impact(t(449),'B',at('B','tipB',449).addScaledVector(L,2),L,15,.3);K.pressure(t(449),'B',at('B','tipB',449).addScaledVector(back,1),back,58,.45);F.flash(t(449),.16,ROSE[2],.28);
  for(const [i,h] of hits.entries()){const p=at('double','chest',451+7*i).addScaledVector(back,4.5);K.impact(h,'B',p,back,13+i,.24);if(i%2)K.pressure(h,'B',p,back,13+i,.2)}
  for(let f=452;f<492;f+=6)F.puffs(t(f),V(...at('double','chest',f).toArray().slice(0,2),FL).addScaledVector(V(L.x,L.y,0),-rnd(1.2,3)).addScaledVector(V(-L.y,L.x,0),(f/6|0)%2?3.2:-3.2),1,1.3,3,1.1,.6);
  // guard breaks, the shot goes through him, over the edge of the yard and into the west tower
  const c=at('double','chest',497);ink(497,['k','b'],'B');
  K.shatterR(n(497),'F',c.clone().addScaledVector(back,4.2),L,27,1.25,1.7);K.impactR(n(497),'B',c.clone().addScaledVector(back,2),back,9,.36);F.flash(t(497),.2,ROSE[2],.34);
  F.puffs(t(497),V(c.x,c.y,FL),7,2.6,15,2.0,.7);F.debris(t(497),V(c.x,c.y,FL+.6),V(L.x,L.y,.7).normalize(),26,46,1.1,.7,FL);shine(t(497),1.3,c,120,ROSE[0],1.9);
  if(far){const nn=far.n.dot(L)>0?far.n.clone().negate():far.n.clone();site('crush',t(500),end,nn,L,11,{deep:9,big:1});K.impactR(n(500),'B',end.clone().addScaledVector(nn,1),nn,30,.5);F.puffs(t(500),end.clone().addScaledVector(L,4),9,3.4,11,2.5,.75);F.debris(t(500),end.clone().addScaledVector(nn,2),nn,30,52,2.2,.8,-1e3);shine(t(500),1.6,end,150,ROSE[0],2)}
  site('trench',t(497),V(c.x,c.y,FL),UP,L,4.2,{to:[end.x,end.y,end.z]})}
 // ---- 4. IT WAS A CLONE: he turns into teal crystal and falls apart ----------------------------------------------------------------
 {const c=at('double','chest',546);K.shatterR(n(547),'F',c.clone(),V(0,0,1),12,1.0,1.0);K.impactR(n(547),'F',c,at('B','chestB',547).sub(c).normalize(),9,.2);
  DUST.forEach((d,i)=>{if(i%2)return;const o=V(d[4],d[5],d[6]),p=c.clone().add(o),v=o.clone().normalize().multiplyScalar(rnd(3,13)).add(unit().multiplyScalar(3)).add(V(L.x*3,L.y*3,rnd(2,9))),s=rnd(.16,.46),w=rnd(-9,9),ax=unit(),lf=rnd(.9,2.1),q0=new Q().setFromUnitVectors(UP,unit()),col=TEAL[i%4].clone().lerp(C.white,rnd(0,.35)),kind=i%6?'petal':'glass';
   add(t(547),lf,(u,a)=>{const e=(1-Math.exp(-2.6*a))/2.6,q=p.clone().addScaledVector(v,e);q.z-=5.5*a*a;if(q.z<FL+.08)q.z=FL+.08;const z=s*(1-sm(.55,1,u));if(near(q,7))return;put('SPK',kind,q,q0.clone().premultiply(new Q().setFromAxisAngle(ax,w*e)),z,z,z*2.3,col,kind==='glass'?.8:1)})});
  // first chips fall off him while the cracks spread
  for(let i=0;i<34;i++){const f=538+(i%9),o=V(rnd(-2.2,2.2),rnd(-2.2,2.2),rnd(-2.6,2.2)),v=o.clone().normalize().multiplyScalar(rnd(1,3)),s=rnd(.10,.24),ax=unit(),w=rnd(-8,8),q0=new Q().setFromUnitVectors(UP,unit());let p=null;add(t(f),rnd(.6,1.1),(u,a)=>{p||=at('double','chest',f).add(o);const q=p.clone().addScaledVector(v,a);q.z-=14*a*a;if(q.z<FL+.06)q.z=FL+.06;const z=s*(1-sm(.7,1,u));put('SPK','petal',q,q0.clone().premultiply(new Q().setFromAxisAngle(ax,w*a)),z,z,z*2,TEAL[i%4])})}
  F.puffs(t(548),V(c.x,c.y,FL+.4),7,1.8,2.8,1.2,1.2,TEAL[2])}
 // ---- 5. BEHIND HER THE WHOLE TIME: his seal opens without a sound -----------------------------------------------------------------
 {const H=V(-37.6,24.2,FL),dir=()=>at('B','chestB').sub(at('real','chest')).normalize(),D=dir();
  K.seal(n(604),n(727),'F',H.clone().add(V(0,0,.22)),UP,u=>10+5*u,{draw:.9,spin:.5,end:.10});
  const h=V(-.763,-.646,0);
  K.seal(n(684),n(728),'F',()=>top().addScaledVector(h,1.3),h,u=>1.3+.5*u,{glow:.5,draw:.8,spin:-1.4,end:.08});
  charge(640,728,'F',top,1.25,1.9);F.dim(t(612),t(727),.66,1.3,.05);
  for(let i=0;i<80;i++){const f=612+Math.floor(rnd(0,96)),a=rnd(0,6.283),r=rnd(2.5,8),p=V(H.x+Math.cos(a)*r,H.y+Math.sin(a)*r,FL+rnd(.2,6)),s=rnd(.08,.2),ax=unit(),w=rnd(-6,6);add(t(f),rnd(.7,1.2),u=>{if(frame()>727)return;const g=u*u,q=p.clone().lerp(top(),g),z=s*clamp(u*5)*(1-.6*g);put('SPK','petal',q,new Q().setFromAxisAngle(ax,w*u),z,z,z*3,TEAL[i%4])})}}
 // ---- 6. THE FINAL BLOW ------------------------------------------------------------------------------------------------------------
 {const a0=at('real','top',728),c=at('B','chestB',728),d=c.clone().sub(a0).normalize();d.z=Math.max(d.z,-.02);d.normalize();
  // no loose stone may cross the line from the camera to her while she is hit and falls
  const clear=(q,r)=>{const f=frame();if(f<734||f>800)return false;const e=eye(),x=at('B','chestB').sub(e),l=x.length();x.divideScalar(l);const y=q.clone().sub(e),s=y.dot(x);return s>0&&s<l+1&&y.addScaledVector(x,-s).length()<(r+2.6)*(.35+.65*s/l)};
  ink(728,['k','k','b','b','b','c'],'F');const look0=kit.look;kit.look=f=>{const r=look0.call(kit,f);return r&&f>=728?{...r,shape:1}:r}; // the ray stands out against the wall instead of drowning in it
  const g=ground(c.clone().addScaledVector(d,6),d,260,t(728)),e=g?g.p:c.clone().addScaledVector(d,150);globalThis.EN.blow=e.toArray();
  K.ray(t(728)-.03,'F_Zoltraak',()=>top(),e,1.5,{hold:.37,grow:.05,fade:.16,muzzle:1.2,core:.5});K.ray(t(728)-.03,'F_Zoltraak',()=>top(),e,.8,{hold:.34,grow:.05,fade:.16,seed:5,muzzle:.7,core:.5});
  K.impactR(n(728),'F',c.clone(),d.clone().negate(),17,.4);K.impactR(n(728),'F',c.clone().addScaledVector(d,2.5),d,25,.42);K.pressure(t(728),'F',c.clone().addScaledVector(d,1),d,46,.45);K.pressure(t(734),'F',c.clone().addScaledVector(d,7),d,52,.26);
  K.seal(n(728),n(742),'F',a0.clone().addScaledVector(d,-.6),d,7,{glow:.6,draw:.05,spin:2.4,end:.6});
  F.flash(t(728)+.02,.22,C.white,.36);shine(t(728),1.5,c,150,C.white,3);F.puffs(t(733),V(c.x,c.y,FL),5,2.0,13,1.8,.3);F.debris(t(733),V(c.x,c.y,FL+.6),V(d.x,d.y,.6).normalize(),20,44,.9,.7,FL,clear);
  if(g){const nn=g.n.dot(d)>0?g.n.clone().negate():g.n.clone();site('crush',t(735),e,nn,d,8,{deep:7,big:1});K.impactR(n(736),'F',e.clone().addScaledVector(nn,1),nn,34,.34);F.debris(t(736),e.clone().addScaledVector(nn,2),nn,22,46,1.9,.8,-1e3,clear)}}
 // ---- 7. MIST OF DUST: she comes apart from the edges to the heart, the wind takes it -----------------------------------------------
 {const W=V(1.0,.52,.60),swirl=(p,a)=>V(Math.sin(p.y*.55+a*1.3)+.5*Math.sin(p.z*.9-a*1.7),Math.cos(p.x*.5-a*1.1)+.5*Math.sin(p.z*.7+a),.6*Math.sin((p.x+p.y)*.45+a*1.5));
  DUST.forEach((d,i)=>{const p=V(d[1],d[2],d[3]),o=V(d[4],d[5],d[6]),lf=i%4?rnd(2.4,4.6):rnd(5,8),s=rnd(.045,.12)*(i%9?1:1.6),ax=unit(),w=rnd(-4,4),q0=new Q().setFromUnitVectors(UP,unit()),col=ROSE[i%4].clone().lerp(C.white,rnd(0,.3)),k1=rnd(1.4,4.2),k2=rnd(.5,1.4);
   add(t(d[0]),lf,(u,a)=>{const e=(1-Math.exp(-1.5*a))/1.5,q=p.clone().addScaledVector(o,.55*e).addScaledVector(W,k1*a*(.35+.65*clamp(a/1.5))).addScaledVector(swirl(p,a),k2*Math.min(a,2.4)*.62),z=s*clamp(a*9)*(1-sm(.5,1,u));put('SPK','petal',q,q0.clone().premultiply(new Q().setFromAxisAngle(ax,w*a)),z,z*1.1,z*1.5,col)})});
  for(let g=0;g<2;g++)DUST.forEach((d,i)=>{if(g&&i%3==0)return;const p=V(d[1],d[2],d[3]).add(unit().multiplyScalar(g?.75:.35)),o=V(d[4],d[5],d[6]),lf=i%3?rnd(2.2,5):rnd(5,8),s=rnd(.03,.085),q0=new Q().setFromUnitVectors(UP,unit()),col=ROSE[i%3].clone().lerp(C.white,rnd(.1,.5)),k1=rnd(1.8,5.4),k2=rnd(.8,2.0);
   add(t(d[0])+rnd(0,.25),lf,(u,a)=>{const e=(1-Math.exp(-1.5*a))/1.5,q=p.clone().addScaledVector(o,.9*e).addScaledVector(W,k1*a*(.35+.65*clamp(a/1.5))).addScaledVector(swirl(p,a+.7),k2*Math.min(a,2.6)*.62),z=s*clamp(a*9)*(1-sm(.4,1,u));put('SPK','glass',q,q0,z,z,z*1.4,col,.75)})});
  shine(t(742),4.2,()=>at('B','chestB'),20,ROSE[0],1.1);
  // her staff falls and stays standing in the floor
  const p=V(-47.6,11.9,FL);F.puffs(t(777),p,8,1.8,3,1.4,1.0);F.debris(t(777),p.clone().add(V(0,0,.4)),UP,8,13,.45,.8,FL);K.pressure(t(777),'B',p.clone().add(V(0,0,.3)),UP,9,.35);site('crush',t(777),p,UP,V(0,0,-1),1.3,{deep:1})}
}
