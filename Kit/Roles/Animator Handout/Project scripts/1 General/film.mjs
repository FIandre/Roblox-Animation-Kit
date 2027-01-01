// film.mjs : lit film picture. Moon shadows, haze, ruby and energy light, low bloom, impact frames. The poses come from the approved bake.
import * as THREE from '/vendor/three.module.js';
import {FullScreenQuad} from '/vendor/Pass.js';
import {makeFX} from '/fx.mjs';
const q=new URLSearchParams(location.search);
const id=q.get('id'),W=+q.get('w'),H=+q.get('h'),still=q.has('still'),plain=q.has('plain');
const r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,alpha:false,stencil:false,powerPreference:'high-performance'});
r.setSize(W,H,false);r.setPixelRatio(1);r.autoClear=false;r.toneMapping=THREE.NoToneMapping;
document.body.appendChild(r.domElement);
const g=r.getContext();
const cam=new THREE.PerspectiveCamera(50,W/H,.3,2400);
cam.up.set(0,0,1);cam.matrixAutoUpdate=false;
const main=new THREE.Scene(),terrain=new THREE.Group(),cast=new THREE.Group(),fxg=new THREE.Group();
main.add(terrain,cast,fxg);
const loader=new THREE.TextureLoader(),textures=new Map();
function tex(name,wrap=true){
 if(!name)return null;
 if(!textures.has(name))textures.set(name,loader.loadAsync('/'+name).then(t=>{t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=wrap?8:1;if(wrap)t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}));
 return textures.get(name);
}
const work='/Motion/Animation/Work/'+id;
async function get(nm,as='json'){const x=await fetch(work+nm);if(!x.ok)throw Error(nm+' HTTP '+x.status);return x[as]()}
const [stage,mapbin,perf,abin,tall,time,light]=await Promise.all([get('-tall-set.json'),get('-tall-set.bin','arrayBuffer'),get('.json'),get('.bin','arrayBuffer'),get('-tall.json'),get('-time.json'),get('-light.json')]);
// ---- shared light -------------------------------------------------------
const V3=(...a)=>new THREE.Vector3(...a);
const moon=V3(...light.moon).normalize();
const NL=6,blue={value:Array.from({length:NL},()=>new THREE.Vector4(0,0,0,1))},blueC={value:Array.from({length:NL},()=>V3())};
const U={moon:{value:moon},sm0:{value:null},sm1:{value:null},sv0:{value:new THREE.Matrix4()},sv1:{value:new THREE.Matrix4()},tx:{value:new THREE.Vector2()},
 lampP:{value:V3(...light.lamp.pos)},lampD:{value:V3(...light.lamp.aim).sub(V3(...light.lamp.pos)).normalize()},lampR:{value:light.lamp.range},
 blue,blueC,ruby:{value:V3()},ink:{value:0},dbg:{value:0},feet:{value:[V3(),V3(),V3(),V3()]}};
const coef=k=>Object.fromEntries(['amb','sun','hemi','lamp','fog','lift'].map(n=>['c_'+n,{value:V3(...light[k][n])}]));
const common=`
 precision highp sampler2DShadow;
 uniform sampler2DShadow sm0,sm1;uniform mat4 sv0,sv1;uniform vec2 tx;
 uniform vec3 moon,lampP,lampD,ruby;uniform float lampR,ink,dbg;
 uniform vec4 blue[${NL}];uniform vec3 blueC[${NL}];
 uniform vec3 c_amb,c_sun,c_hemi,c_lamp,c_fog,c_lift;
 float pcf(sampler2DShadow m,vec4 s,float t,float b){
  vec3 p=s.xyz/s.w*.5+.5;if(min(p.x,p.y)<.002||max(p.x,p.y)>.998||p.z>1.)return 1.;
  float a=0.;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=texture(m,vec3(p.xy+vec2(i,j)*t*1.1,p.z-b));return a/9.;
 }
 float shade2(vec3 wp,vec3 n,float soft){
  vec3 o=wp+n*.10*soft+moon*.05;
  return min(pcf(sm0,sv0*vec4(o,1.),tx.x,.00012),pcf(sm1,sv1*vec4(wp+n*.07+moon*.04,1.),tx.y,.0002));
 }
 float lampAt(vec3 wp,vec3 n){
  vec3 l=lampP-wp;float d=length(l);l/=d;float f=max(0.,1.-pow(d/lampR,2.));
  return f*f*max(dot(n,l),0.)*smoothstep(.866,.95,dot(-l,lampD));
 }
 vec3 energy(vec3 wp,vec3 n){
  vec3 s=vec3(0.);
  for(int i=0;i<${NL};i++){vec3 l=blue[i].xyz-wp;float d=length(l);float f=max(0.,1.-d/blue[i].w);if(f>0.)s+=blueC[i]*f*f*max(0.,.22+.78*dot(n,l/d));}
  return s;
 }`;
