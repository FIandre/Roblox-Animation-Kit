const {start}=require('../../Build/browser.cjs'),fs=require('node:fs'),path=require('node:path'),http=require('node:http'),{spawn}=require('node:child_process'),os=require('node:os'),{once}=require('node:events');
const base=path.resolve(__dirname,'..'),work=path.join(base,'Work'),lib=path.resolve(base,'../../../../scenes/vendor/package');
const [id,which='proof',width='1280',samples='0',suffix='a']=process.argv.slice(2);
if(!/^BG[1-8]$/.test(id)||!/^\w+$/.test(suffix))throw Error(id);
const isVid=which==='video';
const detail=JSON.parse(fs.readFileSync(path.join(work,id+'.json')));
const len=detail.frames.length;
const ff=(process.env.FFMPEG||'ffmpeg');
const allowed=['/Motion/Source/','/Lighting/Source/Geo/','/Motion/Animation/Work/'];
const webpage='<!doctype html><html><head><meta charset="utf-8"><link rel="icon" href="data:,"><style>body{margin:0;background:#000}canvas{display:block;max-width:100%;height:auto}</style><script type="importmap">{"imports":{"three":"/vendor/three.module.js"}}</script></head><body><script type="module" src="/app.mjs"></script></body></html>';
const files=new Map([['/app.mjs',path.join(__dirname,'viewport.mjs')],['/vendor/Pass.js',path.join(lib,'examples/jsm/postprocessing/Pass.js')],...['three.module.js','three.core.js'].map(k=>['/vendor/'+k,path.join(lib,'build',k)])]);
const temp=path.join(work,id+'-'+suffix+'.mp4');
let pipe,closed,writeCount=0;
const server=http.createServer(async(req,res)=>{
 try{
 const u=new URL(req.url,'http://localhost'),p=decodeURIComponent(u.pathname);
 if(p==='/frame'&&req.method==='POST'){
  const f=Number(u.searchParams.get('frame'));
  if(!Number.isInteger(f)||f<0||f>=len)throw Error('invalid frame');
  const chunks=[];for await(const ch of req)chunks.push(ch);
  const b=Buffer.concat(chunks);
  if(isVid){
   if(f!==writeCount||b[0]!==255||b[1]!==216)throw Error('Out of order or corrupt JPEG '+f+' vs '+writeCount);
   if(!pipe.stdin.write(b))await once(pipe.stdin,'drain');
  }else{
   if(b[0]!==137)throw Error('No PNG stream');
   fs.writeFileSync(path.join(base,'Checks',id+'-'+suffix+'-'+String(f).padStart(3,'0')+'.png'),b);
  }
  writeCount++;res.end('ok');return;
 }
 if(p==='/'){res.setHeader('Content-Type','text/html');res.end(webpage);return}
 let file=files.get(p);
 if(!file&&allowed.some(k=>p.startsWith(k))&&!p.includes('..')&&!p.includes('\\')&&/\.(json|bin|jpg|png)$/i.test(p))file=path.resolve(base,'../..',p.slice(1));
 if(!file||!fs.existsSync(file)){res.writeHead(404);res.end();return}
 const ext=path.extname(file),type={'.js':'text/javascript','.mjs':'text/javascript','.png':'image/png','.jpg':'image/jpeg','.bin':'application/octet-stream','.json':'application/json'}[ext]||'application/octet-stream';
 res.writeHead(200,{'Content-Type':type,'Content-Length':fs.statSync(file).size});
 fs.createReadStream(file).pipe(res);
 }catch(err){console.error(err);res.statusCode=500;res.end()}
});
(async()=>{
 const t=Date.now();
 server.listen(0,'127.0.0.1');await once(server,'listening');
 let b;
 try{
  b=await start();const pg=await b.newPage({viewport:{width:+width,height:+width*9/16},deviceScaleFactor:1});
  let faults=[];
  pg.on('pageerror',e=>{console.error(e.stack);faults.push(e.message)});
  pg.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(-1500));if(m.text().includes('Shader Error'))faults.push(m.text().slice(-700))}});
  await pg.goto('http://127.0.0.1:'+server.address().port+'/?id='+id+'&w='+width,{timeout:120000});
  for(let i=0;i<480;i++){
   if(faults.length)throw Error(faults[0]);
   if(await pg.evaluate(()=>!!window.videoReady))break;
   await new Promise(r=>setTimeout(r,250));
  }
  const info=await pg.evaluate(()=>window.videoReady);if(!info||info.proof[2]!==0)throw Error('No WebGL runner');
  console.log(id,info,'startup',Date.now()-t);
  const nums=isVid?Array.from({length:len},(_,i)=>i):[...new Set(samples.split(',').map(Number).map(x=>x<0?len+x:x))];
  if(isVid){
   pipe=spawn(ff,['-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',String(detail.fps),'-i','pipe:0','-an','-vf','scale=iw:ih:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos,format=yuv420p','-c:v','libx264','-preset','fast','-threads','4','-crf','15','-g',String(detail.fps),'-bf','2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-metadata','title=Moonrise '+id+' • Movement test',temp],{windowsHide:true,stdio:['pipe','ignore','inherit']});
   closed=once(pipe,'close');pipe.stdin.on('error',e=>{faults.push(String(e))});
  }
  for(let j=0;j<nums.length;j+=24){
   await pg.evaluate(async([arr,v])=>window.send('/frame',arr,v),[nums.slice(j,j+24),isVid]);
   if(faults.length)throw Error(faults[0]);console.log('captured',writeCount,Date.now()-t);
  }
  if(writeCount!==nums.length)throw Error('Missing frames');
  if(pipe){pipe.stdin.end();const [rc]=await closed;if(rc)throw Error('encoder '+rc);fs.copyFileSync(temp,path.join(base,'Preview',id+'.mp4'));}
  fs.writeFileSync(path.join(base,'Checks',id+'-'+suffix+'-'+which+'.json'),JSON.stringify({...info,width:+width,frames:nums,elapsed:Date.now()-t},null,2));
 }finally{if(pipe&&!pipe.stdin.writableEnded)pipe.stdin.end();if(b)await b.close();server.close()}
})().catch(e=>{console.error(e.stack);process.exitCode=1})
