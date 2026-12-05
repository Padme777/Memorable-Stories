// Emu War v4 rig: shaded characters, layered world, motion helpers. Loaded by film4.html (ES module).
export const W=1080,H=1920;
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,ss=t=>{t=clamp(t);return t*t*(3-2*t)},seg=(t,a,b)=>clamp((t-a)/(b-a));
export const ease=t=>1-Math.pow(1-clamp(t),3),easeIn=t=>clamp(t)**3,back=t=>{t=clamp(t);const c=1.7;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
export function rnd(seed){let s=Math.floor(seed)%2147483647;if(s<=0)s+=2147483646;return ()=>((s=(s*16807)%2147483647)/2147483647)}
export const INK='#1c130d',CREAM='#f6ead0',RED='#e2302f',SKIN='#f2c299',SKIN_D='#d99a72';
export const KH='#a48a52',KH_L='#c2a86a',KH_D='#7a6438',BELT='#6a4524';
export function lin(g,x0,y0,x1,y1,st){const gr=g.createLinearGradient(x0,y0,x1,y1);st.forEach(([o,c])=>gr.addColorStop(o,c));return gr}
export function rad(g,x,y,r,st){const gr=g.createRadialGradient(x,y,0,x,y,r);st.forEach(([o,c])=>gr.addColorStop(o,c));return gr}
export function inkStroke(g,w,c=INK){g.lineWidth=w;g.strokeStyle=c;g.lineJoin='round';g.lineCap='round';g.stroke()}
export function glow(g,x,y,r,col,a=1){g.save();g.globalAlpha=a;g.fillStyle=rad(g,x,y,r,[[0,col],[1,'rgba(0,0,0,0)']]);g.fillRect(x-r,y-r,r*2,r*2);g.restore()}
export function txt(g,s,x,y,size,col='#fff',align='center',sw=0,sc=INK){g.font=`900 ${size}px MSD`;g.textAlign=align;g.textBaseline='middle';if(sw){g.lineWidth=sw;g.strokeStyle=sc;g.lineJoin='round';g.strokeText(s,x,y)}g.fillStyle=col;g.fillText(s,x,y)}
const bez=(p0,p1,p2,p3,t)=>{const u=1-t;return [u*u*u*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t*t*t*p3[0],u*u*u*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t*t*t*p3[1]]};
// tapered tube along a cubic bezier (necks, limbs). w0->w1 widths. returns sampled points
export function tube(g,p0,p1,p2,p3,w0,w1,fillStyle,outline=INK,ow=3){const N=18,L=[],R=[],P=[];
 for(let i=0;i<=N;i++){const t=i/N,p=bez(p0,p1,p2,p3,t),q=bez(p0,p1,p2,p3,Math.min(1,t+.01)),r=bez(p0,p1,p2,p3,Math.max(0,t-.01));let dx=q[0]-r[0],dy=q[1]-r[1];const l=Math.hypot(dx,dy)||1;dx/=l;dy/=l;const w=lerp(w0,w1,t)/2;L.push([p[0]-dy*w,p[1]+dx*w]);R.push([p[0]+dy*w,p[1]-dx*w]);P.push(p)}
 g.beginPath();g.moveTo(L[0][0],L[0][1]);for(const p of L)g.lineTo(p[0],p[1]);for(let i=R.length-1;i>=0;i--)g.lineTo(R[i][0],R[i][1]);g.closePath();
 if(outline){g.lineWidth=ow;g.strokeStyle=outline;g.lineJoin='round';g.stroke()}g.fillStyle=fillStyle;g.fill();return P}
// two-bone IK: returns joint position; bend=+1/-1 picks the side
export function ik(hx,hy,fx,fy,l1,l2,bend){let dx=fx-hx,dy=fy-hy,d=Math.hypot(dx,dy);d=Math.min(d,l1+l2-.01);const a=Math.atan2(dy,dx),c=clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1),b=Math.acos(c);return [hx+Math.cos(a+bend*b)*l1,hy+Math.sin(a+bend*b)*l1]}

