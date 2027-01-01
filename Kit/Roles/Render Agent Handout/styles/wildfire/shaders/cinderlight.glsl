   // Night exposure belongs to the stone pass. Emissive filigree, actors
   // and the transparent guard are separate draws and retain their hues.
   #if !defined(FX)
   if(fireKey.x>.001 && ink<.5){
    float cu=fireKey.x;
    float upStone=smoothstep(.63,.98,n.z);
    vec3 oldC=max(rgb,vec3(0.));
    vec3 shade=mix(vec3(.294,.273,.409),vec3(.144,.142,.236),upStone);
    vec3 cNight=oldC*shade;
    cNight*=1./(1.+.22*max(max(oldC.r,oldC.b),oldC.g));
    cNight+=vec3(.0018,.0034,.0091)*(.35+.65*hemi);
    cNight+=vec3(.005,.011,.027)*pow(1.-clamp(dot(n,e),0.,1.),3.)*(.35+.65*sun);
    rgb=mix(oldC,cNight,cu);
    if(fireKey.y>.0001){
     vec3 axisLight=forge1-forge0;
     float cPos=clamp(dot(wp-forge0,axisLight)/max(dot(axisLight,axisLight),.001),0.,1.);
     vec3 cTo=mix(forge0,forge1,cPos)-wp;
     float cLen=length(cTo);
     if(cLen<17.){
      vec3 dHot=cTo/max(cLen,.001);
      float cFall=1.-smoothstep(1.2,17.,cLen);
      float sideHot=dot(n,dHot);
      float catchFire=pow(max(0.,dot(n,normalize(e+dHot))),23.);
      float flicker=.872+.084*sin(wp.x*.87+wp.y*.31+2.3*fireKey.w)+.078*sin(wp.z*1.13+wp.y-.51*fireKey.w);
      float glowScale=fireKey.y*cFall*cFall*clearTo(wp,n,cTo)*flicker;
      vec3 lightTint=mix(vec3(1.,.073,.032),vec3(1.,.326,.045),cPos*.63);
      vec3 warm=(.047+.198*min(1.,2.1*alb.r))*lightTint*(.08+.92*smoothstep(-.07,.43,sideHot));
      rgb+=glowScale*(warm+vec3(.553,.186,.027)*catchFire);
     }
    }
   }
   #endif