const vert=`
 varying vec3 wp,wn,shade;varying vec2 st;varying float al;
 #ifdef FX
 attribute float ia;
 #endif
 void main(){
  vec4 pt=vec4(position,1.);vec3 nn=normal;shade=vec3(1.);st=vec2(0.);al=1.;
  #ifdef USE_COLOR
   shade=color;
  #endif
  #ifdef FX
   al=ia;
  #else
   st=uv;
  #endif
  #ifdef USE_INSTANCING
   pt=instanceMatrix*pt;mat3 it=mat3(instanceMatrix);nn=it*(nn/vec3(dot(it[0],it[0]),dot(it[1],it[1]),dot(it[2],it[2])));
  #endif
  #ifdef USE_INSTANCING_COLOR
   shade*=instanceColor;
  #endif
  vec4 w=modelMatrix*pt;wp=w.xyz;wn=normalize(mat3(modelMatrix)*nn);
  gl_Position=projectionMatrix*viewMatrix*w;
 }`;
const white=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);white.needsUpdate=true;
const black=new THREE.DataTexture(new Uint8Array([0,0,0,255]),1,1);black.needsUpdate=true;
const names=[...new Set(stage.map(k=>k.t||'none'))];
// kind: base | plant | cast | rock (untextured stone and dust of the effects)
function lit(map,kind,opacity=1,em=null,who='F',name=''){
 const c=kind==='cast',dust=kind==='dust',fx=kind==='rock'||dust;if(dust)opacity=.7;
 return new THREE.ShaderMaterial({side:THREE.DoubleSide,vertexColors:!c&&!fx,transparent:dust||opacity<.74,depthWrite:opacity>=.74,defines:dust?{FX:1,DUST:1}:fx?{FX:1}:{},
  // cast writes 1 into the stencil: see-through light never covers a fighter
  stencilWrite:true,stencilRef:c?1:0,stencilFunc:THREE.AlwaysStencilFunc,stencilZPass:THREE.ReplaceStencilOp,
  uniforms:{...U,...coef(c?'cast'+who:dust?'dust':kind==='plant'?'plant':'base'),diff:{value:map||white},emit:{value:em||black},cut:{value:dust?1:opacity},tid:{value:names.indexOf(name)},gain:{value:q.has('raw')?V3(1,1,1):V3(...(light.gain?.[name]||[1,1,1]))},plant:{value:kind==='plant'?1:0},far:{value:kind==='ridge'?1:0},cls:{value:c?.5:kind==='plant'?.25:0}},
  vertexShader:vert,fragmentShader:common+`
  uniform sampler2D diff,emit;uniform float cut,plant,cls,tid,far;uniform vec3 gain;
  varying vec3 wp,wn,shade;varying vec2 st;varying float al;
  float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
  float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
  void main(){
   vec4 t=texture2D(diff,st);if(plant>.5&&t.a<.3)discard;
   vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.),e=cameraPosition-wp;float d=length(e);e/=d;
   vec3 alb=shade*t.rgb*gain;
   float body=1.;
   #ifdef DUST
    float nz=vn(wp*.75)*.5+vn(wp*1.6)*.32+vn(wp*3.4)*.18;
    n=normalize(n+(vec3(vn(wp*1.1+7.),vn(wp*1.1+31.),vn(wp*1.1+53.))-.5)*1.5);
    body=smoothstep(.2,.95,max(dot(normalize(wn),e),-dot(normalize(wn),e))+(nz-.5)*1.7)*al;if(body<.01)discard;
   #endif
   float isCast=step(.4,cls);
   float s=shade2(wp,n,1.+isCast),nl=dot(n,moon);
   float sun=isCast>.5?smoothstep(-.12,.85,nl)*mix(.25,1.,s):max(nl,0.)*s;
   #ifdef FX
    sun=max(0.,.2+.8*nl)*mix(.35,1.,s);
   #endif
   float hemi=.5+.5*n.z,lamp=lampAt(wp,n),nv=max(dot(n,e),0.);
   float f=isCast>.5?0.:.93*(1.-exp(-pow(d/188.,3.)));
   if(dbg>.5){
    vec3 o=dbg<1.5?sqrt(alb):dbg<2.5?vec3(sun,hemi,f):vec3(isCast>.5?nv:lamp,cls+.125,(tid+.5)/255.);
    gl_FragColor=vec4(o,1.);return;
   }
   vec3 k=c_amb+c_sun*sun+c_hemi*hemi+c_lamp*(isCast>.5?nv:lamp)+energy(wp,n);
   if(isCast>.5)k-=energy(wp,n)*.55;
   vec3 rgb=alb*k*(1.-f)+c_fog*f+c_lift;
   if(isCast>.5){
    float rim=pow(1.-nv,3.)*smoothstep(-.2,.7,dot(n,normalize(vec3(-.24,.85,.45))));
    rgb+=vec3(.32,.62,1.)*rim*.16;
   }
   vec3 rl=ruby-wp;float rd=length(rl);rgb+=alb*vec3(1.,.115,.065)*.9*pow(max(0.,1.-rd/5.),2.)*max(0.,.3+.7*dot(n,rl/max(rd,.01)));
   rgb+=texture2D(emit,st).rgb*1.25;
   if(ink>.5){ // two-tone pictures: plain light and shadow, no haze
    float z=isCast>.5?dot(alb,vec3(.3,.5,.2))*(.55+.45*smoothstep(-.1,.5,nl))*3.4:sun*(.55+dot(alb,vec3(.3,.5,.2))*2.6)+.10*hemi;
    #ifdef FX
     z=sun*.6;
    #endif
    if(far>.5||d>420.)z=1.;
    rgb=vec3(z);
   }
   gl_FragColor=vec4(max(rgb,0.),isCast>.5?0.:cut*body);
  }`,...(opacity>=.74?{}:{blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor})});
}
// flat energy light: solid, see-through, or ink for the impact frames
function glow(kind){
 return new THREE.ShaderMaterial({side:THREE.DoubleSide,defines:{FX:1},transparent:true,depthWrite:kind==='solid',depthTest:kind!=='ink',
  stencilWrite:kind!=='solid',stencilRef:1,stencilFunc:kind==='solid'?THREE.AlwaysStencilFunc:THREE.NotEqualStencilFunc,
  blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,
  uniforms:{ink:U.ink},vertexShader:vert,fragmentShader:`uniform float ink;varying vec3 shade;varying float al;varying vec3 wp,wn;varying vec2 st;
  void main(){vec3 c=shade;float a=al;if(ink>.5){${kind==='ink'?'c=vec3(0.);a=1.;':kind==='solid'?'c=vec3(ink>1.5?0.:1.);a=1.;':'if(al<.99)discard;c=vec3(ink>1.5?0.:1.);'}}gl_FragColor=vec4(c,a);}`});
}
// ---- set ----------------------------------------------------------------
const depthOf=map=>new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{diff:{value:map||white},c:{value:map?1:0}},vertexShader:`varying vec2 st;void main(){st=uv;vec4 p=vec4(position,1.);
 #ifdef USE_INSTANCING
 p=instanceMatrix*p;
 #endif
 gl_Position=projectionMatrix*viewMatrix*modelMatrix*p;}`,fragmentShader:`uniform sampler2D diff;uniform float c;varying vec2 st;void main(){if(c>.5&&texture2D(diff,st).a<.3)discard;gl_FragColor=vec4(1.);}`});
