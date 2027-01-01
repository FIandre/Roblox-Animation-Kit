// kitanime.mjs : kitfilm.mjs drawn like Genshin Impact and Wuthering Waves. Rules, sources and values: Handoff/Anime look.md
// fighters: two-tone ramp with a tinted shadow and a warm edge, hair ring, stepped metal, depth edge light, coloured ink outline.
// world: calm textures, ramped moonlight, tree crowns lit as one volume, sky light, contact shade, lit block edges, haze by height. picture: Gran Turismo curve.
// kitfilm.mjs : spellfilm.mjs with the owner's Spell Kit v2 (kit.mjs) and a tight glow that spares the fighters.
// based on film.mjs plus spells (fire and mana volumes, flowers, storm light, rose impact pictures). film.mjs stays as approved.
// lit film picture. Moon shadows, haze, ruby and energy light, low bloom, impact frames. The poses come from the approved bake.
import * as THREE from '/vendor/three.module.js';
import {FullScreenQuad} from '/vendor/Pass.js';
import {makeFX} from '/spells.mjs';
import {kit} from '/kit.mjs';
import {loadBlocks,holeGLSL,blockGLSL} from '/blocks.mjs';
import {loadGolem,golemGLSL} from '/golem.mjs';
const q=new URLSearchParams(location.search),sitesOnly=q.has('whole');
const id=q.get('id'),W=+q.get('w'),H=+q.get('h'),still=q.has('still'),plain=q.has('plain');
const r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,alpha:false,stencil:false,powerPreference:'high-performance'});
r.setSize(W,H,false);r.setPixelRatio(1);r.autoClear=false;r.toneMapping=THREE.NoToneMapping;
document.body.appendChild(r.domElement);
const g=r.getContext();
const cam=new THREE.PerspectiveCamera(50,W/H,.3,2400);
cam.up.set(0,0,1);cam.matrixAutoUpdate=false;
const main=new THREE.Scene(),rubble=new THREE.Group(),terrain=new THREE.Group(),cast=new THREE.Group(),fxg=new THREE.Group(),giant=new THREE.Group();
main.add(terrain,rubble,giant,cast,fxg);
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
const NL=8,blue={value:Array.from({length:NL},()=>new THREE.Vector4(0,0,0,1))},blueC={value:Array.from({length:NL},()=>V3())};
const U={moon:{value:moon},sm0:{value:null},sm1:{value:null},sv0:{value:new THREE.Matrix4()},sv1:{value:new THREE.Matrix4()},tx:{value:new THREE.Vector2()},
 lampP:{value:V3(...light.lamp.pos)},lampD:{value:V3(...light.lamp.aim).sub(V3(...light.lamp.pos)).normalize()},lampR:{value:light.lamp.range},
 blue,blueC,ruby:{value:V3()},flash:{value:V3()},dim:{value:1},haze:{value:188},clock:{value:0},ink:{value:0},dbg:{value:0},pre:{value:null},res:{value:new THREE.Vector2(W,H)},pxs:{value:1},feet:{value:[V3(),V3(),V3(),V3()]}};
const stone=plain||q.has('whole')?null:await loadBlocks(work,U),HOLES=!!stone;
const filmClock=[];{let run=0;for(let i=0;i<time.T.length;i++){if(i&&!time.hold[i])run+=1/30;filmClock.push(run)}}
const golem=globalThis.golem=plain?null:await loadGolem(work,stone,filmClock);
// a little more local colour in the night: shadows go to indigo instead of pure blue, moonlight to pale blue
const LOOK={base:{amb:[.060,.120,.46],sun:[.62,1.22,2.25],hemi:[.030,.050,.12],fog:[.0085,.036,.165]},plant:{amb:[.055,.125,.38],sun:[.62,1.22,1.95],hemi:[.03,.06,.12],fog:[.0085,.036,.165]},dust:{fog:[.0085,.036,.165]},golem:{fog:[.0085,.036,.165]}};
for(const k in LOOK)Object.assign(light[k],LOOK[k]);
const coef=k=>Object.fromEntries(['amb','sun','hemi','lamp','fog','lift'].map(n=>['c_'+n,{value:V3(...light[k][n])}]));
const common=`
 precision highp sampler2DShadow;
 uniform sampler2DShadow sm0,sm1;uniform mat4 sv0,sv1;uniform vec2 tx;
 uniform vec3 moon,lampP,lampD,ruby,flash;uniform float lampR,ink,dbg,dim,clock,haze;
 uniform vec4 blue[${NL}];uniform vec3 blueC[${NL}];
 uniform vec3 c_amb,c_sun,c_hemi,c_lamp,c_fog,c_lift;
 float pcf(sampler2DShadow m,vec4 s,float t,float b){
  vec3 p=s.xyz/s.w*.5+.5;if(min(p.x,p.y)<.002||max(p.x,p.y)>.998||p.z>1.)return 1.;
  float a=0.;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++)a+=texture(m,vec3(p.xy+vec2(i,j)*t*.95,p.z-b));return a/25.;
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
  for(int i=0;i<${NL};i++){vec3 l=blue[i].xyz-wp;float d=length(l);float f=max(0.,1.-d/blue[i].w);if(f>0.)s+=blueC[i]*f*f*(.16+.84*smoothstep(-.05,.42,dot(n,l/d)));}
  return s;
 }`;
