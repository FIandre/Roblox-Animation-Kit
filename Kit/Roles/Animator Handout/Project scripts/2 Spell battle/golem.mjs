// golem.mjs : the owner's golem. Texture and movement from Build/golem.py; its blocks fly together, stand, chip off and fall apart (Build/fall.py).
import * as THREE from '/vendor/three.module.js';
const V=(...a)=>new THREE.Vector3(...a);
// one row of the table per block: place + size, turn, light
export const golemGLSL=`attribute float ci;attribute float eg;uniform sampler2D gx;varying float gg;varying vec3 gc;
 vec3 gq(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
 vec4 gt(int r){return texelFetch(gx,ivec2(int(ci+.5),r),0);}`;
export async function loadGolem(base,stone,clk){
 const J=await fetch(base+'-golem.json').then(r=>r.ok?r.json():null);if(!J)return null;const bin=await fetch(base+'-golem.bin').then(r=>r.arrayBuffer()),F=(p,n)=>new Float32Array(bin,p,n);
 const n=J.chunks,fr=F(J.frames,J.n*7*7),part=F(J.part,n),c=F(J.c,n*3),h=F(J.h,n*3),ta0=F(J.ta0,n),ta1=F(J.ta1,n),sp=F(J.sp,n*3),sq=F(J.sq,n*4),kb=F(J.kb,n),data=new Float32Array(n*3*4),table=new THREE.DataTexture(data,n,3,THREE.RGBAFormat,THREE.FloatType);table.minFilter=table.magFilter=THREE.NearestFilter;
 const p=V(),q=new THREE.Quaternion(),o=V(),a=new THREE.Quaternion(),U={gx:{value:table},awake:{value:0}};
 const bone=(i,f,P=p,Q=q)=>{const k=(f*7+part[i])*7;Q.set(fr[k+3],fr[k+4],fr[k+5],fr[k+6]);P.set(c[i*3],c[i*3+1],c[i*3+2]).applyQuaternion(Q);P.x+=fr[k];P.y+=fr[k+1];P.z+=fr[k+2];return P};
 const g=stone?.J.g,G=g?{k0:new Float32Array(stone.bin,g.k0,n),off:new Float32Array(stone.bin,g.off,n),len:new Float32Array(stone.bin,g.len,n),track:new Float32Array(stone.bin,g.track,g.samples*8)}:null;
 // first block a ray meets in picture f
 const hit=(o_,d,f)=>{let best=1e9;const P_=V(),Q_=new THREE.Quaternion(),r=V(),e=V();for(let i=0;i<n;i++){if(f>=kb[i]||clk[f]<ta1[i])continue;bone(i,f,P_,Q_);Q_.invert();r.copy(o_).sub(P_).applyQuaternion(Q_);e.copy(d).applyQuaternion(Q_);let a=0,b=1e9;for(const [x,y,z] of [[r.x,e.x,h[i*3]],[r.y,e.y,h[i*3+1]],[r.z,e.z,h[i*3+2]]]){if(Math.abs(y)<1e-6){if(Math.abs(x)>z)a=1e9;continue}const u=(-z-x)/y,w=(z-x)/y;a=Math.max(a,Math.min(u,w));b=Math.min(b,Math.max(u,w))}if(a<=b&&a<best)best=a}return best<1e8?o_.clone().addScaledVector(d,best):null};
 return {J,U,n,hit,at:(i,f)=>bone(i,f).clone(),part:(k,f,v)=>{const j=(f*7+k)*7;return V(...v).applyQuaternion(new THREE.Quaternion(fr[j+3],fr[j+4],fr[j+5],fr[j+6])).add(V(fr[j],fr[j+1],fr[j+2]))},
  build({group,lit,depth}){
   const nq=J.quads,v=F(J.v,nq*12),nr=F(J.nrm,nq*3),co=F(J.col,nq*3),ci=F(J.ci,nq),eyes=new Set(J.eye),B=(k)=>new Float32Array(nq*4*k),P=B(3),N=B(3),C=B(3),I=B(1),E=B(1),T=new Uint32Array(nq*6);P.set(v);
   for(let i=0;i<nq;i++){for(let j=0;j<4;j++){const k=i*4+j;for(let a=0;a<3;a++){N[k*3+a]=nr[i*3+a];C[k*3+a]=co[i*3+a]}I[k]=ci[i];E[k]=eyes.has(i)?1:0}T.set([i*4,i*4+1,i*4+2,i*4,i*4+2,i*4+3],i*6)}
   const G_=new THREE.BufferGeometry();for(const [nm,x,k] of [['position',P,3],['normal',N,3],['color',C,3],['ci',I,1],['eg',E,1],['uv',B(2),2]])G_.setAttribute(nm,new THREE.BufferAttribute(x,k));G_.setIndex(new THREE.BufferAttribute(T,1));
   const m=lit(null,'golem');Object.assign(m.uniforms,U);const d=depth(U),o=new THREE.Mesh(G_,m);o.name='Golem';o.frustumCulled=false;o.matrixAutoUpdate=false;o.userData={mat:m,depth:d,a:1};group.add(o);this.mesh=o;this.last=-1},
  // f = picture; returns true when it moved
  step(f){const t=clk[f],k=Math.round(t*30);if(f===this.last)return false;const on=t>J.born[0]&&f>0;this.mesh.visible=on;if(!on){const w=this.last>=0&&this.was;this.last=f;this.was=false;return w}
   let moved=!this.was||f<this.last;const sm=u=>u*u*(3-2*u);
   for(let i=0;i<n;i++){let s=1,gl=0;
    if(t<ta0[i])s=0;
    else if(t<ta1[i]){const u=(t-ta0[i])/(ta1[i]-ta0[i]),w=Math.min(1,Math.max(0,u*u*u*.35+sm(u)*.65));bone(i,f,o,a);p.set(sp[i*3],sp[i*3+1],sp[i*3+2]);const an=(1-w)*2.6*(i%2?1:.75);p.lerp(o,w);
      const rx=p.x-J.seal[0],ry=p.y-J.seal[1],co=Math.cos(an*w*4*(1-w)),si=Math.sin(an*w*4*(1-w));p.x=J.seal[0]+rx*co-ry*si;p.y=J.seal[1]+rx*si+ry*co;p.z+=5*Math.sin(Math.PI*w)*(.4+.6*((i*37%10)/10));
      q.set(sq[i*4],sq[i*4+1],sq[i*4+2],sq[i*4+3]).slerp(a,sm(Math.min(1,u*1.05)));s=Math.min(1,u*5);gl=.55*Math.min(1,u*3);moved=true}
    else if(f<kb[i]||!G){bone(i,f);const u=(t-ta1[i])/.28;gl=u<1?1.1*(1-u)*(1-u):0}
    else{const e=off(i,k);p.set(G.track[e+1],G.track[e+2],G.track[e+3]);q.set(G.track[e+4],G.track[e+5],G.track[e+6],G.track[e+7]);if(p.z<-100)s=0;if(G.track[e]===k)moved=true}
    const e=i*4,r=n*4;data[e]=p.x;data[e+1]=p.y;data[e+2]=p.z;data[e+3]=s;data[r+e]=q.x;data[r+e+1]=q.y;data[r+e+2]=q.z;data[r+e+3]=q.w;data[2*r+e]=gl}
   if(t>=J.wake&&f<=J.dead)moved=true;table.needsUpdate=true;U.awake.value=t<J.wake?0:f>J.broke?Math.max(0,1-(t-clk[J.broke])/.5):Math.min(1.6,1.6-1.0*Math.exp(-(t-J.wake)*9)+1.6*Math.exp(-(t-J.wake)*6));this.last=f;this.was=true;return moved}};
 function off(i,k){let a=G.off[i],b=a+G.len[i]-1;while(a<b){const m=(a+b+1)>>1;if(G.track[m*8]<=k)a=m;else b=m-1}return a*8}
}
