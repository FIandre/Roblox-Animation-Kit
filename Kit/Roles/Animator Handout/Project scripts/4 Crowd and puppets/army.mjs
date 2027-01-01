// army.mjs : the Demon King's army - slimes and cicin mages (Enemies/*, rigC.py -> Work/IN2-army-rig.*) moved by armyC.py -> Work/IN2-army.*
//  army(T,{rig,rb,mo,mb,mat}) -> { group, show(f), bone(f,actor,name) -> THREE.Vector3 (Blender axes), actors }
//  mb: float32, picture x actor x bone x 12 = rows of the 3x4 matrix that moves the corners from the rest pose to the picture (Blender axes, z up, studs).
//  f may lie between two pictures (motion blur). mat(map,cut,kind) gives the material of a texture; cut = the texture has holes (slime eyes).
export function army(T,{rig,rb,mo,mb,mat,tex}){
 const D=new Float32Array(mb),group=new T.Group();group.matrixAutoUpdate=false;const shared=new Map();
 const actors=mo.actors.map((a,i)=>{const K=rig.kinds[a.kind],E=new Float32Array(a.bones*12);
  const parts=K.meshes.map((m,k)=>{const f=(t,at,n)=>new t(rb,at,n),g=new T.BufferGeometry(),P=new T.BufferAttribute(new Float32Array(m.n*3),3),N=new T.BufferAttribute(new Float32Array(m.n*3),3);P.setUsage(T.DynamicDrawUsage);N.setUsage(T.DynamicDrawUsage);
   const key=a.kind+k;if(!shared.has(key))shared.set(key,{v:f(Float32Array,m.v,m.n*3),nr:f(Float32Array,m.nr,m.n*3),j:f(Uint32Array,m.j,m.n*4),w:f(Float32Array,m.w,m.n*4),uv:new T.BufferAttribute(f(Float32Array,m.uv,m.n*2),2),ix:new T.BufferAttribute(f(Uint32Array,m.ix,m.i),1),mat:mat(tex[m.tex],/Eye/.test(m.name),a.kind,m)});
   const s=shared.get(key);g.setAttribute('position',P);g.setAttribute('normal',N);const eye=/Eye/.test(m.name)?new T.BufferAttribute(new Float32Array(m.n*2),2):null;g.setAttribute('uv',eye||s.uv);g.setIndex(s.ix);const o=new T.Mesh(g,s.mat);o.name=a.id+' '+m.name;o.frustumCulled=false;o.matrixAutoUpdate=false;o.visible=false;group.add(o);return {o,s,P,N,n:m.n,eye}});
  return {...a,E,parts}});
 // slime eyes: the picture holds 4x4 looks; a.eyes = [[from picture,column,row],...] picks one
 const look=(a,f)=>{let e=a.eyes?.[0]||[0,0,1];for(const x of a.eyes||[])if(x[0]<=f)e=x;return e};
 const S=mo.stride,load=(a,f)=>{const x=Math.min(mo.n-1,Math.max(0,f-mo.f0)),k=Math.floor(x),u=x-k,p=k*S+a.at,q=k+1<mo.n?p+S:p,E=a.E;for(let i=0;i<E.length;i++)E[i]=D[p+i]*(1-u)+D[q+i]*u;return E};
 let last=NaN;
 const show=f=>{const on=f>=mo.f0&&f<mo.leave;for(const a of actors)for(const p of a.parts)p.o.visible=on;if(!on||f===last)return;last=f;
  for(const a of actors){const E=load(a,f),e=look(a,f);
   if(a.now!==e){a.now=e;for(const p of a.parts)if(p.eye){const q=p.s.uv.array,r=p.eye.array;for(let i=0;i<q.length;i+=2){r[i]=(q[i]+e[1])/4;r[i+1]=(q[i+1]+3-e[2])/4}p.eye.needsUpdate=true}}
   for(const {s,P,N,n} of a.parts){const {v,nr,j,w}=s,O=P.array,Q=N.array;
    for(let i=0,k=0,t=0;i<n;i++,k+=3,t+=4){let a0=0,a1=0,a2=0,a3=0,b0=0,b1=0,b2=0,b3=0,c0=0,c1=0,c2=0,c3=0;
     for(let h=0;h<4;h++){const W=w[t+h];if(!W)continue;const e=j[t+h]*12;a0+=W*E[e];a1+=W*E[e+1];a2+=W*E[e+2];a3+=W*E[e+3];b0+=W*E[e+4];b1+=W*E[e+5];b2+=W*E[e+6];b3+=W*E[e+7];c0+=W*E[e+8];c1+=W*E[e+9];c2+=W*E[e+10];c3+=W*E[e+11]}
     const x=v[k],y=v[k+1],z=v[k+2],p=nr[k],q=nr[k+1],r=nr[k+2];
     O[k]=a0*x+a1*y+a2*z+a3;O[k+1]=b0*x+b1*y+b2*z+b3;O[k+2]=c0*x+c1*y+c2*z+c3;
     // normal: cofactors, so squashed slimes stay lit correctly
     Q[k]=(b1*c2-b2*c1)*p+(b2*c0-b0*c2)*q+(b0*c1-b1*c0)*r;Q[k+1]=(a2*c1-a1*c2)*p+(a0*c2-a2*c0)*q+(a1*c0-a0*c1)*r;Q[k+2]=(a1*b2-a2*b1)*p+(a2*b0-a0*b2)*q+(a0*b1-a1*b0)*r}
    P.needsUpdate=N.needsUpdate=true}}};
 const bone=(f,i,name)=>{const a=actors[i],K=rig.kinds[a.kind],b=K.bones.findIndex(x=>x.name===name),E=load(a,f),r=new Float32Array(rb,K.rest+b*48,12),x=r[3],y=r[7],z=r[11],e=b*12;return new T.Vector3(E[e]*x+E[e+1]*y+E[e+2]*z+E[e+3],E[e+4]*x+E[e+5]*y+E[e+6]*z+E[e+7],E[e+8]*x+E[e+9]*y+E[e+10]*z+E[e+11])};
 return {group,show,bone,actors};
}
