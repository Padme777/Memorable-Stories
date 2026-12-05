// Emu War v4 shots (everything except the hook and the chase, which live in film4.html). Each shot: (g, lt, t, dur, H) where H = helpers.
import * as R from './rig4.js';
const {W,H:HH,clamp,lerp,ss,seg,ease,back,rnd,INK,CREAM,RED,SKIN,txt,glow,lin,rad,inkStroke,emu,emuFront,truck,lewis,soldier,sky,land,wheat,fgWheat,dust,dustCloud,speedLines}=R;
const H=HH;
const FARMER={coat:'#c9bc98',coatL:'#e0d4b2',coatD:'#9e916f',hat:'straw'},CIVVY={coat:'#4a4038',coatL:'#665a50',coatD:'#2e2722',hat:'cap'};
const ball=(d,v0,gr)=>Math.max(0,v0*d-gr*d*d/2); // ballistic height
export function makeShots(X){const {wt,cam,stamp,blinkAt,scoreboard,bigNum}=X;
// ------------------------------------------------ 2: "with machine guns" - low hero angle, gun slides into the foreground on its bipod
function S_guns(g,lt,t,dur){sky(g,t,{hz:1240,suny:820,sunx:540});land(g,t,{hz:1240,scrub:false});
 const z=1+X.punch(t,[wt(8)],.06);g.save();cam(g,z*1.04,540,1300,0,t,-.03);
 soldier(g,240,1600,98,{who:'lanky',expr:'sad',blink:blinkAt(t,3),seed:1},t);soldier(g,840,1600,98,{who:'kid',expr:'serious',blink:blinkAt(t,4),seed:2},t);soldier(g,540,1640,108,{who:'major',expr:'serious',arms:'hips',blink:blinkAt(t,5),seed:3},t);g.restore();
 const k=ease(seg(lt,0,.35));lewis(g,lerp(W+200,120,k),1790,900,-.06);dustCloud(g,lerp(W+200,500,k),1840,90,t,4,.5*k)}
// ------------------------------------------------ 3: "and the birds won" - emu on a rock, scoreboard flips; emu lifts its head proudly on the flip
function S_won(g,lt,t,dur){sky(g,t,{hz:1150,suny:700});land(g,t,{hz:1150});wheat(g,t,1220);
 const f=wt(12),pr=ease(seg(t,f-.05,f+.25));g.save();cam(g,1.06+lt*.03,540,1300,0,t);
 g.beginPath();g.moveTo(330,1500);g.quadraticCurveTo(360,1380,520,1370);g.quadraticCurveTo(700,1380,740,1500);g.closePath();g.fillStyle=lin(g,0,1370,0,1500,[[0,'#c0603a'],[1,'#7e3418']]);g.fill();inkStroke(g,6);
 emu(g,530,1390-pr*10,300,{brow:'smug',lid:.45,seed:7,look:pr},t);g.restore();scoreboard(g,W/2,1640,1.0,0,1,t,f)}
// ------------------------------------------------ 4: "20,000 giant emus" - stampede rows (depth), dust, counter
function S_army(g,lt,t,dur){const camX=lt*500;sky(g,t,{hz:1000,suny:560,camX});land(g,t,{hz:1000,camX,scrub:false});
 g.save();cam(g,1+lt*.05,540,1400,3,t);
 for(let row=0;row<5;row++){const n=4+row,sc=70+row*45,y=1060+row*170,sp=200+row*110,gap=W/n*1.25;
  for(let i=-1;i<=n;i++){const x=((i*gap+lt*sp+row*137+(i%2)*40)%(W*1.25))-120;emu(g,x,y,sc,{run:t*(16+row)+i*1.3+row,seed:row*20+i},t)}
  if(row%2)dustCloud(g,(lt*sp)%W,y-6,60+row*10,t,row,.4)}
 g.restore();bigNum(g,(Math.round(ease(seg(t,wt(13),wt(16)))*20000)).toLocaleString('en-US'),620,wt(13),t)}
// ------------------------------------------------ 5: "eating all the wheat" - two emus peck; grains fly only when a beak hits the ground
function S_eat(g,lt,t,dur){sky(g,t,{hz:1080,suny:640,sunx:300});land(g,t,{hz:1080});
 g.beginPath();g.rect(120,1010,90,60);g.fillStyle='#8a5a34';g.fill();inkStroke(g,3);g.beginPath();g.moveTo(108,1012);g.lineTo(165,975);g.lineTo(222,1012);g.closePath();g.fillStyle='#6a3a24';g.fill();inkStroke(g,3);
 wheat(g,t,1180);g.save();cam(g,1.1+lt*.04,560,1400,0,t);
 const pk=[t*4.2,t*3.6+1.3];const P=pk.map(p=>Math.pow(Math.max(0,Math.sin(p)),1.5));
 emu(g,380,1640,300,{peck:P[0],seed:11,blink:blinkAt(t,8)},t);emu(g,800,1560,250,{peck:P[1],dir:-1,seed:12},t);
 // grains: spawned at each peck impact (peak of sin), thrown up and falling with gravity
 for(const [k,px,py,sp] of [[0,380+104*3,1640-24*3,4.2],[1,800-104*2.5,1560-24*2.5,3.6]]){const ph=k?1.3:0;const hitT=(n)=>((n+.5)*Math.PI-ph)/sp;const n0=Math.floor((t*sp+ph)/Math.PI-.5);
  for(let n=n0-1;n<=n0;n++){const ti=hitT(n),d=t-ti;if(d<0||d>1.1)continue;const Rr=rnd(n*7+k*99);for(let j=0;j<7;j++){const vx=(Rr()-.5)*420,vy=380+Rr()*300;const gx=px+vx*d,gy=py-(vy*d-1400*d*d/2);if(gy>py+60)continue;g.save();g.translate(gx,gy);g.rotate(d*9+j);g.beginPath();g.ellipse(0,0,6,13,0,0,7);g.fillStyle='#f3cd62';g.fill();g.restore()}}}
 g.restore();fgWheat(g,t)}
// ------------------------------------------------ 6: farmer raises his fist and slams the table; cups jump (gravity)
function S_farmer(g,lt,t,dur){const slam=wt(28);
 g.fillStyle=lin(g,0,0,0,H,[[0,'#6e4c30'],[1,'#3a2416']]);g.fillRect(0,0,W,H);for(let i=0;i<9;i++){g.beginPath();g.moveTo(i*130,0);g.lineTo(i*130,H);inkStroke(g,3,'rgba(30,15,5,.35)')}
 // window: field outside with emus pecking
 g.save();g.beginPath();g.rect(600,560,400,460);g.clip();sky(g,t,{hz:820,suny:640,sunx:900});g.fillStyle='#e3b64a';g.fillRect(600,820,400,200);emu(g,720,980,150,{peck:Math.pow(Math.max(0,Math.sin(t*4)),1.5),seed:3},t);emu(g,900,950,120,{peck:Math.pow(Math.max(0,Math.sin(t*3.4+1)),1.5),dir:-1,seed:4},t);g.restore();
 g.beginPath();g.rect(600,560,400,460);inkStroke(g,16,'#4a2c18');g.beginPath();g.moveTo(800,560);g.lineTo(800,1020);g.moveTo(600,790);g.lineTo(1000,790);inkStroke(g,10,'#4a2c18');
 const hit=t>=slam?Math.exp(-(t-slam)*7):0;g.save();cam(g,1.06+hit*.05,W/2,1300,hit*14,t);
 const raise=t<slam?ss(seg(t,slam-.5,slam-.12)):0,down=t>=slam;
 const arms=down?{l:[.15,.15],r:[.75,1.1]}:{l:[.15,.15],r:[lerp(.2,2.6,raise),lerp(.2,.4,raise)]};
 soldier(g,380,1760,200,{who:'major',outfit:FARMER,expr:'serious',arms,seed:4},t);
 // medals on the shirt (jump on the slam)
 for(let i=0;i<3;i++){const j=t>=slam?ball(t-slam,160,2000):0;const mx=380+(-30+i*28)*2,my=1760-400+(i%2)*6-j;g.beginPath();g.moveTo(mx,my-22);g.lineTo(mx,my);inkStroke(g,7,['#3a6ad6',RED,'#3a6ad6'][i]);g.beginPath();g.arc(mx,my+6,9,0,7);g.fillStyle='#ffcf3a';g.fill();inkStroke(g,2.5)}
 g.beginPath();g.rect(-40,1560,W+80,70);g.fillStyle=lin(g,0,1560,0,1630,[[0,'#9a6034'],[1,'#5e3a1e']]);g.fill();inkStroke(g,8);g.fillStyle='#4a2c18';g.fillRect(60,1630,40,400);g.fillRect(W-100,1630,40,400);
 for(const [cx,v] of [[700,300],[860,420],[180,260]]){const j=t>=slam?ball(t-slam,v,2600):0,r=t>=slam?(t-slam)*v*.004:0;g.save();g.translate(cx,1560-j);g.rotate(Math.sin(r*6)*.3*(j>0?1:0));g.beginPath();g.moveTo(-26,0);g.lineTo(-22,-60);g.lineTo(22,-60);g.lineTo(26,0);g.closePath();g.fillStyle=lin(g,-26,0,26,0,[[0,'#cfc9bd'],[.5,'#f4f0e6'],[1,'#b9b2a4']]);g.fill();inkStroke(g,4);g.beginPath();g.arc(30,-32,14,-1.4,1.4);inkStroke(g,5);g.restore()}
 g.restore();if(t>=slam)dustCloud(g,560,1560,60,t,6,1-seg(t,slam,slam+.8))}
// ------------------------------------------------ 7: telegram types itself out, the key taps, SEND THE GUNS stamp
function S_send(g,lt,t,dur){g.fillStyle=lin(g,0,0,0,H,[[0,'#3a2416'],[1,'#22140b']]);g.fillRect(0,0,W,H);glow(g,180,600,700,'rgba(255,200,120,.35)');
 g.save();cam(g,1.04+lt*.04,540,1180,0,t,-.05);
 g.save();g.translate(540,1200);g.rotate(-.04);g.fillStyle='rgba(0,0,0,.35)';g.fillRect(-400,-330,820,700);g.beginPath();g.rect(-420,-350,820,700);g.fillStyle=lin(g,0,-350,0,350,[[0,'#f3e6c4'],[1,'#e2d0a2']]);g.fill();inkStroke(g,6);
 txt(g,'TELEGRAM',0,-270,70,'#3a2414');g.beginPath();g.moveTo(-360,-220);g.lineTo(360,-220);inkStroke(g,4,'#3a2414');
 const lines=['TO: THE ARMY','EMUS EATING','ALL OUR WHEAT','STOP'];const chars=Math.floor(seg(t,wt(33),wt(36))*40);let c=0;
 lines.forEach((L,i)=>{const n=clamp(chars-c,0,L.length);c+=L.length;g.font='900 54px MSD';g.textAlign='left';g.fillStyle='#3a2414';g.fillText(L.slice(0,n),-330,-140+i*80)});
 g.restore();
 // telegraph key: the lever taps while text types
 const tap=t<wt(36)&&Math.sin(t*38)>0?1:0;g.save();g.translate(860,1700);g.beginPath();g.rect(-120,-20,240,40);g.fillStyle='#5a3a22';g.fill();inkStroke(g,5);g.rotate(-tap*.06);g.beginPath();g.rect(-90,-50,180,16);g.fillStyle='#d6b25a';g.fill();inkStroke(g,4);g.beginPath();g.arc(90,-46,22,0,7);g.fillStyle='#2a2420';g.fill();inkStroke(g,4);g.restore();
 g.restore();stamp(g,'SEND THE GUNS',W/2,1420,92,wt(36),t,RED,-.08)}
// ------------------------------------------------ 8: the squad salutes one by one; camera tilts down to reveal the 2 guns
function S_squad(g,lt,t,dur){sky(g,t,{hz:1150,suny:700});land(g,t,{hz:1150});
 const tilt=ss(seg(t,wt(45)-.1,wt(45)+.35));g.save();cam(g,1.08,540,lerp(1360,1560,tilt),0,t);
 const t3=wt(43);[['lanky',250,2],['major',540,3],['kid',830,4]].forEach(([w,x,sd],i)=>{const k=ss(seg(t,t3+i*.12,t3+i*.12+.22));soldier(g,x,1640,w==='major'?125:115,{who:w,expr:'serious',arms:{l:[.15,.15],r:[lerp(.15,2.3,k),lerp(.15,2.5,k)]},blink:blinkAt(t,sd),seed:sd},t)});
 lewis(g,200,1790,380,0);lewis(g,620,1810,380,0);g.restore()}
// ------------------------------------------------ 9: newsreel cameraman cranks his camera; the kid poses
function S_cam(g,lt,t,dur){sky(g,t,{hz:1180,suny:760});land(g,t,{hz:1180});wheat(g,t,1260);
 g.save();cam(g,1.12-lt*.04,540,1400,0,t);
 soldier(g,300,1700,120,{who:'lanky',outfit:CIVVY,expr:'happy',arms:{l:[.4,1.3],r:[.6,1.1+Math.sin(t*12)*.25]},seed:6},t);
 // camera on tripod with spinning reels + crank
 g.save();g.translate(520,1500);for(const a of [-.3,0,.3]){g.beginPath();g.moveTo(0,0);g.lineTo(Math.sin(a)*120,200);inkStroke(g,8,'#5a3a22')}
 g.beginPath();g.roundRect(-70,-90,150,90,8);g.fillStyle=lin(g,0,-90,0,0,[[0,'#7a5232'],[1,'#4a2e1a']]);g.fill();inkStroke(g,5);g.beginPath();g.arc(100,-46,22,0,7);g.fillStyle='#22201e';g.fill();inkStroke(g,4);
 for(const cx of [-40,30]){g.save();g.translate(cx,-120);g.beginPath();g.arc(0,0,38,0,7);g.fillStyle='#2e2a26';g.fill();inkStroke(g,4);g.rotate(t*7);for(let k=0;k<3;k++){g.rotate(2.09);g.beginPath();g.moveTo(0,0);g.lineTo(30,0);inkStroke(g,4,'#8a8278')}g.restore()}
 g.restore();soldier(g,800,1700,118,{who:'kid',expr:'happy',arms:'salute',blink:blinkAt(t,7),seed:7},t);g.restore();fgWheat(g,t)}
// ------------------------------------------------ 10: DAY 1 - the flock looks at the soldiers, turns and runs; soldiers' jaws drop
function S_day1(g,lt,t,dur){sky(g,t,{hz:1050,suny:620,sunx:820});land(g,t,{hz:1050});
 const see=wt(61),run=wt(66)-.25;g.save();cam(g,1.04+lt*.04,540,1350,t>run?3:0,t);
 const Rr=rnd(3);for(let i=0;i<10;i++){const row=Math.floor(i/5),x=140+(i%5)*190+Rr()*40+row*90,y=1120+row*110,sc=80+row*30;const r=t>=run,dx=r?(t-run)*(700+Rr()*500):0;
  emu(g,x+dx,y,sc,{dir:1,run:r?t*18+i:null,look:t>=see&&!r?-1:0,brow:t>=see?'angry':'calm',seed:30+i,blink:blinkAt(t,30+i)},t);if(r)dustCloud(g,x+dx-sc*.5,y-4,sc*.35,t,i,.6)}
 const shock=t>=wt(66);soldier(g,260,1960,120,{who:'kid',expr:shock?'shock':'serious',seed:8},t);soldier(g,600,1980,128,{who:'lanky',expr:shock?'shock':'sad',seed:9},t);g.restore();
 stamp(g,'DAY 1',W/2,640,150,wt(57),t,INK,-.06)}
// ------------------------------------------------ 11: hiding behind a bush by the water hole; heads slowly rise to peek
function S_hide(g,lt,t,dur){sky(g,t,{hz:1100,sky0:'#e98a40',suny:700});land(g,t,{hz:1100});
 g.save();cam(g,1.1+lt*.04,540,1450,0,t);g.beginPath();g.ellipse(820,1180,240,46,0,0,7);g.fillStyle=lin(g,0,1140,0,1220,[[0,'#7fc6e6'],[1,'#3d8ab0']]);g.fill();inkStroke(g,5);
 const up=ss(seg(lt,.15,.8))*50;[['lanky',260,10],['major',500,11],['kid',740,12]].forEach(([w,x,sd],i)=>soldier(g,x,1900-up+i*8,115,{who:w,expr:'serious',look:1,blink:blinkAt(t,sd),seed:sd},t));
 const Rr=rnd(14);for(let i=0;i<16;i++){const x=40+i*68,y=1660+(i%3)*18+Math.sin(t*1.5+i)*3,r=95+Rr()*30;g.beginPath();g.arc(x,y,r,0,7);g.fillStyle=lin(g,0,y-r,0,y+r,[[0,i%2?'#6f9a3a':'#5a8430'],[1,'#2f4f18']]);g.fill();inkStroke(g,6)}
 for(let i=0;i<50;i++){const x=Rr()*W,y=1580+Rr()*300;g.beginPath();g.ellipse(x,y,14,6,Rr()*3,0,7);g.fillStyle=Rr()>.5?'#8cbc4a':'#3e6a20';g.fill()}
 g.restore();if(lt>.5)txt(g,'SHHH...',W/2,640,96,CREAM,'center',12)}
// ------------------------------------------------ 12: a thousand emus walk in from the left (facing right), stop, and drink
function S_drink(g,lt,t,dur){sky(g,t,{hz:950,sky0:'#e98a40',suny:640});land(g,t,{hz:950,scrub:false});
 g.beginPath();g.ellipse(W/2,1430,600,160,0,0,7);g.fillStyle=lin(g,0,1270,0,1590,[[0,'#8bd0ec'],[1,'#3d84ac']]);g.fill();inkStroke(g,7);
 g.save();cam(g,1+lt*.05,540,1300,0,t);
 for(let row=0;row<2;row++){const n=row?3:6,sc=row?210:110,gap=W/n;for(let i=0;i<n;i++){const arrive=row*.15+i*.07,w=1-ease(seg(lt,arrive,arrive+.85)),tx=i*gap+gap*.3,y=row?1640:1300;
  emu(g,tx-w*800,y,sc,{dir:1,run:w>.02?t*9+i:null,peck:w<=.02?.75+.25*Math.sin(t*3+i):0,seed:50+row*10+i},t)}}
 g.restore();const Rr=rnd(21);for(let i=0;i<8;i++){const x=i<4?-20+i*50:W+20-(i-4)*50,y=1900+Math.sin(t+i)*4;g.save();g.translate(x,y);g.rotate(i<4?-.6:.6);g.beginPath();g.ellipse(0,-120,34,140,0,0,7);g.fillStyle=i%2?'#4f7a2a':'#3a6020';g.fill();inkStroke(g,5);g.restore()}
 X.bigNum(g,'1,000',640,wt(77),t)}
// ------------------------------------------------ 13+14: perfect shot... open fire (recoil, shells fall) ... JAMMED (steam), emus look up
function S_fire(g,lt,t,dur){sky(g,t,{hz:1150,suny:760,sunx:300});land(g,t,{hz:1150});
 const fire=wt(88),jam=wt(92),firing=t>=fire&&t<wt(91)+.15;const recoil=firing?Math.max(0,Math.sin(t*70))*10:0;
 const push=seg(t,wt(84),fire);g.save();cam(g,1.12+push*.18,560,1450,firing?7:0,t);
 for(let i=0;i<8;i++)emu(g,120+i*70,1190,60,{peck:t<jam?.7+.3*Math.sin(t*3+i):0,look:t>=jam+.2?1:0,seed:70+i},t);
 soldier(g,760,1900,150,{who:'kid',expr:t>=jam?'shock':'sweat',arms:'hold',blink:t<fire?blinkAt(t,13):0,seed:13},t);
 g.save();g.translate(720+recoil,1560);g.scale(-1,1);lewis(g,0,0,640,.03,{steam:t>=jam?seg(t,jam,jam+1.2):null});g.restore();
 if(firing&&Math.sin(t*70)>.3){g.save();g.translate(720+recoil-640,1560-18);g.beginPath();for(let k=0;k<8;k++){const a=k/8*6.28,r=k%2?18:46;g.lineTo(Math.cos(a)*r,Math.sin(a)*r)}g.closePath();g.fillStyle='#ffe27a';g.fill();g.restore()}
 // spent shells: ejected while firing, arc down with gravity, bounce once
 if(t>=fire){for(let n=0;n<Math.floor((Math.min(t,wt(91))-fire)*12);n++){const ts=fire+n/12,d=t-ts;const x=650+d*220+(n%3)*10,y0=1520;let y=y0-(260*d-1800*d*d/2);const land=1700;if(y>land){y=land-Math.abs(Math.sin(d*12))*12*Math.exp(-d*3)}g.save();g.translate(x,y);g.rotate(d*14);g.beginPath();g.roundRect(-5,-11,10,22,3);g.fillStyle='#d8a43a';g.fill();inkStroke(g,2);g.restore()}}
 g.restore();if(firing)txt(g,'RAT-TAT-TAT',W/2,640,110,'#ffe066','center',14);if(t>=jam){stamp(g,'JAMMED',W/2,640,140,jam,t,RED,-.1);txt(g,'CLICK.',W/2,800,64,CREAM,'center',10)}}
// ------------------------------------------------ 15: new plan - soldiers lift the gun onto the truck, wrench turns, engine starts (exhaust + shake)
function S_truck(g,lt,t,dur){sky(g,t,{hz:1150,suny:700});land(g,t,{hz:1150});
 const on=wt(97),eng=wt(103);g.save();cam(g,1.18,540,1460,t>eng?3:0,t);
 const k=ease(seg(t,wt(95)-.2,on));truck(g,560,1660,700,t,{bumpY:t>eng?Math.sin(t*40)*2.5:0,driver:true,gun:k>=1});
 if(k<1){const gx=lerp(200,382,k),gy=lerp(1500,1416,k)-Math.sin(k*Math.PI)*60;lewis(g,gx,gy,350,0)}
 soldier(g,lerp(150,250,k),1660,105,{who:'lanky',expr:'serious',arms:k<1?'hold':'down',seed:14},t);
 if(t>=on&&t<eng+.5){const a=Math.sin(t*14)*.6;g.save();g.translate(470,1400);g.rotate(a);g.beginPath();g.roundRect(-10,-110,20,120,8);g.fillStyle='#a8aeb6';g.fill();inkStroke(g,4);g.beginPath();g.arc(0,-112,22,.4,5.9);inkStroke(g,12,'#a8aeb6');g.restore()}
 soldier(g,930,1700,118,{who:'major',expr:'happy',arms:'point',seed:15},t);
 if(t>eng){for(let n=0;n<6;n++){const d=((t-eng)*2+n/6)%1;g.globalAlpha=.6*(1-d);g.beginPath();g.arc(150-d*160,1620-d*60,14+d*40,0,7);g.fillStyle='#6a6058';g.fill()}g.globalAlpha=1}
 g.restore();stamp(g,'NEW PLAN',W/2,640,120,wt(93),t,INK,-.06)}
// ------------------------------------------------ 17: the truck hits an emu (it bounces off, lands, shakes it off) and crashes into a fence
function S_crash(g,lt,t,dur){const camX=Math.min(lt,1.2)*500;sky(g,t,{hz:1100,suny:700,camX});land(g,t,{hz:1100,camX});
 const hit=wt(119)+.15,crash=wt(124);g.save();cam(g,1.2,560,1520,t>=crash?18*Math.exp(-(t-crash)*3):(t>=hit&&t<hit+.3?8:0),t);
 // fence (planks fly on impact)
 for(let i=0;i<7;i++){const fx=720+i*70;let dx=0,dy=0,rot=0;if(t>=crash&&i<3){const d=t-crash;dx=d*(260+i*80);dy=-ball(d,500-i*60,2400);rot=d*(4+i)}g.save();g.translate(fx+dx,1700+dy);g.rotate(rot);g.beginPath();g.rect(-9,-170,18,170);g.fillStyle='#7a5232';g.fill();inkStroke(g,4);g.restore()}
 g.beginPath();g.moveTo(t>=crash?900:700,1580);g.lineTo(W+20,1580);g.moveTo(t>=crash?900:700,1640);g.lineTo(W+20,1640);inkStroke(g,10,'#6a4428');
 const tx=t<crash?lerp(-150,560,seg(t,t-lt,crash)):600,trot=t<crash?0:Math.min(.42,(t-crash)*3);
 truck(g,tx,1720,560,t,{spin:t<crash?18:0,bump:t<crash,rot:trot,driver:true,gun:true,steam:t>=crash?((t-crash)*.8)%1:null});
 // emu: stands in the road, gets bumped -> ballistic arc -> lands -> shakes head
 const ex0=520;let ex=ex0,ey=1730,rot=0,look=-1,dir=-1;if(t>=hit){const d=t-hit,air=ball(d,700,2000),fly=2*700/2000;ex=ex0+Math.min(d,fly)*420;ey=1730-air;rot=d<fly?d*5:0;dir=1;look=0}
 g.save();g.translate(ex,ey);g.rotate(rot*.3);emu(g,0,0,190,{dir,look,brow:t>hit+.9?'smug':'calm',lid:t>hit+.9?.45:0,mouth:t>=hit&&t<hit+.6?.6:0,seed:90},t);g.restore();
 if(t>=hit&&t<hit+1.4){const Rr=rnd(5);for(let j=0;j<10;j++){const d=t-hit,fx=ex0+(Rr()-.5)*300*d,fy=1600-ball(d,300+Rr()*300,900);g.save();g.translate(fx,fy);g.rotate(d*6+j);g.globalAlpha=1-d/1.4;g.beginPath();g.ellipse(0,0,22,7,0,0,7);g.fillStyle='#4a3a2e';g.fill();g.restore()}g.globalAlpha=1}
 if(t>=crash){dustCloud(g,800,1640,130,t,7,1-seg(t,crash,crash+1));const d=t-crash;g.save();g.translate(700+d*380,1700-ball(d,300,1800)*(d<.3?1:0));g.rotate(d*14);g.beginPath();g.arc(0,0,26,0,7);g.fillStyle='#c9b98a';g.fill();inkStroke(g,5);g.restore()}
 g.restore();if(t>=crash)stamp(g,'CRASH',W/2,640,170,crash,t,RED,-.12)}
// ------------------------------------------------ 18: the army gives up: truck leaves with a white flag, emus watch; EMUS 2
function S_retreat(g,lt,t,dur){sky(g,t,{hz:1150,suny:720});land(g,t,{hz:1150});
 const away=ease(seg(lt,.9,dur));g.save();cam(g,1.12,540,1500,0,t);
 truck(g,lerp(620,1250,away),lerp(1600,1450,away),lerp(560,260,away),t,{flag:true,spin:14,driver:true,bump:true});
 for(let i=0;i<4;i++)emu(g,100+i*130,1820+(i%2)*40,200,{dir:1,look:1,brow:i%2?'calm':'smug',lid:i%2?blinkAt(t,i+40):.45,seed:100+i},t);
 g.restore();stamp(g,'RETREAT',W/2,640,130,wt(130),t,INK,-.06);X.scoreboard(g,W/2,1640,.8,0,2,t,wt(133))}
// ------------------------------------------------ 19: here's the thing - night blue, the emu slowly turns to camera
function S_thing(g,lt,t,dur){g.fillStyle=lin(g,0,0,0,H,[[0,'#1a2a4a'],[1,'#070d1c']]);g.fillRect(0,0,W,H);glow(g,800,500,500,'rgba(160,190,255,.25)');
 g.save();cam(g,1+lt*.1,540,1100,0,t);emuFront(g,W/2,1150,85,t,{mouth:0,angry:.2,look:lerp(-1,0,ss(lt/.5)),tilt:lerp(-.2,0,ss(lt/.5))});g.restore()}
// ------------------------------------------------ 20: the major says it; then the blueprint: emu = tank
function S_tank(g,lt,t,dur){const bp=t>=wt(141);
 if(!bp){g.fillStyle=lin(g,0,0,0,H,[[0,'#2a3a5a'],[1,'#141c30']]);g.fillRect(0,0,W,H);g.save();cam(g,1.25+lt*.12,540,1300,0,t);soldier(g,540,1900,190,{who:'major',expr:'talk',arms:'point',seed:16},t);g.restore();return}
 g.fillStyle='#1f4f8f';g.fillRect(0,0,W,H);g.strokeStyle='rgba(255,255,255,.16)';g.lineWidth=2;for(let x=0;x<W;x+=60){g.beginPath();g.moveTo(x,0);g.lineTo(x,H);g.stroke()}for(let y=0;y<H;y+=60){g.beginPath();g.moveTo(0,y);g.lineTo(W,y);g.stroke()}
 X.O2.setTransform(1,0,0,1,0,0);X.O2.clearRect(0,0,W,H);emu(X.O2,470,1640,330,{seed:7},t);X.O2.globalCompositeOperation='source-in';X.O2.fillStyle='#e8f2ff';X.O2.fillRect(0,0,W,H);X.O2.globalCompositeOperation='source-over';g.drawImage(X.off2,0,0);
 const a1=back(seg(t,wt(143),wt(143)+.3)),a2=back(seg(t,wt(144),wt(144)+.3));
 if(a1>0){g.save();g.translate(430,1160);g.scale(a1,a1);g.beginPath();g.roundRect(-120,-70,240,90,30);g.fillStyle='#1f4f8f';g.fill();inkStroke(g,10,'#e8f2ff');g.beginPath();g.roundRect(-400,-50,290,34,10);g.fillStyle='#1f4f8f';g.fill();inkStroke(g,10,'#e8f2ff');g.restore()}
 if(a2>0){g.save();g.translate(470,1660);g.scale(a2,a2);g.beginPath();g.roundRect(-280,-55,560,110,55);g.fillStyle='#1f4f8f';g.fill();inkStroke(g,10,'#e8f2ff');for(let i=0;i<5;i++){g.beginPath();g.arc(-220+i*110,0,38,0,7);inkStroke(g,8,'#e8f2ff')}g.restore()}
 const tl=seg(t,wt(146),wt(146)+.3);g.globalAlpha=tl;txt(g,'ARMOUR: FEATHERS',1040,1400,46,'#e8f2ff','right');txt(g,'TOP SPEED: 50 KM/H',1040,1465,46,'#e8f2ff','right');g.globalAlpha=1;
 stamp(g,'TANK',W/2,620,150,wt(146),t,'#e8f2ff',-.08)}
// ------------------------------------------------ 21: newspaper spins in
function S_paper(g,lt,t,dur){g.fillStyle='#2a1a10';g.fillRect(0,0,W,H);const k=ease(seg(lt,0,.45));g.save();g.translate(W/2,1200);g.rotate((1-k)*6.28*1.5);g.scale(.2+k*.85,.2+k*.85);
 g.beginPath();g.rect(-460,-620,920,1240);g.fillStyle=CREAM;g.fill();inkStroke(g,10);txt(g,'THE DAILY NEWS',0,-540,64,INK);g.beginPath();g.moveTo(-420,-480);g.lineTo(420,-480);inkStroke(g,6);
 const hl=t>=wt(154);txt(g,hl?'MINISTER':'EMU WAR',0,-360,120,INK);txt(g,hl?'FOR THE':'CONTINUES',0,-230,hl?84:96,INK);if(hl)txt(g,'EMU WAR',0,-100,130,RED);
 g.fillStyle='#cdbf9e';for(let i=0;i<9;i++)g.fillRect(-400,40+i*56,i%3===2?420:800,26);
 g.save();g.beginPath();g.rect(80,60,320,460);g.clip();g.fillStyle='#e8dcc0';g.fillRect(80,60,320,460);emu(g,230,500,170,{brow:'smug',lid:.45,seed:7},t);g.restore();g.beginPath();g.rect(80,60,320,460);inkStroke(g,5);
 g.restore()}
// ------------------------------------------------ 22: ROUND 2 - bullets drop into a pile (gravity), 10 bullets = 1 emu
function S_round2(g,lt,t,dur){sky(g,t,{hz:1150,sky0:'#d9622c',suny:740});land(g,t,{hz:1150});
 g.save();cam(g,1.04+lt*.03,540,1400,0,t);
 g.beginPath();g.rect(200,1560,680,170);g.fillStyle=lin(g,0,1560,0,1730,[[0,'#8a5a34'],[1,'#5a3a1e']]);g.fill();inkStroke(g,7);txt(g,'.303',540,1650,60,'#2a1a0c');
 const t0=wt(163),tE=wt(168)+.3;for(let i=0;i<10;i++){const ti=lerp(t0,tE,i/10),d=t-ti;if(d<0)continue;const tx=280+i*58,ty=1560;let y=lerp(900,ty,clamp(d/.35)**2);if(d>.35)y=ty-Math.abs(Math.sin((d-.35)*14))*30*Math.exp(-(d-.35)*6);
  g.save();g.translate(tx,y-50);g.rotate(d<.35?d*8:0);g.beginPath();g.roundRect(-14,-46,28,80,10);g.fillStyle=lin(g,-14,0,14,0,[[0,'#b07a24'],[.5,'#f0c060'],[1,'#a06a1c']]);g.fill();inkStroke(g,4);g.beginPath();g.arc(0,-46,14,Math.PI,0);g.fillStyle='#b0b4ba';g.fill();inkStroke(g,4);g.restore()}
 if(t>=wt(166)){const k=back(seg(t,wt(166),wt(166)+.3));txt(g,'=',540,1340,120*k,CREAM,'center',12);emu(g,780,1420,150,{brow:'smug',lid:.45,seed:7},t)}
 g.restore();stamp(g,'ROUND 2',W/2,640,140,wt(159),t,INK,-.06)}
// ------------------------------------------------ 23: and then they leave, forever - truck to the horizon; two emus watch
function S_leave(g,lt,t,dur){sky(g,t,{hz:1240,sky0:'#c8442c',sky1:'#f08a4a',sky2:'#ffc070',suny:1120,sunx:W/2});land(g,t,{hz:1240,scrub:false});
 const k=ss(seg(lt,0,1.5));truck(g,lerp(W/2,640,k),lerp(1500,1252,k),lerp(520,40,k),t,{flag:true,spin:10});
 emu(g,80,1990,260,{dir:1,look:1,brow:'smug',lid:.45,seed:110},t);emu(g,1000,2000,270,{dir:-1,look:1,seed:111,blink:blinkAt(t,43)},t);
 if(t>=wt(173))stamp(g,'FOREVER',W/2,660,130,wt(173),t,INK,-.06)}
// ------------------------------------------------ 24: the emus are still there today - golden peace
function S_today(g,lt,t,dur){sky(g,t,{hz:1080,sky0:'#f0a040',sky1:'#ffd080',sky2:'#fff0c0',suny:640});land(g,t,{hz:1080});wheat(g,t,1180);
 g.save();cam(g,1.04+lt*.04,540,1450,0,t);emu(g,250,1660,250,{peck:Math.pow(Math.max(0,Math.sin(t*3)),1.5),seed:120},t);emu(g,800,1640,290,{dir:-1,brow:'smug',lid:.45,look:-1,seed:121},t);emu(g,540,1820,220,{peck:Math.pow(Math.max(0,Math.sin(t*2.6+1)),1.5),seed:122},t);g.restore();fgWheat(g,t);
 stamp(g,'TODAY',W/2,640,120,wt(178),t,'#1e9a46',-.06)}
// ------------------------------------------------ 25: a hand pins the medal on the emu
function S_medal(g,lt,t,dur){g.fillStyle=lin(g,0,0,0,H,[[0,'#ffcf7a'],[1,'#e08a3a']]);g.fillRect(0,0,W,H);for(let i=0;i<14;i++){g.save();g.translate(W/2,1100);g.rotate(i/14*6.28+lt*.2);g.fillStyle='rgba(255,255,255,.18)';g.beginPath();g.moveTo(0,0);g.lineTo(-90,-1400);g.lineTo(90,-1400);g.fill();g.restore()}
 const pin=wt(183);g.save();cam(g,1.08+lt*.05,540,1300,0,t);emu(g,480,1820,320,{medal:t>=pin,brow:'smug',lid:.45,seed:7,look:t>pin?1:0},t);
 // medal position follows the rig: body front at (bx+40, by-8) in emu units * 4
 const u=3.2,mx=480+(-4+40)*u,my=1820+(-112-8)*u;const kin=ease(seg(t,pin-.6,pin)),kout=ease(seg(t,pin+.25,pin+.75)),k=kin*(1-kout);
 if(k>0){const hx=lerp(1250,mx+14,k),hy=lerp(1500,my+6,k);g.beginPath();g.moveTo(hx+700,hy+260);g.lineTo(hx+40,hy+10);inkStroke(g,74);g.beginPath();g.moveTo(hx+700,hy+260);g.lineTo(hx+40,hy+10);inkStroke(g,60,'#a48a52');g.beginPath();g.arc(hx+20,hy,38,0,7);g.fillStyle=SKIN;g.fill();inkStroke(g,6);
  if(t<pin){g.beginPath();g.arc(hx-14,hy-6,24,0,7);g.fillStyle='#ffcf3a';g.fill();inkStroke(g,5)}}
 g.restore();if(t>=pin)glow(g,mx,my,170,'rgba(255,255,220,.6)',ss(seg(t,pin,pin+.3))*(1-seg(t,pin+.3,pin+1)))}
return {S_guns,S_won,S_army,S_eat,S_farmer,S_send,S_squad,S_cam,S_day1,S_hide,S_drink,S_fire,S_truck,S_crash,S_retreat,S_thing,S_tank,S_paper,S_round2,S_leave,S_today,S_medal}}
