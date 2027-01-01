
// Reconstruct separate cold and hot radiance channels in world coordinates.
precision highp sampler3D;
uniform highp sampler3D ray,clearance,detail,fault;
uniform vec3 faultStep,faultOrigin,heads[2],centres[2],runes[2],pointHue;
uniform float artbounce,artwet,artportrait,artshine,artcastspill,artstylize,artspill;
const vec3 fieldLo=vec3(-304.,-76.,-8.);
const vec3 fieldSize=vec3(608.,464.,160.);
float mx3(vec3 p){return max(max(p.x,p.y),p.z);}
float mn3(vec3 p){return min(min(p.x,p.y),p.z);}
float lum3(vec3 p){return dot(p,vec3(.2126,.7152,.0722));}
float sq(float v){return v*v;}
float sat(float v){return clamp(v,0.,1.);}
float ramp(float c,float t,float r){return smoothstep(t-r,t+r,c);}
float sep(float x,float w){return exp2(-sq(x/w));}
bool opened(vec3 p) {
 ivec3 v=ivec3(floor((p-faultOrigin)/faultStep));
 ivec3 n=textureSize(fault,0);
 if(any(lessThan(v,ivec3(0)))||any(greaterThanEqual(v,n)))return false;
 return texelFetch(fault,v,0).r<=clock+.002;
}
float inField(vec3 p){return smoothstep(0.,10.,mn3(min(p-fieldLo,fieldLo+fieldSize-p)));}
float breach(vec3 p){
 vec3 g=(p-faultOrigin)/faultStep;
 ivec3 n=textureSize(fault,0);
 if(any(lessThan(g,vec3(1.)))||any(greaterThan(g,vec3(n)-1.)))return 0.;
 float d=0.;
 for(int i=0;i<6;i++){
  vec3 a=i<2?vec3(1,0,0):i<4?vec3(0,1,0):vec3(0,0,1);
  float t=texelFetch(fault,ivec3(g+a*(i%2==0?1.:-1.)),0).r;
  d+=smoothstep(t,t+.37,clock);
 }
 return clamp(d*.41,0.,1.);
}
vec4 illumination(vec3 p,vec3 n){
 vec3 P=p+n*1.44+vec3(0.,0.,.22);
 float fade=inField(P);
 vec4 freeSpace=vec4(.94,.13,0.,.95);
 if(fade<.0001)return freeSpace;
 vec4 a=textureLod(ray,(P-fieldLo)/fieldSize,0.);
 vec4 b=textureLod(ray,(P+n*2.69+vec3(.0,.0,.82)-fieldLo)/fieldSize,0.);
 vec4 c=mix(a,b,.27);
 float released=clock>3.5?breach(p):0.;
 return mix(freeSpace,c,fade*(1.-.92*released));
}
// Conservative visibility against the one-stud distance field. Skip cells
// the animation has removed. Self bias grows a little for distant casters.
float clearTo(vec3 p,vec3 n,vec3 offset){
 float len=length(offset);
 if(len<2.6||p.z>161.&&p.z+offset.z>159.)return 1.;
 vec3 dir=offset/len;
 float shaft=dot(dir,n);
 vec3 origin=p+n*(1.22-.78*max(0.,shaft));
 float s=1.32;float pen=1.;
 for(int i=0;i<13;i++){
  if(s>=len-1.12)break;
  vec3 at=origin+dir*s;
  vec3 f=(at-fieldLo)/fieldSize;
  if(mn3(f)<0.||mx3(f)>1.)break;
  float distanceToWall=textureLod(clearance,f,0.).r*(255./16.);
  if(distanceToWall<1.30){
   if(clock>3.55&&opened(at)){s+=1.06;continue;}
   float e=smoothstep(.21,.97,distanceToWall);
   pen=min(pen,e);
   if(pen<=.03)return 0.;
  }
  s+=max(.72,distanceToWall*.91);
 }
 return pen;
}
// View-dependent sky metal response, with two cel strips on the edge.
vec3 enamel(vec3 v,vec3 n,vec3 moonDir,float roughness){
 vec3 r=reflect(-v,n);
 float stripe=r.z+.11*r.x-.07*r.y;
 float w=.014+roughness*.155;
 vec3 top=mix(vec3(.12,.22,.52),vec3(.53,.83,1.16),ramp(stripe,.05,w));
 vec3 li=mix(vec3(.31,.16,.18),top,ramp(stripe,-.19,w));
 li+=vec3(.73,.87,1.12)*sep(stripe-.22,w*1.35);
 li+=vec3(1.28,.67,.22)*sep(stripe+.32,w*.7)*(.63+.37*r.y);
 return li+vec3(.8,1.1,1.46)*pow(max(0.,dot(r,moonDir)),mix(111.,14.,roughness));
}

