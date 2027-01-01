uniform mat4 orbitLast,orbitNext;
uniform vec4 pull;
uniform sampler2D mirrorPlate;
uniform float artfocus,artreflections,artscatter;
vec3 exposure(vec4 core,vec2 uv){
  float depth=lin(uv);
  float env=smoothstep(.61,.99,core.a);
  if(env<.001||pull.w<.1)return core.rgb;
  float inv=1./depth;
  float radius=max(0.,abs(inv-pull.x)-.0032)*pull.y;
  // Footprint in 1920-line reference pixels. Narrower inside the focus band.
  float dia=min(radius*92.,6.95)*artfocus;
  if(inv>pull.x)dia=min(8.5,dia*1.22);
  vec4 P=vec4((uv*2.-1.)*pj,-1.,inv);
  vec4 src=orbitLast*P,dst=orbitNext*P;
  vec2 velocity=(dst.xy/max(.25,dst.w)-src.xy/max(.25,src.w))*.5;
  vec2 ref=1920.*vec2(px.y/px.x,1.);
  vec2 sweep=velocity*ref*pull.z*artscatter;
  float stretch=length(sweep);
  sweep*=min(1.,13./max(.01,stretch));
  float light=1.-smoothstep(.35,2.,maxRGB(core.rgb));
  float extent=max(length(sweep),dia);
  vec3 color=core.rgb;
  if(extent>.56&&light>.03){
   vec3 sum=core.rgb*1.33;
   float tot=1.33;
   const int samples=22;
   for(int j=0;j<samples;j++){
    float k=(float(j)+.5)/float(samples);
    float phase=float(j)*2.39996323;
    float shutter=fract(float(j)*.31818182+.523)*2.-1.;
    vec2 offset=sqrt(k)*dia*vec2(cos(phase),sin(phase))+sweep*shutter;
    vec2 q=uv+offset/ref;
    vec4 tint=texture2D(t,q);
    float Q=lin(q);
    float same=1.-smoothstep(.012,.063,(depth-Q)/max(.04,depth));
    float valid=smoothstep(.55,.9,tint.a)*same;
    valid*=1.-.67*smoothstep(.64,2.58,maxRGB(tint.rgb));
    sum+=tint.rgb*valid;tot+=valid;
   }
   color=mix(color,sum/tot,env*(.64+.36*light)*smoothstep(.49,1.39,extent));
  }
  if(depth<220.&&artreflections>.001){
    vec3 extra=vec3(0.);
    float w=0.;
    vec2 pitch=1./vec2(textureSize(mirrorPlate,0));
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
      vec2 q=uv+vec2(i,j)*pitch*.866;
      vec4 a=texture2D(mirrorPlate,q);
      float phi=exp2(-abs(a.w-depth)/(.21+depth*.014));
      float tap=1./(1.+float(i*i+j*j));
      extra+=a.rgb*phi*tap;
      w+=tap*(.32+.68*phi);
    }
    color+=extra/max(.1,w)*env;
  }
  return max(color,vec3(0.));
}
