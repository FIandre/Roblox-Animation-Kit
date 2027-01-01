   if(fireKey.x>.001 && ink<.5) {
    // Keep skin and eyes readable. The staff lights the caster's hand.
    vec3 ax=forge1-forge0;
    rgb*=mix(vec3(1.),mix(vec3(.681,.657,.796),vec3(.887,.821,.814),kindof.y),fireKey.x);
    vec3 toward=mix(forge0,forge1,clamp(dot(wp-forge0,ax)/max(dot(ax,ax),.001),0.,1.))-wp;
    float L=length(toward);
    if(fireKey.y>.0001 && L<14.){
     float facing=smoothstep(-.21,.52,dot(n,toward/max(L,.001)));
     float rimLight=pow(clamp(1.-abs(dot(n,e)),0.,1.),2.45);
     vec3 fireEdge=vec3(1.,.221,.031)*(.869*rimLight+.313*rm)+vec3(.138,.039,.012)*alb;
     rgb+=fireKey.y*fireEdge*(.12+.88*facing)*(1.-smoothstep(2.,14.,L))*(1.-.41*kindof.y);
    }
   }