const vert=`
 varying vec3 wp,wn,shade,tc;varying vec2 st;varying float al;uniform vec3 crown;
 #ifdef FX
 attribute float ia;
 #endif
 #ifdef BLOCK
 ${blockGLSL}
 #endif
 #ifdef GOLEM
 ${golemGLSL}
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
  #ifdef BLOCK
   pt.xyz=blockAt();
  #endif
  #ifdef GOLEM
   {vec4 g0=gt(0),g1=gt(1);pt.xyz=gq(g1,position*g0.w)+g0.xyz;nn=gq(g1,normal);gg=gt(2).x;gc=vec3(eg);}
  #endif
  tc=crown;
  #ifdef USE_INSTANCING
   tc=(instanceMatrix*vec4(crown,1.)).xyz;pt=instanceMatrix*pt;mat3 it=mat3(instanceMatrix);nn=it*(nn/vec3(dot(it[0],it[0]),dot(it[1],it[1]),dot(it[2],it[2])));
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
 const c=kind==='cast',gol=kind==='golem',dust=kind==='dust',block=kind==='block',hole=HOLES&&kind==='base',fx=kind==='rock'||kind==='petal'||dust;if(dust)opacity=.7;
 return new THREE.ShaderMaterial({side:THREE.DoubleSide,vertexColors:!c&&!fx&&!block,transparent:dust||opacity<.74,depthWrite:opacity>=.74,defines:gol?{GOLEM:1}:block?{BLOCK:1}:hole?{HOLES:1}:kind==='petal'?{FX:1,PETAL:1}:dust?{FX:1,DUST:1}:fx?{FX:1}:{},
  // cast writes 1 into the stencil: see-through light never covers a fighter
  stencilWrite:true,stencilRef:c?1:0,stencilFunc:THREE.AlwaysStencilFunc,stencilZPass:THREE.ReplaceStencilOp,
  uniforms:{...U,...coef(c?'cast'+who:kind==='petal'?'castF':dust?'dust':kind==='plant'?'plant':gol?'golem':'base'),diff:{value:map||white},emit:{value:em||black},cut:{value:dust?1:opacity},tid:{value:names.indexOf(name)},gain:{value:q.has('raw')?V3(1,1,1):V3(...(light.gain?.[name]||[1,1,1]))},plant:{value:kind==='plant'?1:0},far:{value:kind==='ridge'?1:0},cls:{value:c?.5:kind==='plant'?.25:0},crown:{value:V3()}},
  vertexShader:vert,fragmentShader:common+(hole?holeGLSL:'')+`
  #ifdef BLOCK
   uniform float rep;varying vec3 rp;
  #endif
  #ifdef GOLEM
   uniform float awake;varying float gg;varying vec3 gc;
  #endif
  uniform sampler2D diff,emit;uniform float cut,plant,cls,tid,far;uniform vec3 gain;
  varying vec3 wp,wn,shade,tc;varying vec2 st;varying float al;
  float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
  float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
  void main(){
   #ifdef HOLES
    if(gone(wp,normalize(wn),clock))discard;
   #endif
   #ifdef BLOCK
    vec3 e=cameraPosition-wp;float d=length(e);e/=d;
    vec3 n=normalize(cross(dFdx(wp),dFdy(wp)));if(dot(n,e)<0.)n=-n;
    vec3 rn=abs(cross(dFdx(rp),dFdy(rp)));
    vec2 uvb=rn.z>=max(rn.x,rn.y)?rp.xy:rn.x>rn.y?rp.yz:rp.xz;
    #ifdef FLOOR
     vec4 t=texture2D(diff,vec2(.5-uvb.x,23.-uvb.y)/23.);vec3 alb=mix(shade*gain,t.rgb*vec3(2.,1.98,1.9)*dot(shade,vec3(2.66/3.)),.5);
    #else
     vec4 t=mix(texture2D(diff,uvb/rep,2.2),texture2D(diff,uvb/rep),.55);vec3 alb=shade*t.rgb*gain;
    #endif
   #else
   vec4 t=texture2D(diff,st);if(plant>.5&&t.a<.3)discard;
   t.rgb=mix(texture2D(diff,st,plant>.5?3.:2.2).rgb,t.rgb,plant>.5?.35:.55);
   vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.),e=cameraPosition-wp;float d=length(e);e/=d;
   vec3 alb=shade*t.rgb*gain;
   #endif
   if(plant>.5){vec3 v=wp-tc;v.z*=.8;n=normalize(mix(n,normalize(v+vec3(0.,0.,1.)),.78));}
   float body=1.;
   #ifdef DUST
    float nz=vn(wp*.75)*.5+vn(wp*1.6)*.32+vn(wp*3.4)*.18;
    n=normalize(n+(vec3(vn(wp*1.1+7.),vn(wp*1.1+31.),vn(wp*1.1+53.))-.5)*1.5);
    body=smoothstep(.2,.95,max(dot(normalize(wn),e),-dot(normalize(wn),e))+(nz-.5)*1.7)*al;if(body<.01)discard;
   #endif
   float isCast=step(.4,cls);
   float s=shade2(wp,n,1.+isCast),nl=dot(n,moon);
   float sun=smoothstep(.02,.62,nl)*s;
   if(plant>.5)sun=(.55*smoothstep(-.10,.14,nl)+.45*smoothstep(.34,.52,nl))*mix(.30,1.,s);
   #ifdef GOLEM
    sun=(.35*smoothstep(-.05,.10,nl)+.65*smoothstep(.22,.46,nl))*s;
   #endif
   #ifdef FX
    sun=(.22+.38*smoothstep(-.35,-.10,nl)+.40*smoothstep(.10,.38,nl))*mix(.45,1.,s);
   #endif
   float hemi=.5+.5*n.z,lamp=lampAt(wp,n),nv=max(dot(n,e),0.);
   float low=exp(-max(wp.z-2.,0.)/26.),f=isCast>.5?0.:.93*(1.-exp(-pow(d/haze,3.)*(.80+.55*low)-d*.0011*low));
   vec3 fogc=c_fog*mix(1.,1.55,smoothstep(.12,.0,abs(e.z)))+vec3(.010,.020,.034)*pow(max(dot(-e,normalize(vec3(moon.xy,.12))),0.),4.);
   if(dbg>.5){
    vec3 o=dbg<1.5?sqrt(alb):dbg<2.5?vec3(sun,hemi,f):vec3(isCast>.5?nv:lamp,cls+.125,(tid+.5)/255.);
    gl_FragColor=vec4(o,1.);return;
   }
   vec3 k=(c_amb+c_sun*sun+c_hemi*hemi+c_lamp*(isCast>.5?nv:lamp))*mix(dim,1.,isCast*.75)+energy(wp,n)+flash*(.35+.65*hemi);
   #ifdef PETAL
    k=k*1.15+vec3(.16,.17,.24);
   #endif
   if(isCast>.5)k-=energy(wp,n)*.55;
   vec3 rgb=alb*k*(1.-f)+(fogc*dim+flash*.10)*f+c_lift;
   if(isCast>.5){
    float rim=pow(1.-nv,3.)*smoothstep(-.2,.7,dot(n,normalize(vec3(-.24,.85,.45))));
    rgb+=vec3(.32,.62,1.)*rim*.16;
   }
   vec3 rl=ruby-wp;float rd=length(rl);rgb+=alb*vec3(1.,.115,.065)*.9*pow(max(0.,1.-rd/5.),2.)*max(0.,.3+.7*dot(n,rl/max(rd,.01)));
   rgb+=texture2D(emit,st).rgb*1.25;
   #ifdef GOLEM
    rgb+=vec3(.10,.34,1.)*gg*(.45+.55*nv)+vec3(1.5,.10,.05)*gc.x*awake;
   #endif
   if(ink>.5){ // two-tone pictures: plain light and shadow, no haze
    float z=isCast>.5?dot(alb,vec3(.3,.5,.2))*(.55+.45*smoothstep(-.1,.5,nl))*3.4:sun*(.55+dot(alb,vec3(.3,.5,.2))*2.6)+.10*hemi;
    #ifdef FX
     z=sun*.6;
    #endif
    if(far>.5||d>420.)z=1.;
    rgb=vec3(z);
   }
   gl_FragColor=vec4(max(rgb,0.),isCast>.5?0.:cut*body);
   #ifdef GOLEM
    if(ink<.5)gl_FragColor.a=.6;
   #endif
  }`,...(opacity>=.74?{}:{blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor})});
}
// fighter as in Genshin Impact: one ramp for all light, tinted shadow, hair ring, stepped metal, light edge from the depth picture
function toon(map,em,who,part){
 const hair=(who==='F'&&part.includes('Hair'))||(who==='B'&&part.includes('Handle')),skin=/Head|Face|Ears|Hand/.test(part)&&!hair,metal=part.includes('staff');
 return new THREE.ShaderMaterial({side:THREE.DoubleSide,defines:{TOON:1},stencilWrite:true,stencilRef:1,stencilFunc:THREE.AlwaysStencilFunc,stencilZPass:THREE.ReplaceStencilOp,
  uniforms:{...U,...coef('cast'+who),diff:{value:map||white},emit:{value:em||black},cls:{value:.5},tid:{value:-1},crown:{value:V3()},mid:{value:V3()},kindof:{value:V3(+hair,+skin,+metal)}},vertexShader:vert,
  fragmentShader:common+`uniform sampler2D diff,emit,pre;uniform vec2 res;uniform float pxs;uniform vec3 mid,kindof;varying vec3 wp,wn,shade,tc;varying vec2 st;varying float al;
  void main(){
   vec4 t=texture2D(diff,st);vec3 alb=t.rgb,n=normalize(wn)*(gl_FrontFacing?1.:-1.),e=cameraPosition-wp;float d=length(e);e/=d;
   vec3 nb=normalize(mix(n,normalize(wp-mid+n*.2),kindof.y*.55+.12)),vn=(viewMatrix*vec4(n,0.)).xyz;float nv=max(dot(n,e),0.),nl=dot(nb,moon);
   float s=shade2(wp,n,2.);
   if(dbg>.5){vec3 o=dbg<1.5?sqrt(alb):dbg<2.5?vec3(nl,.5+.5*n.z,0.):vec3(nv,.625,0.);gl_FragColor=vec4(o,1.);return;}
   if(ink>.5){gl_FragColor=vec4(vec3(dot(alb,vec3(.3,.5,.2))*(.55+.45*smoothstep(-.1,.5,nl))*3.4),0.);return;}
   // ramp: shadow - narrow saturated edge - light
   float soft=mix(.05,.11,kindof.y),x=.5+.5*nl,lit=smoothstep(.47-soft,.47+soft,x)*smoothstep(.30,.70,s),rim_=lit*(1.-lit)*4.;
   vec3 keyL=c_amb+c_sun,keyS=(c_amb+c_sun*.17)*vec3(.96,.93,1.05);
   float lum=dot(alb,vec3(.3,.55,.15));vec3 rich=max(mix(vec3(lum),alb,1.28),0.);
   vec3 k=mix(keyS,keyL,lit)*mix(dim,1.,.75),rgb=mix(rich,alb,lit)*k;
   rgb+=rich*rich*vec3(1.05,.72,.78)*rim_*.16*keyL;
   // second, softer tone from the sky so that wide clothes do not go flat
   rgb*=.93+.13*smoothstep(-.4,.9,n.z);
   // hair ring: a band that stays at one height of the picture and breaks at the strands
   if(kindof.x>.5){float b=vn.y+.10*sin(wp.x*7.+wp.y*6.),ring=smoothstep(.20,.30,b)*(1.-smoothstep(.44,.52,b))*smoothstep(.35,.7,nv);rgb+=alb*keyL*ring*mix(.10,.30,lit);}
   // gold and staff: three steps of brightness that turn with the view
   float gold=smoothstep(.16,.30,alb.r-alb.b)*smoothstep(.25,.45,alb.r)*(1.-kindof.y)*(1.-kindof.x),me=max(kindof.z,gold*.8);
   if(me>.01){float m=.5+.5*dot(vn,normalize(vec3(-.35,.75,.55))),g=.62+.45*smoothstep(.52,.58,m)+1.5*smoothstep(.86,.90,m);rgb=mix(rgb,rgb*g,me);}
   vec3 en=energy(wp,nb);rgb+=alb*en*.45+alb*flash*(.35+.65*(.5+.5*n.z));
   // light edge: where the depth picture a few pixels further out lies behind this part
   vec2 dir=normalize(vn.xy+vec2(1e-4)),uv=gl_FragCoord.xy/res;float z=dot(wp-cameraPosition,-vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])),pp=pxs/z,w=clamp(.052*pp,1.1,8.),rm=0.;
   for(int i=1;i<=3;i++)rm+=smoothstep(.22,.55,texture2D(pre,uv+dir*w*float(i)*.5/res).r-z);
   rm*=.333*smoothstep(.95,.35,nv);float side=.30+.70*smoothstep(-.35,.45,dot(n,moon));
   rgb+=(mix(alb,vec3(1.),.35)*vec3(.62,.80,1.10)*side*.50+en*.55*mix(alb,vec3(1.),.3))*rm;
   vec3 rl=ruby-wp;float rd=length(rl);rgb+=alb*vec3(1.,.115,.065)*.9*pow(max(0.,1.-rd/5.),2.)*max(0.,.3+.7*dot(n,rl/max(rd,.01)));
   rgb+=texture2D(emit,st).rgb*1.25+c_lift;
   gl_FragColor=vec4(max(rgb,0.),0.);
  }`});
}
// ink line: the part once more, a little larger, inside out, in its own darkened colour
const line=(map,who)=>new THREE.ShaderMaterial({side:THREE.BackSide,stencilWrite:true,stencilRef:1,stencilFunc:THREE.AlwaysStencilFunc,stencilZPass:THREE.ReplaceStencilOp,uniforms:{diff:{value:map||white},pxs:U.pxs,res:U.res,dim:U.dim,k:{value:V3(...light['cast'+who].amb).addScaledVector(V3(...light['cast'+who].sun),.5)}},
 vertexShader:`attribute vec3 sn;varying vec2 st;uniform float pxs;uniform vec2 res;void main(){st=uv;vec4 v=viewMatrix*modelMatrix*vec4(position,1.);vec3 n=normalize(mat3(viewMatrix)*mat3(modelMatrix)*sn);float pp=pxs/max(-v.z,.1),w=clamp(.021*pp,.55,2.7);v.xyz*=1.+.03/max(-v.z,.3);
  gl_Position=projectionMatrix*v;vec2 d=n.xy/max(length(n.xy),.001)*min(1.,length(n.xy)*2.2);gl_Position.xy+=d*w*2./res*gl_Position.w;}`,
 fragmentShader:`uniform sampler2D diff;uniform vec3 k;uniform float dim;varying vec2 st;void main(){vec3 a=texture2D(diff,st,2.).rgb;float l=dot(a,vec3(.3,.55,.15));a=max(mix(vec3(l),a,1.5),0.);gl_FragColor=vec4(a*(.10+.16*a)*k*mix(dim,1.,.75)+vec3(.004,.005,.012),0.);}`});
// flat energy light: solid, see-through, or ink for the impact frames
function glow(kind){
 return new THREE.ShaderMaterial({side:THREE.DoubleSide,defines:{FX:1},transparent:true,depthWrite:kind==='solid',depthTest:kind!=='ink',
  stencilWrite:kind!=='solid',stencilRef:1,stencilFunc:kind==='solid'?THREE.AlwaysStencilFunc:THREE.NotEqualStencilFunc,
  blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,
  uniforms:{ink:U.ink},vertexShader:vert,fragmentShader:`uniform float ink;varying vec3 shade;varying float al;varying vec3 wp,wn;varying vec2 st;
  void main(){vec3 c=shade;float a=al;if(ink>.5){${kind==='ink'?'c=vec3(0.);a=1.;':kind==='solid'?'c=vec3(ink>1.5?0.:1.);a=1.;':'if(al<.99)discard;c=vec3(ink>1.5?0.:1.);'}}gl_FragColor=vec4(c,a);}`});
}
// noisy volume that shines by itself: fire, mana mist, storm. shade = main colour, al = density
const NOISE=`float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
  float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
