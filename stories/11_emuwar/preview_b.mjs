import puppeteer from 'puppeteer-core';import http from 'http';import fs from 'fs';import path from 'path';
const root=process.cwd();const types={'.js':'text/javascript','.html':'text/html','.otf':'font/otf','.json':'application/json'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8771);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const pg=await b.newPage();await pg.setViewport({width:1080,height:1920});
pg.on('pageerror',e=>{console.log('PAGEERR',e.message);process.exit(1)});pg.on('console',m=>{if(m.type()==='error')console.log('CONSOLE',m.text())});
const q=process.env.Q||'';await pg.goto('http://localhost:8771/film_b.html'+q);await pg.waitForFunction('window.__ready',{timeout:60000});
for(const t of process.argv.slice(2)){await pg.evaluate(t=>window.setTime(+t),t);await pg.screenshot({path:`pb_${q?'L':''}${t}.png`});}
await b.close();srv.close();