// ============================================================ EMU (side view, facing right)
// o: {run: phase|null, speed, peck:0..1, mouth:0..1, lid:0..1, brow:'angry'|'smug'|'calm', look:-1..1, dir:1|-1, seed, medal}
const FEATH=['#2b211a','#43352a','#5e4a3b','#7a6350'];
export function emu(g,x,y,s,o,t){const u=s/100,d=o.dir||1,seed=o.seed||1;g.save();g.translate(x,y);g.scale(d*u,u);
 const run=o.run!=null,p=o.run||0,bob=run?-Math.abs(Math.sin(p))*8:Math.sin(t*2.2+seed)*1.4,bx=-4,by=-112+bob;
 // cast shadow (sun behind-left) + contact shadow
 g.fillStyle='rgba(60,18,6,.22)';g.beginPath();g.ellipse(-30,2,95,10,0,0,7);g.fill();g.fillStyle='rgba(40,12,4,.35)';g.beginPath();g.ellipse(0,1,52,7,0,0,7);g.fill();
 // ----- legs (far leg darker, drawn first)
 const legs=[[p+Math.PI,-8,'#5a4a3e'],[p,8,'#76624f']];
 for(const [ph,hxo,col] of legs){const hx=hxo-6,hy=by+26;let fx,fy;
  if(run){fx=hx+12+Math.cos(ph)*40;fy=-Math.max(0,Math.sin(ph))*30}else{fx=hx+10+(hxo>0?6:-6);fy=0}
  const [kx,ky]=ik(hx,hy,fx,fy,46,56,1);
  tube(g,[hx,hy],[hx,hy],[kx,ky],[kx,ky],26,15,col,INK,3.5); // feathered drumstick -> ankle
  tube(g,[kx,ky],[kx,ky],[fx,fy],[fx,fy],13,9,col,INK,3.5);
  // toes: curl when lifted
  const lift=run?clamp(-fy/20):0,ta=-lift*.9;g.save();g.translate(fx,fy);g.rotate(ta);
  for(const [ang,len] of [[0,24],[-.5,17],[.45,15]]){g.beginPath();g.moveTo(0,0);g.lineTo(Math.cos(ang)*len,Math.sin(ang)*len*.35+1);inkStroke(g,8);g.beginPath();g.moveTo(0,0);g.lineTo(Math.cos(ang)*len,Math.sin(ang)*len*.35+1);inkStroke(g,4.5,col)}
  g.restore()}
 // ----- body: soft feather cloud (overlapping drooping clumps), gradient volume, rim light
 g.save();g.translate(bx,by);const R=rnd(seed*13+7),sway=run?Math.sin(p*2)*5:Math.sin(t*3+seed)*1.2;
 const clumps=[];for(let i=0;i<26;i++){const a=Math.PI*(1.05+i/25*.95);clumps.push([Math.cos(a)*62-6,Math.sin(a)*-40,22+R()*8])} // top arc
 for(let i=0;i<16;i++){const tt=i/15;clumps.push([lerp(-74,40,tt),lerp(18,8,tt)+Math.sin(tt*Math.PI)*22,20+R()*8,1])} // hanging plumes
 const sil=new Path2D();sil.ellipse(-8,0,70,46,-.05,0,7);
 for(const c of clumps){const hang=c[3]?1:0;sil.moveTo(c[0]+c[2],c[1]);sil.ellipse(c[0]+sway*hang*.6,c[1]+(hang?8:0),c[2]*(hang?.55:.9),c[2]*(hang?1.15:.8),hang?.15:0,0,7)}
 g.save();g.lineWidth=9;g.strokeStyle=INK;g.stroke(sil);g.restore();
 g.fillStyle=lin(g,0,-50,0,50,[[0,'#806856'],[.5,'#54423a'],[1,'#30241c']]);g.fill(sil);
 g.save();g.clip(sil);
 g.fillStyle=rad(g,-20,-30,80,[[0,'rgba(255,220,170,.28)'],[1,'rgba(0,0,0,0)']]);g.fillRect(-90,-70,180,140);
 for(let i=0;i<34;i++){const px=-70+R()*110,py=-34+R()*64,len=12+R()*16,ang=1.9+R()*.6;g.beginPath();g.moveTo(px,py);g.quadraticCurveTo(px+Math.cos(ang)*len*.5+3,py+Math.sin(ang)*len*.5,px+Math.cos(ang)*len+sway*.3,py+Math.sin(ang)*len);inkStroke(g,2.2,i%3?'rgba(40,28,20,.55)':'rgba(140,110,85,.5)')}
 g.globalAlpha=.55;g.lineWidth=7;g.strokeStyle='#ffd9a0';g.beginPath();g.ellipse(-8,4,70,46,-.05,3.5,5.9);g.stroke();
 g.restore();g.restore();
 // ----- neck + head
 const pk=o.peck||0;let hx,hy;
 if(run){hx=84+Math.sin(p*2)*8;hy=by-104+Math.cos(p*2)*4}else{hx=68;hy=by-128+Math.sin(t*1.6+seed)*1.5}
 hx=lerp(hx,104,pk);hy=lerp(hy,-24,pk);
 const n0=[bx+44,by-14],n3=[hx,hy],n1=[bx+62,by-44+pk*20],n2=[hx-(1-pk)*14+pk*6,hy+44*(1-pk)+pk*-28];
 const P=tube(g,n0,n1,n2,n3,36,16,lin(g,0,hy,0,by,[[0,'#9fb6d2'],[1,'#6c84a3']]),INK,4.5);
 // fluffy collar where neck meets body
 for(let i=0;i<9;i++){const q=P[2+Math.floor(i/3)];g.beginPath();g.moveTo(q[0]-6,q[1]);g.lineTo(q[0]-14+i%3*6,q[1]+12);inkStroke(g,3.5,FEATH[1])}
 const tg=Math.atan2(P[18][1]-P[15][1],P[18][0]-P[15][0]);
 g.save();g.translate(hx,hy);g.rotate((tg+Math.PI/2)*.55+pk*1.0-.35);
 // crest tuft
 for(let i=0;i<6;i++){const a=-2.3+i*.22;g.beginPath();g.moveTo(-4,-8);g.lineTo(-4+Math.cos(a)*(16+i%2*5),-8+Math.sin(a)*(16+i%2*5));inkStroke(g,3.6,'#2f241c')}
 g.scale(1.25,1.25);g.beginPath();g.ellipse(0,0,18,14.5,0,0,7);inkStroke(g,4.5);g.fillStyle=rad(g,-4,-6,22,[[0,'#6b5443'],[1,'#3d2f25']]);g.fill();
 g.beginPath();g.ellipse(5,-1,11,9,0,0,7);g.fillStyle='#9cb4d0';g.fill(); // blue face skin
 // beak: lower jaw opens around the hinge
 const mo=(o.mouth||0)*.55;g.save();g.translate(12,3);g.rotate(mo);g.beginPath();g.moveTo(0,-1);g.quadraticCurveTo(14,4,26,2);g.lineTo(0,6);g.closePath();inkStroke(g,3.5);g.fillStyle='#3a302a';g.fill();g.restore();
 if(mo>.05){g.beginPath();g.moveTo(12,2);g.lineTo(36,0);g.lineTo(12+Math.cos(mo)*26,3+Math.sin(mo)*26);g.closePath();g.fillStyle='#7a1f25';g.fill()}
 g.beginPath();g.moveTo(10,-5);g.quadraticCurveTo(26,-5,36,0);g.quadraticCurveTo(26,3,10,3);g.closePath();inkStroke(g,3.5);g.fillStyle=lin(g,0,-5,0,3,[[0,'#5a4d44'],[1,'#2c241f']]);g.fill();
 // eye with lid + brow
 const ex=6,ey=-3,lid=clamp(o.lid||0);g.beginPath();g.ellipse(ex,ey,7.5,7,0,0,7);g.fillStyle='#fff';g.fill();inkStroke(g,2.4);
 const lk=(o.look||0)*1.8;g.beginPath();g.arc(ex+1.5+lk,ey,4.6,0,7);g.fillStyle=rad(g,ex+lk,ey-1,5,[[0,'#ffc15a'],[1,'#c9561a']]);g.fill();
 g.beginPath();g.arc(ex+1.8+lk,ey,2.1,0,7);g.fillStyle=INK;g.fill();g.beginPath();g.arc(ex+.4+lk,ey-1.8,1.1,0,7);g.fillStyle='#fff';g.fill();
 if(lid>0){g.save();g.beginPath();g.ellipse(ex,ey,7.5,7,0,0,7);g.clip();g.fillStyle='#4a3a2e';g.fillRect(ex-9,ey-8,18,15*lid);g.restore();g.beginPath();g.moveTo(ex-7.5,ey-7+14*lid);g.lineTo(ex+7.5,ey-7+14*lid);inkStroke(g,2.2)}
 const br=o.brow||'calm';g.beginPath();if(br==='angry'){g.moveTo(ex-7,ey-12);g.lineTo(ex+9,ey-7)}else if(br==='smug'){g.moveTo(ex-7,ey-10);g.quadraticCurveTo(ex,ey-13,ex+8,ey-10)}else{g.moveTo(ex-6,ey-11);g.lineTo(ex+8,ey-11)}inkStroke(g,3.4);
 g.restore();
 if(o.medal){g.save();g.translate(bx+40,by-8);g.beginPath();g.moveTo(-6,-26);g.lineTo(0,0);g.lineTo(6,-26);inkStroke(g,7,RED);g.beginPath();g.arc(0,6,10,0,7);g.fillStyle=rad(g,-3,3,12,[[0,'#fff3b0'],[1,'#e0a020']]);g.fill();inkStroke(g,2.5);g.restore()}
 g.restore()}

