import * as THREE from '/vendor/three.module.js';
import {FullScreenQuad} from '/vendor/Pass.js';
const q=new URLSearchParams(location.search);
const id=q.get('id')||'BG1',W=+(q.get('w')||1280),H=W*9/16;
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:false,powerPreference:'high-performance'});
r.setSize(W,H,false);
r.setPixelRatio(1);r.autoClear=false;
document.body.appendChild(r.domElement);
const g=r.getContext();
const cam=new THREE.PerspectiveCamera(50,16/9,.15,2400);
cam.up.set(0,0,1);cam.matrixAutoUpdate=false;
const main=new THREE.Scene(),terrain=new THREE.Group(),cast=new THREE.Group();
main.add(terrain,cast);
let textures=new Map(),sprites=[],loader=new THREE.TextureLoader();
const dry=q.has('dry');
async function tex(name,wrap=true){
 if(!name)return null;
 if(textures.has(name))return textures.get(name);
 const p=loader.loadAsync('/'+name).then(t=>{t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=wrap?4:1;if(wrap)t.wrapS=t.wrapT=THREE.RepeatWrapping;return t});
 textures.set(name,p);return p;
}
async function get(nm,as='json'){
 const r=await fetch('/Motion/Animation/Work/'+id+nm);if(!r.ok)throw new Error(nm+' HTTP '+r.status);return await r[as]();
}
const skyTextures=await Promise.all([0,1,2,3,4,5].map(i=>tex('Motion/Source/S1-'+i+'.jpg',false)));
const banks=Array.from({length:6},(_,i)=>['sky'+i,{value:skyTextures[i]}]);
const view={value:new THREE.Matrix3()},proj={value:new THREE.Vector2()};
const sk=new FullScreenQuad(new THREE.ShaderMaterial({
 depthWrite:false,depthTest:false,
 uniforms:{view,proj,...Object.fromEntries(banks)},
 vertexShader:`varying vec2 v;void main(){gl_Position=vec4(position.xy,1.,1.);v=position.xy;}`,
 fragmentShader:`
 uniform sampler2D sky0,sky1,sky2,sky3,sky4,sky5;
 uniform mat3 view;
 uniform vec2 proj;
 varying vec2 v;
 vec2 uvp(vec2 p){return .5+vec2(.5*0.769547,.50)*p;}
 void main(){
  vec3 d=view*vec3(proj*v,-1.);
  vec3 a=abs(d);vec4 c;
  if(a.z>max(a.y,a.x)){if(d.z>0.)c=texture2D(sky4,uvp(vec2(-d.x,d.y)/a.z));else c=texture2D(sky5,uvp(d.xy/a.z));}
  else if(a.y>a.x){if(d.y>0.)c=texture2D(sky0,uvp(d.xz/a.y));else c=texture2D(sky2,uvp(vec2(-d.x,d.z)/a.y));}
  else{if(d.x>0.)c=texture2D(sky1,uvp(vec2(-d.y,d.z)/a.x));else c=texture2D(sky3,uvp(d.yz/a.x));}
  gl_FragColor=c;
  #include <colorspace_fragment>
 }`}));