function fume(kind){
 return new THREE.ShaderMaterial({side:kind==='mist'?THREE.FrontSide:THREE.DoubleSide,defines:{FX:1},transparent:true,depthWrite:false,
  stencilWrite:true,stencilRef:1,stencilFunc:THREE.NotEqualStencilFunc,
  blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,
  uniforms:{ink:U.ink,clock:U.clock},vertexShader:vert,fragmentShader:`uniform float ink,clock;varying vec3 shade;varying float al;varying vec3 wp,wn;varying vec2 st;${NOISE}
  void main(){vec3 e=normalize(cameraPosition-wp);float nv=abs(dot(normalize(wn),e));
   ${kind==='fire'?`vec3 q=wp*.55-vec3(0.,0.,clock*7.);float nz=vn(q)*.5+vn(q*2.1+9.)*.32+vn(q*4.3)*.18;
   float d=smoothstep(.12,.95,nv*.95+(nz-.5)*1.5)*al;if(d<.03)discard;
   vec3 c=mix(shade*.30,shade,smoothstep(.10,.45,d));c=mix(c,min(shade*1.5+vec3(.42,.34,.16)*min(1.,dot(shade,vec3(.5))+.18),vec3(1.5)),smoothstep(.55,.98,d));float a=min(1.,d*1.5);`
   :kind==='lava'?`vec3 q=wp*.40-vec3(0.,0.,clock*6.);float n=vn(q)*.5+vn(q*2.2+9.)*.3+vn(q*4.7)*.2;
   float d=smoothstep(.16,.62,nv*1.05+(n-.5)*1.9)*al;if(d<.03)discard;float heat=clamp(n*1.5+nv*.38-.42,0.,1.);
   vec3 c=mix(vec3(.075,.006,.010),vec3(.50,.016,.008),smoothstep(.12,.38,heat));c=mix(c,vec3(.98,.13,.012),smoothstep(.38,.62,heat));c=mix(c,vec3(1.5,.72,.20),smoothstep(.66,.90,heat));c*=.45+.75*shade.r;float a=min(1.,d*1.6);`
   :`vec3 q=wp*.42-vec3(0.,0.,clock*3.4);float nz=vn(q)*.6+vn(q*2.3+5.)*.4;
   float rim=pow(1.-nv,1.6);float d=(rim*.9+.10)*smoothstep(.25,.8,nz+rim*.35)*al;if(d<.01)discard;
   vec3 c=mix(shade,shade*.5+vec3(.55),smoothstep(.45,.9,d));float a=min(.85,d);`}
   if(ink>.5){if(d<.6)discard;c=vec3(ink>1.5?0.:1.);a=1.;}
   gl_FragColor=vec4(c,a);}`});
}
// ---- set ----------------------------------------------------------------
const depthOf=map=>new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{diff:{value:map||white},c:{value:map?1:0}},vertexShader:`varying vec2 st;void main(){st=uv;vec4 p=vec4(position,1.);
 #ifdef USE_INSTANCING
 p=instanceMatrix*p;
 #endif
 gl_Position=projectionMatrix*viewMatrix*modelMatrix*p;}`,fragmentShader:`uniform sampler2D diff;uniform float c;varying vec2 st;void main(){if(c>.5&&texture2D(diff,st).a<.3)discard;gl_FragColor=vec4(1.);}`});