// ============================================================ EMU front face (hook / ending): big, charging, with body + wheat
export function emuFront(g,cx,cy,s,t,o={}){const u=s/100;g.save();g.translate(cx,cy);g.scale(u,u);
 const bob=o.run?Math.abs(Math.sin(t*o.run))*-16:0,sway=o.run?Math.sin(t*o.run*.5)*.05:0;g.translate(0,bob);g.rotate(sway);
 const R=rnd(9);
 // body: big shaggy mass behind the neck base
 g.beginPath();for(let i=0;i<=48;i++){const a=Math.PI+i/48*Math.PI,r=330+(i%2?30:0)+R()*14;g.lineTo(Math.cos(a)*r,330+Math.sin(a)*r*.5)}for(let i=0;i<=24;i++){const x=300-i*25;g.lineTo(x,560+(i%2?40:0))}g.closePath();
 g.fillStyle=lin(g,0,240,0,600,[[0,'#6a5241'],[.6,'#3e2f24'],[1,'#22180f']]);g.fill();inkStroke(g,9);
 for(let i=0;i<120;i++){const x=(R()-.5)*600,y=190+R()*330;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+6,y+20,x+(R()-.5)*14,y+36+R()*24);inkStroke(g,4+R()*2,FEATH[i%4])}
 // neck: thick, tapering up, blue-grey with shading + fuzz at the base
 g.beginPath();g.moveTo(-125,230);g.bezierCurveTo(-100,140,-86,60,-80,-10);g.lineTo(80,-10);g.bezierCurveTo(86,60,100,140,125,230);g.closePath();
 g.fillStyle=lin(g,-120,0,120,0,[[0,'#5e7696'],[.45,'#a8bfdb'],[1,'#5e7696']]);g.fill();inkStroke(g,8);
 for(let i=0;i<30;i++){const y=150+R()*90,x=(R()-.5)*200;g.beginPath();g.moveTo(x,y);g.lineTo(x+(R()-.5)*22,y+30);inkStroke(g,5,'#3a2d23')}
 // head: big round, crest, feather texture
 g.save();g.translate(0,-120);g.rotate(o.tilt||0);
 for(let i=0;i<11;i++){const a=-Math.PI/2+(i-5)*.17;g.beginPath();g.moveTo(Math.cos(a)*80,Math.sin(a)*120);g.lineTo(Math.cos(a)*(130+i%2*26),Math.sin(a)*(170+i%2*26));inkStroke(g,9,'#2f241c')}
 g.beginPath();g.ellipse(0,0,150,150,0,0,7);g.fillStyle=rad(g,-40,-60,200,[[0,'#7a6150'],[1,'#33271e']]);g.fill();inkStroke(g,8);
 for(let i=0;i<70;i++){const a=R()*6.28,r=80+R()*65;const x=Math.cos(a)*r,y=Math.sin(a)*r;g.beginPath();g.moveTo(x,y);g.lineTo(x*1.07,y*1.07+8);inkStroke(g,4,'#2b2018')}
 const lid=clamp(o.lid||0),lk=o.look||0,angry=o.angry??1;
 for(const sx of [-1,1]){g.beginPath();g.ellipse(sx*66,-18,60,54,sx*.2,0,7);g.fillStyle='#a2b9d4';g.fill();inkStroke(g,4,'#4e6480');
  g.beginPath();g.ellipse(sx*66,-18,40,40,0,0,7);g.fillStyle='#fff';g.fill();inkStroke(g,6);
  g.beginPath();g.arc(sx*62+lk*10,-14,26,0,7);g.fillStyle=rad(g,sx*62+lk*10-6,-20,28,[[0,'#ffc865'],[.7,'#e57a24'],[1,'#a8400f']]);g.fill();inkStroke(g,2.5);
  g.beginPath();g.arc(sx*62+lk*10,-14,12,0,7);g.fillStyle=INK;g.fill();g.beginPath();g.arc(sx*62+lk*10-8,-24,6,0,7);g.fillStyle='#fff';g.fill();
  if(lid>0){g.save();g.beginPath();g.ellipse(sx*66,-18,40,40,0,0,7);g.clip();g.fillStyle='#4a3a2e';g.fillRect(sx*66-42,-60,84,80*lid);g.restore()}
  g.beginPath();g.moveTo(sx*22,-74+angry*14);g.quadraticCurveTo(sx*70,-96-angry*10,sx*118,-84-angry*24);inkStroke(g,16)}
 // beak pointing at the camera: wide flat upper bill + dropping lower bill
 const mo=o.mouth??.6;
 if(mo>.05){g.beginPath();g.ellipse(0,92+mo*30,58,18+mo*48,0,0,7);g.fillStyle='#6e1a22';g.fill();g.beginPath();g.ellipse(0,110+mo*52,30,8+mo*14,0,0,Math.PI);g.fillStyle='#c95666';g.fill()}
 g.beginPath();g.moveTo(-62,96+mo*16);g.quadraticCurveTo(0,116+mo*96,62,96+mo*16);g.quadraticCurveTo(0,104+mo*80,-62,96+mo*16);g.fillStyle='#3a302a';g.fill();inkStroke(g,6);
 g.beginPath();g.moveTo(-70,30);g.quadraticCurveTo(0,8,70,30);g.quadraticCurveTo(62,82,0,100);g.quadraticCurveTo(-62,82,-70,30);g.fillStyle=lin(g,0,10,0,100,[[0,'#6a5c52'],[1,'#2c241f']]);g.fill();inkStroke(g,7);
 g.beginPath();g.ellipse(-16,44,6,4,0,0,7);g.ellipse(16,44,6,4,0,0,7);g.fillStyle=INK;g.fill();
 g.globalAlpha=.35;g.beginPath();g.moveTo(-40,30);g.quadraticCurveTo(0,20,40,30);inkStroke(g,5,'#fff');g.globalAlpha=1;
 g.restore();g.restore()}