const root=new THREE.Matrix4(),dplain=depthOf(null);
await Promise.all([...new Set(stage.map(k=>k.t).filter(Boolean))].map(k=>tex(k)));
for(const part of stage){
 const geom=new THREE.BufferGeometry(),ib=new THREE.InterleavedBuffer(new Float32Array(mapbin,part.p,part.v*11),11);
 for(const [name,m,p] of [['position',3,0],['normal',3,3],['uv',2,6],['color',3,8]])geom.setAttribute(name,new THREE.InterleavedBufferAttribute(ib,m,p,false));
 geom.setIndex(new THREE.BufferAttribute(new Uint32Array(mapbin,part.p+part.v*44,part.f*3),1));geom.computeBoundingSphere();
 const map=part.t?.endsWith('Tree0494q1_diff.png')?null:await tex(part.t);
 const mat=lit(map,part.kind==='plant'?'plant':part.kind==='ridge'?'ridge':'base',part.a,null,'',part.t||'none');
 if(part.a<.8){mat.polygonOffset=true;mat.polygonOffsetFactor=mat.polygonOffsetUnits=-1;mat.forceSinglePass=true}
 if(part.kind==='ridge')mat.depthWrite=true;
 let o;
 if(part.tr){o=new THREE.InstancedMesh(geom,mat,part.tr.length);part.tr.forEach((m,i)=>{root.set(...m.slice(0,12),0,0,0,1);o.setMatrixAt(i,root);o.setColorAt(i,new THREE.Color(...m.slice(12)))});o.computeBoundingSphere()}
 else o=new THREE.Mesh(geom,mat);
 o.name=part.name;o.matrixAutoUpdate=false;o.userData={mat,depth:part.kind==='plant'?depthOf(map):dplain,kind:part.kind,a:part.a};terrain.add(o);
}
// ---- cast ---------------------------------------------------------------
const actors=[];
for(const m of perf.meshes){
 let off=m.p;const next=(n,T=Float32Array)=>{const a=new T(abin,off,n);off+=n*4;return a};
 const p=next(m.count*3),n=next(m.count*3),vi=next(m.num,Uint32Array),uv=next(m.num*2),idx=next(m.idx,Uint32Array);
 const geo=new THREE.BufferGeometry();geo.setIndex(new THREE.BufferAttribute(idx,1));geo.setAttribute('uv',new THREE.BufferAttribute(uv,2));
 const a3=()=>new THREE.BufferAttribute(new Float32Array(m.num*3),3),pp=a3(),nn=a3();geo.setAttribute('position',pp);geo.setAttribute('normal',nn);
 const update=(pos,nrm)=>{for(let i=0,j=0;i<m.num;i++,j+=3){const k=3*vi[i];for(let h=0;h<3;h++){pp.array[j+h]=pos[k+h];nn.array[j+h]=nrm[k+h]}}pp.needsUpdate=nn.needsUpdate=true};
 update(p,n);
 const mat=lit(await tex('Motion/Animation/Work/'+m.file),'cast',1,m.e?await tex('Motion/Animation/Work/'+m.e):null,m.key[0]);
 const o=new THREE.Mesh(geo,mat);o.name=m.key;o.frustumCulled=false;o.matrixAutoUpdate=false;o.userData={mat,depth:dplain};
 actors.push({o,update,m});cast.add(o);
}
// ---- shadow maps --------------------------------------------------------
function shadowMap(size){
 const t=new THREE.WebGLRenderTarget(size,size,{depthBuffer:true,format:THREE.RedFormat,type:THREE.UnsignedByteType,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});
 t.depthTexture=new THREE.DepthTexture(size,size,THREE.UnsignedIntType);t.depthTexture.compareFunction=THREE.LessEqualCompare;t.depthTexture.minFilter=t.depthTexture.magFilter=THREE.LinearFilter;return t;
}
const S0=+(q.get('s0')||8192),S1=2048,m0=shadowMap(S0),m1=shadowMap(S1);U.tx.value.set(1/S0,1/S1);
const lcam=new THREE.OrthographicCamera(-1,1,1,-1,1,1400);lcam.up.set(0,0,1);
function moonPass(target,c,half,mat4,groups){
 lcam.left=lcam.bottom=-half;lcam.right=lcam.top=half;lcam.position.copy(c).addScaledVector(moon,700);lcam.lookAt(c);lcam.updateProjectionMatrix();lcam.updateMatrixWorld(true);
 mat4.multiplyMatrices(lcam.projectionMatrix,lcam.matrixWorldInverse);
 const hid=[];main.traverse(o=>{if(o.isMesh){const d=o.userData;if(!groups.includes(o.parent)||!d.depth||d.a<.74){if(o.visible){o.visible=false;hid.push(o)}}else o.material=d.depth}});
 r.setRenderTarget(target);r.clear();r.render(main,lcam);r.setRenderTarget(null);
 hid.forEach(o=>o.visible=true);main.traverse(o=>{if(o.isMesh&&o.userData.mat)o.material=o.userData.mat});
}
// ---- sky ----------------------------------------------------------------
const skyT=await Promise.all([0,1,2,3,4,5].map(i=>tex('Motion/Source/S1-'+i+'.jpg',false))),view={value:new THREE.Matrix3()},proj={value:new THREE.Vector2()};
const sk=new FullScreenQuad(new THREE.ShaderMaterial({depthWrite:false,depthTest:false,uniforms:{view,proj,ink:U.ink,dbg:U.dbg,gain:{value:V3(...light.sky)},...Object.fromEntries(skyT.map((t,i)=>['sky'+i,{value:t}]))},
 vertexShader:`varying vec2 v;void main(){gl_Position=vec4(position.xy,1.,1.);v=position.xy;}`,
 fragmentShader:`uniform sampler2D sky0,sky1,sky2,sky3,sky4,sky5;uniform mat3 view;uniform vec2 proj;uniform float ink,dbg;uniform vec3 gain;varying vec2 v;
 vec2 uvp(vec2 p){return .5+vec2(.5*0.769547,.50)*p;}
 void main(){vec3 d=view*vec3(proj*v,-1.),a=abs(d);vec4 c;
  if(a.z>max(a.y,a.x)){if(d.z>0.)c=texture2D(sky4,uvp(vec2(-d.x,d.y)/a.z));else c=texture2D(sky5,uvp(d.xy/a.z));}
  else if(a.y>a.x){if(d.y>0.)c=texture2D(sky0,uvp(d.xz/a.y));else c=texture2D(sky2,uvp(vec2(-d.x,d.z)/a.y));}
  else{if(d.x>0.)c=texture2D(sky1,uvp(vec2(-d.y,d.z)/a.x));else c=texture2D(sky3,uvp(d.yz/a.x));}
  c.rgb*=gain;if(ink>.5)c.rgb=vec3(1.);if(dbg>.5)c.rgb=dbg>2.5?vec3(0.,1.,0.):vec3(0.);gl_FragColor=vec4(c.rgb,1.);}`}));