const root=new THREE.Matrix4(),dplain=depthOf(null);
const dhole=HOLES?new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{brk:U.brk,bo:U.bo,bc:U.bc,clock:U.clock},vertexShader:`varying vec3 a,b;void main(){a=(modelMatrix*vec4(position,1.)).xyz;b=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*vec4(a,1.);}`,fragmentShader:holeGLSL+`uniform float clock;varying vec3 a,b;void main(){if(gone(a,normalize(b),clock))discard;gl_FragColor=vec4(1.);}`}):dplain;
const dblock=new THREE.ShaderMaterial({side:THREE.DoubleSide,vertexShader:blockGLSL+`void main(){gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(blockAt(),1.);}`,fragmentShader:`varying vec3 rp;void main(){gl_FragColor=vec4(1.);}`});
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
 if(part.kind==='plant'){geom.computeBoundingBox();const b=geom.boundingBox;mat.uniforms.crown.value.set((b.min.x+b.max.x)/2,(b.min.y+b.max.y)/2,b.min.z+(b.max.z-b.min.z)*.42)}
 o.name=part.name;o.matrixAutoUpdate=false;o.userData={mat,depth:part.kind==='plant'?depthOf(map):part.kind==='base'?dhole:dplain,kind:part.kind,a:part.a};terrain.add(o);
}
if(stone)await stone.build({group:rubble,lit,tex,depth:dblock});
// the last shock wave throws the trees over: every tree turns round its foot, away from the middle
const TP=tall.topple,wood=[];
if(TP){const crowns=[],box=new THREE.Box3(),foot=V3();
 for(const o of terrain.children.filter(o=>o.isInstancedMesh&&o.userData.kind==='plant').map(o=>{o.geometry.computeBoundingBox();return o}).filter(o=>o.geometry.boundingBox.max.z-o.geometry.boundingBox.min.z>5).sort((a,b)=>a.geometry.boundingBox.min.z-b.geometry.boundingBox.min.z)){
  box.copy(o.geometry.boundingBox);const list=[];
  for(let i=0;i<o.count;i++){const m=new THREE.Matrix4();o.getMatrixAt(i,m);foot.set((box.min.x+box.max.x)/2,(box.min.y+box.max.y)/2,box.min.z).applyMatrix4(m);
   let c=crowns.find(c=>Math.hypot(c.x-foot.x,c.y-foot.y)<6);
   if(!c){const dx=foot.x-TP.m[0],dy=foot.y-TP.m[1],D=Math.hypot(dx,dy),h=n=>{const q=Math.sin(foot.x*12.9+foot.y*78.2+n*37.7)*43758.5;return q-Math.floor(q)},a=Math.atan2(dy,dx)+(h(1)-.5)*.9;
    c={x:foot.x,y:foot.y,z:Math.min(foot.z,1),t:TP.frame+D/TP.speed*30,ax:V3(-Math.sin(a),Math.cos(a),0),full:h(2)<Math.min(.9,1.25-D/420),big:1.36+.16*h(3),slow:.95+.5*h(4),h1:h(5)};crowns.push(c)}
   list.push([m,c])}
  wood.push([o,list])}
}
let fallen=false;
function topple(frame){
 if(!TP||(frame<TP.frame&&!fallen))return false;fallen=frame>=TP.frame;
 const turn=new THREE.Matrix4(),a=new THREE.Matrix4(),seen=new Map();
 for(const [o,list] of wood){list.forEach(([m,c],i)=>{
  let k=seen.get(c);if(!k){const t=(frame-c.t)/30;let an=0;
   if(t>0){if(c.full){const u=t/c.slow;an=u<1?c.big*(.18*u+.82*u*u*u):c.big-.07*Math.exp(-(u-1)*4)*Math.abs(Math.sin((u-1)*9))}else an=(.34+.2*c.h1)*Math.exp(-t*1.3)*Math.sin(Math.min(t*7,1.57)+Math.max(0,t-.224)*4.2)+.10*Math.min(1,t)}
   k=a.clone().makeTranslation(c.x,c.y,c.z).multiply(turn.makeRotationAxis(c.ax,an)).multiply(new THREE.Matrix4().makeTranslation(-c.x,-c.y,-c.z));seen.set(c,k)}
  a.multiplyMatrices(k,m);o.setMatrixAt(i,a)});o.instanceMatrix.needsUpdate=true}
 return true}
