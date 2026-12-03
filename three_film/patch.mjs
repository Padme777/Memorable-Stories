// node preview.mjs 1.0 38.8 52.8   -> preview_<t>.png  (a few stills, no full render)
import puppeteer from 'puppeteer-core';import http from 'http';import fs from 'fs';import path from 'path';
const root=process.cwd();const types={'.js':'text/javascript','.html':'text/html','.otf':'font/otf','.mp3':'audio/mpeg'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8767);
const b=await puppeteer.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-background-networking','--disable-component-update','--no-first-run']});
const pg=await b.newPage();await pg.setViewport({width:1080,height:1920});
pg.on('pageerror',e=>{console.log('PAGEERR',e.message);process.exit(1)});
await pg.goto('http://localhost:8767/film.html');await pg.waitForFunction('window.__ready',{timeout:90000});
const [A0,B0]=process.argv.slice(2).map(Number);fs.mkdirSync('patch',{recursive:true});for(let i=A0;i<=B0;i++){await pg.evaluate(t=>window.setTime(t),i/30);await pg.screenshot({path:`patch/f_${String(i).padStart(5,'0')}.png`})}console.log("done",A0,B0)
await b.close();srv.close();
