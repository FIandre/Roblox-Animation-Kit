// node filmA.cjs WIDTH hq|fast OUT views.json|a-b[/step]|f,f,...   pictures into the folder OUT, or a film when OUT ends with .mp4
const path=require('path'),fs=require('fs'),http=require('http'),os=require('os'),{spawn}=require('child_process');
const here=__dirname,anim=path.resolve(here,'../..'),moonrise=path.resolve(anim,'../..'),pack=path.resolve(moonrise,'../../scenes/vendor/package'),{start}=require(path.join(anim,'../Build/browser.cjs'));
const roots=[here,path.join(here,'../Work'),path.resolve(moonrise,'../Mondstadt/Roblox'),path.join(pack,'build')],work=process.env.WORK;if(work)roots.unshift(path.resolve(work));
const [size,mode,out,what]=process.argv.slice(2),ff=(process.env.FFMPEG||'ffmpeg'),width=+size,height=Math.round(width*16/9/2)*2;
if(!(width>0)||!/^(hq|fast)$/.test(mode)||!out||!what){console.error('node filmA.cjs WIDTH hq|fast OUT views.json|a-b[/step]|f,f,...');process.exit(2)}
const html='<!DOCTYPE html><meta charset="utf-8"><link rel="icon" href="data:,"><style>html,body{margin:0;overflow:hidden}</style><canvas id="viewport"></canvas><script type="importmap">{"imports":{"three":"/three.module.js","/vendor/three.module.js":"/three.module.js","three/addons/":"/vendor/"}}</script><script type="module">import * as X from "three";import {stage} from "./stageA.mjs";window.T={...X,ShaderChunk:X.ShaderChunk};window.stage=stage;</script>';
const types={'.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.jpg':'image/jpeg','.png':'image/png'};
const sv=http.createServer((q,r)=>{
 const f=decodeURIComponent(q.url.slice(1).split('?')[0]);if(!f){r.writeHead(200,{'Content-Type':'text/html'});return r.end(html)}if(f.includes('..')){r.writeHead(403);return r.end()}
 const alt=f==='kit.mjs'?path.join(anim,'Build/kit.mjs'):f.startsWith('vendor/')?path.join(pack,'examples/jsm',f.slice(7)):f.startsWith('kit/')?path.join(moonrise,'Spell Kit v2/GLB',f.slice(4)):null;
 const fp=[...(alt?[alt]:[]),...roots.map(x=>path.join(x,f))].find(x=>fs.existsSync(x)&&fs.statSync(x).isFile());if(!fp){r.writeHead(404);return r.end()}
 r.writeHead(200,{'Content-Type':types[path.extname(fp)]||'application/octet-stream','Content-Length':fs.statSync(fp).size});fs.createReadStream(fp).pipe(r)});
(async()=>{
 const t=Date.now();await new Promise(r=>sv.listen(0,'127.0.0.1',r));const b=await start();let enc=null;
 try{
  const p=await b.newPage({viewport:{width,height}}),bad=[];
  p.on('console',m=>{const s=m.text();if(m.type()==='error'||s.startsWith('!')||s.startsWith('no spells')){console.log(s.slice(0,1500));if(/THREE|ERROR|Shader/i.test(s)&&m.type()==='error')bad.push('shader')}});p.on('pageerror',e=>{console.error('ERROR',e.stack||e);bad.push('page')});
  await p.goto('http://127.0.0.1:'+sv.address().port+'/');for(let i=0;;i++){if(bad.length)throw Error('stopped: '+bad[0]);if(await p.evaluate(()=>!!window.stage))break;if(i>300)throw Error('page did not start');await new Promise(r=>setTimeout(r,100))}
  const gpu=await p.evaluate(async c=>{window.s=await stage(T,null,{...c,canvas:document.getElementById('viewport')});return s.w.gpu},{width,height,high:mode==='hq'});
  const list=what.endsWith('.json')?JSON.parse(fs.readFileSync(what)):what.split(',').flatMap(x=>{const m=/^(\d+)-(\d+)(?:\/(\d+))?$/.exec(x);if(!m)return[{f:+x}];const o=[];for(let i=+m[1];i<=+m[2];i+=+(m[3]||1))o.push({f:i});return o}),film=out.endsWith('.mp4');
  if(film){fs.mkdirSync(path.dirname(path.resolve(out)),{recursive:true});enc=spawn(ff,['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','16','-preset','fast','-threads','6','-g','30','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',out],{windowsHide:true,stdio:['pipe','inherit','inherit']})}else fs.mkdirSync(out,{recursive:true});
  const t0=Date.now();console.log(gpu,'start-up',((t0-t)/1000).toFixed(1),'s');
  for(const v of list){
   const a=Buffer.from(await p.evaluate(([v,q])=>{s.show(v);return s.w.gl.domElement.toDataURL('image/jpeg',q).split(',')[1]},[process.env.SHARP?{...v,sharp:1}:v,film?.96:.9]),'base64');if(bad.length)throw Error('stopped: '+bad[0]);
   if(film){if(!enc.stdin.write(a))await new Promise(r=>enc.stdin.once('drain',r))}else fs.writeFileSync(path.join(out,(v.id||String(v.f).padStart(4,'0'))+'.jpg'),a)}
  if(film){enc.stdin.end();const rc=await new Promise(r=>enc.on('close',r));if(rc)throw Error('encoder '+rc)}
  console.log(list.length,'pictures',((Date.now()-t0)/1000/list.length).toFixed(2),'s each')
 }finally{if(enc&&enc.exitCode===null){enc.stdin.destroy();enc.kill()}await b.close();sv.close()}
})().catch(e=>{sv.close();console.error(String(e.stack||e).slice(0,1500));process.exitCode=1});