const [stage,mapbin,perf,abin]=await Promise.all([get('-set.json'),get('-set.bin','arrayBuffer'),get('.json'),get('.bin','arrayBuffer')]);
const w2=new THREE.Matrix4();
const feet={value:[new THREE.Vector3(),new THREE.Vector3(),new THREE.Vector3(),new THREE.Vector3()]};
const gray=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);gray.needsUpdate=true;
function viewport(surface,opacity,kind,em=null){
 const a=kind==='cast';
 const mat=new THREE.ShaderMaterial({
  side:THREE.DoubleSide,vertexColors:!a,transparent:opacity<.74,depthWrite:opacity>=.74,
  uniforms:{diff:{value:surface||gray},emissive:{value:em||gray},hasEmit:{value:em?1.:0.},cut:{value:opacity},feet,actor:{value:a?1.:0.},plant:{value:kind==='plant'?1.:0.}},
  vertexShader:`
  varying vec3 wp,wn,shade;
  varying vec2 st;
  void main(){
   vec4 pt=vec4(position,1.);vec3 nn=normal;
   shade=vec3(1.);
   #ifdef USE_COLOR
    shade=color;
   #endif
   #ifdef USE_INSTANCING
    pt=instanceMatrix*pt;
    mat3 it=mat3(instanceMatrix);nn=it*(nn/vec3(dot(it[0],it[0]),dot(it[1],it[1]),dot(it[2],it[2])));
   #endif
   #ifdef USE_INSTANCING_COLOR
    shade*=instanceColor;
   #endif
   vec4 w=modelMatrix*pt;wp=w.xyz;st=uv;
   wn=normalize(mat3(modelMatrix)*nn);
   gl_Position=projectionMatrix*viewMatrix*w;
  }`,
  fragmentShader:`
  uniform sampler2D diff,emissive;
  varying vec3 wp,wn,shade;varying vec2 st;
  uniform float cut,actor,hasEmit,plant;
  uniform vec3 feet[4];
  void main(){
   vec4 texel=texture2D(diff,st);
   if (texel.a<.30 && plant>.5) discard;
   vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.);
   float sky=clamp(.52+.48*dot(n,normalize(vec3(-.3,-.26,.9))),0.,1.);
   float d=distance(wp,cameraPosition);
   vec3 rgb;
   if (actor>.5) {
    rgb=texel.rgb*(.50+.43*sky);
    if (hasEmit>.5) rgb+=texture2D(emissive,st).rgb;
   }else{
    vec3 albedo=shade*texel.rgb;
    rgb=albedo*(.60+.64*sky);
    float scatter=smoothstep(36.,350.,d);
    rgb=mix(rgb,vec3(.092,.155,.28),scatter*.85);
    float ao=0.;
    if(d<86.&&n.z>.16){
     for(int i=0;i<4;i++){
      vec3 l=wp-feet[i];float a=dot(l.xy,l.xy);
      ao=max(ao,exp2(-a*2.15-abs(l.z+.23)*3.)*.52+exp2(-a*.36-abs(l.z+.22)*1.85)*.22);
     }
    }
    rgb*=1.-ao;
   }
   gl_FragColor=vec4(max(rgb,vec3(0.)),cut);
   #include <colorspace_fragment>
  }`
 });
 return mat;
}
const loads=new Set(stage.map(q=>q.t).filter(Boolean));
await Promise.all([...loads].map(k=>tex(k)));
const root=new THREE.Matrix4();
for(const part of stage){
 const geom=new THREE.BufferGeometry();
 const ib=new THREE.InterleavedBuffer(new Float32Array(mapbin,part.p,part.v*11),11);
 for (const [name,m,p] of [['position',3,0],['normal',3,3],['uv',2,6],['color',3,8]])
  geom.setAttribute(name,new THREE.InterleavedBufferAttribute(ib,m,p,false));
 geom.setIndex(new THREE.BufferAttribute(new Uint32Array(mapbin,part.p+part.v*44,part.f*3),1));
 geom.computeBoundingSphere();
 const mat=viewport(part.t?.endsWith("Tree0494q1_diff.png")?null:await tex(part.t),part.a,part.kind);
 if(part.a<.8){mat.polygonOffset=true;mat.polygonOffsetFactor=-1;mat.polygonOffsetUnits=-1;mat.forceSinglePass=true;}
 if(part.kind==='ridge')mat.depthWrite=true;
 let o;
 if(part.tr){
  o=new THREE.InstancedMesh(geom,mat,part.tr.length);
  part.tr.forEach((m,i)=>{
   root.set(...m.slice(0,12),0,0,0,1);o.setMatrixAt(i,root);o.setColorAt(i,new THREE.Color(...m.slice(12)));
  });
  o.computeBoundingSphere();
 }else o=new THREE.Mesh(geom,mat);
 o.name=part.name;o.matrixAutoUpdate=false;terrain.add(o);
}
for(const m of perf.meshes){
 let off=m.p;
 function next(n,T=Float32Array){const a=new T(abin,off,n);off+=n*4;return a}
 let p=next(m.count*3),n=next(m.count*3),vi=next(m.num,Uint32Array),uv=next(m.num*2),idx=next(m.idx,Uint32Array);
 let geo=new THREE.BufferGeometry();
 geo.setIndex(new THREE.BufferAttribute(idx,1));
 geo.setAttribute('uv',new THREE.BufferAttribute(uv,2));
 const a3=()=>new THREE.BufferAttribute(new Float32Array(m.num*3),3);
 let pp=a3(),nn=a3();geo.setAttribute('position',pp);geo.setAttribute('normal',nn);
 function update(pos,nrm){
  for(let i=0,j=0;i<m.num;i++,j+=3){
   let k=3*vi[i];
   pp.array[j]=pos[k];pp.array[j+1]=pos[k+1];pp.array[j+2]=pos[k+2];
   nn.array[j]=nrm[k];nn.array[j+1]=nrm[k+1];nn.array[j+2]=nrm[k+2];
  }
  pp.needsUpdate=nn.needsUpdate=true;
 }
 update(p,n);
 const mtl=viewport(await tex('Motion/Animation/Work/'+m.file),1,'cast',m.e?await tex('Motion/Animation/Work/'+m.e):null);
 const o=new THREE.Mesh(geo,mtl);o.name=m.key;o.frustumCulled=false;o.matrixAutoUpdate=false;
 sprites.push({o,update,m});cast.add(o);
}
function draw(frame){
 const snap=perf.frames[frame];let i=snap.p;
 cam.matrix.fromArray(snap.cam);cam.matrixWorldNeedsUpdate=true;cam.updateMatrixWorld(true);
 cam.fov=snap.angle;cam.updateProjectionMatrix();
 view.value.setFromMatrix4(cam.matrixWorld);
 proj.value.set(1/cam.projectionMatrix.elements[0],1/cam.projectionMatrix.elements[5]);
 for(let j=0;j<4;j++)feet.value[j].fromArray(snap.feet[j]);
 for(const {o,m,update} of sprites){
  o.matrix.fromArray(new Float32Array(abin,i,16));i+=64;
  o.matrixWorldNeedsUpdate=true;
  if(m.live){
   const n=m.count*3;
   update(new Float32Array(abin,i,n),new Float32Array(abin,i+n*4,n));i+=n*8;
  }
 }
 r.clear();sk.render(r);r.render(main,cam);
 return [r.info.render.calls,r.info.render.triangles,g.getError()];
}
const gpu=g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL);
const proof=draw(0);
window.videoReady={gpu,proof,num:perf.frames.length,fps:perf.fps};
window.draw=draw;
window.send=async function(out,nums,preview){
 for(const i of nums){
  const result=draw(i);
  if(result[2]!==0||g.isContextLost())throw Error('WebGL draw failure '+i);
  const blob=await new Promise(resolve=>r.domElement.toBlob(resolve,preview?'image/jpeg':'image/png',.968));
  const res=await fetch(out+'?frame='+i,{method:'POST',body:blob});
  if(!res.ok)throw Error('Frame '+i+' HTTP '+res.status);
 }
 return nums.length;
};
