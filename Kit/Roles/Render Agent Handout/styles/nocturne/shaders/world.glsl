
// Relief and a type-specific specular response, in scene linear RGB.
// 1 dressed stone, 2 brick, 3 timber, 4 slate, 5 paving, 6 plaster, 7 metal.
uniform float surfaceID,artornament;
uniform sampler2D inlay;
vec4 engraving(vec3 p,vec3 n){
 #ifdef BLOCK
   p=rp;
   n=normalize(abs(cross(dFdx(rp),dFdy(rp))));
 #endif
 float ground=smoothstep(.83,.97,n.z);
 vec2 s=(p.xy+vec2(44.,-30.))/vec2(80.,60.);
 float ok=1.-smoothstep(.12,.32,abs(p.z-45.216));
 if(abs(p.z-92.81)<.34){
  s=(p.xy-vec2(-118.,65.))/vec2(63.,47.25);
  ok=.74*(1.-smoothstep(.095,.29,abs(p.z-92.81)));
 }
 // In the main court, the same design is sampled in the original
 // stone coordinates on fragments that have already left the floor.
 float crop=1.-smoothstep(.487,.50,max(abs(s.x),abs(s.y)));
 float coverage=crop*ok*ground*artornament;
 if(coverage<.0001)return vec4(0.);
 vec2 deriv=vec2(length(dFdx(s)),length(dFdy(s)));
 float level=clamp(log2(2944.*max(.00031,max(deriv.x,deriv.y)))-.26,0.,6.);
 return (textureLod(inlay,s+.5,level)-vec4(0.,0.,0.,.498))*coverage;
}
float typeIs(float code){return 1.-step(.45,abs(surfaceID-code));}
vec3 wetNormal(vec3 p,vec3 n,float h){
 vec3 x=dFdx(p),y=dFdy(p);
 vec3 a=cross(y,n),b=cross(n,x);
 float z=dot(a,x),v=max(abs(z),.000001);
 vec3 s=sign(z)*(dFdx(h)*a+dFdy(h)*b);
 s/=max(v,length(s)*2.5);
 return normalize(n-s);
}
vec2 planeAt(vec3 p,vec3 n){
 vec3 a=abs(n);return a.z>max(a.x,a.y)?p.xy:(a.x>a.y?p.yz:p.xz);
}
// Narrow chipped bevel, stable as a surface recedes. Avoid stamp-sized features at distance.
vec4 reliefAt(vec3 p,vec3 n,vec2 st,float d,float textureY){
 vec4 stone=textureLod(detail,p*.022,clamp(log2(.19+.006*d),0.,4.));
 vec2 q=planeAt(p,n);
 float h=smoothstep(.85,.97,n.z);
 #ifdef BLOCK
  q=planeAt(rp,n);
 #endif
 float slate=typeIs(4.),dressed=typeIs(1.),floorT=typeIs(5.),wood=typeIs(3.);
 vec2 pitch=mix(vec2(4.05,1.78),vec2(6.89,4.52),h);
 pitch=mix(pitch,vec2(1.44,.69),slate);
 float strength=max(max(slate,dressed*.62),floorT*.8);
 vec2 pk=q/pitch;
 pk+=.008*vec2(stone.y-.5,stone.z-.5);
 float row=floor(pk.y);
 pk.x+=mod(row,2.)*.5;
 vec2 f=fract(pk),ed=min(f,1.-f)*pitch;
 float chip=.58*stone.g+.42*stone.b;
 float dist=min(ed.x,ed.y)+.047*(chip-.5);
 float aa=clamp(max(length(dFdx(q)),length(dFdy(q))),.004,.32);
 float crisp=1.-smoothstep(.065,.245,aa);
 float groove=1.-ramp(dist,.021,min(.12,aa*.59+.0065));
 float lip=sep(dist-.049,.029+aa*.27)*mix(.82,.21,step(.5,f.y));
 float tile=fract(sin(dot(mod(floor(pk),173.),vec2(32.13,17.17)))*123.27);
 float grime=(stone.r-.48)*.23+(chip-.5)*.10;
 float v=1.+grime+.18*(stone.a-.45)+strength*crisp*(.151*(tile-.5)-.69*groove+.364*lip);
 v*=1.-wood*.1*(1.-textureY);
 float ht=(.019*textureY+.017*chip+.026*stone.g+.006*stone.b);
 ht+=strength*crisp*(.007*lip-.018*groove);
 ht+=floorT*.108*textureY;
 float pooling=smoothstep(.39,.74,.36*stone.r+.43*stone.a+.21*stone.g);
 float polished=mix(.09+.32*pooling,.45+.55*pooling,h);
 vec4 medallion=engraving(p,n);
 ht+=medallion.a*.126;
 polished=mix(polished,.838,medallion.r);
 v*=1.-medallion.g*.56-medallion.b*.106;
 return vec4(v,ht,polished,stone.r);
}
vec3 surfaceLight(vec3 p,vec3 n,vec3 e,vec3 alb,vec3 color,vec3 k,vec3 en,vec4 pr,vec4 grain,float s,float sun,float hemi,float d,float f,float age,float amber,float plant,float farT){
 float occ=mix(.16,1.,smoothstep(.14,.89,pr.a));
 float openSky=smoothstep(.10,.87,pr.x);
 float onHorizon=smoothstep(.1,.76,hemi);
 float up=smoothstep(.80,.99,n.z);
 float clear=(1.-f*.93)*(1.-farT);
 float nl=max(0.,dot(n,moon));
 float grazing=pow(sat(1.-dot(n,e)),3.);
 vec3 corrected=color;
 // Two directional moods coexist. Preserve the saturated blue under eaves.
 vec3 tint=mix(vec3(.98,.86,.95),vec3(.61,.94,1.08),openSky);
 tint=mix(tint,vec3(.80,1.02,1.11),sun*.64);
 vec3 shadow=mix(vec3(.62,.54,.73),vec3(.99,1.,1.),occ);
 float memory=smoothstep(.04,.72,pr.g);
 vec3 fill=alb*vec3(.075,.160,.234)*pr.g*(1.-.33*sun);
 fill+=vec3(.005,.018,.029)*onHorizon*pr.g;
 float steep=1.-smoothstep(.36,.88,sun);
 vec3 neutral=alb*k*clear;
 corrected+=artbounce*(neutral*(tint*shadow-1.)*.78+fill*clear);
 float lit=step(.005,pr.b)*max(0.,pr.b)*shutter(p,age);
 float heat=lit/(.36+lit);
 // Amber lights grazing window jambs and adjacent masonry.
 vec3 heatColor=vec3(1.,.341,.075);
 vec3 lamplight=heatColor*lit*(alb*1.9+vec3(.116,.087,.042))*max(.25,occ)*1.24;
 corrected+=artbounce*lamplight*clear;
 corrected+=artbounce*vec3(.075,.024,.008)*heat*clear*(.35+.65*onHorizon);
 // Source-aware relief and break-up of the broad card-like surfaces.
 float facing=1.-pow(1.-max(.0,dot(n,e)),9.);
 float timber=typeIs(3.),tile=typeIs(4.),floorT=typeIs(5.),wall=typeIs(1.),trim=typeIs(7.);
 float mixedSurface=max(floorT,max(wall,max(tile,typeIs(2.))));
 vec3 detailFade=mix(vec3(.91,.845,.992),vec3(.942,1.064,1.079),smoothstep(.22,.78,grain.w));
 corrected=mix(corrected,corrected*clamp(grain.x,.49,1.26)*detailFade,clear*(1.-plant)*.93);
 float fall=smoothstep(26.,160.,d);
 vec3 V=reflect(-e,n);
 float sheen=max(0.,dot(V,moon));
 float spark=pow(sheen,137.)+.26*pow(sheen,16.);
 float env=pow(sat(V.z+.14),.58)*(.36+.64*openSky);
 vec3 spec=vec3(.084,.163,.262)*env*(.08+.92*grazing);
 spec+=vec3(.46,.801,1.)*spark*s*(.25+.75*openSky);
 spec+=vec3(.68,.30,.098)*heat*(.021+.19*grazing);
 spec+=en*(.052+.21*grazing)*(.15+.85*grain.z);
 vec3 cool=vec3(.074,.193,.289)*sep(max(dot(moon,n),0.)-.18,.108)*(.25+.75*s);
 spec+=cool*.24;
 spec*=grain.z*mix(.59,1.22,up)*mix(.31,1.,mixedSurface)*(1.-timber*.74);
 if(surfaceID>.4&&plant<.5&&farT<.5){
   vec4 filigree=engraving(p,n);
   if(dot(filigree.rgb,vec3(1.))>.001){
    vec3 bronze=vec3(.337,.149,.038)*(.54+.21*grain.w+.85*sun);
    bronze+=enamel(e,n,moon,.38)*vec3(.15,.088,.032)*(.71+grazing);
    bronze+=vec3(.24,.145,.067)*en+heat*vec3(.136,.061,.009);
    bronze+=vec3(.213,.175,.073)*spark;
    vec3 glass=vec3(.008,.041,.067)*(.7+sun)+corrected*vec3(.51,.77,1.01);
    glass+=vec3(.092,.188,.26)*spark+spec*.68;
    corrected=mix(corrected,bronze*mix(.59,1.,s),.815*filigree.r*clear);
    corrected=mix(corrected,glass,.88*filigree.b*clear);
    corrected*=1.-filigree.g*.20;
   }
 }
 // Cool slate caps. Timber has warm highlights but keeps the grain visible.
 spec+=tile*vec3(.031,.085,.167)*(.17+.83*nl)*(.22+.78*openSky);
 spec+=timber*(.02+.36*heat)*vec3(.058,.019,.008);
 spec+=trim*enamel(e,n,moon,.45)*(.014+.068*nl);
 corrected+=artwet*spec*clear*(1.-plant);
 // A few tiny flecks hold the angle of the light as the camera passes.
 float fleck=smoothstep(.714,.84,grain.w)*grazing*max(nl,sun);
 corrected+=artwet*clear*fleck*vec3(.108,.27,.35)*(1.-fall);
 if(plant>.5) {
  vec3 leaf=textureLod(detail,p*.046,1.2).rgb;
  float clusters=smoothstep(.38,.65,leaf.r*.66+leaf.g*.34);
  float darken=smoothstep(.18,.87,hemi);
  float teal=.5+.5*sin(dot(floor((p.xy+vec2(.36,.8))/43.),vec2(5.39,3.173)));
  vec3 tone=mix(vec3(.56,.74,1.07),vec3(.63,1.04,.96),clusters);
  tone=mix(tone,vec3(1.02,.70,1.21),teal*.41*(1.-darken));
  // Cool transmission on lit leaf edges and a softer blue underneath.
  vec3 tx=vec3(.038,.122,.095)*sun*clusters*(.29+.71*hemi);
  tx+=vec3(.063,.178,.173)*pow(max(0.,dot(-e,moon)),5.)*mix(.17,1.,clusters)*(.36+.64*hemi);
  corrected=mix(corrected,corrected*tone*(.49+.40*darken+.27*clusters)+tx,clear*.92);
 }
 #ifdef GOLEM
  vec3 iron=enamel(e,n,moon,.51);
  float seam=.44+.56*smoothstep(.12,.65,lum3(alb));
  corrected=corrected*mix(vec3(.66,.79,.91),vec3(.89,.96,1.),seam)+iron*(.012+.071*grazing)*seam;
  corrected+=vec3(.068,.21,.236)*pow(sat(1.-dot(n,e)),4.)*awake;
 #endif
 // In the distance, favor separated silhouettes over a uniform purple wash.
 vec3 evening=mix(vec3(.92,.82,1.12),vec3(.58,1.09,1.23),smoothstep(.15,.75,onHorizon));
 corrected*=mix(vec3(1.),evening,.29*f);
 return max(corrected,vec3(.0001));
}
