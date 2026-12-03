// Renders film.html frame by frame on YOUR GPU, then muxes vo.mp3 -> bugha_v2.mp4
// Resumable: if you close it, run RENDER.bat again and it continues where it stopped.
import puppeteer from 'puppeteer-core';
import http from 'http'; import fs from 'fs'; import path from 'path'; import { spawnSync } from 'child_process'; import os from 'os';
const root = process.cwd();
const types = {'.js':'text/javascript','.html':'text/html','.otf':'font/otf','.mp3':'audio/mpeg'};
const srv = http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));
  if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
  r.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8799);
// use the Chrome (or Edge) already installed on this PC - nothing to download
const L = process.env.LOCALAPPDATA || '', PF = process.env['ProgramFiles'] || 'C:\\Program Files', PF86 = process.env['ProgramFiles(x86)'] || 'C:\\Program Files (x86)';
const candidates = [ `${PF}\\Google\\Chrome\\Application\\chrome.exe`, `${PF86}\\Google\\Chrome\\Application\\chrome.exe`, `${L}\\Google\\Chrome\\Application\\chrome.exe`,
  `${PF86}\\Microsoft\\Edge\\Application\\msedge.exe`, `${PF}\\Microsoft\\Edge\\Application\\msedge.exe` ];
const exe = process.env.CHROME || candidates.find(p => fs.existsSync(p));
if (!exe) { console.log('Could not find Chrome or Edge. Tell Claude where chrome.exe is.'); process.exit(1); }
console.log('Browser:', exe);
const WORKERS = Math.max(1, +(process.env.WORKERS || Math.min(10, Math.max(2, Math.floor(os.cpus().length / 2)))));
console.log(`CPU threads: ${os.cpus().length}`);
const pages = [], browsers = [];
const ARGS = [...(process.platform === 'linux' ? ['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'] : ['--use-angle=d3d11']), '--enable-gpu', '--ignore-gpu-blocklist', '--enable-webgl', '--disable-gpu-sandbox', '--no-first-run', '--force_high_performance_gpu', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'];
console.log(`Starting ${WORKERS} render browsers...`);
for (let w = 0; w < WORKERS; w++) {
  // one browser per worker: every page is the active page, so screenshots never stall
  const br = await puppeteer.launch({ executablePath: exe, headless: true, args: ARGS, protocolTimeout: 300000 });
  browsers.push(br);
  const pg = (await br.pages())[0] || await br.newPage();
  await pg.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  pg.on('pageerror', e => { console.log('PAGE ERROR:', e.message); process.exit(1); });
  await pg.goto('http://localhost:8799/film.html');
  await pg.waitForFunction('window.__ready', { timeout: 120000 });
  pages.push(pg);
}
const gpu = await pages[0].evaluate(() => { const gl=document.createElement('canvas').getContext('webgl'); const d=gl&&gl.getExtension('WEBGL_debug_renderer_info'); return d?gl.getParameter(d.UNMASKED_RENDERER_WEBGL):'unknown'; });
console.log('\nGPU in use:', gpu, ` | ${WORKERS} frames in parallel`);
if (/swiftshader|llvmpipe|software/i.test(gpu)) console.log('!! WARNING: this is the software renderer, not your graphics card. It will work but slowly. See README.\n');
const N = Math.min(+(process.env.MAXFRAMES || 1e9), Math.round(await pages[0].evaluate('window.DUR') * 30));
fs.mkdirSync('frames', { recursive: true });
const todo = [];
for (let i = 0; i < N; i++) { const f = `frames/f_${String(i).padStart(5,'0')}.png`; if (!(fs.existsSync(f) && fs.statSync(f).size > 10000)) todo.push(i); }
console.log(`${N - todo.length} frames already done, ${todo.length} to render`);
const t0 = Date.now(); let done = 0, next = 0;
async function worker(pg) {
  while (next < todo.length) {
    const i = todo[next++];
    for (let attempt = 1; ; attempt++) {
      try {
        await pg.evaluate(t => window.setTime(t), i / 30);
        await pg.screenshot({ path: `frames/f_${String(i).padStart(5,'0')}.png`, optimizeForSpeed: true });
        break;
      } catch (e) { if (attempt >= 3) throw e; console.log(`\nframe ${i}: retry ${attempt} (${e.message.slice(0,60)})`); await pg.bringToFront(); }
    }
    done++;
    if (done === 1) console.log('first frame done, rendering...');
    if (done % 10 === 0) { const s=(Date.now()-t0)/1000/done; process.stdout.write(`\rframe ${done}/${todo.length}  ~${Math.max(0,Math.round(s*(todo.length-done)/60))} min left   `); }
  }
}
await Promise.all(pages.map(worker));
await Promise.all(browsers.map(b => b.close())); srv.close();
console.log('\nAll frames done. Encoding video...');
const r = spawnSync('ffmpeg', ['-y','-framerate','30','-i','frames/f_%05d.png','-i','audio_master.m4a','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p',
  '-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','bugha_v2.mp4'], { stdio: 'inherit' });
if (r.error) { console.log('\nffmpeg not found. Install it (see README), then run RENDER.bat again: frames are kept, it only encodes.'); process.exit(1); }
console.log('\nDONE -> bugha_v2.mp4');
