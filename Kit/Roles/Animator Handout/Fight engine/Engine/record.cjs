// record.cjs NAME stills|video 9x16|16x9 HEIGHT PICTURES LABEL FFMPEG OUTFILE : draws the baked motion, plain and unlit. Started by run.py.
const {start}=require('./browser.cjs'),fs=require('node:fs'),path=require('node:path'),http=require('node:http'),{spawn}=require('node:child_process'),{once}=require('node:events');
const base=path.resolve(__dirname,'..'),work=path.join(base,'Work'),[name,mode,format,height,pictures,label,ffmpeg,outfile]=process.argv.slice(2);
const isVid=mode==='video',H=+height,W=Math.round(H*(format==='9x16'?9/16:16/9)/2)*2,info=JSON.parse(fs.readFileSync(path.join(work,name+'.json'))),len=info.frames.length;
const page='<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><style>body{margin:0;background:#000}</style><script type="importmap">{"imports":{"three":"/three/three.module.js"}}</script><script type="module" src="/viewport.mjs"></script>';
const type={'.js':'text/javascript','.mjs':'text/javascript','.png':'image/png','.bin':'application/octet-stream','.json':'application/json'};
let pipe,closed,count=0;
const server=http.createServer(async(req,res)=>{try{
 const u=new URL(req.url,'http://localhost'),p=decodeURIComponent(u.pathname);
 if(p==='/frame'&&req.method==='POST'){
  const f=+u.searchParams.get('frame'),c=[];for await(const x of req)c.push(x);const b=Buffer.concat(c);
  if(isVid){if(f!==count||b[0]!==255)throw Error('Picture out of order '+f);if(!pipe.stdin.write(b))await once(pipe.stdin,'drain')}
  else fs.writeFileSync(path.join(base,'Checks',`${name}-${label}-${String(f).padStart(3,'0')}.png`),b);
  count++;return res.end('ok');
 }
 if(p==='/'){res.setHeader('Content-Type','text/html');return res.end(page)}
 const file=p.startsWith('/Work/')?path.join(base,p):path.join(__dirname,p);
 if(p.includes('..')||!type[path.extname(file)]||!fs.existsSync(file)){res.writeHead(404);return res.end()}
 res.writeHead(200,{'Content-Type':type[path.extname(file)],'Content-Length':fs.statSync(file).size});fs.createReadStream(file).pipe(res);
}catch(e){console.error(e.message);res.statusCode=500;res.end()}});
(async()=>{
 const t=Date.now();server.listen(0,'127.0.0.1');await once(server,'listening');let b;
 try{
  b=await start();const pg=await b.newPage({viewport:{width:Math.min(W,1920),height:Math.min(H,1080)},deviceScaleFactor:1}),faults=[];
  pg.on('pageerror',e=>faults.push(e.stack));pg.on('console',m=>{if(m.type()==='error')faults.push(m.text().slice(-900))});
  await pg.goto(`http://127.0.0.1:${server.address().port}/?name=${encodeURIComponent(name)}&format=${format}&w=${W}&h=${H}`,{timeout:120000});
  for(let i=0;i<960&&!faults.length&&!await pg.evaluate(()=>!!window.ready);i++)await new Promise(r=>setTimeout(r,125));
  if(faults.length)throw Error(faults[0]);
  const nums=isVid?Array.from({length:len},(_,i)=>i):[...new Set(pictures.split(',').map(Number).map(x=>x<0?len+x:x))];
  if(nums.some(x=>!(x>=0&&x<len)))throw Error('Pictures go from 0 to '+(len-1));
  if(isVid){
   pipe=spawn(ffmpeg,['-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',String(info.fps),'-i','pipe:0','-an','-vf','scale=iw:ih:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-threads','4','-crf','17','-g',String(info.fps),'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',outfile],{windowsHide:true,stdio:['pipe','ignore','inherit']});
   closed=once(pipe,'close');pipe.on('error',e=>faults.push('ffmpeg: '+e.message));pipe.stdin.on('error',e=>faults.push('ffmpeg: '+e.message));
  }
  for(let j=0;j<nums.length;j+=24){await pg.evaluate(async([a,v])=>window.send(a,v),[nums.slice(j,j+24),isVid]);if(faults.length)throw Error(faults[0])}
  if(count!==nums.length)throw Error('Pictures are missing');
  if(pipe){pipe.stdin.end();const [rc]=await closed;if(rc)throw Error('ffmpeg stopped with '+rc)}
  console.log(isVid?'VIDEO':'STILLS',format,W+'x'+H,nums.length,'pictures in',Math.round((Date.now()-t)/1000)+' s');
 }finally{if(pipe&&!pipe.stdin.writableEnded)pipe.stdin.end();if(b)await b.close();server.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1});
