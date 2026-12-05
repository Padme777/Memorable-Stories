import puppeteer from 'puppeteer-core';import http from 'http';import fs from 'fs';import path from 'path';
const root=process.cwd();const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200);fs.createReadStream(f).pipe(r)}).listen(8768);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const pg=await b.newPage();await pg.setViewport({width:1080,height:1920});
await pg.goto('http://localhost:8768/film.html');await pg.waitForFunction('window.__ready');
const t0=Date.now();for(let f=600;f<630;f++){await pg.evaluate(t=>window.setTime(t),f/30);await pg.screenshot({path:'/tmp/rt.jpg',type:'jpeg',quality:92})}
console.log('s/frame',(Date.now()-t0)/30000);await b.close();srv.close();
