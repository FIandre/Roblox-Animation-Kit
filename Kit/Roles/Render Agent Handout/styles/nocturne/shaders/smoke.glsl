#ifdef DUST
    // Follow the view through each animated ellipsoid in its own coordinates.
    // Avoid the back-face shell and weight the exiting haze toward the key.
    if(!gl_FrontFacing)discard;
    float invDist=1./max(.001,length(smokeDirection));
    float metric=invDist*d;
    vec3 mistHeading=-smokeDirection*invDist;
    float core=-dot(mistHeading,smokeSpace);
    float d2=dot(smokeSpace,smokeSpace)-core*core;
    float lengthInMist=core+sqrt(max(.0,.287-d2));
    float angleFog=smoothstep(.002,.314,core);
    if(angleFog<.002||lengthInMist<.05)discard;
    vec3 wind=vec3(.58,-.13,1.96)*clock;
    vec3 path=(wp-wind)*.049;
    vec4 rms=textureLod(detail,path*.64,.0);
    float tau=0.,scattered=0.,cavity=0.;
    float confine=clamp(log2(max(.61,d*.019)),.0,1.9);
    const int NS=14;
    for(int l=0;l<NS;l++){
     float u=(float(l)+.5)/float(NS);
     float travel=u*lengthInMist;
     vec3 q=smokeSpace+mistHeading*travel;
     vec3 p=wp-e*(travel*metric);
     vec3 flow=(p-wind)*.049+q*.068;
     vec4 warp=textureLod(detail,flow*.87+vec3(.12,.31,.58),.0);
     vec4 wave=textureLod(detail,flow*1.86+.08*(warp.rga-.5),confine);
     float distanceQ=length(q+.168*(warp.rga-.5)+.067*(wave.bgr-.5));
     float ramp=1.-smoothstep(.155,.48,distanceQ);
     float shape=.66*warp.x+.333*wave.y+.246*(wave.b-.5);
     float den=smoothstep(.317,.664,shape+.168*ramp)*ramp;
     float a=den*lengthInMist/float(NS);
     float H=.32+.68*smoothstep(-.25,.43,q.z+.336*(warp.b-.46));
     tau+=a;
     scattered+=a*H*(1.12-.37*den);
     cavity+=a*wave.x;
    }
    float brightness=scattered/max(.003,tau);
    float bank=cavity/max(.003,tau);
    float frontZ=1./max(.000001,gl_FragCoord.w);
    vec3 actor=texture2D(pre,gl_FragCoord.xy/res).rgb;
    float silhouette=actor.r>frontZ-.1&&actor.r<512.?mix(.77,.091,clamp(actor.g,0.,1.)):1.;
    body=(1.-exp(-tau*3.71))*(.56+.44*angleFog)*al*silhouette;
    if(body<.006)discard;
    n=normalize(n*.43+vec3(.0,.0,.45)+(rms.rgb-.50)*1.71);
#endif
