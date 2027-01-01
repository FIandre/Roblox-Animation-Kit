// Motion blur for a stage that draws straight to its canvas: the finished sub-pictures are copied, summed as light and shown once.
export function blender(T,gl,canvas){
 const W=canvas.width,H=canvas.height,copy=new T.FramebufferTexture(W,H),sum=new T.WebGLRenderTarget(W,H,{type:T.FloatType,minFilter:T.NearestFilter,magFilter:T.NearestFilter,depthBuffer:false});
 copy.minFilter=copy.magFilter=T.NearestFilter;copy.generateMipmaps=false;copy.colorSpace=T.NoColorSpace;
 const vs='varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}',mk=(fs,o)=>new T.ShaderMaterial({uniforms:{t:{value:null},k:{value:1}},vertexShader:vs,fragmentShader:'uniform sampler2D t;uniform float k;varying vec2 st;void main(){'+fs+'}',depthTest:false,depthWrite:false,toneMapped:false,...o});
 const add=mk('gl_FragColor=vec4(pow(texture2D(t,st).rgb,vec3(2.2))*k,1.);',{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor}),out=mk('gl_FragColor=vec4(pow(texture2D(t,st).rgb,vec3(1./2.2)),1.);',{blending:T.NoBlending});
 add.uniforms.t.value=copy;out.uniforms.t.value=sum.texture;
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,0,1),quad=new T.Mesh(new T.PlaneGeometry(2,2),add);quad.frustumCulled=false;scene.add(quad);
 /** call right after a sub-picture was drawn to the canvas; i of n */
 return (i,n)=>{const au=gl.autoClear,c=new T.Color(),a=gl.getClearAlpha();gl.getClearColor(c);gl.autoClear=false;gl.setRenderTarget(null);gl.copyFramebufferToTexture(copy);
  gl.setRenderTarget(sum);if(i===0){gl.setClearColor(0,0);gl.clear()}add.uniforms.k.value=1/n;quad.material=add;gl.render(scene,cam);
  if(i===n-1){gl.setRenderTarget(null);quad.material=out;gl.render(scene,cam)}gl.setClearColor(c,a);gl.autoClear=au};
}
