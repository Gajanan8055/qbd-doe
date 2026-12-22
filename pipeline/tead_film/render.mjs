import { createRequire } from 'node:module';
const require_=createRequire('/opt/node-tools/');
const { chromium }=require_('playwright');
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const ROOT=process.cwd();
const MIME={'.html':'text/html','.js':'text/javascript','.cif':'text/plain','.json':'application/json'};
const server=http.createServer((req,res)=>{
  const f=path.join(ROOT,decodeURIComponent(req.url.split('?')[0]));
  if(!f.startsWith(ROOT)||!fs.existsSync(f)){res.writeHead(404);return res.end();}
  res.writeHead(200,{'Content-Type':MIME[path.extname(f)]||'application/octet-stream'});
  fs.createReadStream(f).pipe(res);
});
await new Promise(r=>server.listen(0,r));
const PORT=server.address().port;

const args=process.argv.slice(2);
const probe=args.includes('--probe');
const fps=Number((args.find(a=>a.startsWith('--fps='))||'--fps=25').split('=')[1]);
const outDir=(args.find(a=>a.startsWith('--out='))||'--out=frames').split('=')[1];
const scale=Number((args.find(a=>a.startsWith('--scale='))||'--scale=1').split('=')[1]);
const sl=Number((args.find(a=>a.startsWith('--sample='))||'--sample=1').split('=')[1]);
const fmt=(args.find(a=>a.startsWith('--fmt='))||'--fmt=jpeg').split('=')[1];
const EXT=fmt==='jpeg'?'jpg':'png';
const shot=(p)=>({path:p,type:fmt,...(fmt==='jpeg'?{quality:95}:{})});

const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader',
  '--enable-unsafe-swiftshader','--no-sandbox','--disable-dev-shm-usage']});
const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:scale});
page.on('console',m=>{if(m.type()==='error')console.log('  [page error]',m.text());});
page.on('pageerror',e=>console.log('  [pageerror]',e.message));
await page.goto(`http://127.0.0.1:${PORT}/scene.html`,{waitUntil:'load'});
await page.waitForFunction('window.__ready===true',{timeout:120000});
await page.evaluate(v=>{window.stage.setParameters({sampleLevel:v});},sl);
await page.waitForTimeout(1500);
const DUR=await page.evaluate('window.DURATION');
console.log(`ready. duration=${DUR}s fps=${fps} scale=${scale} sampleLevel=${sl} fmt=${fmt}`);

fs.mkdirSync(outDir,{recursive:true});
if(probe){
  const acts=await page.evaluate('window.ACTS');
  for(const a of acts){
    const t=a.t0+(a.t1-a.t0)*(a.id==='A5'?0.25:0.55);
    await page.evaluate(tt=>window.setT(tt),t);
    await page.waitForTimeout(650);
    await page.screenshot(shot(`${outDir}/probe_${a.id}_t${t.toFixed(0)}.${EXT}`));
    console.log(`  probe ${a.id} @ ${t.toFixed(1)}s`);
    if(a.id==='A5'){const t2=a.t0+(a.t1-a.t0)*0.78;
      await page.evaluate(tt=>window.setT(tt),t2); await page.waitForTimeout(650);
      await page.screenshot(shot(`${outDir}/probe_A5b_t${t2.toFixed(0)}.${EXT}`));
      console.log(`  probe A5b @ ${t2.toFixed(1)}s`);}
  }
} else {
  const total=Math.round(DUR*fps);
  for(let i=0;i<total;i++){
    await page.evaluate(tt=>window.setT(tt),i/fps);
    await page.screenshot(shot(`${outDir}/f${String(i).padStart(5,'0')}.${EXT}`));
    if(i%250===0)console.log(`  frame ${i}/${total} (${(100*i/total).toFixed(0)}%)`);
  }
  console.log(`  frame ${total}/${total} (100%)`);
}
await browser.close(); server.close();
console.log('done ->',outDir);