// ---- cast ---------------------------------------------------------------
const actors=[];
for(const m of perf.meshes){
 let off=m.p;const next=(n,T=Float32Array)=>{const a=new T(abin,off,n);off+=n*4;return a};
 const p=next(m.count*3),n=next(m.count*3),vi=next(m.num,Uint32Array),uv=next(m.num*2),idx=next(m.idx,Uint32Array);
 const geo=new THREE.BufferGeometry();geo.setIndex(new THREE.BufferAttribute(idx,1));geo.setAttribute('uv',new THREE.BufferAttribute(uv,2));
 const a3=()=>new THREE.BufferAttribute(new Float32Array(m.num*3),3),pp=a3(),nn=a3();geo.setAttribute('position',pp);geo.setAttribute('normal',nn);
 const update=(pos,nrm)=>{for(let i=0,j=0;i<m.num;i++,j+=3){const k=3*vi[i];for(let h=0;h<3;h++){pp.array[j+h]=pos[k+h];nn.array[j+h]=nrm[k+h]}}pp.needsUpdate=nn.needsUpdate=true};
 update(p,n);
 const map_=await tex('Motion/Animation/Work/'+m.file),mat=toon(map_,m.e?await tex('Motion/Animation/Work/'+m.e):null,m.key[0],m.key);
 // one smooth normal for every corner, for a closed line
 const sn=a3(),gid=new Uint32Array(m.num),seen=new Map();for(let i=0;i<m.num;i++){const k=3*vi[i],q=[0,1,2].map(h=>Math.round(p[k+h]*800)).join();if(!seen.has(q))seen.set(q,seen.size);gid[i]=seen.get(q)}
 const sum=new Float32Array(seen.size*3),smooth=()=>{sum.fill(0);for(let i=0;i<m.num;i++)for(let h=0;h<3;h++)sum[gid[i]*3+h]+=nn.array[i*3+h];for(let i=0;i<m.num;i++){const k=gid[i]*3,l=Math.hypot(sum[k],sum[k+1],sum[k+2])||1;for(let h=0;h<3;h++)sn.array[i*3+h]=sum[k+h]/l}sn.needsUpdate=true};smooth();geo.setAttribute('sn',sn);
 geo.computeBoundingBox();const half=geo.boundingBox.getCenter(V3());
 const o=new THREE.Mesh(geo,mat);o.name=m.key;o.frustumCulled=false;o.matrixAutoUpdate=false;o.userData={mat,depth:dplain};
 const ln=new THREE.Mesh(geo,line(map_,m.key[0]));ln.name=m.key+' line';ln.frustumCulled=false;ln.matrixAutoUpdate=false;ln.userData={mat:ln.material,line:1};
 actors.push({o,ln,smooth,half,update,m});cast.add(o,ln);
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
const sk=new FullScreenQuad(new THREE.ShaderMaterial({depthWrite:false,depthTest:false,uniforms:{view,proj,ink:U.ink,dbg:U.dbg,flash:U.flash,dim:U.dim,gain:{value:V3(...light.sky)},...Object.fromEntries(skyT.map((t,i)=>['sky'+i,{value:t}]))},
 vertexShader:`varying vec2 v;void main(){gl_Position=vec4(position.xy,1.,1.);v=position.xy;}`,
 fragmentShader:`uniform sampler2D sky0,sky1,sky2,sky3,sky4,sky5;uniform mat3 view;uniform vec2 proj;uniform float ink,dbg,dim;uniform vec3 gain,flash;varying vec2 v;
 vec2 uvp(vec2 p){return .5+vec2(.5*0.769547,.50)*p;}
 void main(){vec3 d=view*vec3(proj*v,-1.),a=abs(d);vec4 c;
  if(a.z>max(a.y,a.x)){if(d.z>0.)c=texture2D(sky4,uvp(vec2(-d.x,d.y)/a.z));else c=texture2D(sky5,uvp(d.xy/a.z));}
  else if(a.y>a.x){if(d.y>0.)c=texture2D(sky0,uvp(d.xz/a.y));else c=texture2D(sky2,uvp(vec2(-d.x,d.z)/a.y));}
  else{if(d.x>0.)c=texture2D(sky1,uvp(vec2(-d.y,d.z)/a.x));else c=texture2D(sky3,uvp(d.yz/a.x));}
  c.rgb=c.rgb*gain*dim+flash*.09;if(ink>.5)c.rgb=vec3(1.);if(dbg>.5)c.rgb=dbg>2.5?vec3(0.,1.,0.):vec3(0.);gl_FragColor=vec4(c.rgb,1.);}`}));
// ---- picture finishing ----------------------------------------------------
const hdr=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4,stencilBuffer:true,depthBuffer:true});
hdr.depthTexture=new THREE.DepthTexture(W,H,THREE.UnsignedInt248Type);hdr.depthTexture.format=THREE.DepthStencilFormat;
const preT=new THREE.WebGLRenderTarget(W,H,{type:THREE.FloatType,depthBuffer:true,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter}),aoT=[0,1].map(()=>new THREE.WebGLRenderTarget(W/2|0,H/2|0,{type:THREE.HalfFloatType,depthBuffer:false}));U.pre.value=preT.texture;
const preM=new THREE.ShaderMaterial({side:THREE.DoubleSide,vertexShader:`varying float z;void main(){vec4 v=viewMatrix*modelMatrix*vec4(position,1.);z=-v.z;gl_Position=projectionMatrix*v;}`,fragmentShader:`varying float z;void main(){gl_FragColor=vec4(z,0.,0.,1.);}`}),far_=new THREE.Color(6e4,6e4,6e4);
function castDepth(){const hid=[];main.traverse(o=>{if(o.isMesh&&o.visible){if(o.parent===cast&&!o.userData.line)o.material=preM;else{o.visible=false;hid.push(o)}}});r.setRenderTarget(preT);r.setClearColor(far_,1);r.clear();r.render(main,cam);r.setClearColor(0,0);hid.forEach(o=>o.visible=true);for(const a of actors)a.o.material=a.o.userData.mat;r.setRenderTarget(null)}
const small=[2,4,12].flatMap(k=>[0,1].map(()=>new THREE.WebGLRenderTarget(W/k|0,H/k|0,{type:THREE.HalfFloatType,depthBuffer:false})));
const vq=`varying vec2 v;void main(){gl_Position=vec4(position.xy,1.,1.);v=position.xy*.5+.5;}`;
const pass=(u,f)=>new FullScreenQuad(new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:u,vertexShader:vq,fragmentShader:f}));
const bright=pass({t:{value:null},px:{value:V3()}},`uniform sampler2D t;uniform vec3 px;varying vec2 v;void main(){vec3 s=vec3(0.);for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){vec4 q=texture2D(t,v+vec2(i,j)*px.xy*1.3);vec3 c=min(q.rgb,1.6)*(px.z>0.?smoothstep(.2,.9,q.a):1.);float l=max(c.r,max(c.g,c.b));s+=c*max(0.,l-px.z)/max(l,.001);}gl_FragColor=vec4(s/9.,1.);}`);
const blur=pass({t:{value:null},px:{value:new THREE.Vector2()}},`uniform sampler2D t;uniform vec2 px;varying vec2 v;void main(){vec3 s=texture2D(t,v).rgb*.16;float w=.16;for(int i=1;i<8;i++){float k=exp(-float(i*i)/18.)*.16;s+=(texture2D(t,v+px*float(i)).rgb+texture2D(t,v-px*float(i)).rgb)*k;w+=2.*k;}gl_FragColor=vec4(s/w,1.);}`);
// contact shade (r) and lit block edges (g) from the depth picture
const NF_=`uniform highp sampler2D dep;uniform vec2 pj;uniform float near,far;float lin(vec2 p){float z=texture2D(dep,p).r*2.-1.;return 2.*near*far/(far+near-z*(far-near));}vec3 at(vec2 p){float z=lin(p);return vec3((p*2.-1.)*pj*z,z);}`;
const dU={dep:{value:hdr.depthTexture},pj:{value:new THREE.Vector2()},near:{value:cam.near},far:{value:cam.far}};
const shadeP=pass({...dU,px:{value:new THREE.Vector2(1/W,1/H)}},NF_+`uniform vec2 px;varying vec2 v;
 void main(){vec3 p=at(v);if(p.z>420.){gl_FragColor=vec4(0.);return;}
  vec3 a=at(v+vec2(px.x,0.))-p,b=p-at(v-vec2(px.x,0.)),c=at(v+vec2(0.,px.y))-p,d=p-at(v-vec2(0.,px.y));vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));if(dot(n,p)>0.)n=-n;
  float o=0.,R=2.6,an=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.283;
  for(int i=0;i<18;i++){float q=(float(i)+.5)/18.,g=an+float(i)*2.39996;vec2 s=vec2(cos(g),sin(g))*sqrt(q)*R/p.z/pj;s=clamp(s,-.09,.09);vec3 w=at(v+s*.5)-p;float l=length(w);o+=max(0.,dot(w,n)/max(l,.01)-.12)*smoothstep(R*1.3,R*.3,l);}
  o=clamp(o/18.*2.6,0.,1.)*(1.-smoothstep(160.,300.,p.z));
  float e=0.,k=clamp(170./p.z,1.,3.5);for(int i=0;i<8;i++){float g=float(i)*.7854;vec3 w=at(v+vec2(cos(g),sin(g))*px*k)-p;float h=dot(w,n);e+=clamp(-h/(length(w)+.0001),0.,.8)*step(length(w),1.6);}
  e=smoothstep(.10,.30,e/8.)*(1.-smoothstep(60.,170.,p.z));gl_FragColor=vec4(o,e,0.,1.);}`);
