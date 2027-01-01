// Energy runs in local coordinates on the supplied moving casts.
#ifdef COURSE
 float depthSize=1./max(1.e-6,gl_FragCoord.w);
 vec2 wheel=lp.xy/max(.00001,length(lp.xy));
 float axis=s;
 float spiral=dot(wheel,vec2(sin(axis*.611-clock*7.12),cos(axis*.611-clock*7.12)));
 float drift=sin(axis*1.52-clock*11.3+.41*sin(axis*.71+seed));
 float jet=.5+.5*cos(axis*.81-clock*11.4+spiral*.47);
 float nib=smoothstep(.17,.98,spiral+.19*drift);
 float stripe=smoothstep(.7,.992,jet);
 float flick=.5+.5*sin(axis*.663-clock*12.03+2.33*spiral+1.14*seed);
 float edge=1.-abs(faceRay);
 float wrap=smoothstep(.17,.51,edge);
 vec3 hot=vec3(.676,1.145,1.31);
 vec3 corona=vec3(.044,.482,1.294);
 vec3 shell=vec3(.013,.054,.596);
 #ifdef ROSE
  hot=vec3(1.61,.887,.626);
  corona=vec3(1.36,.054,.169);
  shell=vec3(.473,.007,.154);
 #endif
 float core=1.-smoothstep(.16,.19+max(.09,fwidth(faceRay)*.43),edge-.052*drift);
 float sheet=1.-smoothstep(.03,.11,abs(spiral-.81-.09*drift));
 float hammer=1.09+stripe*.273;
 #ifdef FORCE
  vec3 vein=mix(corona,hot,core*.62+.20*flick+.12);
  vein=mix(vein,shell,.497*wrap);
  vein+=.263*sheet*hot+.207*stripe*hot;
  c=mix(c,vein*hammer,.65*artstylize);
 #elif defined(FRAY)
  vec3 whip=mix(corona,hot,.37+.61*flick);
  c=mix(c,whip*(.97+.449*stripe),.56*artstylize);
  a*=.73+.27*(.26*thread+.74*flick);
 #else
  c=mix(c,mix(shell,corona,.71+.21*nib)+.39*hot*sheet,.617*artstylize);
  a*=.79+.16*stripe+.19*nib;
 #endif
#endif
#ifdef WRITING
 // Narrow hot inlays within the rotating lettering. No global exposure change.
 float wheel=atan(lp.y,lp.x);
 float phaseA=wheel*7.+length(lp.xy)*.93+2.91*clock+seed;
 float travelling=.5+.5*cos(phaseA);
 float rolled=smoothstep(.83,.972,travelling);
 float silver=.5+.5*cos(phaseA*.714285714+.4);
 vec3 glassHue=vec3(.095,.548,1.22);
 #ifdef ROSE
  glassHue=vec3(1.088,.138,.322);
 #endif
 vec3 white=vec3(1.37,1.24,1.09);
 float origin=1.-smoothstep(.62,2.6,length(lp.xy));
 vec3 glaze=mix(glassHue,white,.87*rolled+.11*silver);
 float gain0=mix(.62,1.32,rolled);
 c=mix(c,glaze*max(.56,peak)*gain0,artstylize*.235*(1.-origin));
#endif