// ============================================================ 1930s TRUCK (side view, facing right). x,y = ground under centre, s = length px
export function truck(g,x,y,s,t,o={}){const u=s/300;g.save();g.translate(x,y);g.rotate(o.rot||0);g.scale(u,u);
 const bump=o.bumpY!=null?o.bumpY:(o.bump?Math.sin(t*28)*3+Math.sin(t*17)*2:0),bodyLift=o.air||0;
 g.fillStyle='rgba(40,12,4,.32)';g.beginPath();g.ellipse(0,0,165,12,0,0,7);g.fill();
 const wheel=(wx)=>{g.save();g.translate(wx,-30);g.beginPath();g.arc(0,0,30,0,7);g.fillStyle='#1d1a17';g.fill();inkStroke(g,4);g.beginPath();g.arc(0,0,19,0,7);g.fillStyle='#7c7348';g.fill();inkStroke(g,3);g.rotate(t*(o.spin??0));for(let k=0;k<6;k++){g.rotate(Math.PI/3);g.beginPath();g.moveTo(0,0);g.lineTo(17,0);inkStroke(g,3,'#3b3626')}g.beginPath();g.arc(0,0,5,0,7);g.fillStyle='#c9b98a';g.fill();g.restore()};
 wheel(-95);wheel(105);
 g.translate(0,bump-bodyLift);
 // chassis + fenders
 g.beginPath();g.moveTo(-150,-48);g.lineTo(150,-48);inkStroke(g,10);
 for(const fx of [-95,105]){g.beginPath();g.arc(fx,-30,40,Math.PI*1.05,Math.PI*1.95);g.lineTo(fx+44,-40);g.lineTo(fx-44,-40);g.closePath();g.fillStyle=lin(g,0,-70,0,-40,[[0,'#7b8a4c'],[1,'#4e5a2e']]);g.fill();inkStroke(g,4)}
 // flatbed planks
 g.beginPath();g.rect(-160,-92,180,40);g.fillStyle=lin(g,0,-92,0,-52,[[0,'#8a9a58'],[1,'#56632f']]);g.fill();inkStroke(g,4);for(let k=1;k<3;k++){g.beginPath();g.moveTo(-160,-92+k*13);g.lineTo(20,-92+k*13);inkStroke(g,2,'#3f4822')}
 if(o.rider){g.save();g.translate(-80,-92);o.rider(g);g.restore()}
 // cab
 g.beginPath();g.moveTo(26,-52);g.lineTo(26,-150);g.quadraticCurveTo(28,-160,40,-160);g.lineTo(96,-160);g.quadraticCurveTo(106,-158,108,-146);g.lineTo(112,-100);g.lineTo(112,-52);g.closePath();g.fillStyle=lin(g,0,-160,0,-52,[[0,'#8c9c5a'],[1,'#56632f']]);g.fill();inkStroke(g,4.5);
 g.beginPath();g.moveTo(40,-146);g.lineTo(96,-146);g.lineTo(100,-106);g.lineTo(40,-106);g.closePath();g.fillStyle=lin(g,40,-146,100,-106,[[0,'#d8eef4'],[1,'#8fb8c4']]);g.fill();inkStroke(g,3.5);
 if(o.driver){g.save();g.beginPath();g.rect(40,-146,60,40);g.clip();g.beginPath();g.ellipse(70,-118,13,14,0,0,7);g.fillStyle=SKIN;g.fill();inkStroke(g,2.5);g.beginPath();g.ellipse(70,-132,22,5,0,0,7);g.fillStyle=KH_D;g.fill();inkStroke(g,2);g.restore()}
 // hood + grille + lamp
 g.beginPath();g.moveTo(112,-120);g.lineTo(176,-112);g.quadraticCurveTo(186,-110,186,-98);g.lineTo(186,-56);g.lineTo(112,-52);g.closePath();g.fillStyle=lin(g,0,-120,0,-52,[[0,'#8c9c5a'],[1,'#4e5a2e']]);g.fill();inkStroke(g,4.5);
 for(let k=0;k<4;k++){g.beginPath();g.moveTo(130+k*12,-108);g.lineTo(130+k*12,-64);inkStroke(g,2,'#3f4822')}
 g.beginPath();g.arc(190,-92,10,0,7);g.fillStyle=rad(g,187,-95,12,[[0,'#fffbe0'],[1,'#c9b56a']]);g.fill();inkStroke(g,3);
 // rim light along the top
 g.globalAlpha=.45;g.beginPath();g.moveTo(28,-156);g.lineTo(104,-156);g.moveTo(114,-118);g.lineTo(180,-110);inkStroke(g,4,'#ffe0a0');g.globalAlpha=1;
 if(o.gun){lewis(g,-70,-104,150,-.04)}
 if(o.flag){g.beginPath();g.moveTo(-150,-92);g.lineTo(-150,-210);inkStroke(g,4);g.beginPath();g.moveTo(-150,-210);for(let k=0;k<=10;k++){g.lineTo(-150+k*7,-210+Math.sin(t*9+k*.7)*5)}for(let k=10;k>=0;k--){g.lineTo(-150+k*7,-176+Math.sin(t*9+k*.7+.4)*5)}g.closePath();g.fillStyle='#fbf7ec';g.fill();inkStroke(g,3)}
 if(o.steam){const a=o.steam;for(let k=0;k<5;k++){g.fillStyle=`rgba(245,245,245,${.7*(1-a)})`;g.beginPath();g.arc(170+k*6,-130-a*90-k*16,12+a*26,0,7);g.fill()}}
 g.restore()}
