// node Build/handout4.cjs SP4 v04 "Handoff/SP4 v04" : frozen copy of the spell battle with Nixon; made from handout.cjs, the clock is checked against SP3 v03
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const [id,ver,out]=process.argv.slice(2),root=path.resolve(__dirname,'../../../../..'),m='World Builder/Moonrise/',dest=path.join(root,m,out);
const a=m+'Motion/Animation/',w=a+'Work/',b=a+'Build/',files=new Set(),json=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8')),add=(dir,...p)=>p.forEach(f=>{if(f)files.add(dir+f)});
const d=json(w+id+'.json'),time=json(w+id+'-time.json'),tall=json(w+id+'-tall.json'),scene=json(w+id+'-tall-set.json'),block=json(w+id+'-blocks.json'),n=d.frames.length;
if(d.fps!==30||[time.T,time.hold,tall.frames,tall.F,tall.B].some(f=>f.length!==n)||tall.frames.some(f=>f.cam.length!==16||!f.cam.every(Number.isFinite)||!(f.angle>0)))throw Error('Inconsistent camera or timing');
const old=json(m+'Handoff/SP3 v03/'+w+'SP3-time.json');if(JSON.stringify([old.T,old.hold,old.marks])!==JSON.stringify([time.T,time.hold,time.marks]))throw Error('Clock differs from the locked handout');
// every baked file has to be newer than what it was made from
const age=f=>fs.statSync(path.join(root,w,f)).mtimeMs,after=(x,...y)=>y.forEach(q=>{if(age(x)<age(q))throw Error(x+' is older than '+q)});
after(id+'-golem.bin',id+'-time.json');after(id+'-sites.json',id+'-tall.json',id+'-golem.bin');after(id+'-break.npz',id+'-sites.json');after(id+'-blocks.bin',id+'-break.npz');
if(fs.existsSync(path.join(dest,'sources.json')))throw Error('This handout exists already');
add(a,'Takes/SP3-v03.blend');
add(w,...fs.readdirSync(path.join(root,w)).filter(f=>new RegExp('^'+id+'(?:-|\\.)').test(f)&&/\.(bin|npz|json)$/.test(f)));
for(const o of d.meshes)add(w,o.file,o.e);
for(const p of scene)add(m,p.t);
add(m,...block.tex.filter(f=>f!=='none'),...[0,1,2,3,4,5].map(i=>'Motion/Source/S1-'+i+'.jpg'),'Motion/Build/browser.cjs','Lighting/Build/soft-lines.ffgraph');
const kit=m+'Spell Kit v2/GLB/';add(kit,...fs.readdirSync(path.join(root,kit)).filter(f=>f.endsWith('.glb')));
add(b,...['swap4.py','clear4.py','SP4fx.mjs','SP3.py','SP3fx.mjs','kitfilm.cjs','kitfilm.mjs','kitanime.mjs','kit.mjs','kitspells.mjs','blocks.mjs','golem.mjs','spells.mjs','breakmap.py','blockmap.py','fallmap.py','common.py','golem.py','staff.py','touch.py','fly.py','act.py','world.py','outer.py']);
add('scenes/','web/fx3d.bin','web/fx3d.json');
add('scenes/vendor/package/','LICENSE','package.json','build/three.module.js','build/three.core.js',...['loaders/GLTFLoader','utils/BufferGeometryUtils','utils/SkeletonUtils','postprocessing/Pass'].map(f=>'examples/jsm/'+f+'.js'));
const miss=[...files].filter(f=>!fs.existsSync(path.join(root,f)));if(miss.length)throw Error('Missing '+miss.join(', '));
const total=[...files].reduce((t,f)=>t+fs.statSync(path.join(root,f)).size,0),free=fs.statfsSync(root);if(free.bavail*free.bsize<total+3e9)throw Error('Too little disk space');
const locked=json(m+'Handoff/SP3 v03/sources.json').ledger,was=new Map(locked.map(o=>[o.file.replace('Work/SP3','Work/SP4'),o.sha256]));
const sum=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex'),ledger=[];
for(const rel of [...files].sort()){
 const s=path.join(root,rel),t=path.join(dest,rel);fs.mkdirSync(path.dirname(t),{recursive:true});fs.copyFileSync(s,t);
 const sha256=sum(t);if(sha256!==sum(s))throw Error('Source changed during copy '+rel);
 ledger.push({file:rel,bytes:fs.statSync(t).size,sha256,since_v03:was.has(rel)?(was.get(rel)===sha256?'same':'changed'):'new'});
}
const info={snapshot:new Date().toISOString(),take:id+'-'+ver,fps:30,frames:n,seconds:n/30,dimensions:[1080,1920],damageSites:json(w+id+'-sites.json').length,animatedBlocks:block.blocks,golemChunks:json(w+id+'-golem.json').chunks,files:ledger.length,bytes:ledger.reduce((t,o)=>t+o.bytes,0)};
fs.writeFileSync(path.join(dest,'sources.json'),JSON.stringify({...info,ledger},null,2));
console.log(info);console.log('changed or new since v03:');for(const o of ledger)if(o.since_v03!=='same')console.log(' ',o.since_v03,o.file,o.bytes);
