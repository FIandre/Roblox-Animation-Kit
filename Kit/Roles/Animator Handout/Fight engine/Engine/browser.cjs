'use strict';
// Finds Playwright and a Chromium browser: Engine/node_modules first, then the Python package, then any other installation on this computer.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const store=process.env.PLAYWRIGHT_BROWSERS_PATH||path.join(os.homedir(),{win32:'AppData/Local/ms-playwright',darwin:'Library/Caches/ms-playwright'}[process.platform]||'.cache/ms-playwright');
function load(){
 const tries=['playwright','playwright-core'];if(process.env.FIGHT_PLAYWRIGHT)tries.push(process.env.FIGHT_PLAYWRIGHT);
 try{for(const f of fs.readdirSync(path.join(store,'.links')))tries.push(fs.readFileSync(path.join(store,'.links',f),'utf8').trim())}catch{}
 for(const t of tries)try{const m=require(t);if(m.chromium)return m.chromium}catch{}
 throw Error('Playwright is missing. In the folder Engine run:  npm install  and then  npx playwright install chromium   (or: python -m pip install playwright  and  python -m playwright install chromium)');
}
function browsers(){
 const l=[];
 try{for(const d of fs.readdirSync(store).filter(f=>/^chromium-\d+$/.test(f)).sort((a,b)=>+b.split('-')[1]-+a.split('-')[1]))
  for(const e of ['chrome-win64/chrome.exe','chrome-win/chrome.exe','chrome-linux64/chrome','chrome-linux/chrome','chrome-mac/Chromium.app/Contents/MacOS/Chromium','chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing'])if(fs.existsSync(path.join(store,d,e)))l.push(path.join(store,d,e))}catch{}
 return l;
}
async function start(){
 const c=load(),args=['--disable-background-networking','--disable-extensions','--disable-features=CalculateNativeWinOcclusion'];if(process.platform==='win32')args.push('--use-angle=d3d11');
 const ways=[...browsers().map(executablePath=>({executablePath})),{},{channel:'chrome'},{channel:'msedge'}];let last;
 for(const w of ways)try{return await c.launch({...w,headless:true,args})}catch(e){last=e}
 throw Error('No Chromium browser could be started. In the folder Engine run:  npx playwright install chromium\n'+last);
}
module.exports={start};
if(require.main===module)(async()=>{const b=await start();try{const p=await b.newPage();const g=await p.evaluate(()=>{const g=document.createElement('canvas').getContext('webgl2');return g&&g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)});if(!g)throw Error('Browser has no WebGL2');console.log('Browser ready, draws with',g)}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1});
