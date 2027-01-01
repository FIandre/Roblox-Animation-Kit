
// Portrait light follows the head surface, the two main sources and the spell kit.
// Protected face values are derived from the existing meshes and costume colors.
uniform vec4 identity;  // rival, face plate, dark hair, spectacles
uniform vec3 attire;    // robes, sleeve satin, lighter skin
varying vec3 pinLocal;
vec3 dress(vec3 old,vec3 wp,vec3 alb,vec3 n,vec3 e,vec3 vn,float s,float oc,float edge,float D,vec2 st,vec3 luminous){
 float rival=identity.x;
 vec3 head=mix(heads[0],heads[1],rival);
 vec3 heart=mix(centres[0],centres[1],rival);
 vec3 headAxis=wp-head;
 float hair=kindof.x,skin=kindof.y,metal=kindof.z;
 float headProx=1.-smoothstep(.66,1.,length(headAxis));
 float coat=attire.x;
 float root=length(wp-heart);
 float brightness=lum3(alb);
 // The opponent's black horns share a single texture and mesh with her hair and face.
 float pink=smoothstep(.065,.28,alb.r-alb.g)*smoothstep(.038,.19,alb.b-alb.g);
 float roseHair=rival*hair;
 float horn=roseHair*(1.-pink)*(1.-smoothstep(.04,.20,brightness));
 hair*=mix(1.,pink,rival);
 float porcelain=smoothstep(.31,.79,alb.g)*smoothstep(.0,.19,alb.r-alb.g+.05)*(1.-pink);
 float face=max(identity.y,roseHair*headProx*porcelain);
 skin=max(skin,max(porcelain*rival*(1.-metal),face));
 if(attire.z>.5&&skin<.05&&metal<.5&&hair<.5)skin=smoothstep(.24,.49,alb.r)*smoothstep(.15,.33,alb.r-alb.g)*smoothstep(.0,.09,alb.g-alb.b);
 // Separate golden piping from cloth. Glasses and horns get their own small glints.
 float gold=smoothstep(.085,.238,alb.r-alb.b)*smoothstep(.025,.17,alb.g-alb.b)*smoothstep(.16,.32,alb.r)*(1.-skin)*(1.-hair);
 gold*=1.-smoothstep(.15,.46,alb.r-alb.g);
 float me=max(metal,max(gold*.94,identity.w*.86));
 vec3 curved=normalize(headAxis*.96+n*.27+e*.14+vec3(0.,0.,.012));
 vec3 roundN=normalize(mix(n,curved,clamp(.12+.51*hair+.73*face,0.,.88)));
 float nv=sat(dot(n,e));
 vec3 viewLift=normalize(e*.23+vec3(-.03,.05,.41)+moon*.72);
 vec3 angledKey=normalize(moon*.46+e*.64+vec3(0.,0.,.50));
 float surface=dot(roundN,viewLift);
 float angular=dot(normalize(curved+.19*e),angledKey);
 float bandW=max(.052+skin*.073,min(.115,fwidth(surface)*.57));
 float lit=ramp(surface,.126,bandW)*mix(.13,1.,smoothstep(.12,.80,s));
 float faceLight=mix(.42,1.,ramp(angular,.145,.13))*mix(.82,1.,s);
 lit=mix(lit,faceLight,skin*.94);
 float transition=4.*lit*(1.-lit);
 float backLight=smoothstep(-.19,.57,dot(roundN,moon));
 vec4 pr=illumination(wp,roundN);
 vec3 softS=mix(vec3(.272,.284,.575),vec3(.414,.252,.498),rival);
 vec3 softL=mix(vec3(.779,.920,1.16),vec3(1.09,.81,.951),rival);
 softS=mix(softS,vec3(.679,.535,.649),skin);
 softL=mix(softL,vec3(1.12,.967,.897),skin);
 float top=.79+.22*smoothstep(-.55,.75,roundN.z)+.092*max(dot(roundN,moon),0.);
 float gradient=1.-.17*(1.-skin)*smoothstep(.7,3.05,root);
 if(hair>.05)gradient=mix(gradient,.725+.247*smoothstep(-1.36,1.05,headAxis.z),hair);
 vec3 satAlb=mix(alb,max(vec3(.0),mix(vec3(brightness),alb,1.19)),.9*(1.-skin)*(1.-lit));
 vec3 light=mix(softS,softL,lit)*top*gradient;
 light+=vec3(.121,.038,.033)*transition;
 vec3 outColor=satAlb*light*mix(dim,1.,.864);
 float deepShade=(1.-lit)*smoothstep(-.15,.61,-n.z);
 outColor*=1.-vec3(.33,.365,.25)*oc*(1.-.33*skin)-vec3(.205,.169,.129)*deepShade;
 outColor+=vec3(.005,.009,.025)*(.65+.35*top)*(1.-smoothstep(.04,.16,brightness));
 // Gentle skin fill and a non-glowing eye line from the existing face albedo.
 if(skin>.01){
  vec3 key=alb*(vec3(.799,.638,.745)+vec3(.247,.274,.172)*faceLight)*(.95+.10*nv)*(1.-.18*oc);
  outColor=mix(outColor,key,.55*skin);
  outColor+=vec3(.046,.015,.011)*satAlb*skin*nv;
 }
 // Direct and indirect color are separate. Compress energy on skin in luma and chroma.
 vec3 shaft=footlight(wp,roundN,e);
 vec3 direct=energy(wp,roundN);
 vec3 pulse=direct*.87+shaft*.59;
 vec3 left=runes[0]-wp,right=runes[1]-wp;
 float nearLeft=1.-smoothstep(.06,5.35,length(left));
 float nearRight=1.-smoothstep(.04,4.19,length(right));
 pulse+=pointHue*(.31+.97*max(0.,dot(normalize(left),n)))*nearLeft*nearLeft;
 pulse+=vec3(1.18,.066,.098)*(.34+.78*max(0.,dot(normalize(right),n)))*nearRight*nearRight;
 vec3 bounce=artbounce*(vec3(.029,.062,.101)*pr.g+vec3(.57,.178,.036)*pr.b*shutter(wp,arrive(wp)));
 vec3 press=(pulse/(1.+.318*mx3(pulse))+min(flash,vec3(.89))*.39)*artcastspill;
 vec3 reflected=press+bounce;
 reflected=mix(reflected,mix(reflected,vec3(lum3(reflected)),.56)*.285,skin);
 outColor+=reflected*(alb*.333+(.019+.043*nv)*(1.-.75*skin))*(1.-.26*oc);
 // Pale, chipped bands follow the view across the rotating clumps, never screen UV.
 float turn=dot(vn,normalize(vec3(-.26,.825,.56)));
 if(hair>.01){
  vec3 roundView=mat3(viewMatrix)*roundN;
  float lock=pinLocal.x*11.7+pinLocal.y*4.43;
  float strands=sin(lock*1.97+pinLocal.z*1.41)+.51*sin(lock*6.35+st.x*3.2);
  float channel=.61*roundView.y+.34*vn.y+.049*sin(lock)+strands*.018;
  float w=max(.029,min(.114,fwidth(channel)*.55));
  float brk=.55+.45*ramp(sin(lock*2.13+.51*strands),-.24,.29);
  float ring=ramp(channel,.174+.021*strands,w)*(1.-ramp(channel,.40-.025*strands,w));
  float fil=sep(channel-.406,.032+w*.28)*brk;
  float highlight=ring*(.53+.47*brk)+.68*fil;
  float stripe=smoothstep(.22,.81,nv)*(.46+.54*backLight)*(1.-.47*oc);
  vec3 hairTint=mix(vec3(.141,.232,.402),vec3(.581,.179,.291),rival);
  hairTint=mix(hairTint,vec3(.059,.122,.215),identity.z);
  outColor+=artshine*hair*stripe*(hairTint*highlight+alb*.18*ring+press*.08*fil);
  outColor+=hair*artshine*hairTint*(.071+.052*strands)*smoothstep(.073,.28,channel)*(.28+.72*backLight);
 }
 // A sharp enamel horizon on gold and a much wider woven sheen on cloth.
 float vfold=vn.x*.635+vn.y*.77;
 vec3 shiny=enamel(e,n,moon,.20);
 if(me+horn>.001){
  float line=sep(vfold-.29,.052);
  float stair=.63+.33*ramp(turn,.19,.038)+.41*ramp(turn,.68,.065);
  vec3 highlights=shiny*(.033+.17*brightness)+vec3(.63,.72,.83)*line;
  vec3 gilded=mix(vec3(1.),vec3(1.29,.824,.395),gold);
  vec3 m=outColor*stair+artshine*highlights*gilded*(.32+.68*max(nv,backLight));
  m+=.16*reflected*(1.-nv);
  float jewel=smoothstep(.27,.78,alb.r-alb.g)*metal;
  m+=artshine*jewel*vec3(.28,.009,.014)*(.39+.61*line);
  outColor=mix(outColor,m,me*.96+horn*.32);
 }
 float satin=(1.-max(hair,max(skin,me)))*(.48+.52*attire.y);
 float weave=sep(turn-.78,.127)*(.31+.69*backLight)+.44*sep(vfold+.18,.11);
 vec3 fiber=mix(vec3(.036,.080,.146),vec3(.129,.052,.126),rival)*(.64+.36*nv);
 outColor+=artshine*fiber*satin*weave*(1.-.62*oc);
 // Directional inner rim. The thin stroke follows real actor depth and takes local color.
 float lip=pow(sat(1.-nv),3.)*(.09+.76*backLight);
 float thick=clamp(edge*1.18+.37*lip,0.,1.)*(1.-oc*.36);
 float folded=smoothstep(.17,.75,dot(roundN,moon)*.68+vn.y*.42+.31);
 vec3 cool=mix(vec3(.090,.316,.714),vec3(.395,.167,.458),rival);
 vec3 rim=vec3(.126,.274,.519)*backLight+cool*(.17+.61*folded);
 rim+=mix(vec3(.157,.462,.55),vec3(.629,.168,.181),rival)*.093;
 rim+=press*.61;
 outColor+=artshine*(rim+vec3(.080,.137,.171)*s)*thick*(1.-.54*skin);
 // A warm floor bounce in shadow and a fine cool light across the upward cloth.
 float foldLight=(.51+.49*backLight)*(.97-.47*oc)*(1.-skin);
 outColor+=foldLight*vec3(.024,.048,.073)*satin*smoothstep(.26,.86,n.z);
 float pin=sep(turn-.627,.036)*(.30+.70*nv);
 outColor+=artshine*pin*me*vec3(.062,.094,.128);
 outColor+=luminous*1.58;
 // Keep the distant avatars' painted color legible at phone size.
 outColor*=1.+.18*smoothstep(33.,100.,D);
 return max(mix(old,outColor,artportrait),vec3(0.));
}