// Lewis gun (side view, pointing right). x,y = grip, s = length
export function lewis(g,x,y,s,rot=0,o={}){g.save();g.translate(x,y);g.rotate(rot);const k=s/100;g.scale(k,k);
 g.beginPath();g.moveTo(-34,-4);g.lineTo(-8,-6);g.lineTo(-6,6);g.lineTo(-38,13);g.closePath();g.fillStyle=lin(g,0,-6,0,13,[[0,'#a06a3c'],[1,'#6a4222']]);g.fill();inkStroke(g,2.4);
 g.beginPath();g.roundRect(-8,-9,82,17,6);g.fillStyle=lin(g,0,-9,0,8,[[0,'#5c6168'],[1,'#2a2d31']]);g.fill();inkStroke(g,2.4);
 for(let i=0;i<9;i++){g.beginPath();g.moveTo(i*8,-9);g.lineTo(i*8,8);inkStroke(g,1.1,'#6d737a')}
 g.beginPath();g.roundRect(72,-4,28,6,2);g.fillStyle='#24272a';g.fill();inkStroke(g,1.8);
 g.save();g.translate(14,-13);g.scale(1,.34);g.beginPath();g.arc(0,0,22,0,7);g.fillStyle='#34383d';g.fill();inkStroke(g,4.5);g.beginPath();g.arc(0,0,7,0,7);g.fillStyle='#6d737a';g.fill();g.restore();
 g.beginPath();g.moveTo(50,8);g.lineTo(40,30);g.moveTo(50,8);g.lineTo(60,30);inkStroke(g,2.4,'#2a2d31');
 if(o.steam!=null){const a=o.steam;for(let i=0;i<5;i++){g.fillStyle=`rgba(245,245,245,${.75*(1-a)})`;g.beginPath();g.arc(30+i*9,-26-a*40-i*4,6+a*13,0,7);g.fill()}}
 g.restore()}

// ============================================================ WORLD: layered outback with parallax (camX shifts layers by depth)
const RW=rnd(5);const STALK=[...Array(240)].map(()=>[RW(),RW(),RW(),RW()]);const SCRUB=[...Array(18)].map(()=>[RW(),RW(),RW()]);const CLOUD=[...Array(6)].map(()=>[RW(),RW(),RW()]);
export function sky(g,t,o={}){const hz=o.hz??1080;g.fillStyle=lin(g,0,0,0,hz,[[0,o.sky0||'#e8743a'],[.6,o.sky1||'#ffb560'],[1,o.sky2||'#ffe0a0']]);g.fillRect(0,0,W,hz+6);
 const sx=o.sunx??760,sy=o.suny??hz-380;glow(g,sx,sy,520,'rgba(255,240,190,.75)');g.beginPath();g.arc(sx,sy,110,0,7);g.fillStyle='#fff3c6';g.fill();
 // god rays
 g.save();g.globalCompositeOperation='lighter';g.globalAlpha=.06;for(let i=0;i<10;i++){const a=i*.62+t*.02;g.beginPath();g.moveTo(sx,sy);g.lineTo(sx+Math.cos(a)*2200,sy+Math.sin(a)*2200);g.lineTo(sx+Math.cos(a+.12)*2200,sy+Math.sin(a+.12)*2200);g.fillStyle='#fff2c0';g.fill()}g.restore();
 // drifting clouds
 for(const [a,b,c] of CLOUD){const cx=((a*W*1.6+t*(14+c*20))%(W*1.6))-W*.3-(o.camX||0)*.05,cy=160+b*(hz-600);g.fillStyle='rgba(255,226,180,.35)';for(let k=0;k<4;k++){g.beginPath();g.ellipse(cx+k*60,cy+(k%2)*-14,90-k*8,26,0,0,7);g.fill()}}}
