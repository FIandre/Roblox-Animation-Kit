// thingsB.mjs : what stands and moves in the castle part besides the people.
//  - the castle world outside the fight's own set (Work/IN2-outer.json/.bin): roads, houses, gates, woods. Gone from picture "leave" on, so that the last pictures are the bare set of the fight.
//  - the Demon King's army: slimes and cicin mages (Enemies/*, rigC.py -> Work/IN2-army-rig.*, armyC.py -> Work/IN2-army.*, army.mjs), the falling house and tower (breaksB.py -> Work/IN2-blocks.*), solid stone chips at every hit.
//  things(T,w) -> { show(f,view), bone(f,actor,name) -> THREE.Vector3 Studio axes, steps:[[picture,actor,x,y,z]] Blender axes, hits:[[picture,[x,y,z]]], G, B }
//  f may lie between two pictures (motion blur). view {eye,aim} only tells where the castle's shadow map has to be; without it the picture number decides.
const J=async f=>{const r=await fetch('/'+f);if(!r.ok)throw Error(f+' HTTP '+r.status);return r.json()},A=async f=>{const r=await fetch('/'+f);if(!r.ok)throw Error(f+' HTTP '+r.status);return r.arrayBuffer()};
import {army as makeArmy} from './army.mjs';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),hash=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export async function things(T,w,{leave=1583}={}){
 const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),[OJ,ob,GI,ga,AR,ar,BI,bb,light]=await Promise.all([J('IN2-outer.json'),A('IN2-outer.bin'),J('IN2-army.json'),A('IN2-army.bin'),J('IN2-army-rig.json'),A('IN2-army-rig.bin'),J('IN2-blocks.json'),A('IN2-blocks.bin'),J('SP3-light.json')]);
 const terrain=w.terrain,main=terrain.parent,S2B=new T.Matrix4().set(1,0,0,0, 0,0,-1,0, 0,1,0,0, 0,0,0,1),B2S=S2B.clone().invert();
 // ---- materials: the set's own shaders, light and depth materials with other pictures
 const own=terrain.children.filter(o=>o.isMesh),first=k=>own.find(k)||(()=>{throw Error('no such material in the set')})(),
  base=first(o=>o.userData.a>=.74&&o.material.uniforms.plant.value===0&&o.material.depthWrite),plant=first(o=>o.userData.a>=.74&&o.material.uniforms.plant.value===1),white=base.userData.depth.uniforms.diff.value,plain=base.userData.depth;
 const tl=new T.TextureLoader(),tx=new Map();for(const o of own){const t=o.material.uniforms.diff.value,m=/Motion\/Source\/.*$/.exec(decodeURI(t?.image?.src||''));if(m)tx.set(m[0],Promise.resolve(t))}
 const tex=n=>{if(!tx.has(n))tx.set(n,tl.loadAsync('/'+n).then(t=>{t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.wrapS=t.wrapT=T.RepeatWrapping;return t}));return tx.get(n)};
 const mats=new Map(),mat=(name,map,leaf,a)=>{const key=[name,leaf,a,!!map].join();if(mats.has(key))return mats.get(key);const q=(leaf?plant:base).material,solid=a>=.74;
  const m=new T.ShaderMaterial({side:T.DoubleSide,vertexColors:true,transparent:!solid,depthWrite:solid,stencilWrite:true,stencilRef:0,stencilFunc:T.AlwaysStencilFunc,stencilZPass:T.ReplaceStencilOp,vertexShader:q.vertexShader,fragmentShader:q.fragmentShader,
   uniforms:{...q.uniforms,diff:{value:map||white},cut:{value:a},gain:{value:V(...(light.gain?.[name]||[1,1,1]))},plant:{value:leaf?1:0}},
   ...(solid?{}:{blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor})});
  if(a<.8){m.polygonOffset=true;m.polygonOffsetFactor=m.polygonOffsetUnits=-1;m.forceSinglePass=true}mats.set(key,m);return m};
 const deep=new Map(),depth=map=>{if(!deep.has(map)){const q=plant.userData.depth;deep.set(map,new T.ShaderMaterial({side:T.DoubleSide,uniforms:{diff:{value:map||white},c:{value:map?1:0}},vertexShader:q.vertexShader,fragmentShader:q.fragmentShader}))}return deep.get(map)};
 // ---- the outer world
 const world=new Map(),M=new T.Matrix4();
 const bare=t=>!t||t.includes('Rubble')||t.endsWith('Tree0494q1_diff.png'); // these are drawn in plain colours
 await Promise.all([...new Set(OJ.map(p=>p.t).filter(t=>!bare(t)))].map(tex));
 for(const p of OJ){
  const g=new T.BufferGeometry(),ib=new T.InterleavedBuffer(new Float32Array(ob,p.p,p.v*11),11);for(const [n,m,q] of [['position',3,0],['normal',3,3],['uv',2,6],['color',3,8]])g.setAttribute(n,new T.InterleavedBufferAttribute(ib,m,q,false));
  g.setIndex(new T.BufferAttribute(new Uint32Array(ob,p.p+p.v*44,p.f*3),1));g.computeBoundingSphere();
  const leaf=p.kind==='grove',a=p.a??1,map=bare(p.t)?null:await tex(p.t),m=mat(p.t||'none',map,leaf,a);let o;
  if(p.tr){o=new T.InstancedMesh(g,m,p.tr.length);p.tr.forEach((t,i)=>{M.set(...t.slice(0,12),0,0,0,1);o.setMatrixAt(i,M);if(t.length>14)o.setColorAt(i,new T.Color(...t.slice(12,15)))});o.computeBoundingSphere()}else o=new T.Mesh(g,m);
  o.name='outer '+p.name;o.matrixAutoUpdate=false;o.userData={depth:leaf?depth(map):plain,a};terrain.add(o);world.set(p.file+p.part,{o,whole:g.index,cut:null});
 }
 // ---- the castle's shadow map follows the place of the scene; the whole world is moved for that moment, so the set's own pass can stay as it is
 const HOME=V(...light.shadow.at),far0=w.far,spots=[[640,-290],[480,-300],[-640,-190],[-580,-190],[-380,-120],[-230,-60],[-15,-98]].map(([x,z])=>V(x,-z,HOME.z));let spot=HOME;
 const far=(c=spot)=>{spot=c;main.position.copy(HOME).sub(c);far0();w.U.sv0.value.multiply(new T.Matrix4().makeTranslation(main.position));main.position.set(0,0,0);main.updateMatrixWorld(true)};w.far=far;
 const place=(f,v)=>{if(f>=leave)return HOME;let x,z;if(v?.eye){const d=V(...v.aim).sub(V(...v.eye)),l=d.length();d.multiplyScalar(Math.min(l,90)/Math.max(l,1e-6));x=v.eye[0]+d.x;z=v.eye[2]+d.z}else[x,z]=!(f<1350)?[-600,-190]:[640,-290];
  return spots.reduce((a,b)=>Math.hypot(b.x-x,b.y+z)<Math.hypot(a.x-x,a.y+z)?b:a)};
 // ---- the Demon King's army, in the light of the fight's femme like the other people of the castle
 const stone=w.castMaterial(null,null,true,{stone:true}),q1=new T.Quaternion(),p1=V();
 const pose=(D,n,m,f0,f,i,p,q)=>{const x=clamp(f-f0,0,n-1),k=Math.floor(x),u=x-k,a=(k*m+i)*7;p.fromArray(D,a);q.fromArray(D,a+3);if(u>0&&k+1<n){p.lerp(p1.fromArray(D,a+m*7),u);q.slerp(q1.fromArray(D,a+m*7+3),u)}};
 const skins={};await Promise.all([...new Set(Object.values(AR.kinds).flatMap(k=>k.meshes.map(m=>m.tex)))].map(n=>tl.loadAsync('/'+n).then(t=>{t.colorSpace=T.NoColorSpace;t.flipY=true;t.anisotropy=8;skins[n]=t})));
 const host=makeArmy(T,{rig:AR,rb:ar,mo:GI,mb:ga,tex:skins,mat:(map,cut)=>{const m=w.castMaterial(map,null,false,{who:'B'});if(cut)m.uniforms.plant.value=1;return m}});
 host.group.matrix.copy(B2S);w.scene.add(host.group);
 const names=new Map(GI.actors.map((a,i)=>[a.id,i])),bone=(f,id,name)=>host.bone(f,names.get(id),name).applyMatrix4(B2S);
 // ---- falling buildings: same triangles, textures and light as the building that disappears
 const falls=BI.sets.map(s=>({s,cut:null,last:NaN,rt:new Float32Array(bb,s.rt,s.n*s.blocks*7),E:new Float32Array(s.blocks*12),live:[],groups:s.groups.map(g=>{
  const src=new Float32Array(bb,g.p,g.verts*11),out=src.slice(),ib=new T.InterleavedBuffer(out,11),geo=new T.BufferGeometry();ib.setUsage(T.DynamicDrawUsage);for(const [n,m,q] of [['position',3,0],['normal',3,3],['uv',2,6],['color',3,8]])geo.setAttribute(n,new T.InterleavedBufferAttribute(ib,m,q,false));
  const from=world.get(g.file+g.part).o,o=new T.Mesh(geo,from.material);o.name='falling '+s.name;o.matrixAutoUpdate=false;o.frustumCulled=false;o.visible=false;o.userData={depth:from.userData.depth,a:from.userData.a};terrain.add(o);return {o,src,out,ib,ci:new Uint32Array(bb,g.ci,g.verts)}})}));
 const without=(m,list)=>{ // index of a part without the triangles that have become blocks
  const P=m.o.geometry.attributes.position.data.array,I=m.whole.array,K=[];for(let i=0;i<I.length;i+=3){const a=I[i]*11,b=I[i+1]*11,c=I[i+2]*11,x=(P[a]+P[b]+P[c])/3,y=(P[a+1]+P[b+1]+P[c+1])/3,z=(P[a+2]+P[b+2]+P[c+2])/3;if(!list.some(([,,l,h])=>x>=l[0]&&x<=h[0]&&y>=l[1]&&y<=h[1]&&z>=l[2]&&z<=h[2]))K.push(I[i],I[i+1],I[i+2])}return new T.BufferAttribute(new Uint32Array(K),1)};
 const stillness=s=>{const rt=new Float32Array(bb,s.rt,s.n*s.blocks*7);let k=s.n-1;for(;k>0;k--){let d=0;for(let i=0;i<s.blocks;i++){const a=(k*s.blocks+i)*7,b=a-s.blocks*7;d=Math.max(d,Math.abs(rt[a]-rt[b])+Math.abs(rt[a+1]-rt[b+1])+Math.abs(rt[a+2]-rt[b+2]))}if(d>.05)break}return k};
 const still=falls.map(b=>stillness(b.s)),p=V(),q=new T.Quaternion();let night=null,holes=null;const shared=new Map();for(const {s} of falls)for(const h of s.hide){const id=h[0]+h[1];shared.has(id)||shared.set(id,[]);shared.get(id).push([s.f0,h])}
 const buildings=f=>{let dirty=false;const gone=f>=leave;
  if(gone!==night){night=gone;for(const {o} of world.values())o.visible=!gone;dirty=true}
  const key=falls.map(b=>+(f>=b.s.f0)).join('');if(key!==holes){holes=key;for(const [id,L] of shared){const on=L.filter(([f0])=>f>=f0),m=world.get(id),k=on.map(x=>x[0]).join();m.cuts??={'':m.whole};m.o.geometry.setIndex(m.cuts[k]??=without(m,on.map(x=>x[1])))}}   // several breaks may share a part of the world
  falls.forEach((b,n)=>{const {s,E,rt}=b,cut=f>=s.f0;
   if(cut!==b.cut){b.cut=cut;dirty=true}
   for(const g of b.groups)g.o.visible=cut&&!gone;if(!cut||gone)return;
   const x=clamp(f-s.f0,0,s.n-1);if(x===b.last)return;if(Math.floor(x)!==Math.floor(b.last)&&Math.min(x,b.last||0)<=still[n]+1)dirty=true;b.last=x;
   for(let i=0;i<s.blocks;i++){pose(rt,s.n,s.blocks,0,x,i,p,q);const e=M.makeRotationFromQuaternion(q).elements;E.set([e[0],e[1],e[2],e[4],e[5],e[6],e[8],e[9],e[10],p.x,p.y,p.z],i*12)}
   for(const {src,out,ib,ci} of b.groups){for(let i=0,k=0;i<ci.length;i++,k+=11){const e=ci[i]*12,X=src[k],Y=src[k+1],Z=src[k+2],a=src[k+3],c=src[k+4],d=src[k+5];
     out[k]=E[e]*X+E[e+3]*Y+E[e+6]*Z+E[e+9];out[k+1]=E[e+1]*X+E[e+4]*Y+E[e+7]*Z+E[e+10];out[k+2]=E[e+2]*X+E[e+5]*Y+E[e+8]*Z+E[e+11];
     out[k+3]=E[e]*a+E[e+3]*c+E[e+6]*d;out[k+4]=E[e+1]*a+E[e+4]*c+E[e+7]*d;out[k+5]=E[e+2]*a+E[e+5]*c+E[e+8]*d}ib.needsUpdate=true}});
  return dirty};
 // ---- chips: solid stones that fly out of the hit and stay where they land until they are small
 const cube=c=>{const g=new T.BoxGeometry(1,1,1).toNonIndexed();g.setAttribute('tone',new T.Float32BufferAttribute([...Array(36)].flatMap(()=>c),3));g.computeBoundingSphere();return g},kinds=[[.60,.57,.55],[.47,.44,.44],[.36,.25,.18]].map(cube);
 // picture, place, main direction, number, size, share of wood, ground
 const bursts=[[1097,V(565.5,75.5,-331),V(.9,.35,.1),14,1.3,0,-1.5],[1118,V(648.5,17,-283),V(-.3,.6,1),16,1.1,.6,-1.5],[1131,V(566,75,-284),V(.9,.35,-.1),14,1.3,0,-1.5],[1140,V(687,.6,-319),V(-.1,.9,-.3),12,.8,0,-1.5],[1154,V(661,12,-283.5),V(-.2,.4,1),14,1.,.4,-1.5],[1200,V(592,24.5,-280),V(.1,.5,1),64,1.7,.4,-1.5],[1226,V(606,7.8,-282.6),V(-.1,.4,1),44,1.5,.4,-1.5],[1474,V(-558,52,-178),V(-.8,.35,-.5),46,1.8,0,-1.5],[1500,V(-556,42,-172),V(-.6,.5,-.6),80,2.4,0,-1.5],[1512,V(-549,30,-176),V(-.3,.5,-.8),50,2.2,0,-1.5]];
 const chips=[...Array(190)].map((_,i)=>{const o=new T.Mesh(kinds[0],stone);o.visible=false;o.frustumCulled=false;w.scene.add(o);return o});
 const chip=f=>{let i=0;for(const [f0,at,d,n,s,wood,gr] of bursts){const u=(f-f0)/30;if(u<0||u>2.6)continue;
  for(let k=0;k<n&&i<chips.length;k++){const h=x=>hash(k*x+f0),a=h(1)*6.283,b=Math.acos(1-1.5*h(3)),sp=(13+24*h(7))*s**.4,vx=Math.sin(b)*Math.cos(a),vy=Math.sin(b)*Math.sin(a),n0=d.clone().normalize(),e1=V(0,1,0).cross(n0).normalize(),e2=n0.clone().cross(e1),v=n0.multiplyScalar(Math.cos(b)).addScaledVector(e1,vx).addScaledVector(e2,vy).multiplyScalar(sp),z0=(.16+.55*h(11)**2)*s;v.y+=6*h(13);
   const g=48,H=at.y-gr-z0*.4,land=(v.y+Math.sqrt(Math.max(0,v.y*v.y+2*g*H)))/g,life=land+.35+.7*h(5),z=z0*clamp((life-u)*3);if(z<=.02)continue;const t=Math.min(u,land),o=chips[i++];
   o.geometry=kinds[h(17)<wood?2:h(19)<.5?0:1];o.visible=true;o.position.set(at.x+v.x*t,at.y+v.y*t-g/2*t*t,at.z+v.z*t);o.rotation.set(t*9*h(23)+k,t*7*h(29)+k,t*5);o.scale.set(z*(1+.6*h(31)),z*(.7+.3*h(37)),z)}}
  for(;i<chips.length;i++)chips[i].visible=false};
 let was=null;
 return {bone,steps:GI.lands,hits:BI.sets.flatMap(s=>s.hits),G:GI,B:BI,leave,far,
  show(f,view){const t=f===undefined?-1:f;host.show(t);chip(t);const dirty=buildings(t),c=place(f,view);if(dirty||c!==was){was=c;far(c)}}};
}
