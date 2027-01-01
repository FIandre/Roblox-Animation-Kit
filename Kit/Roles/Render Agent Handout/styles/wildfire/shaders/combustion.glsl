
// A volume bound to the moving shaft and the measured face of the ward.
// The scene depth stops the integration. In the local frame, +Z travels
// along the spell, +X across it, and +Y is the projected up vector.
precision highp sampler3D;
uniform sampler3D fuelField;
uniform vec3 forge0,forge1,stationC;
uniform mat3 orbitC;
uniform vec4 fireKey;
uniform vec4 pressureC;
varying vec2 v;
vec3 cinderHue(float heat){
 vec3 c=vec3(.184,.0024,.011);
 c=mix(c,vec3(.841,.011,.034),smoothstep(.01,.17,heat));
 c=mix(c,vec3(1.78,.058,.012),smoothstep(.154,.283,heat));
 c=mix(c,vec3(2.05,.305,.022),smoothstep(.293,.367,heat));
 c=mix(c,vec3(2.72,.87,.061),smoothstep(.43,.55,heat));
 c=mix(c,vec3(3.71,2.10,.514),smoothstep(.55,.72,heat));
 return mix(c,vec3(5.65,4.01,1.28),smoothstep(.78,1.,heat));
}
void main(){
  vec3 sight=vec3((v*2.-1.)*pj,-1.);
  float farWall=lin(v)*length(sight);
  vec3 dir=orbitC*normalize(sight);
  vec3 shaft=forge1-forge0;
  float len=max(.1,length(shaft));
  vec3 front=shaft/len;
  vec3 wing=normalize(vec3(-front.y,front.x,0.));
  vec3 up=cross(front,wing);
  mat3 axes=mat3(wing,up,front);
  vec3 ro=(stationC-forge0)*axes,rd=dir*axes;
  vec3 inv=sign(rd)/max(vec3(.0000001),abs(rd));
  vec3 A=(vec3(-13.,-7.,-5.)-ro)*inv,B=(vec3(13.,16.,len+7.)-ro)*inv;
  vec3 nearB=min(A,B),farB=max(A,B);
  float s=max(.05,max(max(nearB.x,nearB.y),nearB.z)),edge=min(farWall,min(min(farB.x,farB.y),farB.z));
  gl_FragColor=vec4(0.);
  if(s>=edge)return;
  float tau=fireKey.w;
  float reach=pressureC.x;
  float pulse=pressureC.y;
  float loosen=pressureC.z;
  float rest=pressureC.w;
  float backLife=1.-loosen;
  float T=1.,brightest=0.,flick=0.;
  vec3 sum=vec3(0.);
  // The displacement is fixed in world space. No screen-space grain.
  float stride=max(.094,max(0.,min(min(farB.x,farB.y),farB.z)-s)/64.);
  s+=.46*stride;
  for(int i=0;i<64;++i){
    if(s>=edge)break;
    vec3 a=ro+rd*s;
    float height=forge0.z+a.z*front.z+a.y*up.z;
    float z=a.z,t=clamp(z/len,0.,1.);
    float stop=z-len,distToEnd=max(0.,-stop);
    float nearEnd=1.-smoothstep(2.,9.,abs(stop));
    float age=(.28+.49*t+.27*nearEnd)*(1.-rest*.61);
    vec3 q=a;
    q.y-=.24+.27*sin(z*.78-tau*1.63)+age*.42+rest*(1.1+2.9*t);
    // The vacuum in front of the staff keeps the casting hand visible.
    float whorl=smoothstep(1.22,8.,q.y)*nearEnd;
    q.x+=whorl*(.722*sin(1.392*q.y+.77*tau)+.287*sin(2.4*q.y+tau));
    q.y+=whorl*(.96*sin(q.x*1.819+.89*tau)+.68*cos(3.63*q.x-.54*tau));
    float radial=length(q.xy);
    if(radial>12.8||height<41.9||z< -3.6){s+=stride;continue;}
    float flowGate=smoothstep(-1.6,.21,z)*(1.-smoothstep(len*reach-.32,len*reach+1.61,z));
    float roll=tau*.41-.23*z;
    vec2 vort=vec2(cos(roll),sin(roll));
    vec3 point=q;
    point.xy+=vort*(.64+.5*t);
    point.z-=tau*2.88;
    point.y-=tau*.93;
    vec4 gust=textureLod(fuelField,point*vec3(.034,.032,.014)+vec3(.529,.271,.026),0.);
    // Two velocities shear the profile, leaving narrow tongues beyond
    // the main combustion sheet. At the shield the flow goes sideways.
    vec2 twist=(gust.gb-.5)*(1.2+age*2.35);
    vec2 core=q.xy+twist+vort*.34;
    float r=length(core);
    vec3 adv=vec3(q.xy+twist,z);
    adv.y-=tau*1.72;
    adv.z-=tau*mix(3.98,1.16,nearEnd);
    adv.x+=.62*sin(q.y*.99-.32*z-1.92*tau);
    vec4 detail=textureLod(fuelField,adv*vec3(.057,.041,.022)+vec3(.4,.28,.46),0.);
    vec4 high=textureLod(fuelField,adv*vec3(.121,.068,.042)+vec3(.17,.536,-.431)+twist.x*.012,0.);
    float tongues=.54*(gust.r-.515)+.49*(detail.g-.49)+.241*(detail.a-.46)+.133*(high.b-.5);
    float hollows=.75*max(0.,2.*detail.r+.65*high.g-1.419);
    float fringe=dot(detail.ra,vec2(.548,.721))+.274*high.a-.51;
    float base=1.17+.81*t+(.34+.4*pulse)*sin(t*3.14)+.32*cos(.72*z-3.04*tau);
    float radius=base*(.9+.23*gust.g)*(.91+.23*pulse)+1.6*rest;
    float body=(.953-r/(1.31*radius)+tongues*.621)*flowGate-.21*(1.-flowGate);
    // Heated gas piles up at the face of the ward and spills around
    // its curved edge, rolling back along the arriving beam.
    float heightFactor=smoothstep(-4.4,-1.,q.y);
    float blast=reach*nearEnd*heightFactor*(.94+.084*pulse);
    float wrap=stop+1.52-.32*r+.063*r*r;
    float eddy=length(vec2((r-3.26-.65*pulse)*.58,wrap*.74));
    float crest=(.732-eddy*.409+1.05*tongues)*blast-.24*(1.-nearEnd);
    float around=(.713-abs(stop+.52)*.218-r*.116+.71*tongues)*blast;
    float big=max(crest*backLife,around);
    // A lifting plume breaks into alternating dark and orange bands.
    vec2 wingTip=vec2(abs(q.x)+.7*twist.x,stop+.26*q.y);
    float lift=.481-.142*length(wingTip-vec2(3.577+.19*q.y,0.))-.045*max(0.,q.y);
    lift=(lift+.896*tongues-.068)*smoothstep(.04,2.1,q.y)*(1.-smoothstep(4.1,11.4,q.y));
    lift*=(1.-smoothstep(4.,8.,abs(q.x)))*(.81+.37*detail.g);
    lift-=smoothstep(3.,9.,q.y)*.087;
    float heat=max(body,max(big,lift*nearEnd*reach));
    float pilot=length(vec2(r,z*.87-.77));
    heat=max(heat,.682-.193*pilot+1.13*tongues);
    // The leading pressure pulse is projected through the broken shield.
    if(loosen>.02){
      float crack=length(vec2(r*.54,(stop+1.25)*.71));
      heat=max(heat,loosen*(.85-.22*crack+1.04*tongues));
    }
    float rim=1.-smoothstep(.0,1.7,max(0.,s-(farWall-1.7)));
    float gap=smoothstep(42.4,44.93,height);
    heat=(heat-.06-rest*.572-hollows*.59*smoothstep(1.,4.,r))*gap;
    heat-=.38*(1.-smoothstep(.09,1.,fireKey.z));
    float gas=smoothstep(.021,.121,heat);
    if(gas>.001){
     float layer=1.-exp(-gas*(.213+1.34*max(.0,heat))*stride*rim*fireKey.z);
     if(heat*rim>brightest){brightest=heat*rim; flick=fringe;}
     vec3 emit=cinderHue(heat);
     emit*=.88+.35*detail.r;
     emit+=vec3(.13,.001,.018)*pulse;
     sum+=T*emit*layer;
     T*=1.-layer;
    }
    s+=stride;
  }
  float q=clamp(brightest*1.14,0.,1.);
  vec3 cel=cinderHue(q);
  float density=smoothstep(.025,.12,q);
  float curl=smoothstep(.09,.175,q)*(1.-smoothstep(.171,.205,q));
  float core=smoothstep(.455,.48,q)*(1.-smoothstep(.54,.639,q));
  vec3 finalFlame=mix(sum,cel,.72);
  finalFlame+=vec3(1.5,.17,.004)*curl*(.25+.51*flick);
  finalFlame+=vec3(1.12,.49,.032)*core;
  float coverage=clamp(mix((1.-T),density,.763)*fireKey.z,0.,1.);
  gl_FragColor=vec4(finalFlame*coverage,coverage);
}
