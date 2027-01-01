// stageB.mjs : the owner's castle world "Moonrise" at night, drawn exactly as picture 0 of the fight SP3 v03 (set, sky, light, fog, tone, glow
// copied from Animation/Build/kitfilm.mjs), with the castle whole. Outside everything is Studio axes (Y up, -Z north); inside the world is Z up, as in the fight.
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
const SRC='/',SET='SP3';
const DECODE=`vec3 lin(vec3 c){return mix(c/12.92,pow((max(c,0.)+.055)/1.055,vec3(2.4)),step(.04045,c));}`;
export async function stageB(T,canvas,{width:W,height:H,high=true}={}){
 const V3=(...a)=>new T.Vector3(...a),S2B=new T.Matrix4().set(1,0,0,0, 0,0,-1,0, 0,1,0,0, 0,0,0,1),toB=a=>V3(a[0],-a[2],a[1]);
 const r=new T.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true,alpha:false,stencil:false,powerPreference:'high-performance'});
 r.setPixelRatio(1);r.setSize(W,H,false);r.autoClear=false;r.toneMapping=T.NoToneMapping;const g=r.getContext();
 const main=new T.Scene(),terrain=new T.Group(),people=new T.Group(),spells=new T.Group();main.add(terrain,people,spells);
 for(const o of [people,spells]){o.matrixAutoUpdate=false;o.matrix.copy(S2B)}
 const get=async(f,as='json')=>{const x=await fetch(SRC+SET+f);if(!x.ok)throw Error(SET+f+' HTTP '+x.status);return x[as]()};
 const [set,bin,light]=await Promise.all([get('-tall-set.json'),get('-tall-set.bin','arrayBuffer'),get('-light.json')]);
 const tl=new T.TextureLoader(),texs=new Map(),tex=(n,wrap=true)=>{if(!n)return null;if(!texs.has(n))texs.set(n,tl.loadAsync(SRC+n).then(t=>{t.colorSpace=T.SRGBColorSpace;t.anisotropy=wrap?8:1;if(wrap)t.wrapS=t.wrapT=T.RepeatWrapping;return t}));return texs.get(n)};
 // ---- shared light
 const moon=V3(...light.moon).normalize(),NL=8,blue={value:Array.from({length:NL},()=>new T.Vector4(0,0,0,1))},blueC={value:Array.from({length:NL},()=>V3())};
 const U={moon:{value:moon},sm0:{value:null},sm1:{value:null},sm2:{value:null},sv0:{value:new T.Matrix4()},sv1:{value:new T.Matrix4()},sv2:{value:new T.Matrix4()},tx:{value:V3()},soft:{value:1},
  lampP:{value:V3(...light.lamp.pos)},lampD:{value:V3(...light.lamp.aim).sub(V3(...light.lamp.pos)).normalize()},lampR:{value:light.lamp.range},
  blue,blueC,ruby:{value:V3(0,0,-1e4)},flash:{value:V3()},dim:{value:1},haze:{value:188},clock:{value:0}};
 const coef=k=>Object.fromEntries(['amb','sun','hemi','lamp','fog','lift'].map(n=>['c_'+n,{value:V3(...light[k][n])}]));
 const vert=`
 varying vec3 wp,wn,shade;varying vec2 st;
 #ifdef TONED
 attribute vec3 tone;
 #endif
 void main(){
  vec4 pt=vec4(position,1.);vec3 nn=normal;shade=vec3(1.);st=uv;
  #ifdef USE_COLOR
   shade=color;
  #endif
  #ifdef TONED
   shade=tone;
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
 const frag=`
 precision highp sampler2DShadow;
 uniform sampler2DShadow sm0,sm1,sm2;uniform mat4 sv0,sv1,sv2;uniform vec3 tx;
 uniform vec3 moon,lampP,lampD,ruby,flash;uniform float lampR,dim,haze,soft;
 uniform vec4 blue[${NL}];uniform vec3 blueC[${NL}];
 uniform vec3 c_amb,c_sun,c_hemi,c_lamp,c_fog,c_lift;
 uniform sampler2D diff,emit;uniform float cut,plant;uniform vec3 gain;
 varying vec3 wp,wn,shade;varying vec2 st;
 ${DECODE}
 float pcf(sampler2DShadow m,vec4 s,float t,float b){
  vec3 p=s.xyz/s.w*.5+.5;if(min(p.x,p.y)<.002||max(p.x,p.y)>.998||p.z>1.)return 1.;
  if(soft<.5)return texture(m,vec3(p.xy,p.z-b));
  float a=0.;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=texture(m,vec3(p.xy+vec2(i,j)*t*1.1,p.z-b));return a/9.;
 }
 // sm0 the castle, sm1 the people near the camera, sm2 everybody (only when they do not all fit into sm1)
 float shade2(vec3 wp,vec3 n,float k){
  vec3 o=wp+n*.10*k+moon*.05,q=wp+n*.07+moon*.04;
  float s=min(pcf(sm0,sv0*vec4(o,1.),tx.x,.00012),pcf(sm1,sv1*vec4(q,1.),tx.y,.0002));
  return tx.z>0.?min(s,pcf(sm2,sv2*vec4(wp+n*.16+moon*.09,1.),tx.z,.0003)):s;
 }
 float lampAt(vec3 wp,vec3 n){
  vec3 l=lampP-wp;float d=length(l);l/=d;float f=max(0.,1.-pow(d/lampR,2.));
  return f*f*max(dot(n,l),0.)*smoothstep(.866,.95,dot(-l,lampD));
 }
 vec3 energy(vec3 wp,vec3 n){
  vec3 s=vec3(0.);
  for(int i=0;i<${NL};i++){vec3 l=blue[i].xyz-wp;float d=length(l);float f=max(0.,1.-d/blue[i].w);if(f>0.)s+=blueC[i]*f*f*max(0.,.22+.78*dot(n,l/d));}
  return s;
 }
 void main(){
  vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.),e=cameraPosition-wp;float d=length(e);e/=d;vec3 own=vec3(0.);
  #ifdef TONED
   vec3 alb=lin(shade);own=alb*1.1*smoothstep(1.,1.3,max(shade.r,max(shade.g,shade.b)));
  #else
   vec4 t=texture2D(diff,st);if(plant>.5&&t.a<.3)discard;
   #ifdef RAW
    t.rgb=lin(t.rgb);
   #endif
   vec3 alb=shade*t.rgb*gain;
  #endif
  #ifdef CAST
   const float isCast=1.;
  #else
   const float isCast=0.;
  #endif
  float s=shade2(wp,n,1.+isCast),nl=dot(n,moon);
  float sun=isCast>.5?smoothstep(-.12,.85,nl)*mix(.25,1.,s):max(nl,0.)*s;
  float hemi=.5+.5*n.z,lamp=lampAt(wp,n),nv=max(dot(n,e),0.);
  float f=isCast>.5?0.:.93*(1.-exp(-pow(d/haze,3.)));
  vec3 k=(c_amb+c_sun*sun+c_hemi*hemi+c_lamp*(isCast>.5?nv:lamp))*mix(dim,1.,isCast*.75)+energy(wp,n)*(1.-.55*isCast)+flash*(.35+.65*hemi);
  vec3 rgb=alb*k*(1.-f)+(c_fog*dim+flash*.10)*f+c_lift;
  if(isCast>.5){float rim=pow(1.-nv,3.)*smoothstep(-.2,.7,dot(n,normalize(vec3(-.24,.85,.45))));rgb+=vec3(.32,.62,1.)*rim*.16;}
  vec3 rl=ruby-wp;float rd=length(rl);rgb+=alb*vec3(1.,.115,.065)*.9*pow(max(0.,1.-rd/5.),2.)*max(0.,.3+.7*dot(n,rl/max(rd,.01)));
  #ifdef EMIT
   rgb+=lin(texture2D(emit,st).rgb)*1.25;
  #endif
  gl_FragColor=vec4(max(rgb+own*(1.-f),0.),isCast>.5?0.:cut);
 }`;
 const white=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);white.needsUpdate=true;
 const depthOf=map=>new T.ShaderMaterial({side:T.DoubleSide,uniforms:{diff:{value:map||white},c:{value:map?1:0}},vertexShader:`varying vec2 st;void main(){st=uv;vec4 p=vec4(position,1.);
  #ifdef USE_INSTANCING
  p=instanceMatrix*p;
  #endif
  gl_Position=projectionMatrix*viewMatrix*modelMatrix*p;}`,fragmentShader:`uniform sampler2D diff;uniform float c;varying vec2 st;void main(){if(c>.5&&texture2D(diff,st).a<.3)discard;gl_FragColor=vec4(1.);}`}),dplain=depthOf(null);
 const lit=(map,kind,opacity=1,name='')=>new T.ShaderMaterial({side:T.DoubleSide,vertexColors:true,transparent:opacity<.74,depthWrite:opacity>=.74,
  stencilWrite:true,stencilRef:0,stencilFunc:T.AlwaysStencilFunc,stencilZPass:T.ReplaceStencilOp,
  uniforms:{...U,...coef(kind==='plant'?'plant':'base'),diff:{value:map||white},cut:{value:opacity},gain:{value:V3(...(light.gain?.[name]||[1,1,1]))},plant:{value:kind==='plant'?1:0}},vertexShader:vert,fragmentShader:frag,
  ...(opacity>=.74?{}:{blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor})});
 /** map: albedo picture (NoColorSpace) or null; emit: shining picture or null; toned: colour from attribute "tone".
  *  o.who 'F' (default) | 'B' = the fight's light for Frieren or femme; o.stone = lit like the fight's golem (with haze, spells may cover it). */
 const castMaterial=(map=null,emit=null,toned=false,o={})=>{
  const defines={};if(!o.stone)defines.CAST=1;if(toned)defines.TONED=1;else if(map&&map.colorSpace!==T.SRGBColorSpace)defines.RAW=1;if(emit)defines.EMIT=1;
  const m=new T.ShaderMaterial({side:T.DoubleSide,defines,stencilWrite:true,stencilRef:o.stone?0:1,stencilFunc:T.AlwaysStencilFunc,stencilZPass:T.ReplaceStencilOp,
   uniforms:{...U,...coef(o.stone?'golem':'cast'+(o.who||'F')),diff:{value:map||white},emit:{value:emit},cut:{value:1},gain:{value:V3(1,1,1)},plant:{value:0}},vertexShader:vert,fragmentShader:frag});
  m.userData.caster=true;return m};
 // ---- the set
 await Promise.all([...new Set(set.map(k=>k.t).filter(Boolean))].map(k=>tex(k)));
 const M=new T.Matrix4();
 for(const p of set){
  const geom=new T.BufferGeometry(),ib=new T.InterleavedBuffer(new Float32Array(bin,p.p,p.v*11),11);
  for(const [n,m,q] of [['position',3,0],['normal',3,3],['uv',2,6],['color',3,8]])geom.setAttribute(n,new T.InterleavedBufferAttribute(ib,m,q,false));
  geom.setIndex(new T.BufferAttribute(new Uint32Array(bin,p.p+p.v*44,p.f*3),1));geom.computeBoundingSphere();
  const map=p.t?.endsWith('Tree0494q1_diff.png')?null:await tex(p.t),mat=lit(map,p.kind,p.a,p.t||'none');
  if(p.a<.8){mat.polygonOffset=true;mat.polygonOffsetFactor=mat.polygonOffsetUnits=-1;mat.forceSinglePass=true}
  if(p.kind==='ridge')mat.depthWrite=true;
  let o;if(p.tr){o=new T.InstancedMesh(geom,mat,p.tr.length);p.tr.forEach((m,i)=>{M.set(...m.slice(0,12),0,0,0,1);o.setMatrixAt(i,M);o.setColorAt(i,new T.Color(...m.slice(12)))});o.computeBoundingSphere()}else o=new T.Mesh(geom,mat);
  o.name=p.name;o.matrixAutoUpdate=false;o.userData={depth:p.kind==='plant'?depthOf(map):dplain,a:p.a};terrain.add(o);
 }
 // ---- moon shadows
 const shadowMap=n=>{const t=new T.WebGLRenderTarget(n,n,{depthBuffer:true,format:T.RedFormat,type:T.UnsignedByteType,minFilter:T.NearestFilter,magFilter:T.NearestFilter});
  t.depthTexture=new T.DepthTexture(n,n,T.UnsignedIntType);t.depthTexture.compareFunction=T.LessEqualCompare;t.depthTexture.minFilter=t.depthTexture.magFilter=T.LinearFilter;return t};
 const S0=high?8192:4096,S1=2048,m0=shadowMap(S0),m1=shadowMap(S1),m2=shadowMap(S1);U.sm0.value=m0.depthTexture;U.sm1.value=m1.depthTexture;U.sm2.value=m2.depthTexture;U.tx.value.set(1/S0,1/S1,0);
 const lcam=new T.OrthographicCamera(-1,1,1,-1,1,1400);lcam.up.set(0,0,1);
 const depthFor=o=>o.userData.depth||(o.material.userData.caster&&!o.userData.noShadow?dplain:null);
 function moonPass(target,c,half,mat4,want){ // want(o): does this mesh throw a shadow into this map?
  lcam.left=lcam.bottom=-half;lcam.right=lcam.top=half;lcam.position.copy(c).addScaledVector(moon,700);lcam.lookAt(c);lcam.updateProjectionMatrix();lcam.updateMatrixWorld(true);
  mat4.multiplyMatrices(lcam.projectionMatrix,lcam.matrixWorldInverse);
  const hid=[],kept=[];main.traverse(o=>{if(!(o.isMesh||o.isPoints||o.isLine||o.isSprite)||!o.visible)return;const d=o.isMesh&&want(o)&&depthFor(o);if(d){kept.push([o,o.material]);o.material=d}else{o.visible=false;hid.push(o)}});
  r.setRenderTarget(target);r.clear();if(kept.length)r.render(main,lcam);r.setRenderTarget(null);
  for(const o of hid)o.visible=true;for(const [o,m] of kept)o.material=m;
 }
 const inside=(o,p)=>{for(;o;o=o.parent)if(o===p)return true;return false};
 /** the castle's own shadows; meshes in w.scene with userData.far=true are put into this map too. Call it again when one of them has moved. */
 function far(){main.updateMatrixWorld(true);const own=new Set();people.traverse(o=>{if(o.isMesh&&o.userData.far)own.add(o)});
  moonPass(m0,V3(...light.shadow.at),light.shadow.half,U.sv0.value,o=>o.parent===terrain?o.userData.a>=.74:own.has(o))}
 const ball=new T.Sphere(),frus=new T.Frustum(),box=new T.Box3(),box2=new T.Box3(),size=V3();
 function near(cam){ // the closest people into the fine map, everybody into the wide one if they stand too far apart
  const L=[];people.traverseVisible(o=>{if(!o.isMesh||o.userData.far||!depthFor(o))return;let s;
   if(o.isInstancedMesh){o.computeBoundingSphere();s=o.boundingSphere}else{if(!o.geometry.boundingSphere||o.userData.live)o.geometry.computeBoundingSphere();s=o.geometry.boundingSphere}
   ball.copy(s).applyMatrix4(o.matrixWorld);if(!(ball.radius>=0))return;L.push({o,c:ball.center.clone(),r:ball.radius,d:ball.center.distanceTo(cam.position)-ball.radius})});
  frus.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
  const V=L.filter(q=>frus.intersectsSphere(ball.set(q.c,q.r+12))).sort((a,b)=>a.d-b.d);
  const grow=(q,b)=>b.expandByPoint(size.copy(q.c).addScalar(q.r)).expandByPoint(size.copy(q.c).addScalar(-q.r)),halfOf=b=>b.getSize(size).length()/2;
  const fit=(list,b,cap)=>{b.makeEmpty();const inn=new Set();for(const q of list){box2.copy(b);grow(q,box2);if(inn.size&&halfOf(box2)>cap)continue;b.copy(box2);inn.add(q.o)}return inn};
  const a=fit(V,box,46);moonPass(m1,a.size?box.getCenter(V3()):V3(0,0,0),Math.max(14,halfOf(box)+2),U.sv1.value,o=>a.has(o));
  if(V.length>a.size){const b=fit(V,box,320);moonPass(m2,box.getCenter(V3()),Math.max(30,halfOf(box)+4),U.sv2.value,o=>b.has(o));U.tx.value.z=1/S1}else U.tx.value.z=0;
 }
 // ---- sky
 const cam=new T.PerspectiveCamera(50,W/H,.3,2400);cam.up.set(0,0,1);
 const view={value:new T.Matrix3()},proj={value:new T.Vector2()},skyT=await Promise.all([0,1,2,3,4,5].map(i=>tex('Motion/Source/S1-'+i+'.jpg',false)));
 const sk=new FullScreenQuad(new T.ShaderMaterial({depthWrite:false,depthTest:false,uniforms:{view,proj,flash:U.flash,dim:U.dim,gain:{value:V3(...light.sky)},...Object.fromEntries(skyT.map((t,i)=>['sky'+i,{value:t}]))},
  vertexShader:`varying vec2 v;void main(){gl_Position=vec4(position.xy,1.,1.);v=position.xy;}`,
  fragmentShader:`uniform sampler2D sky0,sky1,sky2,sky3,sky4,sky5;uniform mat3 view;uniform vec2 proj;uniform float dim;uniform vec3 gain,flash;varying vec2 v;
  vec2 uvp(vec2 p){return .5+vec2(.5*0.769547,.50)*p;}
  void main(){vec3 d=view*vec3(proj*v,-1.),a=abs(d);vec4 c;
   if(a.z>max(a.y,a.x)){if(d.z>0.)c=texture2D(sky4,uvp(vec2(-d.x,d.y)/a.z));else c=texture2D(sky5,uvp(d.xy/a.z));}
   else if(a.y>a.x){if(d.y>0.)c=texture2D(sky0,uvp(d.xz/a.y));else c=texture2D(sky2,uvp(vec2(-d.x,d.z)/a.y));}
   else{if(d.x>0.)c=texture2D(sky1,uvp(vec2(-d.y,d.z)/a.x));else c=texture2D(sky3,uvp(d.yz/a.x));}
   gl_FragColor=vec4(c.rgb*gain*dim+flash*.09,1.);}`}));
 // ---- finishing: bloom that spares the people, soft shoulder, sRGB
 const target=n=>new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,samples:n,stencilBuffer:true,depthBuffer:true}),plain=target(0),fine=high?target(4):plain;
 const small=[2,4,12].flatMap(k=>[0,1].map(()=>new T.WebGLRenderTarget(W/k|0,H/k|0,{type:T.HalfFloatType,depthBuffer:false})));
 const pass=(u,f)=>new FullScreenQuad(new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:u,vertexShader:`varying vec2 v;void main(){gl_Position=vec4(position.xy,1.,1.);v=position.xy*.5+.5;}`,fragmentShader:f}));
 const bright=pass({t:{value:null},px:{value:V3()}},`uniform sampler2D t;uniform vec3 px;varying vec2 v;void main(){vec3 s=vec3(0.);for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){vec4 q=texture2D(t,v+vec2(i,j)*px.xy*1.3);vec3 c=min(q.rgb,1.6)*(px.z>0.?smoothstep(.2,.9,q.a):1.);float l=max(c.r,max(c.g,c.b));s+=c*max(0.,l-px.z)/max(l,.001);}gl_FragColor=vec4(s/9.,1.);}`);
 const blur=pass({t:{value:null},px:{value:new T.Vector2()}},`uniform sampler2D t;uniform vec2 px;varying vec2 v;void main(){vec3 s=texture2D(t,v).rgb*.16;float w=.16;for(int i=1;i<8;i++){float k=exp(-float(i*i)/18.)*.16;s+=(texture2D(t,v+px*float(i)).rgb+texture2D(t,v-px*float(i)).rgb)*k;w+=2.*k;}gl_FragColor=vec4(s/w,1.);}`);
 const end=pass({t:{value:null},b0:{value:small[0].texture},b1:{value:small[2].texture},b2:{value:small[4].texture},bloom:{value:V3(.34,.40,.34)}},`
  uniform sampler2D t,b0,b1,b2;uniform vec3 bloom;varying vec2 v;
  void main(){vec4 c=texture2D(t,v);
   vec3 o=c.rgb+(texture2D(b0,v).rgb*bloom.x+texture2D(b1,v).rgb*bloom.y+texture2D(b2,v).rgb*bloom.z)*mix(.22,1.,c.a);
   o=mix(o,1.-exp(-(o-.72)/.28)*.28,step(.72,o));gl_FragColor=vec4(o,1.);
   #include <colorspace_fragment>
  }`);
 const eyeS=new T.PerspectiveCamera(50,W/H,.3,2400),err=[];
 /** view {eye,aim,fov,roll,haze}: Studio axes, fov = vertical degrees, roll as in the first introduction. haze (studs): the fight's rule when left out. */
 function draw(v,fast=false){
  const p=toB(v.eye),a=toB(v.aim),roll=-(v.roll||0)*Math.PI/180;
  cam.position.copy(p);cam.lookAt(a);cam.rotateZ(roll);cam.fov=v.fov||50;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
  eyeS.position.fromArray(v.eye);eyeS.lookAt(...v.aim);eyeS.rotateZ(roll);eyeS.fov=cam.fov;eyeS.updateProjectionMatrix();eyeS.updateMatrixWorld(true);
  U.haze.value=v.haze||Math.max(188,(188**4+(2.9*p.distanceTo(a))**4)**.25);U.soft.value=fast?0:1;
  view.value.setFromMatrix4(cam.matrixWorld);proj.value.set(1/cam.projectionMatrix.elements[0],1/cam.projectionMatrix.elements[5]);
  main.updateMatrixWorld();near(cam);
  const hdr=fast?plain:fine;r.info.autoReset=false;r.info.reset();r.setRenderTarget(hdr);r.clear();sk.render(r);r.render(main,cam);const calls=r.info.render.calls,tris=r.info.render.triangles;r.setRenderTarget(null);
  let src=hdr.texture;
  for(const k of [0,1,2]){const x=small[k*2],y=small[k*2+1],B=bright.material.uniforms,L=blur.material.uniforms;
   B.t.value=src;B.px.value.set(1/x.width,1/x.height,k?0:.82);r.setRenderTarget(x);bright.render(r);
   L.t.value=x.texture;L.px.value.set(1/x.width,0);r.setRenderTarget(y);blur.render(r);L.t.value=y.texture;L.px.value.set(0,1/x.height);r.setRenderTarget(x);blur.render(r);src=x.texture}
  end.material.uniforms.t.value=hdr.texture;r.setRenderTarget(null);end.render(r);
  const e=g.getError();if(e||g.isContextLost())throw Error('WebGL draw failure '+e);return {calls,tris};
 }
 /** light from spells, up to 8: [{at:[x,y,z] Studio, reach:studs, colour:[r,g,b]}]. Stays until the next call. */
 const lights=(list=[])=>{for(let i=0;i<NL;i++){const q=list[i];blueC.value[i].fromArray(q?q.colour:[0,0,0]);if(q)blue.value[i].set(q.at[0],-q.at[2],q.at[1],q.reach)}};
 /** first solid thing of the castle along a ray, Studio axes: {p,n,d} or null */
 const ray=new T.Raycaster(),solid=terrain.children.filter(o=>o.userData.a>=.74),toS=v=>[v.x,v.z,-v.y];
 const hit=(from,dir,reach=2000)=>{ray.set(toB(from),toB(dir).normalize());ray.far=reach;const h=ray.intersectObjects(solid,false)[0];if(!h)return null;const n=h.face.normal.clone();if(h.instanceId!==undefined){h.object.getMatrixAt(h.instanceId,M);n.transformDirection(M)}return {p:toS(h.point),n:toS(n),d:h.distance,name:h.object.name}};
 for(const m of [m1,m2]){r.initRenderTarget(m);r.setRenderTarget(m);r.clear();r.setRenderTarget(null)} // empty maps: nobody in them yet
 far();
 return {scene:people,glow:spells,castMaterial,draw,far,gl:r,clock(f){U.clock.value=f/30},lights,hit,cam:eyeS,U,terrain,gpu:g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)};
}
