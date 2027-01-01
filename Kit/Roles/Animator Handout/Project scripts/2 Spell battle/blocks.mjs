// blocks.mjs : the castle's own blocks. Broken cells vanish from the set, their blocks fly, fall and stay. Data from Build/blockset.py.
import * as THREE from '/vendor/three.module.js';
// studs for one texture repeat, as in the Studio parts
const REP={Tree0085q1:6.67,Tree0483q1:10,Tree0003q1:8,Tree0098q1:5,Tree0097q1:8,Tree0054q1:14.8,Castle658:8};
export const holeGLSL=`precision highp sampler3D;uniform sampler3D brk;uniform vec3 bo,bc;
 bool gone(vec3 p,vec3 n,float t){ivec3 c=ivec3(floor((p-n*.12-bo)/bc)),s=textureSize(brk,0);if(any(lessThan(c,ivec3(0)))||any(greaterThanEqual(c,s)))return false;return texelFetch(brk,c,0).r<=t+.002;}`;
export const blockGLSL=`attribute vec3 ih,ic,bv;varying vec3 rp;
 float hs(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
 vec3 blockAt(){float m=min(ih.x,min(ih.y,ih.z)),b=m*(.13+.10*hs(ic));vec3 q=position*(ih-bv*b);float c=hs(ic+position*3.1);if(c>.62)q-=position*m*(c-.62)*vec3(1.1,.9,.8);rp=ic+q;return q;}`;
export async function loadBlocks(base,U){
 const J=await fetch(base+'-blocks.json').then(r=>r.ok?r.json():null);if(!J)return null;const bin=await fetch(base+'-blocks.bin').then(r=>r.arrayBuffer()),F=(p,n)=>new Float32Array(bin,p,n);
 const [nx,ny,nz]=J.N,g=F(J.grid,nx*ny*nz),t3=new THREE.Data3DTexture(g,nx,ny,nz);t3.format=THREE.RedFormat;t3.type=THREE.FloatType;t3.minFilter=t3.magFilter=THREE.NearestFilter;t3.unpackAlignment=4;t3.needsUpdate=true;
 U.brk={value:t3};U.bo={value:new THREE.Vector3(...J.O)};U.bc={value:new THREE.Vector3(...J.C)};
 const n=J.blocks,A=F(J.a,n*10),L=F(J.l,J.lining*10),ls=F(J.ls,J.lining),k0=F(J.k0,n),len=F(J.len,n),off=F(J.off,n),track=F(J.track,J.samples*8);
 const pick_=(r,k)=>{let a=off[r],b=a+len[r]-1;while(a<b){const m=(a+b+1)>>1;if(track[m*8]<=k)a=m;else b=m-1}return a};
 return {J,bin,g,n,A,L,ls,k0,len,off,track,
  gone(p,t){const i=[0,1,2].map(k=>Math.floor((p.getComponent(k)-J.O[k])/J.C[k]));if(i.some((v,k)=>v<0||v>=J.N[k]))return false;return g[i[0]+nx*(i[1]+ny*i[2])]<=t+.002},
  async build({group,lit,tex,depth}){
   // block with worn edges: three points for every corner
   const P=[],B=[],T=[],id=(x,y,z,a)=>((x*2+y)*2+z)*3+a;for(const x of[0,1])for(const y of[0,1])for(const z of[0,1])for(let a=0;a<3;a++){P.push(x*2-1,y*2-1,z*2-1);B.push(+(a!==0),+(a!==1),+(a!==2))}
   const quad=(a,b,c,d)=>T.push(a,b,c,a,c,d),at=(k,v,b,c)=>{const o=[0,0,0];o[k]=v;o[(k+1)%3]=b;o[(k+2)%3]=c;return o};
   for(let a=0;a<3;a++)for(const s of[0,1])quad(...[[0,0],[1,0],[1,1],[0,1]].map(([u,v])=>id(...at(a,s,u,v),a)));
   for(let k=0;k<3;k++)for(const u of[0,1])for(const v of[0,1]){const a=(k+1)%3,b=(k+2)%3,c0=at(k,0,u,v),c1=at(k,1,u,v);quad(id(...c0,a),id(...c1,a),id(...c1,b),id(...c0,b))}
   for(const x of[0,1])for(const y of[0,1])for(const z of[0,1])T.push(id(x,y,z,0),id(x,y,z,1),id(x,y,z,2));
   const make=async(D,rows,t,name)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(P),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(P),3));g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(48),2));g.setAttribute('bv',new THREE.BufferAttribute(new Float32Array(B),3));g.setIndex(T);
     const h=new Float32Array(rows.length*3),c=new Float32Array(rows.length*3);rows.forEach((r,i)=>{for(let k=0;k<3;k++){c[i*3+k]=D[r*10+k];h[i*3+k]=D[r*10+3+k]}});g.setAttribute('ih',new THREE.InstancedBufferAttribute(h,3));g.setAttribute('ic',new THREE.InstancedBufferAttribute(c,3));
     const floor=t.includes('Tree0494q1'),m=lit(floor?await tex('Motion/Source/Castle3_diff.png'):t==='none'?null:await tex(t),'block',1,null,'',t);m.defines[floor?'FLOOR':'WALL']=1;m.uniforms.rep={value:REP[Object.keys(REP).find(k=>t.includes(k))]||8};
     const o=new THREE.InstancedMesh(g,m,rows.length);rows.forEach((r,i)=>o.setColorAt(i,new THREE.Color(D[r*10+6],D[r*10+7],D[r*10+8])));o.frustumCulled=false;o.matrixAutoUpdate=false;o.name=name;o.userData={mat:m,depth,rows,a:1};group.add(o);return o};
   this.moving=[];this.fixed=[];
   for(let t=0;t<J.tex.length;t++){const pick=(D,n)=>Array.from({length:n},(_,i)=>i).filter(i=>D[i*10+9]===t),a=pick(A,n),l=pick(L,J.lining);if(a.length)this.moving.push(await make(A,a,J.tex[t],'Blocks'+t));if(l.length)this.fixed.push(await make(L,l,J.tex[t],'Inner'+t))}
   this.last=-1},
  // true when something in the set has changed since the last picture
  step(t){const k=Math.round(t*30);if(k===this.last)return false;let act=this.last<0||k<this.last;const M=new THREE.Matrix4(),q=new THREE.Quaternion(),p=new THREE.Vector3(),one=new THREE.Vector3(1,1,1),zero=new THREE.Matrix4().makeScale(0,0,0);
   for(const o of this.moving){o.userData.rows.forEach((r,i)=>{if(k<k0[r]){o.setMatrixAt(i,zero);return}const e=pick_(r,k),j=e*8+1;if(this.last<track[e*8])act=true;p.set(track[j],track[j+1],track[j+2]);if(p.z<-100){o.setMatrixAt(i,zero);return}q.set(track[j+3],track[j+4],track[j+5],track[j+6]);o.setMatrixAt(i,M.compose(p,q,one))});o.instanceMatrix.needsUpdate=true}
   for(const o of this.fixed){o.userData.rows.forEach((r,i)=>o.setMatrixAt(i,ls[r]<=t+.002?M.makeTranslation(L[r*10],L[r*10+1],L[r*10+2]):zero));o.instanceMatrix.needsUpdate=true}
   this.last=k;return act}};
}
