  if(fireKey.x>.001 && mode<.5){
   vec2 distEdge=(v-vec2(.504,.498))*vec2(1.21,1.64);
   float outer=smoothstep(.029,.79,dot(distEdge,distEdge));
   float detailKeep=1.-smoothstep(.40,.965,max(o.r,max(o.g,o.b)));
   float shadeWeight=(.18+.51*outer)*fireKey.x*detailKeep*(.25+.75*protect);
   o*=vec3(1.)-vec3(.999,.974,.825)*shadeWeight;
   if(fireKey.z>.001){
    // Premultiplied radiance and a local bloom kernel.
    vec4 py=texture2D(pyrePlate,v);
    vec3 wardRadiance=texture2D(wardPlate,v).rgb;
    vec3 plume=py.rgb;
    vec3 cinderBloom=vec3(0.);
    for(int j=0;j<8;j++){
     float theta=float(j)*2.399963+.227;
     vec2 d=vec2(cos(theta),sin(theta))*pyreStep;
     cinderBloom+=min(vec3(1.92),texture2D(pyrePlate,v+d*(1.517+float(j)*2.317)).rgb);
    }
    float cyan=smoothstep(.015,.31,c.g-c.r)*smoothstep(.086,.4,c.b-c.r);
    float guard=smoothstep(.36,.91,c.b)*(1.-smoothstep(.0,.071,c.r-c.g))*smoothstep(.01,.28,c.b-c.r);
    float cover=(1.-.83*max(cyan,guard))*mix(.04,1.,smoothstep(.013,.821,protect));
    float occlude=cover*py.a;
    o=o*(1.-occlude*.948)+plume*cover+cinderBloom*vec3(.013,.011,.009)*(.211+.789*protect);
    float blueEdge=max(wardRadiance.g,wardRadiance.b);
    float glassLine=smoothstep(.17,.88,blueEdge);
    float glassShade=smoothstep(.003,.192,blueEdge);
    vec2 grStep=pyreStep*1.45;
    vec3 n0=texture2D(wardPlate,v+vec2(grStep.x,0.)).rgb+texture2D(wardPlate,v-vec2(grStep.x,0.)).rgb;
    vec3 n1=texture2D(wardPlate,v+vec2(0.,grStep.y)).rgb+texture2D(wardPlate,v-vec2(0.,grStep.y)).rgb;
    float edgeCore=smoothstep(.27,1.01,(n0.b+n1.b)*.25);
    vec3 coldGlass=vec3(.015,.08,.169)+vec3(.012,.51,1.12)*glassLine+vec3(.614,.796,.945)*glassLine*edgeCore;
    float fx=fireKey.z*protect;
    o=mix(o,coldGlass,fx*(.309*glassShade+.674*glassLine));
    o+=vec3(.012,.082,.16)*fx*edgeCore;
    hot=max(hot,plume.r*.49);
   }
  }
