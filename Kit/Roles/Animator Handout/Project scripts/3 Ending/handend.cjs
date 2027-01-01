// node Build/handend.cjs "Handoff/Ending EN1 v01" : frozen copy of the ending scene, made after handout4.cjs. Files that SP4 v04 froze are checked against its ledger.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const out=process.argv[2],id='EN1',root=path.resolve(__dirname,'../../../../..'),m='World Builder/Moonrise/',dest=path.join(root,m,out);
const a=m+'Motion/Animation/',w=a+'Work/',b=a+'Build/',i2=a+'Introduction 2/',files=new Set(),json=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8')),add=(dir,...p)=>p.forEach(f=>{if(f)files.add(dir+f)});
const d=json(w+id+'.json'),time=json(w+id+'-time.json'),tall=json(w+id+'-tall.json'),scene=json(w+'SP4-tall-set.json'),block=json(w+id+'-blocks.json'),dust=json(w+id+'-dust.json'),n=d.frames.length;
if(d.fps!==30||n!==994||[time.T,time.hold,tall.frames,tall.F,tall.B,tall.real].some(f=>f.length!==n)||tall.frames.some(f=>f.cam.length!==16||!f.cam.every(Number.isFinite)||!(f.angle>0)))throw Error('Inconsistent camera or timing');
if(fs.statSync(path.join(root,w,id+'.bin')).size<d.frames[n-1].p+64*d.meshes.length||time.clock0!==52.9)throw Error('Bodies or clock');
// every baked file has to be newer than what it was made from
const age=f=>fs.statSync(path.join(root,w,f)).mtimeMs,after=(x,...y)=>y.forEach(q=>{if(age(x)<age(q))throw Error(x+' is older than '+q)});
after('EN1-break.npz','EN1-sites.json');after('EN1-fall.npz','EN1-break.npz');after('EN1-blocks.bin','EN1-fall.npz');
if(fs.existsSync(path.join(dest,'sources.json')))throw Error('This handout exists already');
const all=fs.readdirSync(path.join(root,w));
add(w,...all.filter(f=>/^EN1(?:-(?:tall|time|dust|sites|blocks|ground|break|fall))?\.(bin|npz|json)$/.test(f)));
add(w,...all.filter(f=>/^SP4(?:-(?:tall|tall-set|time|light|blocks|golem|break|sites))?\.(bin|npz|json)$/.test(f)));
for(const o of d.meshes)add(w,o.file,o.e);
for(const p of scene)add(m,p.t);
add(m,...block.tex.filter(f=>f!=='none'),...[0,1,2,3,4,5].map(i=>'Motion/Source/S1-'+i+'.jpg'),'Motion/Build/browser.cjs','Lighting/Build/soft-lines.ffgraph');
const kit=m+'Spell Kit v2/GLB/';add(kit,...fs.readdirSync(path.join(root,kit)).filter(f=>f.endsWith('.glb')));
add(b,...['EN1.py','enbase.py','enmap.py','enbreak.py','enfall.py','enblocks.py','entrim.py','EN1fx.mjs','endspells.mjs','endfilm.mjs','endfilm.cjs','kit.mjs','kitspells.mjs','blocks.mjs','golem.mjs','handend.cjs']);
add(w,'EN1-Nixon-Ears.png'); // Nixon's ears in the colour of his face; endfilm.cjs serves it for the request T-Nixon-Ears.png
add(i2,'Build/puppet.py','Work/cast.json','Work/cast.bin');
add('scenes/','web/fx3d.bin','web/fx3d.json');
add('scenes/vendor/package/','LICENSE','package.json','build/three.module.js','build/three.core.js',...['loaders/GLTFLoader','utils/BufferGeometryUtils','utils/SkeletonUtils','postprocessing/Pass'].map(f=>'examples/jsm/'+f+'.js'));
const miss=[...files].filter(f=>!fs.existsSync(path.join(root,f)));if(miss.length)throw Error('Missing '+miss.join(', '));
const total=[...files].reduce((t,f)=>t+fs.statSync(path.join(root,f)).size,0),free=fs.statfsSync(root);if(free.bavail*free.bsize<total+5e9)throw Error('Too little disk space');
const was=new Map(json(m+'Handoff/SP4 v04/sources.json').ledger.map(o=>[o.file,o.sha256]));
const sum=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex'),ledger=[];
for(const rel of [...files].sort()){
 const s=path.join(root,rel),t=path.join(dest,rel);fs.mkdirSync(path.dirname(t),{recursive:true});fs.copyFileSync(s,t);
 const sha256=sum(t);if(sha256!==sum(s))throw Error('Source changed during copy '+rel);
 ledger.push({file:rel,bytes:fs.statSync(t).size,sha256,since_SP4_v04:was.has(rel)?(was.get(rel)===sha256?'same':'changed'):'new'});
}
const info={snapshot:new Date().toISOString(),take:'EN1-v01',follows:'SP4-v04',fps:30,frames:n,seconds:n/30,dimensions:[1080,1920],damageSites:json(w+'EN1-sites.json').length,animatedBlocks:block.blocks,dustPieces:dust.length,files:ledger.length,bytes:ledger.reduce((t,o)=>t+o.bytes,0)};
fs.writeFileSync(path.join(dest,'sources.json'),JSON.stringify({...info,ledger},null,2));
console.log(info);const c=ledger.filter(o=>o.since_SP4_v04==='changed');console.log('same as SP4 v04:',ledger.filter(o=>o.since_SP4_v04==='same').length,'new:',ledger.filter(o=>o.since_SP4_v04==='new').map(o=>o.file.split('/').pop()).join(' '),'CHANGED:',c.map(o=>o.file).join(' ')||'none');
