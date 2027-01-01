// Resolve polished stone from the real scene, using the positive-Z form of at().
// Roughness is locked to the paving. The ray intersection is never carried across shots.
uniform sampler2D radiance,glassView;
uniform vec2 glassZ;
uniform highp sampler3D detail;
uniform mat3 invOrbit;
uniform vec2 invSize;
uniform vec3 station;
uniform float artreflections;
varying vec2 v;
float satR(float x){return clamp(x,0.,1.);}
vec2 toScreen(vec3 p){return .5+.5*p.xy/(p.z*pj);}
float peakR(vec3 c){return max(c.r,max(c.g,c.b));}
void main(){
  vec2 uv=(floor(v/invSize)+.5)*invSize;
  vec3 P=at(uv);
  gl_FragColor=vec4(0.);
  if(P.z>221.||artreflections<=0.)return;
  vec4 here=texture2D(radiance,uv);
  if(here.a<.875||peakR(here.rgb)>1.28)return;
  vec3 I=invOrbit*normalize(P*vec3(1.,1.,-1.));
  if(I.z>-.042)return;
  vec3 dx=at(uv+vec2(invSize.x,0.))-P,dy=at(uv+vec2(0.,invSize.y))-P;
  vec3 bx=P-at(uv-vec2(invSize.x,0.)),by=P-at(uv-vec2(0.,invSize.y));
  vec3 face=cross(abs(dx.z)<abs(bx.z)?dx:bx,abs(dy.z)<abs(by.z)?dy:by);
  if(dot(face,face)<1.e-14)return;
  vec3 N=invOrbit*(normalize(face)*vec3(1.,1.,-1.));
  if(abs(N.z)<.954)return;
  vec3 w=station+invOrbit*(P*vec3(1.,1.,-1.));
  if(w.z>117.||w.z<-.6)return;
  vec4 a=textureLod(detail,w*.021,0.);
  vec4 b=textureLod(detail,w*vec3(.119,.109,.034),clamp(log2(.021*P.z),0.,3.));
  float wet=smoothstep(.381,.617,.35*a.x+.37*a.w+.12*b.r+.16*a.g);
  float stone=1.-.81*smoothstep(22.,66.,w.z);
  float fresnel=pow(satR(1.+I.z),2.35);
  float k=(.084+.259*fresnel)*(.42+.99*wet)*(.70+.65*stone);
  k*=(1.-smoothstep(86.,208.,P.z))*(1.-smoothstep(.62,.95,-I.z));
  if(k<.004)return;
  vec3 up=normalize(vec3(((a.rg-.5)*.019+(b.ag-.5)*.031)*(.94-.53*wet),1.));
  float weight=glassZ.y*(1.-smoothstep(.15,.319,abs(w.z-glassZ.x)));
  if(weight>.003){
    // Floor-space ripples and angle-dependent lost detail. Widen along the
    // projected normal. Work in HDR so the response can share the final rolloff.
    vec2 f=dot(vec2(1.),abs(I.xy))<.001?vec2(1.,0.):normalize(I.xy);
    vec2 off=vec2(dot(up.xy,invOrbit[0].xy),dot(up.xy,invOrbit[1].xy));
    vec2 u=uv+off*(.35+.42*fresnel)*vec2(1.,1.38)/max(.32,pj.y);
    vec2 dd=vec2(0.,1.);
    vec2 tangent=(transpose(invOrbit)*vec3(0.,0.,1.)).xy;
    tangent.y=-tangent.y;
    float spread=(.00135+.0041*(1.-wet))*(1.+.41*fresnel);
    dd=length(tangent)>.001?normalize(tangent)*spread:vec2(0.,spread);
    u.y=1.-u.y;
    float level=clamp(log2(float(textureSize(glassView,0).y)/590.)+.19+1.28*(1.-wet),.20,3.9);
    vec3 roof=textureLod(glassView,u,level).rgb*.34;
    roof+=(textureLod(glassView,u+dd*.60,level).rgb+textureLod(glassView,u-dd*.60,level).rgb)*.22;
    roof+=(textureLod(glassView,u+dd*1.72,level+.36).rgb+textureLod(glassView,u-dd*1.72,level+.36).rgb)*.11;
    float gain=smoothstep(.071,.69,peakR(roof));
    float haze=(1.-smoothstep(53.,181.,P.z));
    float mixin=k*(.64+.51*gain)*haze;
    vec3 fresh=roof/(1.+.246*peakR(roof));
    vec3 delta=(fresh-here.rgb*(.46+.22*gain))*mixin;
    // Bring up highlights in dark blue pools only. Keep the courtyard dry in daylight.
    delta*=mix(.58,1.,stone);
    gl_FragColor=vec4(delta*artreflections*weight,P.z);
    return;
  }
  vec3 dir=reflect(I,up);
  vec3 ray=transpose(invOrbit)*dir*vec3(1.,1.,-1.);
  vec3 ro=P+(transpose(invOrbit)*vec3(0.,0.,.072))*vec3(1.,1.,-1.);
  if(length(toScreen(P+ray*.5)-uv)<.00036)return;
  float nearT=max(.19,P.z*.007);
  float maxT=min(105.,P.z*.95+58.);
  float t=nearT,prevT=nearT;
  bool clear=false;
  vec2 st=uv;
  float quality=0.;
  for(int i=0;i<50;i++){
    vec3 q=ro+t*ray;
    if(q.z<.6||t>maxT)break;
    vec2 cur=toScreen(q);
    if(max(abs(cur.x-.5),abs(cur.y-.5))>.496)break;
    float rz=lin(cur);
    float dz=q.z-rz;
    if(dz<-.017){clear=true;prevT=t;}
    else if(clear&&dz>=0.){
      float x=prevT,y=t;
      for(int j=0;j<5;j++){
        float h=(x+y)*.5;
        vec3 a=ro+h*ray;
        if(lin(toScreen(a))>a.z)x=h;else y=h;
      }
      vec3 H=ro+y*ray;
      vec2 hit=toScreen(H);
      float gap=H.z-lin(hit);
      if(gap>-.4&&gap<.52+H.z*.014){
        vec3 dh=(H-P)*vec3(1.,1.,-1.);
        float rise=(invOrbit*dh).z;
        if(rise>.17){
          st=hit;t=y;
          quality=smoothstep(.002,.075,.5-max(abs(st.x-.5),abs(st.y-.5)));
          quality*=smoothstep(.1,.52,rise)*(1.-smoothstep(maxT*.66,maxT,t));
          break;
        }
      }
      clear=false;
    }
    t+=.173+P.z*.003+t*.10;
  }
  if(quality<.002)return;
  vec2 diffusion=vec2(.006,.0081)*(.32+1.55*(1.-wet))*min(1.5,t/max(P.z,1.));
  diffusion+=invSize*1.28;
  vec3 beam=texture2D(radiance,st).rgb*1.6;
  float taps=1.6;
  for(int i=0;i<12;i++){
    float angle=float(i)*2.39996323;
    vec2 q=st+vec2(cos(angle),sin(angle))*sqrt((float(i)+.5)/12.)*diffusion;
    vec3 r=texture2D(radiance,q).rgb;
    float weight=1./(1.+.133*peakR(r));
    beam+=r*weight;taps+=weight;
  }
  beam/=taps;
  float hot=peakR(beam);
  vec3 reflected=beam/(1.+.161*hot);
  float light=smoothstep(.103,.58,hot);
  float gain=k*quality*(.52+.47*light);
  vec3 color=reflected*vec3(.98,1.,1.02)-here.rgb*(.43+.15*light);
  gl_FragColor=vec4(color*gain*artreflections,P.z);
}
