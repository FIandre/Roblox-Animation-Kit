// The film's impact holds bypass this pass. Pull exposure around the
// caster's line of action while retaining the light on glass and faces.
float duelBell(float f,float centre,float radius){float x=(f-centre)/radius;return exp(-x*x);}
vec3 nightIris(vec3 c,vec2 uv,float f,float env,float energy){
  float bridge=smoothstep(-113.,-68.,f)*(1.-smoothstep(161.,229.,f));
  float focus=smoothstep(152.,203.,f)*(1.-smoothstep(480.,568.,f));
  float charge=smoothstep(250.,424.,f)*(1.-smoothstep(450.,506.,f));
  float after=smoothstep(542.,603.,f)*(1.-smoothstep(780.,980.,f));
  float rose=duelBell(f,5.,12.)+.62*duelBell(f,84.,14.)+duelBell(f,193.,11.)+.73*duelBell(f,349.,15.)+duelBell(f,402.,19.);
  float hit=duelBell(f,450.,7.)+.87*duelBell(f,496.,5.)+.73*duelBell(f,726.,12.)+duelBell(f,545.,6.);
  float amount=.26*bridge+.33*focus+.25*charge+.167*after+.18*rose+.242*hit;
  vec2 d=(uv-vec2(.5,.522+.031*charge))*vec2(1.39,1.68);
  float r=dot(d,d);
  float corners=smoothstep(.067,1.03,r);
  float sides=smoothstep(.246,.56,abs(uv.x-.5));
  float matte=(.845*corners+.261*sides+.13*r)*amount;
  float guard=1.-smoothstep(.43,.91,max(c.r,max(c.g,c.b)));
  float shade=min(.729,matte*(.34+.66*guard)*(.72+.28*env));
  c*=1.-shade*vec3(.963,1.01,.841);
  c+=shade*(charge+.31*rose)*vec3(.015,.0,.011);
  return c;
}
