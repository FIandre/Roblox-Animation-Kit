#version 300 es
precision highp float;
precision highp sampler3D;
uniform sampler3D grains;
uniform float row;
uniform vec2 dims;
out vec4 result;
const vec3 key=vec3(-.1909,.7864,.5875);
float sampleCloud(vec3 p,vec3 centre,float tier){
  vec3 u=p-centre;
  float r=length(u.xy);
  float height=u.z-.10*tier;
  float broad=texture(grains,p*.207+2.141).r;
  vec4 a=texture(grains,p*.59+.215);
  vec4 b=texture(grains,p*1.40+.782);
  vec4 c=texture(grains,p*3.66+.414);
  float fine=texture(grains,p*10.4).g;
  float loft=.55*broad+.31*a.r+.14*a.a;
  float top=.115+max(-.12,loft-.429)*1.01+.085*tier;
  float base=.029+.094*(a.g-.5)+.049*(b.r-.5);
  float sponge=min(top-height,height-base)*2.55;
  sponge+=(a.r-.48)*.54+(b.r-.50)*.255+(c.r-.50)*.137+(fine-.5)*.051;
  float cutoff=(1.-smoothstep(.23,.52,abs(r-(1.31+tier*.8))))*smoothstep(-.04,.042,height);
  return smoothstep(.018,.142,sponge)*cutoff;
}
void main(){
 vec2 uv=(gl_FragCoord.xy+vec2(0,row))/dims;
 float phi=(uv.x-.5)*6.2831853;
 float theta=uv.y*.73-.095;
 vec3 ray=vec3(sin(phi)*cos(theta),cos(phi)*cos(theta),sin(theta));
 float aiming=dot(key,ray);
 vec4 accum=vec4(0.);
 vec3 centre=vec3(12.41,15.24,3.11);
 for (int layer=0;layer<2;layer++){
  float tier=float(layer);
  if(theta>.62)continue;
  vec3 C=centre+tier*vec3(3.19,2.8,0.);
  const int n=72;
  for(int i=0;i<n;i++){
   if(accum.a>.995)break;
   float t=.76+tier*.8+(float(i)+.5)*(1.10/float(n));
   vec3 p=C+ray*t;
   float d=sampleCloud(p,C,tier)*(1.-smoothstep(.48,.61,theta));
   if(d<.003)continue;
   float optical=0.;
   for(int j=0;j<6;j++){
    float dist=.021+.021*float(j)+.008*float(j*j);
    optical+=sampleCloud(p+key*dist,C,tier)*(.55+.25*float(j));
   }
   float sun=exp(-optical*.72);
   float sky=smoothstep(.02,.37,p.z-C.z-tier*.10);
   float weight=(1.-exp(-d*.40))*(1.-accum.a);
   float edge=sun*pow(1.-d,.6);
   float v=texture(grains,p*.63).b;
   accum+=weight*vec4(.24*sky+.65*sun+.11*v,edge,.19+.47*sky+.32*tier,1.);
  }
 }
 result=accum;
}

