#ifndef MOONRISE_RENDER_VFX
#define MOONRISE_RENDER_VFX

// Portable fragment helpers adapted from the owner's Moonrise World FX render.
// Supply linear RGB and unit vectors. Set precision in the host shader.
// All masks are 0..1. Use a separate shadow/occlusion test for each light.
float mrPeak(vec3 c) { return max(c.r, max(c.g, c.b)); }
float mrBell(float x) { return exp(-x*x); }

// nDotL uses the shading normal. bowlDotL uses a rounded head normal.
// shadow is visibility (one means fully lit). Feed a painted face mask instead
// of the portrait calculation when the rig provides one.
float mrBand(float nDotL, float bowlDotL, float shadow, float skin) {
    float w = mix(0.05, 0.11, skin);
    float base = smoothstep(0.47-w, 0.47+w, 0.5+0.5*nDotL)
               * smoothstep(0.30, 0.70, shadow);
    float portrait = smoothstep(-0.18, 0.13, bowlDotL+0.095);
    return mix(base, 0.23+0.77*portrait*mix(0.60,1.0,shadow), 0.80*skin);
}

vec3 mrCel(vec3 albedo, vec3 fill, vec3 key, float band, float normalUp) {
    vec3 high = fill+key;
    vec3 low = (fill+0.17*key)*vec3(0.96,0.93,1.05);
    float y = dot(albedo,vec3(0.30,0.55,0.15));
    vec3 rich = max(mix(vec3(y),albedo,1.28),0.0);
    vec3 rgb = mix(rich,albedo,band)*mix(low,high,band);
    float edge = 4.0*band*(1.0-band);
    rgb += rich*rich*vec3(1.05,0.72,0.78)*edge*0.16*high;
    return rgb*(0.93+0.13*smoothstep(-0.4,0.9,normalUp));
}

// Bind phase to the hair. Use a view-space normal with positive Y up.
float mrHair(vec3 viewN, float nDotV, float strandPhase, float band) {
    float b = viewN.y+0.078*sin(strandPhase);
    float ring = smoothstep(0.20,0.30,b)*(1.0-smoothstep(0.44,0.52,b));
    return ring*smoothstep(0.35,0.70,nDotV)*mix(0.03,0.36,band);
}
float mrMetal(vec3 viewN) {
    float m = 0.5+0.5*dot(viewN,normalize(vec3(-0.35,0.75,0.55)));
    return 0.62+0.45*smoothstep(0.52,0.58,m)+1.50*smoothstep(0.86,0.90,m);
}

// Add to the character after masking each local source for visibility.
vec3 mrSpill(vec3 albedo, vec3 energy, float skin) {
    vec3 lit = energy/(1.0+0.53*mrPeak(energy));
    vec3 gray = vec3(dot(lit,vec3(0.26,0.61,0.13)));
    return 0.52*albedo*mix(lit,0.62*mix(lit,gray,0.31),skin);
}

// unitScale converts one reference unit to the host's world units.
// Use max across contacts and multiply the receiver by 1 - the result.
float mrContact(vec3 p, vec3 foot, vec3 up, vec3 n, float unitScale) {
    vec3 s = (p-foot)/max(0.0001,unitScale);
    float z = dot(s,up), h = max(0.0,-z);
    vec3 tangent = s-z*up;
    float occlusion = (1.0-smoothstep(0.12,0.62,z))
                    * exp(-dot(tangent,tangent)/(0.52+0.46*h)-h*0.82);
    return 0.55*occlusion*smoothstep(0.25,0.8,dot(n,up));
}

// a==b gives a point source. v points from receiver to camera.
// Radius is in the same units as p. Apply color and intensity externally.
float mrBeam(vec3 p, vec3 a, vec3 b, float radius, vec3 n, vec3 v, float visibility) {
    if (radius<=0.0 || visibility<=0.0) return 0.0;
    vec3 ab = b-a;
    float u = clamp(dot(p-a,ab)/max(1e-8,dot(ab,ab)),0.0,1.0);
    vec3 gap = a+ab*u-p;
    float d = length(gap)/radius;
    vec3 l = gap/max(1e-5,length(gap));
    vec3 halfDir = (v+l)/max(1e-5,length(v+l));
    float hot = pow(max(0.0,dot(n,halfDir)),15.0);
    float wrap = 0.16+0.74*smoothstep(-0.20,0.57,dot(n,l))+0.41*hot;
    return visibility*wrap*(1.0-smoothstep(0.76,1.42,d))/(1.0+9.7*d*d);
}

// age = active seconds since impact minus distance / propagation speed.
// Returns leading light, afterglow and signed foliage response.
// Zero before arrival. Use a separate immediate light for an optical flash.
vec3 mrWave(float age) {
    if (age<0.0) return vec3(0.0);
    return vec3(mrBell(age/0.034),mrBell((age-0.23)/0.17),
                sin(age*7.6)*exp(-age*2.35));
}

// Apply to bright-pass samples, then blur at half, quarter and 1/12 size.
vec3 mrBright(vec3 rgb, float eligible) {
    vec3 c = clamp(rgb,0.0,2.4)*eligible;
    float l = mrPeak(c);
    return c*(max(0.0,l-0.72)/max(0.001,l));
}
vec3 mrBloom(vec3 small, vec3 mediumGlow, vec3 broad, float protect) {
    vec3 glow = 0.48*small+0.46*mediumGlow+0.41*broad;
    return glow*mix(1.0,0.09,protect)/(1.0+1.4*mrPeak(glow));
}

// A wall, a protected face, or an occluded sample must kill the offset.
// front is a signed distance in ring widths. Output is bend and RGB split in
// pixels at the host resolution. Multiply by a radial unit direction and texel size.
vec2 mrLens(float front, float strength, float visible, float protect, float height) {
    float w = exp(-front*front*0.7)*strength*visible*(1.0-protect);
    return vec2(5.5*(1.0-front*0.42),2.45)*w*(height/1920.0);
}
#endif