// ---- picture finishing ----------------------------------------------------
const hdr=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4,stencilBuffer:true,depthBuffer:true});
const small=[4,8].flatMap(k=>[0,1].map(()=>new THREE.WebGLRenderTarget(W/k|0,H/k|0,{type:THREE.HalfFloatType,depthBuffer:false})));
const vq=`varying vec2 v;void main(){gl_Position=vec4(position.xy,1.,1.);v=position.xy*.5+.5;}`;
const pass=(u,f)=>new FullScreenQuad(new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:u,vertexShader:vq,fragmentShader:f}));
const bright=pass({t:{value:null},px:{value:V3()}},`uniform sampler2D t;uniform vec3 px;varying vec2 v;void main(){vec3 s=vec3(0.);for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){vec3 c=min(texture2D(t,v+vec2(i,j)*px.xy*1.3).rgb,2.);float l=max(c.r,max(c.g,c.b));s+=c*max(0.,l-px.z)/max(l,.001);}gl_FragColor=vec4(s/9.,1.);}`);
const blur=pass({t:{value:null},px:{value:new THREE.Vector2()}},`uniform sampler2D t;uniform vec2 px;varying vec2 v;void main(){vec3 s=texture2D(t,v).rgb*.16;float w=.16;for(int i=1;i<8;i++){float k=exp(-float(i*i)/18.)*.16;s+=(texture2D(t,v+px*float(i)).rgb+texture2D(t,v-px*float(i)).rgb)*k;w+=2.*k;}gl_FragColor=vec4(s/w,1.);}`);
const end=pass({t:{value:null},b0:{value:null},b1:{value:null},px:{value:new THREE.Vector2(1/W,1/H)},bloom:{value:.16},mode:{value:0},mixin:{value:0},th:{value:.3},dbg:U.dbg},`
 uniform sampler2D t,b0,b1;uniform vec2 px;uniform float bloom,mode,mixin,th,dbg;varying vec2 v;
 float tone(vec2 p){return dot(texture2D(t,p).rgb,vec3(.3,.5,.2));}
 void main(){
  vec4 c=texture2D(t,v);if(dbg>.5){gl_FragColor=vec4(c.rgb,1.);return;}
  vec3 o=c.rgb+(texture2D(b0,v).rgb+texture2D(b1,v).rgb)*bloom;
  o=mix(o,1.-exp(-(o-.72)/.28)*.28,step(.72,o));
  if(mode>.5){
   float l=smoothstep(th*.86,th*1.14,tone(v)),a0=1.,a1=0.;
   for(int i=0;i<12;i++){float a=float(i)*.5236;float k=texture2D(t,v+vec2(cos(a),sin(a))*px*2.6).a;a0=min(a0,k);a1=max(a1,k);}
   l*=1.-smoothstep(.35,.75,a1-a0);
   if(mode>1.5&&mode<2.5)l=1.-l;if(mode>2.5&&texture2D(t,v).r>.99&&a1>.9)l*=.22;
   o=mode>2.5?mix(vec3(.012,.030,.13),vec3(.15,.34,.82),l):vec3(l);
  }
  gl_FragColor=vec4(o,1.);
  #include <colorspace_fragment>
 }`);