const shadeB=pass({...dU,t:{value:null},px:{value:new THREE.Vector2(2/W,2/H)}},NF_+`uniform sampler2D t;uniform vec2 px;varying vec2 v;void main(){float z=lin(v),w=0.,s=0.;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){vec2 q=v+vec2(i,j)*px;float k=exp(-abs(lin(q)-z)*2.);s+=texture2D(t,q).r*k;w+=k;}gl_FragColor=vec4(s/w,texture2D(t,v).g,0.,1.);}`);
const end=pass({...dU,ao:{value:null},t:{value:null},b0:{value:null},b1:{value:null},b2:{value:null},px:{value:new THREE.Vector2(1/W,1/H)},bloom:{value:V3(...(q.get('glow')||'.34,.40,.34').split(',').map(Number))},mode:{value:0},mixin:{value:0},th:{value:.3},lo:{value:V3(.012,.030,.13)},hi:{value:V3(.15,.34,.82)},dbg:U.dbg},`
 uniform sampler2D t,b0,b1,b2,ao;uniform vec2 px;uniform vec3 bloom;${NF_}uniform float mode,mixin,th,dbg;uniform vec3 lo,hi;varying vec2 v;
 float tone(vec2 p){return dot(texture2D(t,p).rgb,vec3(.3,.5,.2));}
  // Gran Turismo curve (Uchimura): straight middle, soft foot and shoulder
 vec3 gt(vec3 x){const float P=1.,a=1.,m=.22,l=.4,c=1.25,b=0.;float l0=(P-m)*l/a,S0=m+l0,S1=m+a*l0,C2=a*P/(P-S1);vec3 w0=1.-smoothstep(vec3(0.),vec3(m),x),w2=step(vec3(m+l0),x),w1=1.-w0-w2;return m*pow(x/m,vec3(c))*w0+(m+a*(x-m))*w1+(P-(P-S1)*exp(-C2*(x-S0)/P))*w2;}
 void main(){
  vec4 c=texture2D(t,v);if(dbg>.5){gl_FragColor=vec4(c.rgb,1.);return;}
  vec3 o=c.rgb+(texture2D(b0,v).rgb*bloom.x+texture2D(b1,v).rgb*bloom.y+texture2D(b2,v).rgb*bloom.z)*mix(.22,1.,c.a);
  vec2 oc=texture2D(ao,v).rg;float bl=dot(c.rgb,vec3(.3,.5,.2)),stone=smoothstep(.75,.95,c.a)*(1.-smoothstep(.35,.9,bl));
  o*=mix(vec3(1.),vec3(.34,.38,.52),min(1.,oc.r*1.25)*stone);o*=1.+.55*oc.g*stone;
  // ink line of the golem, from the depth picture
  if(mode<.5){float g=0.,z=lin(v),e=0.;for(int i=0;i<8;i++){float a=float(i)*.7854;vec2 q=v+vec2(cos(a),sin(a))*px*1.35;float k=texture2D(t,q).a;g=max(g,step(.52,k)*step(k,.68));e+=max(0.,lin(q)-z)/z;}
   if(g>.5)o*=1.-.72*smoothstep(.012,.05,e)*(1.-smoothstep(.5,1.,bl));}
  o=gt(max(o,0.));float lu=dot(o,vec3(.25,.6,.15));o=max(mix(vec3(lu),o,1.10),0.);o+=vec3(.0016,.0018,.0050)*(1.-smoothstep(0.,.12,lu));
  if(mode>.5){
   float l=smoothstep(th*.86,th*1.14,tone(v)),a0=1.,a1=0.;
   for(int i=0;i<12;i++){float a=float(i)*.5236;float k=texture2D(t,v+vec2(cos(a),sin(a))*px*2.6).a;a0=min(a0,k);a1=max(a1,k);}
   l*=1.-smoothstep(.35,.75,a1-a0);
   if(mode>1.5&&mode<2.5)l=1.-l;if(mode>2.5&&texture2D(t,v).r>.99&&a1>.9)l*=.22;
   o=mode>2.5?mix(lo,hi,l):vec3(l);
  }
  gl_FragColor=vec4(o,1.);
  #include <colorspace_fragment>
 }`);