export function land(g,t,o={}){const hz=o.hz??1080,cx=o.camX||0;
 // far mesas (hazy), mid hills
 g.fillStyle=o.far||'#d98a52';g.beginPath();g.moveTo(-50,hz);const f=[[0,-60],[120,-80],[170,-40],[380,-50],[440,-130],[640,-135],[700,-60],[900,-70],[1000,-110],[1130,-90]];for(const [x,y] of f)g.lineTo(x-cx*.1,hz+y);g.lineTo(W+50,hz);g.fill();
 g.fillStyle=o.mid||'#c4622e';g.beginPath();g.moveTo(-50,hz+40);for(let x=-50;x<=W+50;x+=60)g.lineTo(x,hz+20+Math.sin((x+cx*.3)*.006)*26);g.lineTo(W+50,hz+60);g.fill();
 g.fillStyle=lin(g,0,hz,0,H,[[0,o.e0||'#c25a2a'],[1,o.e1||'#7e2c14']]);g.fillRect(0,hz+30,W,H-hz);
 // ground texture strokes (move fastest with camera)
 const R=rnd(17);for(let i=0;i<70;i++){const y=hz+40+R()*(H-hz),k=(y-hz)/(H-hz),x=((R()*W*1.4-cx*(0.4+k))%(W*1.4)+W*1.4)%(W*1.4)-W*.2;g.beginPath();g.moveTo(x,y);g.lineTo(x+20+k*60,y);g.lineWidth=2+k*4;g.strokeStyle='rgba(90,30,10,.25)';g.stroke()}
 // scrub bushes on the mid ground
 if(o.scrub!==false)for(const [a,b,c] of SCRUB){const y=hz+30+b*b*320,k=(y-hz)/400,x=((a*W*1.5-cx*(0.3+k*.6))%(W*1.5)+W*1.5)%(W*1.5)-W*.25,r=12+k*30;for(let j=0;j<4;j++){g.beginPath();g.arc(x+(j-1.5)*r*.7,y-r*.5-(j%2)*r*.3,r*.7,0,7);g.fillStyle=j%2?'#6b7a32':'#55642a';g.fill()}}}
// wheat: band of stalks from y0 to bottom; fg=true draws big blurred foreground stalks in front of everything
export function wheat(g,t,y0,o={}){const cx=o.camX||0,wind=o.wind??1,part=o.part;
 for(const [a,b,c,d] of STALK){const y=y0+b*(H-y0),k=(y-y0)/(H-y0),x=((a*W*1.3-cx*(0.5+k))%(W*1.3)+W*1.3)%(W*1.3)-W*.15;
  let sw=Math.sin(t*2.6+a*12)*(6+k*10)*wind;if(part){const dx=x-part[0],dd=Math.abs(dx);if(dd<part[2]){sw+=Math.sign(dx)*(part[2]-dd)*.5}}
  const h=50+k*120+c*40;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+sw*.3,y-h*.6,x+sw,y-h);g.lineWidth=2+k*3;g.strokeStyle=d>.5?'#b98a2c':'#a87a24';g.stroke();
  g.save();g.translate(x+sw,y-h);g.rotate(sw*.02);g.beginPath();g.ellipse(0,0,4+k*5,12+k*16,0,0,7);g.fillStyle=d>.5?'#f2cd62':'#e3b64a';g.fill();g.restore()}}
export function fgWheat(g,t,o={}){const cx=o.camX||0;g.save();g.filter='blur(6px)';const R=rnd(31);for(let i=0;i<14;i++){const x=((R()*W*1.4-cx*1.8)%(W*1.4)+W*1.4)%(W*1.4)-W*.2,h=500+R()*400,sw=Math.sin(t*2+i)*30;
 g.beginPath();g.moveTo(x,H+20);g.quadraticCurveTo(x+sw*.4,H-h*.6,x+sw,H-h);g.lineWidth=18;g.strokeStyle='#8a6420';g.stroke();g.save();g.translate(x+sw,H-h);g.beginPath();g.ellipse(0,0,22,70,sw*.01,0,7);g.fillStyle='#d9a843';g.fill();g.restore()}g.restore()}
export function dust(g,t,o={}){const R=rnd(o.seed||3),n=o.n||40;g.save();for(let i=0;i<n;i++){const x=(R()*W+t*(o.vx??30)*(0.5+R()))%W,y=(R()*H+Math.sin(t+i)*20+t*(o.vy??-8))%H;g.globalAlpha=.25+R()*.35;g.beginPath();g.arc((x+W)%W,(y+H)%H,1.5+R()*3,0,7);g.fillStyle=o.col||'#fff0cc';g.fill()}g.restore()}
export function dustCloud(g,x,y,r,t,seed=1,a=1){const R=rnd(seed);for(let i=0;i<10;i++){const ox=(R()-.5)*r*1.6+Math.sin(t*2+i)*8,oy=(R()-.5)*r*.5-R()*r*.4;g.globalAlpha=(.35+R()*.3)*a;g.beginPath();g.arc(x+ox,y+oy,r*(.35+R()*.4),0,7);g.fillStyle=i%2?'#e9b98a':'#d9a070';g.fill()}g.globalAlpha=1}
export function speedLines(g,t,a=1,dir=-1){const R=rnd(Math.floor(t*30)%9+1);g.save();g.globalAlpha=.3*a;g.strokeStyle='#fff6e0';g.lineCap='round';for(let i=0;i<16;i++){const y=R()*H,x=R()*W,l=220+R()*420;g.lineWidth=3+R()*6;g.beginPath();g.moveTo(x,y);g.lineTo(x-dir*l,y);g.stroke()}g.restore()}

