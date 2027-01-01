
// The existing moon and celestial axis remain the timing and orientation reference.
// RGB stores sun, edge and altitude premultiplied by cumulative density.
uniform sampler2D clouds;
uniform highp sampler3D detail;
uniform float artnight;
float brushBand(float x,float w){return exp2(-pow(abs(x)/w,2.));}
vec3 paintedSky(vec3 d,vec3 old,vec3 mapColor,float lunar){
  float alt=asin(clamp(d.z,-1.,1.)),phi=atan(d.x,d.y);
  vec2 ax=vec2(-.883,.469);
  float al=length(d-moon);
  float fac=smoothstep(.04,.46,alt);
  float drift=clock*.00082;
  vec4 high=texture(detail,d*1.36+vec3(2.56,.83,1.76));
  vec4 front=texture(detail,d*vec3(.88,.88,1.48)+vec3(4.2,-.371,3.18)+vec3(-.0012,.0004,.0001)*clock);
  float wash=.5+.5*sin(2.*phi+.44+front.r*1.57);
  float warm=.52+.44*sin(1.45+phi*3.+high.r*.8);
  vec3 upper=mix(vec3(.0062,.0095,.053),vec3(.024,.009,.069),front.g*.64);
  vec3 shore=mix(vec3(.083,.17,.36),vec3(.265,.099,.244),warm);
  vec3 low=mix(vec3(.014,.108,.261),vec3(.051,.046,.191),wash);
  vec3 sky=mix(mix(shore,low,smoothstep(-.045,.19,alt)),upper,smoothstep(.09,.67,alt));
  sky+=mapColor*vec3(.17,.15,.17)*fac;
  vec3 axis=normalize(vec3(-.49,.64,.543));
  float orbit=dot(d,axis);
  float rift=orbit-.265-.088*(high.x-.46);
  // Streaks and stars remain fixed in celestial space through the full camera roll.
  float veil=.45*front.y+.36*high.x+.19*high.y;
  float ribbon=brushBand(rift,.20)*smoothstep(.27,.77,veil);
  float silk=brushBand(rift+.045,.056)*smoothstep(.32,.70,.74*veil+.26*high.w);
  float line=brushBand(rift+.092+.026*high.g,.006)*smoothstep(.4,.96,front.x);
  float hush=(1.-lunar)*smoothstep(.037,.21,al)*smoothstep(-.006,.164,alt);
  vec3 dust=(ribbon*.84+silk*.58+line*.49)*mix(vec3(.009,.158,.215),vec3(.102,.063,.217),front.w);
  sky+=dust*hush;
  float milky=brushBand(dot(d,normalize(vec3(1.,.36,.09)))+.24+.13*(front.w-.5),.167);
  sky+=vec3(.125,.124,.264)*milky*smoothstep(.3,.92,high.r*.46+high.g*.27+front.a*.27)*hush;
  float arctic=brushBand(alt-.265-.046*sin(6.*phi+.07*clock)-.11*(front.x-.5),.108);
  sky+=hush*vec3(.005,.106,.128)*arctic*smoothstep(.32,.8,.68*high.r+.32*front.y);
  sky+=hush*(.96*pointsAbove(d,136.)+.51*pointsAbove(d,233.)+.27*pointsAbove(d,416.));
  sky+=hush*vec3(.115,.17,.23)*pow(high.b,3.)*smoothstep(.31,.83,front.g);
  // A narrow silver ring and one larger, discontinuous ice halo around the moon.
  float daylight=exp(-al*3.32);
  sky+=vec3(.054,.09,.182)*daylight+vec3(.120,.212,.365)*brushBand(al,.17);
  sky+=vec3(.068,.093,.140)*(brushBand(al-.122,.005)*.46+brushBand(al-.28,.008)*smoothstep(.35,.75,high.r)*.38);
  sky=mix(sky,vec3(.89,1.05,1.27)*(.73+.26*high.g)+mapColor*.13,lunar);
  // Two cloud ranges. Clamp vertical drift and handle the azimuth wrap explicitly.
  float span=.493+.108*sin(phi*3.+.53)+.067*cos(phi*7.+.77);
  vec2 coord=vec2(phi*.159154943+.5+drift*(.19+.31*max(alt,0.)),((alt+.006)/span+.095+(front.g-.5)*.057)/.73);
  vec2 smoothCoord=vec2(length(dFdx(d)),length(dFdy(d)));
  float lod=clamp(log2(max(1.,1550.*max(smoothCoord.x,smoothCoord.y))),0.,4.);
  vec4 co=textureLod(clouds,coord,lod);
  float inv=1./max(.026,co.a);
  vec3 ch=co.rgb*inv;
  float rim=smoothstep(.197,.476,ch.g);
  float bounce=smoothstep(.05,.82,ch.r);
  float bevel=smoothstep(.60,.69,ch.r);
  vec3 tint=mix(vec3(.028,.045,.134),vec3(.089,.108,.268),ch.b);
  tint=mix(tint,vec3(.035,.018,.102),warm*.38);
  vec3 cool=mix(vec3(.064,.213,.39),vec3(.234,.112,.274),warm*.60);
  vec3 cloud=mix(tint,cool,.46*bounce+.28*bevel);
  cloud+=vec3(.028,.061,.096)*smoothstep(.27,.37,ch.r)*(.39+.61*ch.b);
  cloud+=(1.19*rim+.83*smoothstep(.72,.87,ch.r))*mix(vec3(.042,.145,.253),vec3(.392,.601,.78),daylight);
  cloud+=vec3(.052,.182,.251)*smoothstep(.58,.79,ch.g)*(.61+daylight);
  cloud+=vec3(.016,.018,.043)*high.r+vec3(.027,.026,.076)*brushBand(alt,.079);
  cloud+=skyPulse*(.14+.34*bounce);
  float cover=co.a*smoothstep(-.011,.053,alt)*(1.-smoothstep(.36,.60,alt))*.943;
  sky=mix(sky,cloud,cover);
  vec3 haze=mix(vec3(.053,.161,.25),vec3(.192,.071,.196),warm);
  sky+=haze*brushBand(alt-.001,.083)*(.27+.23*front.x);
  // Sunset afterglow in the last few degrees above the far skyline.
  float slant=sin(2.*phi+.92)+.55*sin(4.*phi-1.1)+.32*sin(phi*9.);
  float glowBand=brushBand(alt-.009-.018*slant,.101);
  sky+=mix(vec3(.023,.065,.075),vec3(.157,.04,.025),.46+.31*warm)*glowBand;
  sky+=skyPulse*(.050+.10*brushBand(alt,.23));
  float impact=clock-blastTime;
  sky+=vec3(.068,.17,.263)*smoothstep(0.,.41,impact)*(1.-smoothstep(1.6,3.45,impact))*brushBand(alt-.61+impact*.291-.078*front.b,.047);
  float density=smoothstep(.075,.43,alt);
  sky*=mix(.505,.675,density)+.315*lunar;
  sky+=old*(.030+.072*lunar);
  sky+=vec3(.017,.114,.153)*smoothstep(.68,.892,high.r)*hush*arctic;
  return mix(old,sky,artnight);
}
