// The castle film: world, people, slimes, mages, breaking buildings (filmstageB.mjs) + stand-in spells + motion blur.
import {stage as base} from './filmstageB.mjs';
import {spells} from './spellsB.mjs';
import {blender} from './blurB.mjs';
export async function stage(T,w,c){
 const s=await base(T,w,c),sp=await spells(T,s.w,s.cast,s.things.bone),{n,cam,blur=[]}=s.cast.I,gl=s.w.gl,blend=blender(T,gl,gl.domElement);
 const at=f=>{const i=Math.min(n-1,Math.max(0,Math.floor(f))),j=Math.min(n-1,i+1),u=Math.min(1,Math.max(0,f-i)),a=cam[i],b=cam[j],m=(p,q)=>p*(1-u)+q*u,v={f,eye:a[0].map((x,k)=>m(x,b[0][k])),aim:a[1].map((x,k)=>m(x,b[1][k])),fov:m(a[2],b[2]),roll:m(a[3]||0,b[3]||0)};if(a[4]&&b[4])v.haze=m(a[4],b[4]);else if(a[4]||b[4])v.haze=a[4]||b[4];return v};
 return {...s,w:s.w,
  show(v,fast){
   if(v.f===undefined){sp.off();return s.show(v,fast)}
   if(v.eye){sp.at(v.f);return s.show(v,fast)}
   // blurred stretches [first,last,samples,opening,cut]: the shutter stays open for "opening" pictures and never looks across a cut
   const b=blur.find(b=>v.f>=b[0]&&v.f<=b[1]),k=v.sharp||!b?1:b[2];if(k<2){sp.at(v.f);return s.show(at(v.f),fast)}
   const lim=b[4]===undefined?[0,n-1]:v.f<b[4]?[0,b[4]-1]:[b[4],n-1];
   for(let i=0;i<k;i++){const f=Math.min(lim[1],Math.max(lim[0],v.f+((i+.5)/k-.5)*b[3]));sp.at(f);s.show(at(f),fast);blend(i,k)}}};
}
