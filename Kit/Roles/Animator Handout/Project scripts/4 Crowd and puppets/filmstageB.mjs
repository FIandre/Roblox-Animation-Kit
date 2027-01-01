// The castle part of the introduction: the owner's castle at night (stageB.mjs) and the people of IN2.json who belong there.
import {stageB} from './stageB.mjs';
import {loadCast} from './cast.mjs';
import {things as makeThings} from './thingsB.mjs';
const KEYS=['haze'];
/** T, w = finished stage or null, c = {width,height,high,canvas} */
export async function stage(T,w,c){
 w??=await stageB(T,c.canvas,c);
 const cast=await loadCast(T,w.scene,(map,toned)=>w.castMaterial(map,null,toned,{who:/C-femme-/.test(map?.image?.src||'')?'B':'F'}),a=>!a.world||a.world==='castle');
 const things=await makeThings(T,w); // outer castle world, golems, falling house and tower
 const {n,cam}=cast.I,hide=()=>{for(const q of cast.actors)for(const [o] of q.list)o.visible=false};
 return {w,cast,things,frames:n,
  /** v.f poses the people and takes the camera of that picture; v.eye (aim, fov, roll, haze) is a free camera. Without v.f nobody is there. */
  show(v,fast){
   if(v.f===undefined)hide();else{w.clock(v.f);cast.pose(v.f)}
   if(v.eye){things.show(v.f,v);return w.draw(v,fast)}
   const k=cam?.[Math.floor(v.f)];if(!k)throw Error('No camera for picture '+v.f);
   const u={eye:k[0],aim:k[1],fov:k[2],roll:k[3]||0};if(k[4])u.haze=k[4];for(const q of KEYS)if(v[q]!==undefined)u[q]=v[q];
   things.show(v.f,u);return w.draw(u,fast)}};
}
