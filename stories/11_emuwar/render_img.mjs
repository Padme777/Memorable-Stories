import puppeteer from 'puppeteer-core';import http from 'http';import fs from 'fs';import path from 'path';import {spawn} from 'child_process';
const root=process.cwd();const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200);fs.createReadStream(f).pipe(r)}).listen(8769);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const pg=await b.newPage();await pg.setViewport({width:1080,height:1920});
pg.on('pageerror',e=>{console.log('PAGEERR',e.message);process.exit(1)});
await pg.goto('http://localhost:8769/film_img.html');await pg.waitForFunction('window.__ready');
const DUR=await pg.evaluate('window.DUR'),NF=Math.round(DUR*30);
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','video_img.mp4'],{stdio:['pipe','inherit','inherit']});
for(let f=0;f<NF;f++){await pg.evaluate(t=>window.setTime(t),f/30);const buf=await pg.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(f%300==0)console.log('frame',f,'/',NF)}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();srv.close();console.log('done')
