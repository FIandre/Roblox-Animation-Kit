// mond.mjs : the owner's newest Mondstadt (Roblox edition, read only) in studs, with the light, fog, sky and water of its own viewer.
// Studio axes: Y up, -Z north. world.draw({eye,aim,fov,roll}) ; world.blend(k,n) sums n pictures for motion blur.
import {GLTFLoader} from '/vendor/loaders/GLTFLoader.js';
export async function mondstadt(T,canvas,{width:W,height:H,high=true}={}){
 const STUD=1/.28,V=(x,y,z)=>new T.Vector3(x,y,z);
 // the sun throws two shadows: light 0 near the camera, light 1 the whole town (drawn once)
 T.ShaderChunk.lights_fragment_begin=T.ShaderChunk.lights_fragment_begin.replace(/(directLight\.color \*= [^;]*directionalShadowMap\[ i \][^;]*;)/,`
  #if ( UNROLLED_LOOP_INDEX == 0 )
   directLight.color *= receiveShadow ? min( getShadow( directionalShadowMap[ 0 ], directionalLightShadows[ 0 ].shadowMapSize, 1., directionalLightShadows[ 0 ].shadowBias, directionalLightShadows[ 0 ].shadowRadius, vDirectionalShadowCoord[ 0 ] ), getShadow( directionalShadowMap[ 1 ], directionalLightShadows[ 1 ].shadowMapSize, 1., directionalLightShadows[ 1 ].shadowBias, directionalLightShadows[ 1 ].shadowRadius, vDirectionalShadowCoord[ 1 ] ) ) : 1.0;
  #endif
`);
 const gl=new T.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance',reversedDepthBuffer:true});
 gl.setPixelRatio(1);gl.setSize(W,H,false);gl.toneMapping=T.NoToneMapping;gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFShadowMap;gl.shadowMap.autoUpdate=true;gl.info.autoReset=false;
 const scene=new T.Scene(),glow=new T.Group();scene.add(glow);
 const sky=await new T.TextureLoader().loadAsync('/sky.jpg');sky.mapping=T.EquirectangularReflectionMapping;sky.colorSpace=T.SRGBColorSpace;scene.background=sky;scene.backgroundIntensity=1.11;scene.fog=new T.FogExp2(0xc6d8e7,.00074*.28);
 scene.add(new T.HemisphereLight(0xd7e9ff,0xe8c7b5,1.89));const fill=new T.DirectionalLight(0x9caeff,1.04);
 const dir=V(334,471,-392).normalize(),lamp=(i,size,far)=>{const s=new T.DirectionalLight(0xffe2b1,i);s.castShadow=true;s.shadow.mapSize.set(size,size);s.shadow.radius=2;s.shadow.camera.near=10;s.shadow.camera.far=far;scene.add(s,s.target);return s};
 const sun=lamp(2.81,4096,1500),wide=lamp(1e-5,4096,2400);fill.position.set(-1.4,1.3,1.05);scene.add(fill);
 const aimSun=(s,c,r)=>{const o=s.shadow.camera;o.left=o.bottom=-r;o.right=o.top=r;o.updateProjectionMatrix();s.shadow.normalBias=Math.max(.06,r*.0008);s.shadow.bias=.00002;
  // whole texels only, so that the edges do not crawl while the camera flies
  const q=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().lookAt(dir,V(0,0,0),V(0,1,0))),i=q.clone().invert(),p=c.clone().applyQuaternion(i),t=2*r/s.shadow.mapSize.x;p.x=Math.round(p.x/t)*t;p.y=Math.round(p.y/t)*t;p.applyQuaternion(q);s.target.position.copy(p);s.position.copy(p).addScaledVector(dir,s===wide?1100:700);s.target.updateMatrixWorld();s.updateMatrixWorld()};
 aimSun(wide,V(0,60,60),640);wide.shadow.autoUpdate=false;wide.shadow.needsUpdate=true;
 const root=new T.Group();root.scale.setScalar(STUD);const {scene:set}=await new GLTFLoader().loadAsync('/Mondstadt.glb');root.add(set);scene.add(root);
 const water=sky.clone();water.mapping=T.UVMapping;water.needsUpdate=true;const rotors=[],boats=[],U={clock:{value:0}},seen=new Set();
 set.traverse(o=>{
  if(/^Rotor/.test(o.name)&&!/^Rotor/.test(o.parent.name))rotors.push({o,q:o.quaternion.clone(),k:rotors.length});
  if(/^Sailboat/.test(o.name)&&!/^Sailboat/.test(o.parent.name))boats.push({o,p:o.position.clone(),q:o.quaternion.clone(),k:boats.length});
  if(!o.isMesh)return;const hor=(()=>{for(let a=o;a;a=a.parent)if(a.userData.kind==='horizon')return true;return false})();
  const m=o.material,flag=m.userData.finish;o.castShadow=!hor&&flag!==3&&flag!==4;o.receiveShadow=!hor;if(seen.has(m))return;seen.add(m);if(m.map)m.map.anisotropy=8;
  if(flag===undefined)m.color.multiplyScalar(1.07);
  if(flag===4){m.color.set(0xb5deef);m.roughness=.31;m.metalness=.08;m.envMap=sky;m.envMapIntensity=.15;
   m.onBeforeCompile=s=>{s.uniforms.atlasSky={value:water};s.uniforms.tide=U.clock;s.fragmentShader='uniform sampler2D atlasSky;uniform float tide;\n'+s.fragmentShader.replace('#include <fog_fragment>',`
    #include <fog_fragment>
    vec3 dir=normalize((-vViewPosition)*mat3(viewMatrix));vec3 wp=(cameraPosition-vViewPosition*mat3(viewMatrix))*.28;vec2 sp=wp.xz+vec2(tide*.35,tide*.2);
    float rip=sin(sp.x*2.7+sp.y*6.8+sin(sp.x*1.1)*.3)+.52*cos(sp.y*12.3+sin(sp.x*3.1+sp.y)),beams=sin(.81*sp.y+sp.x*.43)+cos(sp.x*1.19-sp.y*.78);
    float glitter=smoothstep(1.24,1.62,rip)*smoothstep(.54,1.6,beams)*(.08+.32*pow(max(0.,dot(dir,normalize(vec3(.67,-.33,-.79)))),4.));
    gl_FragColor.rgb+=vec3(.82,.94,1.)*(glitter+rip*.011)*(1.-smoothstep(160.,850.,length(vViewPosition)*.28));
    vec3 horizon=texture2D(atlasSky,equirectUv(dir)).rgb*1.11;float thin=smoothstep(1260.,1770.,max(abs(wp.x),abs(wp.z)));gl_FragColor.rgb=mix(gl_FragColor.rgb,horizon,thin);`)}}
 });
 root.updateMatrixWorld(true);
 if(rotors.length!==2||!boats.length)console.log('! rotors '+rotors.length+' boats '+boats.length);
 const ax=V(1,0,0),up=V(0,1,0),tq=new T.Quaternion();
 function clock(t){U.clock.value=t;for(const r of rotors)r.o.quaternion.copy(r.q).multiply(tq.setFromAxisAngle(ax,t*(.42+.07*r.k)));
  for(const b of boats){b.o.position.copy(b.p).add(V(Math.sin(t*.21+b.k*1.7)*2.2,.12*Math.sin(t*.9+b.k),Math.cos(t*.17+b.k*2.3)*2.2));b.o.quaternion.copy(b.q).premultiply(tq.setFromAxisAngle(up,.05*Math.sin(t*.4+b.k)))}}
 /** picture (map) or weapon (own colours in the attribute "tone") lit like the town */
 function castMaterial(map,e,toned){
  if(map){map.colorSpace=T.SRGBColorSpace;map.needsUpdate=true}
  const m=new T.MeshStandardMaterial({map:map||null,roughness:.86,metalness:0,side:T.DoubleSide,shadowSide:T.DoubleSide});if(map)m.alphaTest=.5;
  if(toned)m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 tone;varying vec3 vTone;').replace('#include <begin_vertex>','#include <begin_vertex>\nvTone=tone;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vTone;').replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=vTone;')};
  return m}
 // ---- picture: linear colours, a soft shoulder for the bright spells, sums for motion blur
 const rt=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,samples:high?4:0,depthBuffer:true}),sum=new T.WebGLRenderTarget(W,H,{type:T.FloatType,depthBuffer:false});
 const flat=new T.OrthographicCamera(-1,1,1,-1,0,1),quad=new T.Mesh(new T.PlaneGeometry(2,2)),qs=new T.Scene();qs.add(quad);quad.frustumCulled=false;
 const vs='varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}',
  add=new T.ShaderMaterial({uniforms:{t:{value:rt.texture},k:{value:1}},vertexShader:vs,fragmentShader:'uniform sampler2D t;uniform float k;varying vec2 st;void main(){gl_FragColor=vec4(min(texture2D(t,st).rgb,vec3(6.))*k,1.);}',depthTest:false,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor}),
  out=new T.ShaderMaterial({uniforms:{t:{value:null}},vertexShader:vs,fragmentShader:`uniform sampler2D t;varying vec2 st;void main(){vec3 c=max(texture2D(t,st).rgb,0.);c=mix(c,.78+.22*(1.-exp(-(c-.78)/.22)),step(.78,c));gl_FragColor=vec4(mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c)),1.);}`,depthTest:false,depthWrite:false});
 const cam=new T.PerspectiveCamera(50,W/H,.5,9000);
 function scenePass(v){
  const e=V(...v.eye),a=V(...v.aim),d=e.distanceTo(a);cam.position.copy(e);cam.up.set(0,1,0);cam.lookAt(a);if(v.roll)cam.rotateZ(v.roll*Math.PI/180);cam.fov=v.fov||50;cam.near=v.near||.4;cam.updateProjectionMatrix();cam.updateMatrixWorld();
  const r=Math.min(320,Math.max(36,v.shade||d*1.15)),c=e.clone().lerp(a,Math.min(1,r*.8/d));aimSun(sun,c,r);scene.fog.density=Math.min(.00154,.31/Math.max(d*.28,1))*.28;scene.fog.density=Math.min(scene.fog.density,.00074*.28);
  gl.setRenderTarget(rt);gl.clear();gl.render(scene,cam)}
 function draw(v){scenePass(v);out.uniforms.t.value=rt.texture;quad.material=out;gl.setRenderTarget(null);gl.render(qs,flat)}
 /** one of n pictures that together make a blurred one */
 function blend(v,k,n){scenePass(v);const au=gl.autoClear;gl.autoClear=false;gl.setRenderTarget(sum);if(k===0){gl.setClearColor(0,0);gl.clear()}add.uniforms.k.value=1/n;quad.material=add;gl.render(qs,flat);if(k===n-1){out.uniforms.t.value=sum.texture;quad.material=out;gl.setRenderTarget(null);gl.render(qs,flat)}gl.autoClear=au}
 return {gl,scene,glow,cam,draw,blend,clock,castMaterial,rotors,boats,far(){wide.shadow.needsUpdate=true},gpu:(()=>{const g=gl.getContext(),x=g.getExtension('WEBGL_debug_renderer_info');return x?g.getParameter(x.UNMASKED_RENDERER_WEBGL):'?'})()};
}