// ---- effects ----------------------------------------------------------------
let ground=()=>null;
{const ray=new THREE.Raycaster(),solid=terrain.children.filter(o=>o.userData.a>=.74);ray.firstHitOnly=false;
 // with a time: a shot into a hole goes on to the stone behind it
 ground=(from,dir,far,t=null)=>{ray.set(from,dir);ray.far=far;const h=ray.intersectObjects(solid,false)[0];if(!h)return null;const o={p:h.point,n:h.face.normal.clone(),d:h.distance};
  if(stone&&t!==null&&!sitesOnly){const q=o.p.clone().addScaledVector(dir,.15);let i=0;for(;i<40&&stone.gone(q,t);i++)q.addScaledVector(dir,.3);if(i&&i<40)o.p.copy(q)}return o}}
main.updateMatrixWorld(true);
const KIT=['Seal','Charge','Zoltraak','Return','Judradjim','Vollzanbel','Ward','Shell','Shatter','Impact','Pressure','Detection','Mana'].map(k=>'F_'+k).concat(['Seal','Charge','Zoltraak','Barrage','Longshot','Ward','Shell','Shatter','Impact','Pressure','Veil'].map(k=>'B_'+k));
if(!plain)await kit.init({U,group:fxg,names:KIT});
const fx=plain?null:await makeFX({THREE,id,time,tall,perf,group:fxg,lit,glow,fume,depth:dplain,ground,U});
const setShadow=()=>moonPass(m0,V3(...light.shadow.at),light.shadow.half,U.sv0.value,[terrain,rubble,giant]);setShadow();U.sm0.value=m0.depthTexture;U.sm1.value=m1.depthTexture;
const mid=V3();
if(golem)golem.build({group:giant,lit,depth:U_=>new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:U_,vertexShader:golemGLSL+`void main(){vec4 g0=gt(0);gl_Position=projectionMatrix*viewMatrix*vec4(gq(gt(1),position*g0.w)+g0.xyz,1.);}`,fragmentShader:`void main(){gl_FragColor=vec4(1.);}`})});
function draw(frame,dbg=0){
 const snap=perf.frames[frame],shot=still?perf.frames[0]:tall.frames[frame];let i=snap.p;
 cam.matrix.fromArray(shot.cam);cam.fov=shot.angle;if(q.has('cam')){const c=q.get('cam').split(',').map(Number),v=new THREE.Matrix4().lookAt(V3(c[0],c[1],c[2]),V3(c[3],c[4],c[5]),V3(0,0,1));v.setPosition(c[0],c[1],c[2]);cam.matrix.copy(v);cam.fov=c[6]}U.haze.value=+q.get('haze')||shot.haze||188;cam.updateProjectionMatrix();cam.matrixWorldNeedsUpdate=true;cam.updateMatrixWorld(true);
 view.value.setFromMatrix4(cam.matrixWorld);proj.value.set(1/cam.projectionMatrix.elements[0],1/cam.projectionMatrix.elements[5]);
 for(const {o,ln,smooth,half,m,update} of actors){o.matrix.fromArray(new Float32Array(abin,i,16));i+=64;o.matrixWorldNeedsUpdate=true;ln.matrix.copy(o.matrix);ln.matrixWorldNeedsUpdate=true;o.userData.mat.uniforms.mid.value.copy(half).applyMatrix4(o.matrix);if(m.live){const n=m.count*3;update(new Float32Array(abin,i,n),new Float32Array(abin,i+n*4,n));smooth();i+=n*8}}
 U.ruby.value.fromArray(snap.top);U.dbg.value=dbg;
 const F=V3(...tall.F[frame]),B=V3(...tall.B[frame]);
 blueC.value.forEach(c=>c.set(0,0,0));
 U.flash.value.set(0,0,0);U.dim.value=1;kit.begin();let look=fx?fx.step(frame,cam):{mode:0};kit.end();look=kit.look(frame)||look;
 U.ink.value=look.shape||look.mode;
 {const a=stone&&stone.step(U.clock.value),b=golem&&golem.step(frame),t=topple(frame);if(a||b||t)setShadow()}
 mid.copy(F).add(B).multiplyScalar(.5);moonPass(m1,mid,F.distanceTo(B)/2+14,U.sv1.value,[cast,fxg,giant]);
 U.pxs.value=H/2/Math.tan(cam.fov*Math.PI/360);castDepth();for(const a of actors)a.ln.visible=!look.mode&&!look.shape&&!dbg;
 r.setRenderTarget(hdr);r.clear();sk.render(r);r.render(main,cam);
 const info=[r.info.render.calls,r.info.render.triangles];
 r.setRenderTarget(null);
 if(!dbg&&!look.mode){
  dU.pj.value.copy(proj.value);r.setRenderTarget(aoT[0]);shadeP.render(r);shadeB.material.uniforms.t.value=aoT[0].texture;r.setRenderTarget(aoT[1]);shadeB.render(r);end.material.uniforms.ao.value=aoT[1].texture;
  let src=hdr.texture;
  for(const k of [0,1,2]){
   const [a,b]=[small[k*2],small[k*2+1]];
   bright.material.uniforms.t.value=src;bright.material.uniforms.px.value.set(1/a.width,1/a.height,k?0:.82);r.setRenderTarget(a);bright.render(r);
   blur.material.uniforms.t.value=a.texture;blur.material.uniforms.px.value.set(1/a.width,0);r.setRenderTarget(b);blur.render(r);
   blur.material.uniforms.t.value=b.texture;blur.material.uniforms.px.value.set(0,1/a.height);r.setRenderTarget(a);blur.render(r);src=a.texture;
  }
 }
 const e=end.material.uniforms;e.t.value=hdr.texture;e.b0.value=small[0].texture;e.b1.value=small[2].texture;e.b2.value=small[4].texture;e.mode.value=look.mode;e.th.value=look.th||.3;if(look.lo){e.lo.value.set(...look.lo);e.hi.value.set(...look.hi)}
 r.setRenderTarget(null);end.render(r);
 return [...info,g.getError()];
}
const gpu=g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL);
window.names=names;window.videoReady={names:q.has('raw')?names:undefined,gpu,proof:draw(0),num:perf.frames.length,fps:perf.fps,fx:fx?.info,kit:kit.stats()};
window.send=async function(out,nums,jpg,dbg=0){
 for(const i of nums){
  const x=draw(i,dbg);if(x[2]!==0||g.isContextLost())throw Error('WebGL draw failure '+i);
  const blob=await new Promise(ok=>r.domElement.toBlob(ok,jpg?'image/jpeg':'image/png',.97));
  const res=await fetch(out+'?frame='+i,{method:'POST',body:blob});if(!res.ok)throw Error('Frame '+i+' HTTP '+res.status);
 }
 return nums.length;
};
