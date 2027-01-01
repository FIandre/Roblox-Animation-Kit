// BG4fx.mjs : what happens when in the BG4 fight. Story seconds from Build/BG4.py; the poses are not touched.
export function play({V,UP,P,T,N,clk,at,F,rnd,unit,ground,C,perf,shine}){
 const c=s=>clk[at(s)],pos=(w,s)=>P[w][at(s)].clone(),dir=(w,s)=>{const i=at(s),d=P[w][Math.min(N-1,i+3)].clone().sub(P[w][i]);return d.length()<.2?UP.clone():d.normalize()};
 const tip=s=>V(...perf.frames[at(s)].top);
 const disc=(w,s,size=20)=>F.disc(c(s)+1e-4,pos(w,s),dir(w,s),size);
 // launches
 disc('F',.57,20);disc('B',.91,22);disc('B',1.35,18);disc('B',1.81,18);disc('B',2.26,16);
 disc('B',3.66,22);disc('B',4.06,16);disc('F',6.63,24);disc('B',9.31,24);disc('B',9.73,18);disc('F',9.76,18);disc('B',10.13,18);disc('F',10.21,18);
 disc('F',10.65,14);disc('B',10.63,14);
 for(const [w,s] of [['F',6.63],['B',9.31]]){const g=ground(pos(w,s),V(0,0,-1),9);if(g){F.puffs(c(s),g.p,9,3.4,5,2,.8);F.debris(c(s),g.p,UP,10,30,1,.8,g.p.z)}}
 // Frieren's barrage: a circle beside her, then a beam that just misses femme and hits the stone behind her
 const cast=(s,off,miss,size=8.5,w=2.1,life=.62)=>{const from=tip(s).add(V(...off)),j=Math.min(N-1,at(s)+5),aim=P.B[j].clone().add(V(...miss)),d=aim.clone().sub(from).normalize(),t=c(s);
  F.ring(t,from,d,size,life);const h=ground(from.clone().addScaledVector(d,3),d,260),end=h?h.p:from.clone().addScaledVector(d,170);
  F.beam(t+.15,from.clone().addScaledVector(d,.6),end,w,.3);
  if(h){const n=h.n.dot(d)>0?h.n.negate():h.n,floor=n.z>.6?end.z:-1e3;F.burst(t+.2,end,n,20,9,.2);F.shock(t+.18,end.clone().addScaledVector(n,.5),n,17);F.puffs(t+.22,end,11,5.5,6.5,4,1.05);F.debris(t+.2,end.clone().addScaledVector(n,1),n,16,42,1.5,.8,floor)}};
 cast(.98,[9,2,4],[7,3,-3]);cast(1.18,[-9,1,5],[-4,5,5]);cast(1.44,[10,-1,1],[-7,2,-4]);cast(1.62,[-10,3,0],[5,3,6]);cast(1.88,[7,0,9],[6,-6,-5],8,2,.42);
 cast(9.36,[9,3,4],[8,3,-5]);cast(9.52,[-10,2,3],[-6,5,4]);cast(9.86,[8,-2,6],[7,4,-6]);cast(10.04,[-9,2,1],[-8,3,3],8,2,.5);
 // small energy drops between the beams
 const drops=(s0,s1,n)=>{for(let i=0;i<n;i++){const s=s0+(s1-s0)*i/n,a=tip(s).add(unit().multiplyScalar(2)),j=Math.min(N-1,at(s)+7),b=P.B[j].clone().add(unit().multiplyScalar(rnd(4,8)));F.drop(c(s),a,b,.24,.62);F.burst(c(s)+.24,b,b.clone().sub(a).normalize().negate(),8,4,.15)}};
 drops(1.0,2.15,9);drops(9.4,10.4,8);drops(3.05,3.6,5);
 // hits: shock ring, sparks and stone splinters leave the contact point when the held picture is released
 const mid=s=>pos('F',s).add(pos('B',s)).multiplyScalar(.5);
 const hit=(s,size,push)=>{const p=mid(s),t=c(s);F.shock(t+.01,p,push,size*.8,.24);F.shock(t+.05,p,push,size*1.2,.26);F.burst(t+.005,p,push,46,size*.75,.3);F.debris(t+.01,p,push,12,46,.8,1);shine(t,.5,p,size*2.6,C.blue,4)};
 hit(2.45,20,pos('B',2.45).sub(pos('F',2.45)).normalize());hit(4.28,24,V(0,.75,-.65).normalize());hit(6.95,26,V(-.1,-.75,.65).normalize());hit(10.84,26,V(.45,-.75,.45).normalize());
 F.disc(c(4.31),pos('F',4.31),dir('F',4.31),22);F.disc(c(6.99),pos('B',6.99),dir('B',6.99),22);F.disc(c(10.88),pos('F',10.88),dir('F',10.88),18);F.disc(c(10.88)+.01,pos('B',10.88),dir('B',10.88),18);
 // landings: crater, dust, then a line of stones along the slide
 for(const [w,s,e,rad] of [['F',4.92,5.55,9],['B',7.62,8.5,8]]){const p=pos(w,s),g=ground(p,V(0,0,-1),12),fl=g?g.p.z:p.z-2.75;p.z=fl;F.crater(c(s)-.03,p,rad,3);F.shock(c(s)+.02,p.clone().add(V(0,0,.8)),UP,rad*3.4,.4);F.skid(w,at(s)+1,at(e),fl);shine(c(s),.4,p.clone().add(V(0,0,3)),30,C.blue,2)}
 // impact frames inside the held pictures (picture numbers of the film)
 const W=['dot','star','black','black','black'];
 F.impact(at(2.45),mid(2.45),[...W,'blue']);
 F.impact(at(4.28),mid(4.28),[...W,'thin','blue']);
 F.impact(at(6.95),mid(6.95),[...W,'thin','thin','blue']);
 F.impact(at(10.84),mid(10.84),[...W,'thin','thin','blue']);
}
