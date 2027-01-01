// kitfilm.cjs : spellfilm.cjs with the owner's Spell Kit v2, read only.
// spellfilm.cjs ID video|proof width height frames suffix [query] : lit film. Same server as record.cjs, any picture shape.
const {start}=require('../../Build/browser.cjs'),fs=require('node:fs'),path=require('node:path'),http=require('node:http'),{spawn}=require('node:child_process'),os=require('node:os'),{once}=require('node:events');
const base=path.resolve(__dirname,'..'),work=path.join(base,'Work'),two=path.resolve(base,'../../../..'),lib=path.join(two,'scenes/vendor/package');
const [id,which,width,height,samples='0',suffix='a',extra='']=process.argv.slice(2);
if(!/^EN\d$/.test(id)||!/^\w+$/.test(suffix))throw Error(id);
const isVid=which==='video',D=JSON.parse(fs.readFileSync(path.join(work,id+'.json'))),len=D.frames.length;
const ff=(process.env.FFMPEG||'ffmpeg');
const page='<!doctype html><html><head><meta charset="utf-8"><link rel="icon" href="data:,"><script type="importmap">{"imports":{"three":"/vendor/three.module.js"}}</script></head><body><script type="module" src="/app.mjs"></script></body></html>';
// Nixon's ears (real Nixon and clone) in the colour of his face: EN1's own atlas, the raw T-Nixon-Ears.png of SP4 stays as it is
const files=new Map([['/Motion/Animation/Work/T-Nixon-Ears.png',path.join(work,'EN1-Nixon-Ears.png')],['/app.mjs',path.join(__dirname,'endfilm.mjs')],['/kit.mjs',path.join(__dirname,'kit.mjs')],['/kitspells.mjs',path.join(__dirname,'kitspells.mjs')],['/blocks.mjs',path.join(__dirname,'blocks.mjs')],['/golem.mjs',path.join(__dirname,'golem.mjs')],['/vendor/loaders/GLTFLoader.js',path.join(lib,'examples/jsm/loaders/GLTFLoader.js')],['/vendor/utils/BufferGeometryUtils.js',path.join(lib,'examples/jsm/utils/BufferGeometryUtils.js')],['/vendor/utils/SkeletonUtils.js',path.join(lib,'examples/jsm/utils/SkeletonUtils.js')],['/spells.mjs',path.join(__dirname,'endspells.mjs')],['/play.mjs',path.join(__dirname,id+'fx.mjs')],['/fx3d.json',path.join(two,'scenes/web/fx3d.json')],['/fx3d.bin',path.join(two,'scenes/web/fx3d.bin')],['/vendor/Pass.js',path.join(lib,'examples/jsm/postprocessing/Pass.js')],...['three.module.js','three.core.js'].map(k=>['/vendor/'+k,path.join(lib,'build',k)])]);
const temp=path.join(work,id+'-'+suffix+'.mp4');let pipe,closed,n=0,dbg=0;
const nums=isVid?(samples==='all'?Array.from({length:len},(_,i)=>i):(([a,b])=>Array.from({length:b-a+1},(_,i)=>a+i))(samples.split('-').map(Number))):[...new Set(samples.split(',').map(Number).map(x=>x<0?len+x:x))];
const server=http.createServer(async(req,res)=>{try{
 const u=new URL(req.url,'http://localhost'),p=decodeURIComponent(u.pathname);
 if(p==='/frame'&&req.method==='POST'){
  const f=+u.searchParams.get('frame'),ch=[];for await(const c of req)ch.push(c);const b=Buffer.concat(ch);
  if(isVid){if(f!==nums[n]||b[0]!==255||b[1]!==216)throw Error('Out of order '+f);if(!pipe.stdin.write(b))await once(pipe.stdin,'drain')}
  else fs.writeFileSync(path.join(base,'Checks',id+'-'+suffix+(dbg?'-d'+dbg:'')+'-'+String(f).padStart(3,'0')+'.png'),b);
  n++;res.end('ok');return}
 if(p==='/'){res.setHeader('Content-Type','text/html');res.end(page);return}
 let file=files.get(p);if(!file&&/^\/kit\/[FB]_[A-Za-z]+\.glb$/.test(p))file=path.resolve(base,'../../Spell Kit v2/GLB',path.basename(p));
 if(!file&&['/Motion/Source/','/Lighting/Source/Geo/','/Motion/Animation/Work/'].some(k=>p.startsWith(k))&&!p.includes('..')&&!p.includes('\\')&&/\.(json|bin|jpg|png)$/i.test(p))file=path.resolve(base,'../..',p.slice(1));
 if(!file||!fs.existsSync(file)){res.writeHead(404);res.end();return}
 const type={'.js':'text/javascript','.mjs':'text/javascript','.png':'image/png','.jpg':'image/jpeg','.json':'application/json'}[path.extname(file)]||'application/octet-stream';
 res.writeHead(200,{'Content-Type':type,'Content-Length':fs.statSync(file).size});fs.createReadStream(file).pipe(res);
}catch(e){console.error(e);res.statusCode=500;res.end()}});
(async()=>{
 const t=Date.now();server.listen(0,'127.0.0.1');await once(server,'listening');let b;
 try{
  b=await start();const pg=await b.newPage({viewport:{width:400,height:300}}),bad=[];
  pg.on('pageerror',e=>{console.error(e.stack);bad.push(e.message)});
  pg.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(-1800));if(/Shader Error/.test(m.text()))bad.push('shader')}else if(m.type()==='log')console.log(m.text())});
  await pg.goto('http://127.0.0.1:'+server.address().port+`/?id=${id}&w=${width}&h=${height}${extra?'&'+extra:''}${which==='sites'?'&whole=1':''}`,{timeout:120000});
  for(let i=0;i<480;i++){if(bad.length)throw Error(bad[0]);if(await pg.evaluate(()=>!!window.videoReady))break;await new Promise(k=>setTimeout(k,250))}
  const info=await pg.evaluate(()=>window.videoReady);if(!info||info.proof[2]!==0)throw Error('No WebGL '+JSON.stringify(info));
  console.log(id,JSON.stringify(info),'startup',Date.now()-t);
  if(which==='sites'){const s=await pg.evaluate(()=>window.sites);fs.writeFileSync(path.join(work,id+'-sites.json'),JSON.stringify(s));console.log('sites',s.length);return}
  if(isVid){
   const soft=fs.readFileSync(path.resolve(base,'../../Lighting/Build/soft-lines.ffgraph'),'utf8').trim();
   pipe=spawn(ff,['-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',String(D.fps),'-i','pipe:0','-an','-filter_complex','[0:v]scale=iw:ih:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos,format=yuv420p,'+soft+'[o]','-map','[o]','-c:v','libx264','-preset','medium','-threads','6','-crf','16','-maxrate','15M','-bufsize','24M','-g',String(D.fps),'-bf','2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',temp],{windowsHide:true,stdio:['pipe','ignore','inherit']});
   closed=once(pipe,'close');pipe.stdin.on('error',e=>bad.push(String(e)));
  }
  for(dbg of extra.includes('dump')?[0,1,2,3]:[0])for(let j=0;j<nums.length;j+=24){
   await pg.evaluate(async([a,v,d])=>window.send('/frame',a,v,d),[nums.slice(j,j+24),isVid,dbg]);if(bad.length)throw Error(bad[0]);if(isVid)console.log('captured',n,Date.now()-t)}
  if(pipe){pipe.stdin.end();const [rc]=await closed;if(rc)throw Error('encoder '+rc);if(n!==nums.length)throw Error('Missing frames')}
  console.log('done',n,Date.now()-t);
 }finally{if(pipe&&!pipe.stdin.writableEnded)pipe.stdin.end();if(b)await b.close();server.close()}
})().catch(e=>{console.error(e.stack);process.exitCode=1});
