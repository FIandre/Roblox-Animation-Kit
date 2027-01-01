// The Mondstadt part of the introduction: people of IN2.json who belong to the town, camera, stand-in spells (spellsA.mjs).
import {mondstadt} from './mond.mjs';
import {loadCast} from './cast.mjs';
/** T, null, {width,height,high,canvas} */
export async function stage(T,w,c){
 w??=await mondstadt(T,c.canvas,c);
 const cast=await loadCast(T,w.scene,(map,toned)=>w.castMaterial(map,null,toned),a=>a.world!=='castle'),{n,cam,blur=[]}=cast.I;
 const make=await import('./spellsA.mjs').catch(e=>(console.log('no spells: '+e.message),null)),sp=make?await make.spells(T,w,cast):null;
 const at=f=>{const i=Math.floor(f),u=f-i,a=cam[Math.min(i,n-1)],b=cam[Math.min(i+1,n-1)];if(!a)throw Error('No camera for picture '+f);const m=(x,y)=>Array.isArray(x)?x.map((q,k)=>m(q,y[k])):(x||0)*(1-u)+(y||0)*u;return !u||!b?{eye:a[0],aim:a[1],fov:a[2],roll:a[3]||0}:{eye:m(a[0],b[0]),aim:m(a[1],b[1]),fov:m(a[2],b[2]),roll:m(a[3],b[3])}};
 const set=f=>{w.clock(f/30);cast.pose(f);sp?.at(f)};
 return {w,cast,frames:n,show(v){
  if(v.f===undefined){for(const q of cast.actors)for(const [o] of q.list)o.visible=false;w.clock(0);sp?.off();return w.draw(v)}
  if(v.eye){set(v.f);return w.draw(v)}
  // blurred stretches [first,last,samples,opening,cut] : the shutter stays open for "opening" pictures and never looks across a cut
  const b=blur.find(b=>v.f>=b[0]&&v.f<=b[1]),k=v.sharp||!b?1:b[2];if(k<2){set(v.f);return w.draw(at(v.f))}
  const lim=b[4]===undefined?[0,n-1]:v.f<b[4]?[0,b[4]-1]:[b[4],n-1];
  for(let i=0;i<k;i++){const f=Math.min(lim[1],Math.max(lim[0],v.f+((i+.5)/k-.5)*b[3]));set(f);w.blend(at(f),i,k)}}};
}
