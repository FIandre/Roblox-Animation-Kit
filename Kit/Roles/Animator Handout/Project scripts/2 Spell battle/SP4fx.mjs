// made by swap4.py from SP3fx.mjs: the same spells, femme's leave the tip of her staff (castB) and not her palm
// SP3fx.mjs : spells of the whole-map version. Times in beats, like Build/SP3.py. Every hit on stone is a site for Build/breakmap.py.
import {kit} from '/kit.mjs';
import {spells} from '/kitspells.mjs';
export function play(X){
 const {S,now,basis,frame,V,UP,P,N,clk,at,F,rnd,unit,ground,C,perf,shine,add}=X,K=spells(X),{A,c,BT,eye}=K;
 const FL=45.2,below=(p,t)=>{const h=ground(V(p.x,p.y,Math.max(p.z,8)),V(0,0,-1),170,t);return h?h.p:V(p.x,p.y,1.25)},pos=(w,n)=>P[w][A(n)].clone(),cl=i=>Math.min(N-1,Math.max(0,i)),foe=w=>w==='F'?'B':'F';
 const vel=(w,n)=>{const i=A(n),d=P[w][cl(i+3)].clone().sub(P[w][i]);return d.length()<.2?UP.clone():d.normalize()};
 const tip=()=>V(...perf.frames[frame()].top),hand=()=>V(...perf.frames[frame()].castB),tipAt=n=>V(...perf.frames[A(n)].top),handAt=n=>V(...perf.frames[A(n)].castB),palmAt=n=>V(...perf.frames[A(n)].hands[1]);
 const to=(w,n)=>pos(foe(w),n).sub(pos(w,n)).normalize(),toNow=w=>now(foe(w)).clone().sub(now(w)).normalize();
 // where stone breaks: read by Build/breakset.py, which lets the blocks fall
 const sites=globalThis.sites=[],site=(kind,t,p,n,d,rad,o={})=>sites.push({kind,t,p:p.toArray(),n:n.toArray(),d:d.toArray(),rad,...o});
 F.noRibbon('F',0,99);F.noRibbon('B',0,99);
 const INK={F:{lo:[.012,.030,.13],hi:[.15,.34,.82]},B:{lo:[.05,.008,.03],hi:[.86,.17,.38]},V:{lo:[.022,.008,.07],hi:[.40,.20,.92]}};
 const ink=(n,order,col='F',th=.24)=>kit.inks.push({f:A(n),order,th,...INK[col]});
 // every take-off tears the air open behind the fighter
 for(const [w,n,z] of [['B',8.05,14],['F',8.75,11],['B',11.05,12],['F',12.65,11],['B',14.05,12],['F',15.85,10],['B',17.05,12],['B',22.55,7],['B',23.55,7],['B',26.55,13],['B',27.35,11],['F',29.05,16],['B',29.15,11],['B',35.03,12],['B',36.03,11],['B',37.03,11],['B',37.8,10],['B',38.55,11],['B',39.15,10],['B',63.88,13],['B',66.48,15],['B',67.23,12],['B',68.33,12],['F',70.65,16],['B',70.08,13],['F',72.95,12],['B',74.18,15],['F',75.15,12],['B',77.1,12],['B',81.85,12],['F',88.85,13],['B',88.85,13]])K.pressure(c(n),w,pos(w,n),vel(w,n),z,.3);
 // where a missed shot lands: broken stone, a little dust
 const land=(w,a,b,t,z)=>{const d=b.clone().sub(a).normalize(),h=ground(a.clone().addScaledVector(d,4),d,280,t);if(!h)return a.clone().addScaledVector(d,190);const n=h.n.dot(d)>0?h.n.negate():h.n.clone();site('shot',t,h.p,n,d,Math.max(3.6,z*.42));K.impact(t,w,h.p.clone().addScaledVector(n,.4),n,z,.28);F.puffs(t+.05,h.p,5,4.2,4.4,3.4,1.0);F.debris(t+.02,h.p.clone().addScaledVector(n,1),n,7,34,1.1,.8,n.z>.6?h.p.z:-1e3);return h.p};
 // a beam that goes through everything on its way: a hole at every face
 const pierce=(w,a,b,t,rad,most=8)=>{const d=b.clone().sub(a).normalize(),L=b.distanceTo(a);let q=a.clone().addScaledVector(d,5),run=5,k=0;while(k<most){const h=ground(q,d,L-run-6);if(!h)break;const n=h.n.dot(d)>0?h.n.negate():h.n.clone(),tt=t+(run+h.d)/2600;site('shot',tt,h.p,n,d,rad);K.impact(tt,w,h.p.clone().addScaledVector(n,.4),n,rad*3,.28);F.puffs(tt+.05,h.p,5,3.6,4,3,1);F.debris(tt+.02,h.p.clone().addScaledVector(n,1),n,8,36,1.2,.8,-1e3);run+=h.d+4;q=h.p.clone().addScaledVector(d,4);k++}return k};
 const camAt=n=>{const m=X.tall.frames[A(n)].cam;return V(m[12],m[13],m[14])},nb=()=>X.T[frame()]/BT;
 const miss=(w,n,a,k=0,near=5.5,far=8.5)=>{const f=pos(w,n),i=A(n),d=f.clone().sub(a).normalize(),v=f.clone().sub(camAt(n)).normalize(),s=V().crossVectors(d,v);if(s.length()<.2)s.copy(basis(d)[0]);s.normalize();const m=P[w][cl(i+3)].clone().sub(P[w][cl(i-2)]).dot(s);return f.addScaledVector(s,(Math.abs(m)>.6?-Math.sign(m):k%2?1:-1)*rnd(near,far)).addScaledVector(v,rnd(-2,2))};
 const shot=(w,n,from,aim,wd,{live=null,end=null,stop=false,hold=.11,name=w+'_Zoltraak',z=11,seed=rnd(0,6),burst=true,...o}={})=>{const t=c(n);let e=aim.clone();if(!stop)e=land(w,from,aim,t+.06,z);else if(burst)K.impact(t+.05,w,e,from.clone().sub(aim).normalize(),z,.24);K.ray(t,name,live||from,end||e,wd,{hold,seed,...o});return{t:t+.05,p:e}};
 // ---- 1. MANA: femme folds hers away in petals, Frieren lets a little of hers out ------------------------------------
 K.veil(.1,4.6,'B',1.15,{burst:.5});
 K.mana(1.4,8.5,'F',1.25);K.pressure(c(1.5),'F',pos('F',1.5).add(V(0,0,-3)),UP,22,.45);K.seal(1.6,8.2,'F',()=>now('F').clone().add(V(0,0,-3.5)),UP,14,{draw:.5});
 // ---- 2. FIVE-SEAL VOLLEY: faster and faster; Frieren covers only the spot that is hit -----------------------------------
 {const shots=[],G=[[9.1,11.95,[]],[12.35,14.7,[]],[14.95,17.5,[]],[17.75,19.95,[]]],order=[1,3,5,2,4];let i=0;
  for(let n=9.0,gap=.62;n<19.1;i++,n+=gap,gap=Math.max(.19,gap*.94)){const e=order[i%5],m=K.muzzle(e,n),f=pos('F',n+.1),d=f.clone().sub(m).normalize(),g=G.find(q=>n>q[0]+.15&&n<q[1]-.1),[x,y]=basis(d);shots.push({i:e,t:c(n)});
   if(g&&i%5!==1&&i%5!==3){const h=f.clone().addScaledVector(to('F',n+.1),4.5).addScaledVector(x,rnd(-1.6,1.6)).addScaledVector(y,rnd(-1.4,1.4)),r=shot('B',n,m,h,1.5,{stop:true,z:6.5,hold:.09,live:()=>K.muzzle(e,nb())});g[2].push(r.t)}
   else shot('B',n,m,miss('F',n+.1,m,i),1.5,{hold:.09,z:10,live:()=>K.muzzle(e,nb())})}
  K.volley(8.5,20.3,shots);
  for(const [a,b,h] of G)K.ward(a,b,'F',()=>toNow('F'),b>19?12:8.6,{R:4.5,hits:b>19?[...h,c(19.6)]:h,brk:b>19});
  const d=to('B',19.6),a=pos('B',19.6).addScaledVector(d,5);K.seal(18.9,20.4,'B',()=>now('B').clone().addScaledVector(toNow('B'),5),()=>toNow('B'),12);K.ray(c(19.55),'B_Zoltraak',()=>now('B').clone().addScaledVector(toNow('B'),5),()=>now('F').clone().addScaledVector(toNow('F'),4.2),3.4,{hold:.17,fade:.2});K.impact(c(19.62),'B',pos('F',19.62).addScaledVector(d,-4.5),d.clone().negate(),13,.24);
  const w=pos('F',19.95).addScaledVector(d,-4.4);K.shatterR(19.95,'F',w,d,12,.9);K.impactR(19.95,'B',w,d,20,.42);K.pressure(c(19.95),'B',w,d,20,.35)}
 // ---- 3. FRIEREN'S ZOLTRAAK: femme steps aside just enough, then stops the bent one without looking ----------------------
 for(const [n,s] of [[21.75,1],[22.75,-1]]){const e=n+.72,tn=e+.1,o=()=>tip().addScaledVector(toNow('F'),1.2);K.seal(n,e+.45,'F',o,()=>toNow('F'),11,{spin:s*1.4,draw:.2,hole:2.6});K.charge(n+.05,e,'F',()=>o().addScaledVector(toNow('F'),1.6),1.5,{far:2.4});const a=tipAt(e).addScaledVector(to('F',e),1.4),q=pos('B',e+.1),y=V().crossVectors(q.clone().sub(a),UP).normalize();shot('F',e,a,miss('B',e+.1,a,s>0?1:0,4.6,5.4),.95,{hold:.2,fade:.2,z:16,live:()=>tip().addScaledVector(toNow('F'),1.4)})}
 {const n=24.66,b=pos('B',24.95),a=pos('F',24.3).add(V(5,3,5)),d=b.clone().sub(a).normalize(),x=V().crossVectors(d,UP).normalize(),side=x.clone().multiplyScalar(1).addScaledVector(UP,.35).normalize(),inn=d.clone().multiplyScalar(.36).addScaledVector(side,-.93).normalize(),e=b.clone().addScaledVector(inn,-3.9);
  K.seal(23.9,25.5,'F',a,d.clone().addScaledVector(side,.8),9,{draw:.22});K.charge(24,n,'F',()=>a.clone(),2,{far:1.6});K.ray(c(n),'F_Return',a,e,1.05,{hold:.24,fade:.24,side});K.ward(24.75,26.2,'B',inn.clone().negate(),8,{R:3.7,hits:[c(24.92),c(25.1),c(25.25)]});K.impact(c(24.9),'F',e,inn.clone().negate(),12,.3);K.impact(c(25.15),'F',e,inn.clone().negate(),9,.26)}
 for(const [n,k] of [[27.0,0],[27.7,1],[28.1,0]]){const o=palmAt(n),lh=()=>hand().addScaledVector(toNow('B'),1);K.seal(n-.35,n+.5,'B',lh,()=>toNow('B'),5.5,{draw:.12});shot('B',n,o,miss('F',n+.1,o,k,4.6,7),1.5,{hold:.1,live:lh})}
 // ---- 4. JUDRADJIM ------------------------------------------------------------------------------------------------------
 F.dim(c(30.4),c(42.5),.55,.8,.9);
 K.seal(30.8,35.3,'F',()=>tip().addScaledVector(toNow('F'),-1.5),()=>eye().sub(tip()).multiplyScalar(1),13,{draw:.7,spin:.8});K.charge(31,34.97,'F',()=>{const q=tip();return q.addScaledVector(q.clone().sub(eye()).normalize(),1.7)},3.4,{far:3.2});
 for(let n=31.5;n<34.8;n+=.21){const t=c(n),d=unit();if(d.z<-.2)d.z*=-1;const v=tipAt(n).sub(camAt(n)).normalize();d.addScaledVector(v,-d.dot(v)*.9).normalize();K.bolt(t,tipAt(n),tipAt(n).addScaledVector(d,rnd(5,10)),.30+.12*(n-31.5)/3.3,.13,true)}
 K.impact(c(34.97),'F',tipAt(35),eye?V(0,1,.2):UP,15,.3);
 // the bolt leaves the staff to the side, never down over her own body
 const beside=(a,e,n)=>{const v=a.clone().sub(camAt(n)).normalize(),s=V().crossVectors(v,UP).normalize(),k=e.clone().sub(a).dot(s);return a.clone().addScaledVector(s,(k<0?-1:1)*4.2).add(V(0,0,-.6))};
 for(const n of [35.3,36.05,36.7,37.3,37.9,38.55,39.1]){const q=pos('B',n-.32).add(V(rnd(-5,5),rnd(-5,5),0)),e=below(q,c(n)),a=tipAt(n),t=c(n),a2=beside(a,e,n);K.bolt(t,a,a2,.4,.3,true);K.bolt(t,a2,e,1.15,.32);site('bolt',t+.03,e,UP,e.clone().sub(a).normalize(),8.2,{deep:6.5});K.impact(t+.03,'F',e.clone().add(V(0,0,.5)),UP,24,.34);K.pressure(t+.05,'F',e.clone().add(V(0,0,1)),UP,26,.34);F.puffs(t+.05,e,11,5.4,8,5,1.1);F.debris(t+.02,e.clone().add(V(0,0,1)),UP,16,48,1.6,.8,e.z)}
 {const p=pos('B',40),a=tipAt(39.9),d=p.clone().sub(a).normalize(),w=p.clone().addScaledVector(d,-4);K.ward(39.35,40,'B',()=>toNow('B'),8.6,{R:4,hits:[c(39.85)],brk:true});{const a2=beside(a,w,39.9);K.bolt(c(39.82),a,a2,.5,.42,true);K.bolt(c(39.82),a2,w,1.0,.42);K.bolt(c(39.84),a2,w,.62,.36,true);K.bolt(c(39.9),a2,w,.5,.32,true)}K.shatterR(40,'B',w,d,9,.95,1.15);K.impactR(40,'F',w,d.clone().negate(),24,.5);K.pressure(c(40)+.02,'F',w,d,24,.36);ink(40,['w','w','b','b','c'],'V')}
 const crash=(w,n,e,rad)=>{const p=pos(w,n);p.z-=2.7;const FL=p.z;site('fall',c(n),p,UP,V(0,0,-1),rad);F.puffs(c(n)-.03,p.clone().add(V(0,0,.4)),22,rad*.34,rad*1.7,rad*.2,1.0);F.debris(c(n),p.clone().add(V(0,0,1)),UP,18,rad*6,rad*.15,.9,FL);K.impactR(n,w,p.clone().add(V(0,0,.7)),UP,rad*2.6,.42);K.pressure(c(n)-.01,w,p.clone().add(V(0,0,1)),UP,rad*3,.4);F.skid(w,A(n)+1,A(e),FL)};
 crash('B',41.8,43.2,8.5);
 // ---- 5. HIDDEN MANA, SEARCH, LONG SHOT -----------------------------------------------------------------------------------
 K.veil(45.1,47.6,'B',1.5,{burst:1.3,at_:pos('B',45.3).add(V(0,0,.4))});K.veil(45.5,47.4,'B',1.0,{burst:.8});
 K.detect(46.9,'F',175,1.5,-1);K.detect(48.7,'F',175,1.5,-1);
 F.dim(c(50.4),c(57),.75,.6,.3);
 {const L=to('B',54),o=()=>hand().addScaledVector(L,1.2);K.seal(50.9,56.8,'B',()=>now('B').clone().addScaledVector(L,-2.6),L,11.5,{hole:2.4,draw:.8,spin:.7});K.seal(52.3,56.8,'B',()=>now('B').clone().addScaledVector(L,-3.6),L,17,{hole:2.6,draw:.9,spin:-.45});K.seal(53.6,57,'B',o,L,5,{draw:.4,spin:1.6});K.charge(51.2,56.2,'B',o,2.3,{far:3.4});
  const a=handAt(56.25).addScaledVector(L,1.2),f=pos('F',56.95),d=f.clone().sub(a).normalize(),e=f.clone().addScaledVector(d,-4.6),t=c(56.25);pierce('B',a,e,t,5.2);K.ray(t,'B_Longshot',a,e,1.7,{hold:c(57)-t+.08,fade:.26,grow:.10,muzzle:.7,core:.6});K.impact(t,'B',a,d,9,.24);
  K.ward(55.95,57,'F',()=>toNow('F'),13.5,{R:4.6,hits:[t+.10,t+.2,t+.3],brk:true});for(const q of [.09,.17,.25])K.impact(t+q,'B',e,d.clone().negate(),12+q*20,.2);
  K.shatterR(57,'F',e,d,14,1.05,1.3);K.impactR(57,'B',e,d,30,.55);K.pressure(c(57)+.02,'B',e,d,26,.4);ink(57,['k','k','b','b','b','c'],'B')}
 crash('F',59,60.6,8.5);
 // ---- 6. THE GOLEM (owner's drawing) builds itself while Frieren sits in her closed guard -------------------------------------
 const GO=globalThis.golem,gp=(i,n)=>GO.at(i,A(n)),part={waist:2,body:3,head:4,armR:5,armL:6},gv=(k,n,v)=>GO.part(part[k],A(n),v.map(x=>x*.62)),gsite=(kind,k)=>GO.J.sites.filter(q=>q.kind===kind)[k];
 if(GO){for(const q of GO.J.sites)sites.push(q.kind==='punch'?{...q,rad:14.5,deep:10}:q.kind==='slam'?{...q,rad:9.6,deep:3.4}:q);
  const G=V(...GO.J.seal).add(V(0,0,.25));K.seal(61.0,65.2,'F',G,UP,30,{draw:.9,spin:.5,end:.5});K.seal(61.5,64.9,'F',G.clone().add(V(0,0,.12)),UP,18,{draw:.7,spin:-.9,end:.4});K.pressure(c(61.35),'F',G.clone().add(V(0,0,.6)),UP,26,.5);
  for(let n=61.5;n<64;n+=.36){const a=rnd(0,6.28),q=G.clone().add(V(Math.cos(a)*rnd(5,12),Math.sin(a)*Math.min(8,rnd(4,10)),.4));F.puffs(c(n),q,3,3,2.6,5,1.0)}
  shine(c(61.2),c(65)-c(61.2),()=>G.clone().add(V(0,-6,9)),44,S.F.light,1.7);K.impact(c(64.02),'F',gv('head',64.05,[0,7.5,4]),V(.2,-1,.15),9,.26);
  // heavy steps
  for(const [t,x,y] of GO.J.steps){const p=V(x,y,FL+.4);F.puffs(t,p,7,3.4,4.6,1.6,1);F.debris(t,p,UP,5,20,.7,.9,FL);K.impact(t+.01,'F',p.clone().add(V(0,0,.2)),UP,9,.22)}}
 {const shots=[],hits=[],order=[1,4,2,5,3],chips=GO?GO.J.chips:[];let i=0;for(let n=62.5,gap=.34;n<66.35;i++,n+=gap,gap=Math.max(.155,gap*.965)){const e=order[i%5],m=K.muzzle(e,n);shots.push({i:e,t:c(n)});const lm=()=>K.muzzle(e,nb());
    if(n<64.45){const f=pos('F',n).add(V(rnd(-1.8,1.8),rnd(-1.8,1.8),rnd(-.5,2.4))),d=f.clone().sub(m).normalize();if(i%6===4){shot('B',n,m,miss('F',n+.1,m,i,7.5,11),1.5,{hold:.09,live:lm});continue}
     const o=m.clone().sub(pos('F',n)),b=o.dot(d),q=b*b-o.lengthSq()+5.3*5.3,h=q>0?m.clone().addScaledVector(d,-b-Math.sqrt(q)):pos('F',n).addScaledVector(d,-5.3),nr=h.clone().sub(pos('F',n)).normalize();K.ray(c(n),'B_Zoltraak',lm,h,1.5,{hold:.09,seed:i});K.impact(c(n)+.05,'B',h.addScaledVector(nr,.2),nr,7.5,.24);hits.push([c(n)+.05,nr])}
    else{const q=chips.find(x=>!x.u&&x[0]>c(n)-.08&&x[0]<c(n)+.12);if(q)q.u=1;const h=q?gp(q[1],n+.1):i%2?gv('armL',n+.1,[rnd(-1.5,1.5),2.5,-rnd(6,24)]):gv('body',n+.1,[rnd(-7,7),6,rnd(1,11)]),d=h.clone().sub(m).normalize();h.copy(GO.hit(m,d,A(n+.05))||h);shot('B',n,m,h.addScaledVector(d,-.3),1.5,{stop:true,z:q?11:8,hold:.09,live:lm});F.debris(c(n)+.05,h,d.clone().negate(),q?6:3,26,.55,.8,FL);F.puffs(c(n)+.06,h,2,2.2,1.6,2,.6)}}
  K.volley(62.0,66.6,shots);K.shell(61.7,65.15,'F',5.1,{hits});K.pressure(c(61.75),'F',pos('F',62).add(V(0,0,-1.8)),UP,14,.4)}
 if(GO){// both fists into the yard, femme slips past them
  const p=V(...GO.J.slam),t=c(67.45);K.impactR(67.45,'F',p.clone().add(V(0,0,.8)),UP,34,.5);K.pressure(t+.03,'F',p.clone().add(V(0,0,1.2)),UP,46,.55);K.pressure(t+.12,'F',p.clone().add(V(0,0,2.2)),UP,30,.5);F.puffs(t+.03,p.clone().add(V(-1,3,.8)),22,3.6,15,3,1.05);F.debris(t,p.clone().add(V(0,0,1)),UP,22,56,1.5,.9,FL);shine(t,.5,p.clone().add(V(0,-4,5)),44,S.F.light,2.2)}
 for(const [n,k,v] of [[68.05,'body',[4,-4,8]],[68.62,'head',[0,-2,8]],[69.12,'body',[-5,-4,9]],[69.55,'armR',[2,0,-5]]]){if(!GO)break;const o=handAt(n),h=gv(k,n+.1,v),d=h.clone().sub(o).normalize(),lh=()=>hand().addScaledVector(h.clone().sub(hand()).normalize(),1);h.copy(GO.hit(o,d,A(n+.05))||h);K.seal(n-.35,n+.5,'B',lh,()=>h.clone().sub(hand()).normalize(),6,{draw:.12});shot('B',n,o,h,1.7,{stop:true,z:11,hold:.1,live:lh});F.debris(c(n)+.05,h,d.negate(),6,26,.6,.8,FL);F.puffs(c(n)+.05,h,3,2.4,2,2,.7)}
 // ---- 7. FIVE BEAMS AT ONCE drive her into the golem's reach -------------------------------------------------------------------
 {const L=()=>toNow('F'),fan=[[0,5.4],[-6.2,2.6],[6.2,2.6],[-9.6,-1.4],[9.6,-1.4]],o=(k,p,l)=>{const [x,y]=basis(l);return p.clone().addScaledVector(l,2.4-Math.abs(fan[k][0])*.12).addScaledVector(x,fan[k][0]).addScaledVector(y,fan[k][1]+1.6)};
  fan.forEach((_,k)=>{K.seal(68.5+k*.2,70.75,'F',()=>o(k,now('F'),L()),L,k?6.6:8.4,{spin:k%2?1.5:-1.5,draw:.22});K.charge(68.8+k*.18,69.98,'F',()=>o(k,now('F'),L()).addScaledVector(L(),.8),1.7,{far:k?0:2.2});
   const n=70,f=o(k,pos('F',n),to('F',n)),t=pos('B',n).add(k?V(...[[-6,3,4],[5,-4,5],[-7,-4,-5],[7,4,-4]][k-1]):V(0,0,7));shot('F',n,f.addScaledVector(to('F',n),.8),t,k?.8:1.1,{hold:.2,fade:.2,z:16,seed:k,live:()=>o(k,now('F'),L()).addScaledVector(L(),.8)})});
  K.pressure(c(70),'F',pos('F',70).add(V(0,0,1)),to('F',70),26,.34);K.impactR(70,'F',pos('F',70).addScaledVector(to('F',70),3).add(V(0,0,2)),to('F',70),17,.34);ink(70,['k','b','c'],'F')}
 if(GO){// backhand: her ward breaks, she goes through the face of the tower
  const e=pos('B',71.2),d=pos('B',71.6).sub(e).normalize(),w=e.clone().addScaledVector(d,-3.2);K.ward(70.72,71.2,'B',()=>d.clone().negate(),8.6,{R:3.6,hits:[c(71.12)],brk:true});K.shatterR(71.2,'B',w,d,9.5,.95,1.2);K.impactR(71.2,'F',w,d,24,.46);K.pressure(c(71.2)+.03,'F',w,d,26,.4);F.debris(c(71.2),w,d,8,40,.7,.7,FL);
  const h=pos('B',71.7),t=c(71.7),p=V(-87,h.y,h.z),n=V(1,0,0);site('crush',t,p,n,d,11,{deep:8});K.impact(t+.01,'B',p.clone().add(V(.6,0,0)),n,24,.4);K.pressure(t+.03,'B',p.clone().add(V(1,0,0)),n,22,.4);F.puffs(t+.04,p.clone().add(V(0,0,-2)),9,2.7,8.5,1.5,.95);F.debris(t+.02,p.clone().add(V(1,0,0)),n,18,38,1.5,.9,-1e3);
  // the fist follows; she is gone a moment before
  const q=V(...GO.J.punch),u=c(74.5);K.impactR(74.5,'F',q.clone().add(V(.8,0,0)),n,34,.5);K.pressure(u+.03,'F',q.clone().add(V(1.5,0,0)),n,32,.45);F.puffs(u+.04,q.clone().add(V(1.5,0,0)),22,6.5,9,3,1.7);F.debris(u+.02,q.clone().add(V(1.5,0,0)),n,24,46,1.8,.9,-1e3);for(let k=0;k<5;k++)F.puffs(u+.35+k*.16,V(-83,q.y+rnd(-6,6),FL+1),4,4.6,6,3,1.4);
  // the long shot right through its chest
  const H=V(...GO.J.heart),L=V(...GO.J.beam),o=()=>V(...perf.frames[frame()].hands[1]).addScaledVector(L,1.4);F.dim(c(75.2),c(77.2),.35,.6,.3);
  K.seal(74.95,77.5,'B',()=>now('B').clone().addScaledVector(L,3.4),L,9.5,{hole:2.4,draw:.5,spin:.9});K.seal(75.5,77.5,'B',()=>now('B').clone().addScaledVector(L,4.8),L,13,{hole:2.6,draw:.5,spin:-.6});K.seal(75.9,77.45,'B',o,L,5,{draw:.3,spin:2});K.charge(75.1,76.93,'B',o,2.5,{far:3.6});
  const a=palmAt(76.95).addScaledVector(L,1.4),t0=c(76.95),e2=land('B',H.clone().addScaledVector(L,9),H.clone().addScaledVector(L,40),t0+.12,12);K.ray(t0,'B_Longshot',a,e2,1.25,{hold:.30,fade:.26,grow:.07,muzzle:.8,core:.6});K.impact(t0+.01,'B',a,L,9,.24);
  K.impactR(77,'B',H.clone().addScaledVector(L,-5),L.clone().negate(),30,.5);K.impactR(77,'B',H.clone().addScaledVector(L,5),L,34,.55);K.pressure(c(77)+.03,'B',H.clone().addScaledVector(L,5),L,34,.45);F.debris(c(77),H.clone().addScaledVector(L,5),L,16,60,.8,.6,FL);F.puffs(c(77)+.05,H,14,4,9,3,1.2);ink(77,['w','w','b','b','c','c'],'B');shine(c(77),.5,H,60,S.B.light,2.6);
  const f=V(H.x,H.y,FL+1);for(let k=0;k<7;k++)F.puffs(c(77)+.45+k*.12,f.clone().add(V(rnd(-9,9),rnd(-8,8),0)),4,4.6,6,2.4,1.5)}
 for(const [n,x] of [[74.42,0],[75.4,1]]){const a=tipAt(n).addScaledVector(to('F',n),1.4);K.seal(n-.45,n+.4,'F',()=>tip().addScaledVector(toNow('F'),1.2),()=>toNow('F'),7.5,{draw:.16,spin:1.8});shot('F',n,a,miss('B',n+.1,a,x,5,7),.85,{hold:.14,fade:.18,z:15,live:()=>tip().addScaledVector(toNow('F'),1.4)})}
 // ---- 8. VOLLZANBEL: femme flies through it inside her closed guard -----------------------------------------------------------
 F.dim(c(79.6),c(87),.72,.4,.8);
 {const o=()=>tip().addScaledVector(toNow('F'),1.6),R=4.6;K.seal(78.6,86.4,'F',()=>now('F').clone().addScaledVector(toNow('F'),-2.6),()=>toNow('F'),14,{hole:1.8,draw:.3,spin:1.2});K.seal(79,86.3,'F',o,()=>toNow('F'),4.6,{draw:.2,spin:2});K.charge(78.8,80,'F',o,3.2,{far:2.6});K.impact(c(80),'F',tipAt(80),to('F',80),16,.3);
  const t=c(80),T1=c(83.45),L=c(86.3)-t,LAG=.075,track=[];
  // the ploughed line: where the fire meets stone behind her
  for(let q=t+.06;q<T1+.10;q+=.05){const n=nOf(q),a=tipAt(n).addScaledVector(to('F',n),1.6),b=below(pos('B',nOf(Math.max(t+.02,q-LAG)))),d=b.clone().sub(a).normalize(),h=ground(a.clone().addScaledVector(d,6),d,420);if(!h)continue;const nr=h.n.dot(d)>0?h.n.negate():h.n.clone();track.push({t:q,p:h.p.clone(),n:nr});
   site('crush',q+.05,h.p,nr,d,7.4,{deep:5.5});if(track.length%2)F.debris(q+.06,h.p.clone().addScaledVector(nr,1),nr.clone().add(UP),7,44,1.7,.8,-1e3);F.puffs(q+.09,h.p,5,5.4,6,5,1.5);K.impact(q+.05,'F',h.p.clone().addScaledVector(nr,.5),nr,17,.26)}
  const onTrack=x=>{let i=track.findIndex(k=>k.t>x);if(i<0)return track.at(-1);if(!i)return track[0];const u=track[i-1],v=track[i],k=(x-u.t)/(v.t-u.t);return u.p.distanceTo(v.p)>70?(k<.5?u:v):{p:u.p.clone().lerp(v.p,k),n:u.n.clone().lerp(v.n,k).normalize()}};
  add(t,L,(u,age)=>{const a=o(),x=t+age;if(x<T1){const k=onTrack(x),d=k.p.clone().sub(a).normalize();K.dFire(a,k.p,1.25,age,L-age);K.dSplash(k.p.clone().addScaledVector(d,-1),k.n,9,1.15,age,8);return}
   const b=now('B').clone(),d=b.clone().sub(a),l=d.length();d.normalize();const e=b.clone().addScaledVector(d,-Math.min(R*.92,l*.5)),w=.62+.55*Math.min(1,l/55);K.dFire(a,e,w,age,L-age);K.dSplash(e,d.clone().negate(),R*1.55,w*.62,age,6)});
  // the ploughed line keeps burning for a moment
  track.forEach((k,i)=>{if(i%4===0){const z=rnd(3.4,5.2);add(k.t+.12,1.15,(u,age)=>K.dSplash(k.p,k.n,z*(1-.5*u),.62*(1-u),age+i,3));shine(k.t+.05,1.3,k.p.clone().addScaledVector(k.n,3),34,S.fire.light,2.0)}});
  shine(t,L*1.8,()=>tip(),36,S.fire.light,2.4);shine(t+.1,T1-t,()=>{const k=onTrack(clk[frame()]);return k.p.clone().addScaledVector(k.n,6)},72,S.fire.light,3);shine(T1,c(86.3)-T1,()=>now('B').clone().addScaledVector(toNow('B'),5),40,S.fire.light,2.8);K.shell(83.1,86.3,'B',R);for(let n=83.6;n<86;n+=.55){const h=()=>0;K.pressure(c(n),'B',pos('B',n).addScaledVector(to('B',n),4),to('B',n),8,.22)}
  const f=pos('F',86.4),b=pos('B',86.4),d=f.clone().sub(b).normalize(),m=f.clone().addScaledVector(d,-3.4);K.seal(85.7,86.9,'B',()=>now('B').clone().addScaledVector(toNow('B'),2.6),()=>toNow('B'),8,{draw:.14,spin:2});K.ward(85.9,86.4,'F',()=>toNow('F'),9,{R:3.4,hits:[c(86.3)],brk:true});K.ray(c(86.33),'B_Zoltraak',()=>now('B').clone().addScaledVector(toNow('B'),2.2),m,3.2,{hold:.16,fade:.12});K.ray(c(86.4),'B_Zoltraak',m,m.clone().addScaledVector(d,120),2.6,{hold:.06,fade:.16});
  K.shatterR(86.4,'F',m,d,10,.95,1.2);K.impactR(86.4,'B',m,d,24,.5);K.pressure(c(86.42),'B',m,d,24,.38);ink(86.4,['w','b','b','c'],'B')}
 // ---- 9. CLIMB: shot against shot until the two guards meet --------------------------------------------------------------------
 {let i=0;const hitF=[],hitB=[];for(let n=89.5,gap=.52;n<95.3;i++,n+=gap,gap=Math.max(.2,gap*.92)){const w=i%2?'F':'B',o=foe(w),stop=i%4<2,a=w==='F'?tipAt(n):handAt(n),q=pos(o,n+.07),d=q.clone().sub(a).normalize(),lv=()=>(w==='F'?tip():hand()).addScaledVector(toNow(w),1);K.seal(n-.35,n+.4,w,lv,()=>toNow(w),w==='F'?6:5,{draw:.1,spin:2});
    if(stop){shot(w,n,a,q.addScaledVector(to(o,n+.07),4.1),1.4,{stop:true,z:8.5,hold:.07,fade:.13,live:lv,end:()=>now(o).clone().addScaledVector(toNow(o),4.1)});(o==='F'?hitF:hitB).push(c(n)+.05)}else shot(w,n,a,miss(o,n+.07,a,i>>2,4.6,6.5),1.4,{hold:.07,fade:.13,live:lv,z:15})}
  for(const [w,h] of [['F',hitF],['B',hitB]])for(const t of h)K.ward(nOf(t-.10),nOf(t+.26),w,()=>toNow(w),7.4,{R:4,hits:[t]});
  K.ward(95.0,96.4,'F',()=>toNow('F'),10.5,{R:3.7,hits:[],brk:true});K.ward(95.0,96.4,'B',()=>toNow('B'),8.6,{R:3.7,hits:[],brk:true});
  const f=pos('F',96.4),b=pos('B',96.4),m=f.clone().lerp(b,.5),d=b.clone().sub(f).normalize();K.impactR(96.4,'F',m,d.clone().negate(),38,.55);K.impactR(96.4,'B',m,d,38,.55);K.shatterR(96.4,'F',m.clone().addScaledVector(d,-.7),d.clone().negate(),10.5,.95,1.2);K.shatterR(96.4,'B',m.clone().addScaledVector(d,.7),d,8.6,.95,1.2);K.pressure(c(96.42),'F',m,d.clone().negate(),26,.4);K.pressure(c(96.42),'B',m,d,26,.4);ink(96.4,['k','k','b','c'],'F')}
 function nOf(t){let i=0;while(i<N-1&&clk[i]<t)i++;return X.T[i]/BT}
 // ---- 10. LAST CLASH ---------------------------------------------------------------------------------------------------------
 F.dim(c(103),c(118),.6,1,.8);K.mana(103.5,110.4,'F',1.6,{rate:1.25});K.veil(103.5,109.9,'B',1.25,{burst:.15});
 {const d=()=>toNow('F'),e=()=>toNow('B'),st=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},grow=z=>()=>z*(.7+.3*st(104,109.6,nb())),pull=z=>()=>z*(.62+.38*st(105.8,109.5,nb()))*(1-.8*st(109.5,110.2,nb()));
  K.seal(104,116.05,'F',()=>now('F').clone().addScaledVector(d(),-3),d,grow(15),{hole:1.9,draw:.8,spin:.9,end:.05});K.seal(105.8,110.25,'F',()=>now('F').clone().addScaledVector(d(),-4.4+4.4*st(109.5,110.2,nb())),d,pull(52),{hole:2.8,draw:.9,spin:-.5,end:.05});
  K.seal(104,116.05,'B',()=>now('B').clone().addScaledVector(e(),3.6),e,grow(14),{hole:2,draw:.8,spin:.9,end:.05});K.seal(105.8,110.25,'B',()=>now('B').clone().addScaledVector(e(),5.2-2.6*st(109.5,110.2,nb())),e,pull(46),{hole:2.8,draw:.9,spin:-.5,end:.05});
  const oF=()=>tip().addScaledVector(d(),1.2),oB=()=>V(...perf.frames[frame()].hands[1]).addScaledVector(e(),2.4);K.charge(104.2,110.1,'F',oF,3,{far:3});K.charge(104.2,110.1,'B',oB,3,{far:3});K.seal(109.6,116.05,'F',oF,d,4.4,{spin:2.4,draw:.15,end:.05});K.seal(109.6,116.05,'B',oB,e,4.4,{spin:2.4,draw:.15,end:.05});
  const t0=c(110.1),t1=c(116)+.012,L=t1-t0,mix=t=>{const n=(t-t0)/BT;return .5+.10*Math.sin(n*1.5)*Math.min(1,n/2)*(n<4.6?1:Math.max(0,1-(n-4.6)/1.2))};
  add(t0,L,(u,age)=>{const a=oF(),b=oB(),m=a.clone().lerp(b,mix(t0+age)),ab=b.clone().sub(a).normalize(),g=1+.35*u;K.dRay('F_Zoltraak',a,m,3.1*g,age,{hold:9,grow:.14,seed:1,muzzle:1.1});K.dRay('B_Longshot',b,m,1.9*g,age,{hold:9,grow:.09,seed:4,muzzle:.45,core:.55});
   for(const [w,o,s,x] of [['F',a,ab,0],['B',b,ab.clone().negate(),.5]]){const l=m.distanceTo(o);for(let j=0;j<2;j++){const v=K.fr(age*2.1+j*.5+x*.5);K.dPressure(w,o.clone().addScaledVector(s,l*(.15+.75*v)),s,17*g,.12+.7*v,j*2+Math.floor(age*2.1+j*.5+x*.5))}
     for(let j=0;j<2;j++){const v=K.fr(age*4.2+j*.5+x),r=Math.floor(age*4.2+j*.5+x);if(age>.08)K.dImpact(w,m,s.clone().negate(),(26+40*u*u)*(.85+.3*K.hash(r)),.1+.85*v,r*2.3)}}
   K.dCharge('F',m,(12+16*u*u)*(1+.08*Math.sin(age*41)),age,1);K.dCharge('B',m,(10+14*u*u)*(1+.08*Math.sin(age*37+1)),age*1.2,1)});
  shine(t0,L*3,()=>oF().lerp(oB(),mix(clk[frame()])),150,S.F.light,2.6);shine(t0,L*3,()=>oF().lerp(oB(),mix(clk[frame()])).add(V(0,0,-10)),120,S.B.light,2.0)}
 {const f=pos('F',116),b=pos('B',116),m=f.clone().lerp(b,.5),d=b.clone().sub(f).normalize(),nd=d.clone().negate(),t=c(116);ink(116,['k','k','b','b','b','b','c','c2'],'F');F.flash(t+.02,.2,C.white,.4);
  // one shock wave over the whole map (170 studs a second): the tops crumble everywhere, the large buildings get a deep bite on the side of the blast
  const SP=170,ONLY=[-272,-42,-6],TO=[242,246,112];sites.push({kind:'wave',t:t+.04,p:m.toArray(),n:[0,0,1],d:[0,0,-1],rad:60,lo:ONLY,hi:TO,share:.30,deep:6,map:1});
  for(const [x,y,z,rad] of [[-88,60,88,15],[-88,98,82,13],[-120,64,97,13],[-28,60,58,12],[-28,96,56,12],[10,75,64,13],[-52,82,58,11],[0,0,58,13],[-224,0,52,13],[112,0,62,13],[-60,2,48,9],[60,2,48,9],[-160,2,48,9],[-110,-6,60,10],[-114,228,40,12],[2,228,42,12],[60,146,46,13],[104,146,52,14],[142,146,46,12],[76,224,32,11],[64,58,20,9],[142,61,46,12],[208,62,36,11],[208,134,36,11],[-218,138,30,12],[-216,60,26,11],[-152,136,28,11]]){
   const w=V(x,y,z),d_=w.clone().sub(m).normalize(),h=ground(m.clone().addScaledVector(d_,4),d_,w.distanceTo(m)+50),p=h?h.p:w,nr=h?(h.n.dot(d_)>0?h.n.negate():h.n.clone()):d_.clone().negate(),tt=t+.06+p.distanceTo(m)/SP;site('crush',tt,p,nr,d_,rad,{deep:rad*.8,big:1});F.puffs(tt+.08,p.clone().addScaledVector(nr,2),10,7,11,4,1.9);F.debris(tt+.03,p.clone().addScaledVector(nr,2),nr.clone().add(V(0,0,.5)),7,52,2.6,.8,-1e3)}
  // dust front that runs outward over yard, roofs and street
  for(let R_=28;R_<290;R_+=26){const k=Math.round(5+R_/13);for(let j=0;j<k;j++){const a_=(j+rnd(0,.8))/k*6.283,q=V(m.x+Math.cos(a_)*R_,m.y+Math.sin(a_)*R_,120);if(q.x<-275||q.x>245||q.y<-45||q.y>250)continue;const g_=below(q);F.puffs(t+.08+Math.hypot(R_,m.z-g_.z)/SP,g_.clone().add(V(0,0,1)),2,6.5+R_*.012,5,3,1.7)}}
  K.impactR(116,'F',m,nd,120,.95);K.impactR(116,'B',m,d,112,.9);K.shatterR(116,'F',m.clone().addScaledVector(d,-3),nd,40,1.4,3.4);K.shatterR(116,'B',m.clone().addScaledVector(d,3),d,37,1.4,3.4);K.pressure(t+.03,'F',m,nd,150,.8);K.pressure(t+.03,'B',m,d,150,.8);K.pressure(t+.10,'F',m,UP,210,1.1);K.pressure(t+.22,'B',m,UP,230,1.2);K.impact(t+.12,'F',m,UP,86,.7);K.impact(t+.18,'B',m,UP,78,.7);
  K.veil(116.1,120.5,'B',9,{burst:.8,at_:m});F.puffs(t+.1,m,24,9,34,4,1.0);shine(t,1.8,m,330,C.white,3.4)}
 // ---- 11. STILLNESS: both fold their mana away -----------------------------------------------------------------------------------
 {const f=pos('F',124),b=pos('B',124),o=V(f.x,f.y,FL);F.puffs(c(122.4),o,5,2.4,2.4,1,.8);F.puffs(c(122.4),V(b.x,b.y,FL),5,2.4,2.4,1,.8);
  K.seal(123.3,130.6,'F',V(o.x,o.y,FL+.22),UP,13,{draw:.9,spin:.35,end:.8});K.mana(123.6,130.8,'F',.8,{rate:.4});K.detect(123.9,'F',46,1.7,-2.3);K.veil(125.2,131.6,'B',1.35,{burst:.55})}
}
