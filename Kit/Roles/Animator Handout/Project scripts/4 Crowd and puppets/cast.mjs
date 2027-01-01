// The cast of the new introduction, for any stage. Rigid parts on joints; IN2.json/.bin hold one 3x4 matrix per joint and picture (Studio axes).
// cast(T, group, mat) : mat(texture|null, toned) -> material.  Toned meshes (weapons) carry the attribute "tone" (rgb) and no texture.
const J=async f=>(await fetch('/'+f)).json(),A=async f=>(await fetch('/'+f)).arrayBuffer();
export async function loadCast(T,group,mat,which=()=>true){
 const [C,cb,I,ib]=await Promise.all([J('cast.json'),A('cast.bin'),J('IN2.json'),A('IN2.bin')]),tl=new T.TextureLoader(),tx={},ms={},geo={};
 const tex=f=>tx[f]??=new Promise((ok,no)=>tl.load('/'+f,t=>{t.colorSpace=T.NoColorSpace;t.flipY=true;t.anisotropy=8;ok(t)},0,no));
 const mt=async f=>ms[f||'']??=mat(f?await tex(f):null,!f);
 const shape=m=>geo[m.v]??=(()=>{const g=new T.BufferGeometry(),a=(k,s,n)=>g.setAttribute(n,new T.BufferAttribute(new Float32Array(cb,m[k],m.n*s),s));a('v',3,'position');a('nr',3,'normal');a('uv',2,'uv');if(m.tone!==undefined)a('tone',3,'tone');g.setIndex(new T.BufferAttribute(new Uint32Array(cb,m.ix,m.i),1));return g})();
 const actors=[];
 for(const a of I.actors){
  if(!which(a))continue;const av=C.avatars[a.avatar],list=[];
  const add=async(m,f,j)=>{const o=new T.Mesh(shape(m),await mt(f));o.matrixAutoUpdate=false;o.frustumCulled=false;o.visible=false;o.castShadow=o.receiveShadow=true;group.add(o);list.push([o,a.joints.indexOf(j)])};
  for(const p of av.parts)await add(p,(a.tex&&a.tex[p.tex])||p.tex,p.joint);
  if(a.weapon)await add(C.weapons[a.weapon],null,'weapon');
  actors.push({a,list,D:new Float32Array(ib,a.at,a.n*a.joints.length*12)});
 }
 const M=new T.Matrix4();
 const joint=(q,f,j)=>{const {a,D}=q,k=Math.floor(f)-a.f0;if(k<0||k>=a.n||a.off&&a.off.some(([x,y])=>f>=x&&f<y))return null;const n=a.joints.length,p=(k*n+j)*12,e=M.elements;
  // between two pictures (motion blur): blend the matrices, the angles are tiny
  const u=f-Math.floor(f),r=u&&k+1<a.n?p+n*12:p,g=i=>D[p+i]*(1-u)+D[r+i]*u;
  e[0]=g(0);e[1]=g(1);e[2]=g(2);e[3]=0;e[4]=g(3);e[5]=g(4);e[6]=g(5);e[7]=0;e[8]=g(6);e[9]=g(7);e[10]=g(8);e[11]=0;e[12]=g(9);e[13]=g(10);e[14]=g(11);e[15]=1;return M};
 return {I,C,actors,
  pose(f){for(const q of actors)for(const [o,j] of q.list){const m=joint(q,f,j);o.visible=!!m;if(m){o.matrix.copy(m);o.matrixWorldNeedsUpdate=true}}},
  /** world point of a local point on a joint: at('nixon',f,'weapon',[0,3.3,0]) */
  at(id,f,j,l=[0,0,0]){const q=actors.find(q=>q.a.id===id);if(!q)return null;const m=joint(q,f,q.a.joints.indexOf(j));return m?new T.Vector3(...l).applyMatrix4(m):null}};
}
