import puppeteer from 'puppeteer-core';import http from 'http';import fs from 'fs';import path from 'path';import {spawn} from 'child_process';
const root=process.cwd();const types={'.js':'text/javascript','.html':'text/html','.otf':'font/otf','.json':'application/json'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8773);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const pg=await b.newPage();await pg.setViewport({width:1080,height:1920});
pg.on('pageerror',e=>{console.log('PAGEERR',e.message);process.exit(1)});
await pg.goto('http://localhost:8773/overlay_hud.html');await pg.waitForFunction('window.__ready');
const out=process.argv[2];const NF=1434;
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','30','-i','-','-c:v','qtrle',out],{stdio:['pipe','inherit','inherit']});
for(let f=0;f<NF;f++){await pg.evaluate(t=>window.setTime(t),f/30);const buf=await pg.screenshot({type:'png',omitBackground:true});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();srv.close();console.log('done')
