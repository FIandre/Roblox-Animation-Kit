'use strict';
// The castle part. node filmC.cjs WIDTH hq|fast OUT  views.json | a-b[/step] | f,f,... [ffmpeg]     OUT folder -> jpg pictures, OUT .mp4 -> film
// A film gets the soft lines and the encoding of the fight's film (SP3 v03); pictures are plain, LINES=1 puts the soft lines into them as well (LINES=0 leaves them out of a film).
// SAVE_CLEAN=1 with LINES=0 saves a restartable sequence at the same JPEG quality as the film input.
const path=require('path'),fs=require('fs'),http=require('http'),os=require('os'),{spawn}=require('child_process');
const here=__dirname,anim=path.resolve(here,'../..'),moonrise=path.resolve(anim,'../..'),pack=path.resolve(moonrise,'../../scenes/vendor/package'),{start}=require(path.join(anim,'../Build/browser.cjs'));
const roots=[here,path.join(here,'..'),path.join(here,'../Work'),path.join(here,'../Work/tests-castle'),path.join(anim,'Work'),path.join(pack,'build')];
const [size,mode,out,what,ff=(process.env.FFMPEG||'ffmpeg')]=process.argv.slice(2),width=+size,height=Math.round(width*16/9/2)*2;
if(!(width>0)||!/^(hq|fast)$/.test(mode)||!out||!what){console.error('node filmC.cjs WIDTH hq|fast OUT views.json|a-b[/step]|f,f,... [ffmpeg]');process.exit(2)}
const html='<!DOCTYPE html><meta charset="utf-8"><link rel="icon" href="data:,"><style>html,body{margin:0;overflow:hidden}</style><canvas id="viewport"></canvas><script type="importmap">{"imports":{"three":"/three.module.js","/vendor/three.module.js":"/three.module.js","three/addons/":"/vendor/"}}</script><script type="module">import * as T from "three";import {stage} from "./showC.mjs";window.T=T;window.stage=stage;</script>';
const types={'.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.jpg':'image/jpeg','.png':'image/png'};
const sv=http.createServer((q,r)=>{
 const f=decodeURIComponent(q.url.slice(1).split('?')[0]);
 if(!f){r.writeHead(200,{'Content-Type':'text/html'});return r.end(html)}
 if(f.includes('..')){r.writeHead(403);return r.end()}
 const alt=f==='kit.mjs'?path.join(anim,'Build/kit.mjs'):f.startsWith('vendor/')?path.join(pack,'examples/jsm',f.slice(7)):f.startsWith('kit/')?path.join(moonrise,'Spell Kit v2/GLB',f.slice(4)):f.startsWith('Motion/Source/')?path.join(moonrise,f):null;
 const fp=[...(alt?[alt]:[]),...roots.map(x=>path.join(x,f))].find(x=>fs.existsSync(x)&&fs.statSync(x).isFile());
 if(!fp){r.writeHead(404);return r.end()}
 const n=fs.statSync(fp).size,h={'Content-Type':types[path.extname(fp)]||'application/octet-stream'},m=/bytes=(\d+)-(\d+)/.exec(q.headers.range||'');
 if(m){r.writeHead(206,{...h,'Content-Length':m[2]-m[1]+1,'Content-Range':`bytes ${m[1]}-${m[2]}/${n}`});return fs.createReadStream(fp,{start:+m[1],end:+m[2]}).pipe(r)}
 r.writeHead(200,{...h,'Content-Length':n});fs.createReadStream(fp).pipe(r)
});
(async()=>{
 const t=Date.now();await new Promise(r=>sv.listen(0,'127.0.0.1',r));const b=await start();let enc=null;
 try{
  const p=await b.newPage({viewport:{width,height}}),bad=[];
  p.on('console',m=>{const s=m.text();if(m.type()==='error'||s.startsWith('!')){console.log(s.slice(-1800));if(/ERROR|Shader/i.test(s))bad.push('shader')}});p.on('pageerror',e=>{console.error('ERROR',e.stack||e);bad.push('page')});
  await p.goto('http://127.0.0.1:'+sv.address().port+'/');for(;;){if(bad.length)throw Error('stopped: '+bad[0]);if(await p.evaluate(()=>!!window.stage))break;await new Promise(r=>setTimeout(r,100))}
  const gpu=await p.evaluate(async c=>{window.s=await stage(T,null,{...c,canvas:document.getElementById('viewport')});return s.w.gpu},{width,height,high:mode==='hq'});
  let list;
  if(what.endsWith('.json'))list=JSON.parse(fs.readFileSync(what));
  else list=what.split(',').flatMap(x=>{const m=/^(\d+)-(\d+)(?:\/(\d+))?$/.exec(x);if(!m)return[{f:+x}];const o=[];for(let i=+m[1];i<=+m[2];i+=+(m[3]||1))o.push({f:i});return o});
  const film=/\.mp4$/i.test(out),soft=process.env.LINES?process.env.LINES!=='0':film,name=v=>v.id||String(v.f).padStart(4,'0'),
   chain='[0:v]scale=iw:ih:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos,format=yuv420p'+(soft?','+fs.readFileSync(path.join(moonrise,'Lighting/Build/soft-lines.ffgraph'),'utf8').trim():'')+'[o]';
  let end=null;const tmp=path.join(out,'lines-'+process.pid+'-'),run=a=>{enc=spawn(ff,['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-an',...a],{windowsHide:true,stdio:['pipe','inherit','inherit']});enc.stdin.on('error',e=>bad.push(String(e)));end=new Promise((r,no)=>{enc.on('close',r);enc.on('error',no)})};
  if(film){fs.mkdirSync(path.dirname(path.resolve(out)),{recursive:true});run(['-filter_complex',chain,'-map','[o]','-c:v','libx264','-preset','medium','-threads','6','-crf','16','-maxrate','15M','-bufsize','24M','-g','30','-bf','2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',out])}
  else{fs.mkdirSync(out,{recursive:true});if(soft)run(['-filter_complex',chain.replace('[o]',',scale=iw:ih:in_range=tv:out_range=full:in_color_matrix=bt709:out_color_matrix=bt601:flags=lanczos,format=yuvj420p[o]'),'-map','[o]','-c:v','mjpeg','-q:v','2','-start_number','0',tmp+'%05d.jpg'])}
  const t0=Date.now();console.log(gpu,'start-up',((t0-t)/1000).toFixed(1),'s');
  for(const v of list){
   const a=Buffer.from(await p.evaluate(([v,q,fast])=>{s.show(v,fast);return s.w.gl.domElement.toDataURL('image/jpeg',q).split(',')[1]},[process.env.SHARP?{...v,sharp:1}:v,(enc||process.env.SAVE_CLEAN==='1')?.97:.9,mode==='fast']),'base64');
   if(bad.length)throw Error('stopped: '+bad[0]);
   if(enc){if(!enc.stdin.write(a))await Promise.race([new Promise(r=>enc.stdin.once('drain',r)),end])}else fs.writeFileSync(path.join(out,name(v)+'.jpg'),a)
  }
  if(enc){enc.stdin.end();const rc=await end;if(rc||bad.length)throw Error('encoder '+rc+' '+bad.join())}
  if(enc&&!film)list.forEach((v,i)=>fs.renameSync(tmp+String(i).padStart(5,'0')+'.jpg',path.join(out,name(v)+'.jpg')));
  console.log(list.length,'pictures',((Date.now()-t0)/1000/list.length).toFixed(2),'s each')
 }finally{if(enc&&enc.exitCode===null){enc.stdin.destroy();enc.kill()}await b.close();sv.close()}
})().catch(e=>{sv.close();console.error(String(e.stack||e).slice(0,1500));process.exitCode=1});
