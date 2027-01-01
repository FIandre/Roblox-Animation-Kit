// Plain, unlit view of the baked motion: soft sky light, haze for depth, contact shade under the feet. No effects.
import * as THREE from '/three/three.module.js';
import {FullScreenQuad} from '/three/Pass.js';
const q=new URLSearchParams(location.search),name=q.get('name'),format=q.get('format'),W=+q.get('w'),H=+q.get('h');
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(W,H,false);r.autoClear=false;document.body.appendChild(r.domElement);
const cam=new THREE.PerspectiveCamera(50,W/H,.15,2600);cam.matrixAutoUpdate=false;
const main=new THREE.Scene(),loader=new THREE.TextureLoader(),kept=new Map(),url=f=>'/Work/'+encodeURIComponent(f);
const tex=f=>{if(!f)return null;if(!kept.has(f))kept.set(f,loader.loadAsync(url(f)).then(t=>{t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}));return kept.get(f)};
const get=async(f,as='json')=>{const a=await fetch(url(f));if(!a.ok)throw Error('Missing: Work/'+f);return a[as]()};
const [film,shot,bin]=await Promise.all([get(name+'.json'),get(name+'-cam.json'),get(name+'.bin','arrayBuffer')]);
const [set,setbin]=await Promise.all([get(shot.set+'-set.json'),get(shot.set+'-set.bin','arrayBuffer')]);
const SKY='vec3 skyc(float h){return mix(vec3(.23,.31,.44),vec3(.035,.07,.17),smoothstep(-.02,.75,h));}';
const view={value:new THREE.Matrix3()},proj={value:new THREE.Vector2()},feet={value:[0,1,2,3].map(()=>new THREE.Vector3())};
const sky=new FullScreenQuad(new THREE.ShaderMaterial({depthWrite:false,depthTest:false,uniforms:{view,proj},
 vertexShader:'varying vec2 v;void main(){gl_Position=vec4(position.xy,1.,1.);v=position.xy;}',
 fragmentShader:SKY+'uniform mat3 view;uniform vec2 proj;varying vec2 v;void main(){vec3 d=normalize(view*vec3(proj*v,-1.));gl_FragColor=vec4(skyc(d.z),1.);\n#include <colorspace_fragment>\n}'}));
const white=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);white.needsUpdate=true;
function plain(map,actor,glow){return new THREE.ShaderMaterial({side:THREE.DoubleSide,vertexColors:!actor,
 uniforms:{map:{value:map||white},glow:{value:glow||white},hasGlow:{value:glow?1:0},actor:{value:actor?1:0},feet},
 vertexShader:`varying vec3 wp,wn,shade;varying vec2 st;void main(){shade=vec3(1.);
 #ifdef USE_COLOR
 shade=color;
 #endif
 vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;st=uv;wn=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}`,
 fragmentShader:SKY+`uniform sampler2D map,glow;uniform float actor,hasGlow;uniform vec3 feet[4];varying vec3 wp,wn,shade;varying vec2 st;
 void main(){vec4 t=texture2D(map,st);if(actor<.5&&t.a<.3)discard;vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.);float up=clamp(.52+.48*dot(n,normalize(vec3(-.3,-.26,.9))),0.,1.);vec3 c;
  if(actor>.5){c=t.rgb*(.50+.43*up);if(hasGlow>.5)c+=texture2D(glow,st).rgb;}
  else{c=t.rgb*shade*(.55+.75*up);float d=distance(wp,cameraPosition);
   if(n.z>.16&&d<120.){float ao=0.;for(int i=0;i<4;i++){vec3 l=wp-feet[i];float a=dot(l.xy,l.xy);ao=max(ao,exp2(-a*2.15-abs(l.z+.23)*3.)*.52+exp2(-a*.36-abs(l.z+.22)*1.85)*.22);}c*=1.-ao;}
   c=mix(c,skyc(0.),smoothstep(60.,900.,d)*.92);}
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
 }`})}
for(const p of set){
 const g=new THREE.BufferGeometry(),ib=new THREE.InterleavedBuffer(new Float32Array(setbin,p.p,p.v*11),11);
 for(const [n,m,o] of [['position',3,0],['normal',3,3],['uv',2,6],['color',3,8]])g.setAttribute(n,new THREE.InterleavedBufferAttribute(ib,m,o,false));
 const o=new THREE.Mesh(g,plain(await tex(p.t),false));o.frustumCulled=false;main.add(o);
}
const cast=[];
for(const m of film.meshes){
 let off=m.p;const next=(n,T=Float32Array)=>{const a=new T(bin,off,n);off+=n*4;return a};
 const p=next(m.count*3),n=next(m.count*3),vi=next(m.num,Uint32Array),uv=next(m.num*2),idx=next(m.idx,Uint32Array),g=new THREE.BufferGeometry();
 const pp=new THREE.BufferAttribute(new Float32Array(m.num*3),3),nn=new THREE.BufferAttribute(new Float32Array(m.num*3),3);
 g.setIndex(new THREE.BufferAttribute(idx,1));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setAttribute('position',pp);g.setAttribute('normal',nn);
 const fill=(a,b)=>{for(let i=0,j=0;i<m.num;i++,j+=3){const k=3*vi[i];for(let e=0;e<3;e++){pp.array[j+e]=a[k+e];nn.array[j+e]=b[k+e]}}pp.needsUpdate=nn.needsUpdate=true};fill(p,n);
 const o=new THREE.Mesh(g,plain(await tex(m.file),true,m.e?await tex(m.e):null));o.frustumCulled=false;o.matrixAutoUpdate=false;main.add(o);cast.push({o,m,fill});
}
function draw(f){
 let i=film.frames[f].p;const c=shot[format][f];
 cam.matrix.fromArray(c.cam);cam.matrixWorldNeedsUpdate=true;cam.updateMatrixWorld(true);cam.fov=c.angle;cam.updateProjectionMatrix();
 view.value.setFromMatrix4(cam.matrixWorld);proj.value.set(1/cam.projectionMatrix.elements[0],1/cam.projectionMatrix.elements[5]);
 shot.feet[f].forEach((p,j)=>feet.value[j].fromArray(p));
 for(const {o,m,fill} of cast){o.matrix.fromArray(new Float32Array(bin,i,16));o.matrixWorldNeedsUpdate=true;i+=64;if(m.live){const n=m.count*3;fill(new Float32Array(bin,i,n),new Float32Array(bin,i+n*4,n));i+=n*8}}
 r.clear();sky.render(r);r.render(main,cam);return r.getContext().getError();
}
window.send=async(nums,video)=>{for(const f of nums){if(draw(f)||r.getContext().isContextLost())throw Error('Drawing failed at picture '+f);
 const b=await new Promise(k=>r.domElement.toBlob(k,video?'image/jpeg':'image/png',.968));const a=await fetch('/frame?frame='+f,{method:'POST',body:b});if(!a.ok)throw Error('Picture '+f+' was not stored')}};
draw(0);window.ready=true;
