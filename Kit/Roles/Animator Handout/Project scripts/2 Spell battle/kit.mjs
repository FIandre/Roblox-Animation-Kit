// kit.mjs : loads the owner's Spell Kit v2 (GLB, read only) and hands out independent copies, picture by picture.
// Every copy starts each picture in its authored state; the score then moves, wipes, erodes or fades single layers.
import * as THREE from 'three';
import {GLTFLoader} from '/vendor/loaders/GLTFLoader.js';
const vert=`
 #include <common>
 varying vec3 lp;varying float va;
 #ifdef USE_COLOR_ALPHA
 #endif
 uniform float clock,flut,flutK,flutW,seed,up,thick,lift;
 void main(){vec3 p=position;lp=p;va=1.;
  #ifdef USE_COLOR_ALPHA
   va=color.a;
  #endif
  p.xy*=thick;
  if(flut>0.){
   if(up<.5){float z=p.z,a=z*flutK-clock*flutW+seed;p.x+=flut*(sin(a)+.5*sin(a*2.3+1.));p.y+=flut*(cos(a*1.13+2.)+.5*sin(a*1.9));}
   else{float h=max(0.,p.y+2.6),a=p.y*flutK-clock*flutW+seed;p.x+=flut*h*sin(a);p.z+=flut*h*cos(a*1.1);}
  }
  p.y+=lift*max(0.,p.y+2.6);
  gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
 }`;
const frag=`
 uniform vec3 col,tint;uniform float alpha,fade,cutA,cutB,soft,sweep,turn,ero,eroK,seed,ink,radA,radB,up,gain;
 varying vec3 lp;varying float va;
 float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
 float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
 void main(){
  float s=up>.5?lp.y:lp.z,a=alpha*va*fade;vec3 c=col*tint*gain;
  if(soft>0.){float j=soft*(vn(vec3(lp.xy*2.6+seed,seed))-.5)*2.;if(s<cutA+j||s>cutB+j)discard;}else if(s<cutA||s>cutB)discard;
  if(sweep<1.){float w=fract(atan(lp.y,lp.x)/6.28318+turn);if(w>sweep)discard;}
  float r=length(lp.xy);if(r<radA||r>radB)discard;
  if(ero>0.){float n=vn(lp*vec3(eroK,eroK,up>.5?eroK:eroK*.55)+seed)*.62+vn(lp*eroK*2.7+seed*2.)*.38,e=ero*1.15-.08;if(n<e)discard;c*=1.+.7*smoothstep(e+.10,e,n);}
  if(ink>.5){if(alpha<.99)discard;c=vec3(ink>1.5?0.:1.);a=1.;}
  if(a<.004)discard;
  gl_FragColor=vec4(c,a);
 }`;
const D={fade:1,cutA:-1e4,cutB:1e4,soft:0,sweep:1,turn:0,ero:0,eroK:1.1,flut:0,flutK:.5,flutW:9,seed:0,up:0,thick:1,lift:0,radA:-1,radB:1e4,gain:1.12};
const T={},pools={};let U,group;
const short=n=>n.replace(/^[FB]_/,'');
function make(name){
 const root=T[name].clone(true),L={},nodes=new Map();root.name=name;
 const layer=(o,key)=>{const u={};for(const k in D)u[k]={value:D[k]};u.tint={value:new THREE.Vector3(1,1,1)};L[key]={o,u,p:o.position.clone(),q:o.quaternion.clone(),s:o.scale.clone()};
  o.traverse(m=>{if(!m.isMesh)return;const s=m.material,al=s.opacity,wash=!!m.geometry.attributes.color,see=al<.99||wash;
   m.material=new THREE.ShaderMaterial({name:s.name,side:THREE.DoubleSide,vertexColors:wash,transparent:true,forceSinglePass:true,depthWrite:!see,
    stencilWrite:see,stencilRef:1,stencilFunc:see?THREE.NotEqualStencilFunc:THREE.AlwaysStencilFunc,
    blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,
    uniforms:{...u,col:{value:s.emissive.clone().multiplyScalar(s.emissiveIntensity)},alpha:{value:see?Math.min(al,.98):1},ink:U.ink,clock:U.clock},vertexShader:vert,fragmentShader:frag});
   m.renderOrder=see?6:5;m.frustumCulled=false;m.castShadow=false})};
 for(const o of root.children){if(/_Origin$|_Tip$/.test(o.name))continue;const e=/^Emitter_(\d)/.exec(o.name);
  if(e)o.children.find(k=>/^Glyph/.test(k.name)).children.forEach(k=>layer(k,e[1]+'.'+short(k.name).replace(/_\d+$/,'')));else layer(o,short(o.name))}
 root.traverse(o=>{if(!o.isMesh&&o!==root)nodes.set(o.name,{o,p:o.position.clone(),q:o.quaternion.clone(),s:o.scale.clone()})});
 root.visible=false;group.add(root);
 return{name,root,L,nodes,kind:root.userData.kind,span:root.userData.span};
}
export const kit={
 T,ready:false,
 async init({U:u,group:g,names}){U=u;group=g;const ld=new GLTFLoader();
  await Promise.all(names.map(async n=>{const {scene}=await ld.loadAsync('/kit/'+n+'.glb');const root=scene.getObjectByName(n);root.removeFromParent();T[n]=root;pools[n]={n:0,list:[]}}));this.ready=true},
 begin(){for(const k in pools)pools[k].n=0},
 use(name){const P=pools[name];if(!P)throw Error('No kit asset '+name);let i=P.list[P.n];if(!i){i=make(name);P.list.push(i)}P.n++;
  i.root.visible=true;i.root.position.set(0,0,0);i.root.quaternion.identity();i.root.scale.set(1,1,1);
  for(const e of i.nodes.values()){e.o.position.copy(e.p);e.o.quaternion.copy(e.q);e.o.scale.copy(e.s);e.o.visible=true}
  for(const k in i.L){const l=i.L[k];for(const n in D)l.u[n].value=D[n];l.u.tint.value.set(1,1,1);l.o.visible=true;l.o.position.copy(l.p);l.o.quaternion.copy(l.q);l.o.scale.copy(l.s)}
  return i},
 end(){for(const k in pools)pools[k].list.forEach((i,n)=>{if(n>=pools[k].n)i.root.visible=false})},
 inks:[],
 look(f){let r=null;for(const s of this.inks){const k=f-s.f;if(k>=0&&k<s.order.length&&s.order[k]!=='-')r={mode:'wk'.includes(s.order[k])?1:s.order[k]==='b'?2:3,shape:s.order[k]==='k'?2:0,th:s.th,lo:s.lo,hi:s.hi}}return r},
 stats(){return Object.fromEntries(Object.entries(pools).filter(([,v])=>v.list.length).map(([k,v])=>[k,v.list.length]))}
};
