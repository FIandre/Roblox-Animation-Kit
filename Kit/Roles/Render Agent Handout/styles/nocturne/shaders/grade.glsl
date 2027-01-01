
// Soft, hue-preserving highlight shoulder. Luminous cores stay warm or cool
// until the very last stop. Distinct toe colors for the architecture and cast.
uniform float artgrade,shockCode;
uniform vec3 eventTint;
float maxRGB(vec3 c){return max(c.r,max(c.g,c.b));}
float l709(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 discharge(vec3 c,float env,vec2 uv,float heat){
 c=max(c,vec3(0.));
 float Y=l709(c);
 float peak=maxRGB(c);
 float toe=1.-smoothstep(.018,.24,Y);
 float high=smoothstep(.32,.99,peak);
 float magic=smoothstep(.087,.78,heat);
 float a=env*(1.-.93*magic);
 vec3 ink=vec3(.0011,.0017,.0048);
 // Deeper indigo shadows with a blue-green middle band, clear warm highlights.
 vec3 midtone=mix(vec3(.98,1.015,1.048),vec3(.98,1.04,1.077),a);
 vec3 shadows=mix(vec3(.99,.94,1.045),vec3(.785,.801,.934),a);
 vec3 outp=c*mix(midtone,shadows,toe);
 outp=mix(outp,c*vec3(1.042,1.005,.986),high*.58);
 float ch=maxRGB(outp);
 float saturation=(ch-min(min(outp.r,outp.g),outp.b))/max(.005,ch);
 float richness=mix(1.158,1.047,smoothstep(.15,.8,saturation));
 outp=max(mix(vec3(l709(outp)),outp,richness),0.);
 float local=mix(1.005,1.054,smoothstep(.092,.46,Y));
 outp*=local*(1.-a*.185*toe);
 // Filmic compression on the brightest channel, plus a small white center for
 // truly hot lights. Red spells retain the pink contour instead of clipping.
 vec3 shoulder=gt(outp);
 float mx=maxRGB(outp),mxNew=maxRGB(shoulder);
 vec3 bounded=outp*(mxNew/max(mx,1.e-5));
 float keepHue=smoothstep(.53,1.56,mx)*(.54+.237*magic);
 vec3 finalColor=mix(shoulder,bounded,keepHue);
 finalColor+=vec3(.009,.016,.021)*smoothstep(1.54,4.2,mx);
 finalColor+=ink*(1.-smoothstep(.0,.077,l709(finalColor)));
 // A very slight warm coat on practicals, kept outside cool energy.
 float lamp=smoothstep(.06,.45,c.r-c.b)*smoothstep(.015,.15,c.g-c.b);
 finalColor+=vec3(.024,.011,.002)*lamp;
 vec3 previous=gt(c);
 float l=l709(previous);
 previous=max(mix(vec3(l),previous,1.048),0.)+vec3(.0024,.0019,.0054)*(1.-smoothstep(0.,.12,l));
 return mix(previous,finalColor,artgrade);
}
// The existing high-contrast holds use the attacking color only along the contact.
vec3 strike(vec3 now,float field,float toneMid,vec2 uv,vec2 px,vec3 low,vec3 high,float mode){
 float boundary=abs(toneMid-field);
 float edge=smoothstep(.042,.44,boundary);
 float dark=1.-smoothstep(.066,.36,l709(now));
 float key=shockCode>9.5?smoothstep(.28,.7,uv.x):0.;
 vec3 tint=mix(eventTint,vec3(.085,.78,1.),key);
 float flick=1.-smoothstep(.12,.73,length((uv-.5)*vec2(.8,1.)));
 vec3 cold=vec3(.003,.004,.015)+tint*(.011+.016*flick);
 vec3 white=mix(vec3(.79,.831,.94),vec3(1.,.95,.87),tint.r*.36);
 vec3 b=mix(white,cold,dark);
 if(mode>2.5)b=mix(now,now*vec3(1.,1.05,1.12),.45);
 return mix(now,b,.75)+tint*(.39*edge)*(.18+.82*flick);
}