// ============================================================ SOLDIER v2 (front, 3/4 feel). who: 'kid' | 'major' | 'lanky'
// o: {who, expr:'serious'|'shock'|'happy'|'sweat'|'sad'|'talk', look, blink, arms:{l:[shoulderAng,elbowAng],r:[...]} | preset name, t}
const ARMP={down:{l:[.15,.15],r:[.15,.15]},salute:{l:[.15,.15],r:[2.3,2.5]},up:{l:[2.7,.2],r:[2.7,.2]},point:{l:[.15,.15],r:[1.55,.05]},hips:{l:[.75,-1.9],r:[.75,-1.9]},hold:{l:[.35,1.5],r:[.35,1.5]},fist:{l:[.15,.15],r:[2.5,.7]},shrug:{l:[.9,-1.2],r:[.9,-1.2]}};
export function soldier(g,x,y,s,o,t){const OF=o.outfit||{};const KH=OF.coat||'#a48a52',KH_L=OF.coatL||'#c2a86a',KH_D=OF.coatD||'#7a6438';const u=s/100,who=o.who||'kid',fat=who==='major'?1.35:who==='lanky'?.82:1,tall=who==='lanky'?1.12:who==='major'?.96:.95;
 g.save();g.translate(x,y);g.scale(u,u);const br=Math.sin(t*2.4+(o.seed||0))*1.2;
 g.fillStyle='rgba(40,12,4,.3)';g.beginPath();g.ellipse(0,2,60*fat,9,0,0,7);g.fill();
 const hipY=-118*tall,shY=-232*tall+br,tw=58*fat;
 // legs: jodhpurs + puttees + boots
 for(const sx of [-1,1]){const lx=sx*22*fat;
  g.beginPath();g.moveTo(lx-20*fat,hipY);g.quadraticCurveTo(lx-30*fat,hipY+40,lx-13,-50);g.lineTo(lx+13,-50);g.quadraticCurveTo(lx+28*fat,hipY+40,lx+20*fat,hipY);g.closePath();g.fillStyle=lin(g,lx-30,0,lx+30,0,[[0,KH_D],[.5,KH],[1,KH_D]]);g.fill();inkStroke(g,4);
  g.beginPath();g.rect(lx-13,-52,26,34);g.fillStyle=KH_L;g.fill();inkStroke(g,3.5);for(let k=0;k<4;k++){g.beginPath();g.moveTo(lx-13,-46+k*8);g.lineTo(lx+13,-50+k*8);inkStroke(g,2,KH_D)}
  g.beginPath();g.moveTo(lx-15,-18);g.lineTo(lx+15,-18);g.quadraticCurveTo(lx+sx*30,-10,lx+sx*30,0);g.lineTo(lx-15,0);g.closePath();g.fillStyle=lin(g,0,-18,0,0,[[0,'#7a4a26'],[1,'#4a2a14']]);g.fill();inkStroke(g,3.5)}
 // torso / jacket
 g.beginPath();g.moveTo(-tw,shY+14);g.quadraticCurveTo(-tw-6*fat,(shY+hipY)/2,-tw*.92,hipY+10);g.quadraticCurveTo(0,hipY+22+(fat>1?10:0),tw*.92,hipY+10);g.quadraticCurveTo(tw+6*fat,(shY+hipY)/2,tw,shY+14);g.quadraticCurveTo(0,shY-6,-tw,shY+14);g.closePath();
 g.fillStyle=lin(g,-tw,0,tw,0,[[0,KH_D],[.35,KH],[.7,KH_L],[1,KH_D]]);g.fill();inkStroke(g,4.5);
 g.beginPath();g.moveTo(-tw*.5,shY+10);g.lineTo(tw*.7,hipY-4);inkStroke(g,7,'#5a3a1e'); // cross strap
 g.beginPath();g.rect(-tw*.95,hipY-14,tw*1.9,14);g.fillStyle=BELT;g.fill();inkStroke(g,3);g.beginPath();g.rect(-8,hipY-15,16,16);g.fillStyle='#d6b25a';g.fill();inkStroke(g,2.5);
 for(const sx of [-1,1]){g.beginPath();g.roundRect(sx*tw*.5-14,shY+30,28,22,4);inkStroke(g,2.5,KH_D);g.beginPath();g.roundRect(sx*tw*.5-15,hipY-48,30,26,4);inkStroke(g,2.5,KH_D)}
 for(let k=0;k<4;k++){g.beginPath();g.arc(0,shY+24+k*((hipY-shY-40)/3),3.5,0,7);g.fillStyle='#e0c060';g.fill();inkStroke(g,1.5)}
 // arms (upper + fore as tubes, hand)
 const ap=typeof o.arms==='string'?ARMP[o.arms]:(o.arms||ARMP.down);
 for(const [side,sx] of [['l',-1],['r',1]]){const [a1,a2]=ap[side];const sxp=sx*(tw-6),syp=shY+20,L1=60*tall,L2=56*tall;
  const t1=Math.PI/2-a1,t2=t1-a2;const ex2=sxp+sx*Math.cos(t1)*L1,ey2=syp+Math.sin(t1)*L1,hx=ex2+sx*Math.cos(t2)*L2,hy=ey2+Math.sin(t2)*L2;
  tube(g,[sxp,syp],[sxp,syp],[ex2,ey2],[ex2,ey2],30*Math.min(fat,1.15),24,KH,INK,4);tube(g,[ex2,ey2],[ex2,ey2],[hx,hy],[hx,hy],23,19,KH_L,INK,4);
  g.beginPath();g.arc(hx+sx*Math.cos(t2)*8,hy+Math.sin(t2)*8,13,0,7);g.fillStyle=SKIN;g.fill();inkStroke(g,3.5)}
 // head
 const hy=shY-70*(who==='lanky'?1.08:1),hw=who==='major'?62:who==='lanky'?44:52,hh=who==='lanky'?60:56;
 g.beginPath();g.ellipse(-hw,hy+4,9,13,0,0,7);g.ellipse(hw,hy+4,9,13,0,0,7);g.fillStyle=SKIN_D;g.fill();
 g.beginPath();g.ellipse(0,hy,hw,hh,0,0,7);g.fillStyle=rad(g,-12,hy-16,hw*1.4,[[0,'#f8d2ac'],[1,SKIN_D]]);g.fill();inkStroke(g,4.5);
 if(who==='kid'||who==='major'){g.fillStyle='rgba(235,110,100,.35)';g.beginPath();g.ellipse(-hw*.55,hy+18,12,8,0,0,7);g.ellipse(hw*.55,hy+18,12,8,0,0,7);g.fill()}
 const e=o.expr||'serious',lk=(o.look||0)*4,bl=o.blink;
 for(const sx of [-1,1]){const exx=sx*hw*.38,eyy=hy-6;
  if(bl){g.beginPath();g.moveTo(exx-9,eyy);g.quadraticCurveTo(exx,eyy+4,exx+9,eyy);inkStroke(g,3.5)}
  else{const big=e==='shock'?1.35:1;g.beginPath();g.ellipse(exx,eyy,9*big,11*big,0,0,7);g.fillStyle='#fff';g.fill();inkStroke(g,2.5);g.beginPath();g.arc(exx+lk,eyy+1,(e==='shock'?3.5:5),0,7);g.fillStyle=INK;g.fill();g.beginPath();g.arc(exx+lk-1.5,eyy-2,1.6,0,7);g.fillStyle='#fff';g.fill();
   if(who==='lanky'||e==='sad'){g.beginPath();g.ellipse(exx,eyy-6,10,6,0,Math.PI,0);g.fillStyle=SKIN_D;g.fill()}}
  // brows
  g.beginPath();const by0=eyy-18-(e==='shock'?8:0);if(e==='serious'||e==='sweat'){g.moveTo(exx-sx*-10,by0-sx*0);g.lineTo(exx+sx*12,by0-6)}else if(e==='sad'||who==='lanky'){g.moveTo(exx-sx*10,by0-6);g.lineTo(exx+sx*12,by0+2)}else{g.moveTo(exx-11,by0-2);g.quadraticCurveTo(exx,by0-7,exx+11,by0-2)}inkStroke(g,who==='major'?7:4.5,who==='major'?'#e8e2d6':'#5a3a22')}
 // nose
 g.beginPath();g.ellipse(0,hy+10,who==='major'?14:9,who==='major'?11:8,0,0,7);g.fillStyle=who==='major'?'#e8806a':SKIN_D;g.fill();inkStroke(g,2.5);
 // mouth
 const my=hy+32;g.beginPath();if(e==='shock'){g.ellipse(0,my,10,14,0,0,7);g.fillStyle='#5a1a1a';g.fill();inkStroke(g,3)}else if(e==='happy'){g.arc(0,my-8,16,.3,2.84);inkStroke(g,3.5)}else if(e==='talk'){const op=Math.abs(Math.sin(t*14))*10+3;g.ellipse(0,my,10,op,0,0,7);g.fillStyle='#5a1a1a';g.fill();inkStroke(g,3)}else if(e==='sad'||who==='lanky'){g.arc(0,my+8,12,3.5,5.9);inkStroke(g,3.5)}else{g.moveTo(-10,my);g.lineTo(10,my);inkStroke(g,3.5)}
 if(who==='major'){for(const sx of [-1,1]){g.beginPath();g.moveTo(0,hy+18);g.quadraticCurveTo(sx*30,hy+14,sx*52,hy+30);g.quadraticCurveTo(sx*34,hy+32,0,hy+28);g.closePath();g.fillStyle=lin(g,0,hy+14,0,hy+32,[[0,'#ffffff'],[1,'#d8d2c6']]);g.fill();inkStroke(g,3)}}
 if(who==='kid'){g.fillStyle='rgba(150,80,40,.5)';for(const [fx,fy] of [[-18,10],[-24,16],[-14,18],[18,10],[24,16],[14,18]]){g.beginPath();g.arc(fx,hy+fy,1.8,0,7);g.fill()}}
 if(e==='sweat'){const k=(t*1.4)%1;g.beginPath();g.ellipse(hw*.8,hy-20+k*40,5,8,0,0,7);g.fillStyle='#9ad8ff';g.fill();inkStroke(g,1.5)}
 if(OF.hat==='straw'){const hb=hy-hh*.55;g.beginPath();g.ellipse(0,hb,hw*1.9,hw*.34,0,0,7);g.fillStyle='#e6c26a';g.fill();inkStroke(g,4);g.beginPath();g.moveTo(-hw*.9,hb);g.quadraticCurveTo(-hw*.9,hb-hw*1.0,0,hb-hw*1.05);g.quadraticCurveTo(hw*.9,hb-hw*1.0,hw*.9,hb);g.closePath();g.fillStyle=lin(g,-hw,0,hw,0,[[0,'#c9a24e'],[.5,'#f0d27e'],[1,'#c9a24e']]);g.fill();inkStroke(g,4);g.beginPath();g.rect(-hw*.9,hb-16,hw*1.8,12);g.fillStyle=RED;g.fill()}
 else if(OF.hat==='cap'){const hb=hy-hh*.5;g.beginPath();g.moveTo(-hw*1.05,hb+6);g.quadraticCurveTo(-hw*1.0,hb-hw*.8,0,hb-hw*.85);g.quadraticCurveTo(hw*1.1,hb-hw*.8,hw*1.15,hb+2);g.quadraticCurveTo(hw*1.6,hb+10,hw*1.5,hb+16);g.lineTo(-hw*1.05,hb+12);g.closePath();g.fillStyle=lin(g,0,hb-hw,0,hb+16,[[0,'#6a625a'],[1,'#3e3832']]);g.fill();inkStroke(g,4)}
 else {
 // slouch hat: brim, pinned-up left side, crown with dent, band
 const hb=hy-hh*.55;g.beginPath();g.ellipse(0,hb,hw*1.75,hw*.32,0,0,7);g.fillStyle=lin(g,0,hb-20,0,hb+20,[[0,KH],[1,KH_D]]);g.fill();inkStroke(g,4);
 g.beginPath();g.moveTo(-hw*1.7,hb);g.quadraticCurveTo(-hw*1.6,hb-hw*.9,-hw*.9,hb-hw*.7);g.lineTo(-hw*.75,hb-4);g.closePath();g.fillStyle=KH_D;g.fill();inkStroke(g,4);
 g.beginPath();g.moveTo(-hw*.95,hb);g.quadraticCurveTo(-hw*1.0,hb-hw*1.05,-hw*.2,hb-hw*1.1);g.quadraticCurveTo(0,hb-hw*.85,hw*.2,hb-hw*1.1);g.quadraticCurveTo(hw*1.0,hb-hw*1.05,hw*.95,hb);g.closePath();g.fillStyle=lin(g,-hw,0,hw,0,[[0,KH_D],[.4,KH_L],[1,KH]]);g.fill();inkStroke(g,4);
 g.beginPath();g.moveTo(-hw*.95,hb-4);g.quadraticCurveTo(0,hb+4,hw*.95,hb-4);g.lineTo(hw*.95,hb-16);g.quadraticCurveTo(0,hb-8,-hw*.95,hb-16);g.closePath();g.fillStyle='#5a4426';g.fill();
 }
 g.restore()}