// ---- effects ----------------------------------------------------------------
let ground=()=>null;
{const ray=new THREE.Raycaster(),solid=terrain.children.filter(o=>o.userData.a>=.74);ray.firstHitOnly=false;
 ground=(from,dir,far)=>{ray.set(from,dir);ray.far=far;const h=ray.intersectObjects(solid,false)[0];return h?{p:h.point,n:h.face.normal.clone(),d:h.distance}:null}}
main.updateMatrixWorld(true);
const fx=plain?null:await makeFX({THREE,id,time,tall,perf,group:fxg,lit,glow,depth:dplain,ground,U});
moonPass(m0,V3(...light.shadow.at),light.shadow.half,U.sv0.value,[terrain]);U.sm0.value=m0.depthTexture;U.sm1.value=m1.depthTexture;
const mid=V3();
function draw(frame,dbg=0){
 const snap=perf.frames[frame],shot=still?perf.frames[0]:tall.frames[frame];let i=snap.p;
 cam.matrix.fromArray(shot.cam);cam.fov=shot.angle;cam.updateProjectionMatrix();cam.matrixWorldNeedsUpdate=true;cam.updateMatrixWorld(true);
 view.value.setFromMatrix4(cam.matrixWorld);proj.value.set(1/cam.projectionMatrix.elements[0],1/cam.projectionMatrix.elements[5]);
 for(const {o,m,update} of actors){o.matrix.fromArray(new Float32Array(abin,i,16));i+=64;o.matrixWorldNeedsUpdate=true;if(m.live){const n=m.count*3;update(new Float32Array(abin,i,n),new Float32Array(abin,i+n*4,n));i+=n*8}}
 U.ruby.value.fromArray(snap.top);U.dbg.value=dbg;
 const F=V3(...tall.F[frame]),B=V3(...tall.B[frame]);
 blueC.value.forEach(c=>c.set(0,0,0));
 const look=fx?fx.step(frame,cam):{mode:0};
 U.ink.value=look.mode;
 mid.copy(F).add(B).multiplyScalar(.5);moonPass(m1,mid,F.distanceTo(B)/2+14,U.sv1.value,[cast,fxg]);
 r.setRenderTarget(hdr);r.clear();sk.render(r);r.render(main,cam);
 const info=[r.info.render.calls,r.info.render.triangles];
 r.setRenderTarget(null);
 if(!dbg&&!look.mode){
  let src=hdr.texture;
  for(const k of [0,1]){
   const [a,b]=[small[k*2],small[k*2+1]];
   bright.material.uniforms.t.value=src;bright.material.uniforms.px.value.set(1/a.width,1/a.height,k?0:.82);r.setRenderTarget(a);bright.render(r);
   blur.material.uniforms.t.value=a.texture;blur.material.uniforms.px.value.set(1/a.width,0);r.setRenderTarget(b);blur.render(r);
   blur.material.uniforms.t.value=b.texture;blur.material.uniforms.px.value.set(0,1/a.height);r.setRenderTarget(a);blur.render(r);src=a.texture;
  }
 }
 const e=end.material.uniforms;e.t.value=hdr.texture;e.b0.value=small[0].texture;e.b1.value=small[2].texture;e.mode.value=look.mode;e.th.value=look.th||.3;
 r.setRenderTarget(null);end.render(r);
 return [...info,g.getError()];
}
const gpu=g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL);
window.names=names;window.videoReady={names:q.has('raw')?names:undefined,gpu,proof:draw(0),num:perf.frames.length,fps:perf.fps,fx:fx?.info};
window.send=async function(out,nums,jpg,dbg=0){
 for(const i of nums){
  const x=draw(i,dbg);if(x[2]!==0||g.isContextLost())throw Error('WebGL draw failure '+i);
  const blob=await new Promise(ok=>r.domElement.toBlob(ok,jpg?'image/jpeg':'image/png',.97));
  const res=await fetch(out+'?frame='+i,{method:'POST',body:blob});if(!res.ok)throw Error('Frame '+i+' HTTP '+res.status);
 }
 return nums.length;
};
