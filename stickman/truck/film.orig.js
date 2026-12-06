// TruLoader trucker film: night highway, you get pulled over, a cop walks up, you sweat it out, and while you wait you find your
// next load on TruLoader. Beats (ORIG line starts): 0.5 hook · 3 driving · 6 lights · 9 pulled over · 12 cop at window ·
// 15 the reason · 18 waiting / TruLoader · 22 let go, drive off · 25.5 ending question · 28 end.
const RY=930;                                  // road line (tires)
const TX=900;                                  // truck front x while stopped
const COP={skin:'#E9C7A2',cloth:'#1F2E56',hood:'#16223F',hand:'#E9C7A2',face:INK,leg:'#16223F',shoe:'#0f0d15',finger:INK};
const flash=t=>Math.floor(t*6)%2;
const truckX=t=>t<9?TX:t<21.6?TX:TX+ease(seg(t,22,25.5))*1700;
const scroll=t=>t<8.6?t*900:8.6*900+Math.max(0,1-(t-8.6)/0.6)*0;
function sky(x,t){x.fillStyle='#120f2c';x.fillRect(-2000,-2000,6000,2200);let g=x.createLinearGradient(0,-300,0,760);
  const dawn=seg(t,22,25.5);g.addColorStop(0,'#141238');g.addColorStop(.6,dawn>0?`rgb(${60+120*dawn},${40+60*dawn},${110+20*dawn})`:'#2C2358');g.addColorStop(1,dawn>0?`rgb(${120+130*dawn},${70+90*dawn},${110})`:'#3F3480');
  x.fillStyle=g;x.fillRect(-2000,-300,6000,1080);const r=rng(4);x.fillStyle='rgba(255,240,210,.55)';for(let i=0;i<60;i++){const sx=-1500+r()*4500,sy=-260+r()*500;x.fillRect(sx,sy,3,3)}
  x.fillStyle='#1d1840';const r2=rng(8);let px=-2000;while(px<4000){const w=200+r2()*300,h=60+r2()*140;x.beginPath();x.moveTo(px,760);x.quadraticCurveTo(px+w/2,760-h*2,px+w,760);x.fill();px+=w*.7}}
function road(x,t){const off=scroll(t)%420;x.fillStyle='#2a2548';x.fillRect(-2000,740,6000,60);
  x.fillStyle='#8a86a8';x.fillRect(-2000,760,6000,10);for(let i=-6;i<16;i++)x.fillRect(i*300-((scroll(t)*.5)%300),735,10,30);
  let g=x.createLinearGradient(0,790,0,1400);g.addColorStop(0,'#3a3456');g.addColorStop(1,'#1c1830');x.fillStyle=g;x.fillRect(-2000,790,6000,1600);
  x.fillStyle='#e9e4c8';for(let i=-6;i<20;i++)x.fillRect(i*420-off,1060,200,14);x.fillStyle='#d8b84a';x.fillRect(-2000,960,6000,8);
  x.fillStyle='rgba(255,220,160,.06)';x.fillRect(-2000,1100,6000,700)}
function semi(x,X,t,driving){const y=RY;
  // trailer
  x.fillStyle='#d9d6e6';x.beginPath();x.roundRect(X-1820,y-470,1380,400,10);x.fill();x.fillStyle='#bdb8d0';x.fillRect(X-1820,y-90,1380,22);
  x.strokeStyle='rgba(60,50,90,.25)';x.lineWidth=4;for(let i=1;i<8;i++){x.beginPath();x.moveTo(X-1820+i*172,y-460);x.lineTo(X-1820+i*172,y-80);x.stroke()}
  // cab
  x.fillStyle='#E4493F';x.beginPath();x.moveTo(X-430,y-60);x.lineTo(X-430,y-420);x.quadraticCurveTo(X-420,y-470,X-330,y-470);x.lineTo(X-160,y-470);x.lineTo(X-40,y-300);x.lineTo(X,y-280);x.lineTo(X,y-60);x.closePath();x.fill();
  x.fillStyle='#b8352d';x.fillRect(X-430,y-120,430,40);x.fillStyle='#2b2140';x.fillRect(X-440,y-80,450,24);
  x.fillStyle='#c9c4dc';x.fillRect(X-12,y-260,18,170);                                     // grille
  x.fillStyle='#ffe9a8';x.beginPath();x.roundRect(X-26,y-150,26,30,6);x.fill();             // headlight
  if(driving||t>22){const g=x.createLinearGradient(X,0,X+700,0);g.addColorStop(0,'rgba(255,236,190,.45)');g.addColorStop(1,'rgba(255,236,190,0)');x.fillStyle=g;x.beginPath();x.moveTo(X,y-150);x.lineTo(X+760,y-230);x.lineTo(X+760,y+40);x.lineTo(X,y-110);x.closePath();x.fill()}
  // stack
  x.fillStyle='#9a96b4';x.fillRect(X-450,y-640,26,240);
  // wheels
  for(const wx of [X-1700,X-1560,X-640,X-520,X-120]){x.fillStyle='#14111F';x.beginPath();x.arc(wx,y-16,66,0,7);x.fill();x.fillStyle='#5f5b74';x.beginPath();x.arc(wx,y-16,26,0,7);x.fill()}
  // brake lights at the trailer end
  x.fillStyle=t>8.4&&t<9.6?'#ff3b3b':'#8a2a2a';x.fillRect(X-1830,y-140,14,40)}
// the window and the driver's head (drawn into the cab window, clipped)
const WIN=[-300,-440,170,150];
function driver(x,X,t,pose,cam){x.save();x.beginPath();x.roundRect(X+WIN[0],RY+WIN[1],WIN[2],WIN[3],14);x.clip();
  x.fillStyle='#241d3f';x.fillRect(X+WIN[0],RY+WIN[1],WIN[2],WIN[3]);
  actor(x,'driver',HERO,Object.assign({x:X+WIN[0]+90,y:RY+WIN[1]+120,s:.42,face:1,noLegs:true,breath:t*2},pose),cam);x.restore();
  x.strokeStyle='#2b2140';x.lineWidth=10;x.strokeRect(X+WIN[0],RY+WIN[1],WIN[2],WIN[3])}
function copCar(x,cx,t,lights){const y=RY;x.fillStyle='#1b1f33';x.beginPath();x.moveTo(cx-330,y-40);x.lineTo(cx-320,y-170);x.lineTo(cx-180,y-190);x.lineTo(cx-110,y-290);x.lineTo(cx+120,y-290);x.lineTo(cx+200,y-190);x.lineTo(cx+330,y-170);x.lineTo(cx+340,y-40);x.closePath();x.fill();
  x.fillStyle='#e9e6f2';x.fillRect(cx-320,y-170,660,60);x.fillStyle='#3a5c9a';x.beginPath();x.moveTo(cx-95,y-275);x.lineTo(cx+105,y-275);x.lineTo(cx+170,y-195);x.lineTo(cx-160,y-195);x.closePath();x.fill();
  for(const w of [cx-210,cx+210]){x.fillStyle='#14111F';x.beginPath();x.arc(w,y-24,52,0,7);x.fill();x.fillStyle='#5f5b74';x.beginPath();x.arc(w,y-24,20,0,7);x.fill()}
  const f=flash(t);x.fillStyle=lights?(f?'#ff2d4a':'#5a1f2a'):'#5a1f2a';x.fillRect(cx-90,y-320,80,30);x.fillStyle=lights?(f?'#2a3f7a':'#3f8cff'):'#1f2a50';x.fillRect(cx+10,y-320,80,30);
  if(lights){const c=f?'255,45,74':'63,140,255',g=x.createRadialGradient(cx,y-300,10,cx,y-300,900);g.addColorStop(0,`rgba(${c},.35)`);g.addColorStop(1,`rgba(${c},0)`);x.fillStyle=g;x.fillRect(cx-1000,y-1200,2000,1600)}}
const copWalkIn=makeWalk({pts:[[TX-1900,RY+40],[TX+80,RY+40]],t0:9.4,t1:11.8,steps:8,s:.7});
const copWalkOut=makeWalk({pts:[[TX+80,RY+40],[TX-1900,RY+40]],t0:21.4,t1:23.6,steps:8,s:.7});
function cop(t){let p;if(t<11.8)p=walkPose({x:0,y:0,s:.7,face:1,breath:t*2},copWalkIn.at(t));else if(t<21.4)p={x:TX+80,y:0,s:.7,face:-1,breath:t*2};else p=walkPose({x:0,y:0,s:.7,face:-1,breath:t*2},copWalkOut.at(t));
  const w=t<11.8?copWalkIn.at(t):t<21.4?{c:[TX+80,RY+40],s:.7}:copWalkOut.at(t);p.x=w.c[0];p.y=standY(w.c[1],.7);
  if(t>=11.8&&t<21.4){p.hands={l:[-90,200],r:[110,120]};p.tuck={r:true};p.brow=kf(t,[[12,-.2],[14.8,-.2],[15,-.6],[18,-.6],[20.5,.2]]);p.sad=kf(t,[[12,-.4],[20.5,-.4],[21,.1]]);p.mouth=kf(t,[[12,-.3],[20.5,-.3],[21,.4]]);p.look=-.4;p.open=talk(t,12.2,14.6)*.6+talk(t,15.1,17.4)*.6}
  return Object.assign(p,{hat:true,glasses:t>=11.8&&t<14.8})}
function driverPose(t){return {look:kf(t,[[0,.4],[6,.4],[6.2,-.9],[8.8,-.9],[9,.2],[12,.6],[18,.2]]),lookY:kf(t,[[18,0],[18.3,.9],[21.5,.9],[21.8,0]]),
  sad:kf(t,[[0,.2],[6,.2],[6.3,.7],[18,.7],[21.6,.1],[25,-.2]]),wide:kf(t,[[6,0],[6.3,1],[8.8,1],[9,0],[15,0],[15.3,1],[17.8,1],[18,0]]),
  brow:kf(t,[[6,0],[6.3,1],[8.8,1],[9,.2]]),mouth:kf(t,[[0,.2],[6,0],[6.3,-.4],[18,-.4],[21.8,.6],[25,.9]]),open:kf(t,[[6.2,0],[6.4,.3],[8.6,.3],[8.8,0]]),
  laugh:t>25.8&&t<27.4,blink:blinkAt(t,[2,4.6,13.3,19.6,24])}}
// phone insert: TruLoader load + broker check, while you wait on the shoulder
function loadInsert(x,t){const k=ease(seg(t,18,18.5));x.save();x.translate(0,lerp(2100,0,k));
  const f=flash(t),bg=x.createLinearGradient(0,0,0,H);bg.addColorStop(0,f?'#2a1530':'#141b3a');bg.addColorStop(1,'#0e0a1c');x.fillStyle=bg;x.fillRect(0,0,W,H);
  const PX=150,PY=280,PW=780,PH=1380;x.fillStyle='#0d0b14';x.beginPath();x.roundRect(PX-22,PY-22,PW+44,PH+44,96);x.fill();x.fillStyle='#0B1220';x.beginPath();x.roundRect(PX,PY,PW,PH,78);x.fill();
  x.fillStyle='#0066FF';x.beginPath();x.roundRect(PX+40,PY+110,PW-80,110,28);x.fill();x.fillStyle='#fff';x.font='900 58px Arial';x.textAlign='center';x.fillText('TruLoader',PX+PW/2,PY+186);
  x.textAlign='left';x.font='700 38px Arial';x.fillStyle='#9fb3d9';x.fillText('Loads near you · all boards',PX+50,PY+300);
  const loads=[LOADS[0],LOADS[1],LOADS[2]];loads.forEach((l,i)=>{const ly=PY+360+i*300;x.fillStyle=i===0?'#13254a':'#121a2e';x.beginPath();x.roundRect(PX+30,ly,PW-60,260,30);x.fill();
    x.fillStyle='#fff';x.font='800 44px Arial';x.fillText(l[0],PX+70,ly+75);x.fillStyle='#FDC902';x.font='900 64px Arial';x.fillText(l[1],PX+70,ly+160);
    x.fillStyle=i===0?'#3ddc84':'#9fb3d9';x.font='700 34px Arial';x.fillText(i===0?'✓ Broker check: pays in 2 days':l[2],PX+70,ly+220)});
  const on=t>20.2;x.fillStyle=on?'#3ddc84':'#0066FF';x.beginPath();x.roundRect(PX+PW-300,PY+470,220,84,42);x.fill();x.fillStyle='#fff';x.font='800 40px Arial';x.textAlign='center';x.fillText(on?'Booked ✓':'Book',PX+PW-190,PY+526);x.textAlign='left';
  x.restore()}
const LOADS=[['Dallas, TX → Atlanta, GA','$2.85/mi'],['Dallas, TX → Memphis, TN','$2.40/mi','Broker check ✓'],['Dallas, TX → Houston, TX','$2.10/mi','Broker check ✓']];
FILM={dur:28,cuts:[0,90,180,270,360,450,540,660,765,840],fadeIn:.3,fadeOut:.5,
 cam(s,u,t){return [
   {x:TX-210,y:RY-370,z:lerp(2.6,2.9,u),b:[6,0,0]},                  // hook: you in the cab
   {x:TX-560,y:RY-260,z:.8,b:[3,0,0]},                               // driving
   {x:TX-1950,y:RY-330,z:lerp(.95,1.1,u),b:[4,0,0]},                  // lights behind you
   {x:lerp(TX-1300,TX-500,u),y:RY-260,z:.8,b:[3,0,0]},                // pulled over, cop walks up
   {x:TX+80,y:RY-430,z:lerp(2.3,2.5,u),b:[8,0,0]},                    // cop at the window
   {x:TX-210,y:RY-370,z:lerp(2.8,3.2,ease(u)),b:[6,0,0]},             // you sweating
   {x:540,y:960,z:1,b:[0,0,0]},                                       // TruLoader on your phone
   {x:lerp(TX-300,TX+700,u),y:RY-260,z:.8,b:[3,0,0]},                // let go, drive off at dawn
   {x:TX+1490,y:RY-370,z:lerp(2.6,2.9,u),b:[6,0,0]}][s]},             // ending
 draw(t,cam,s){
  if(s===6){const x=layer('ins',null);loadInsert(x,t);comp([['ins']]);return}
  const X=s===8?TX+1700:truckX(t),driving=t<8.6||t>22;
  let x=layer('sky',cam,.25);sky(x,t);x=layer('road',cam);road(x,t);
  const a=layer('act',cam);if(t>6&&t<23.8)copCar(a,(t<9?lerp(TX-2700,TX-2250,ease(seg(t,6,9))):TX-2250),t,true);
  semi(a,X,t,driving);driver(a,X,t,driverPose(t),cam);
  if(t>9.3&&t<23.7)actor(a,'cop',COP,cop(t),cam);
  comp([['sky',cam.b[0]],['road',0],['act',0]]);reflect('act',RY+10,cam,.12,10)},
 plants(){return {}}};

// ---- auto timing (pipeline/truckfilm.mjs): re-timed to each new voiceover, same as stickman/engine/film.orig.js
const ORIG=[0,0.5,3,6,9,12,15,18,22,25.5,27.6,28],NEWT=/*NEW*/ORIG;
const pw=(t,a,b)=>{for(let i=1;i<a.length;i++)if(t<=a[i])return b[i-1]+(b[i]-b[i-1])*(t-a[i-1])/((a[i]-a[i-1])||1);return b[b.length-1]};
{const F0=FILM,oc=F0.cuts.map(f=>f/30),d=NEWT[NEWT.length-1];const cuts=oc.map(t=>Math.round(pw(t,ORIG,NEWT)*30));cuts[cuts.length-1]=Math.round(d*30);
 FILM={dur:d,cuts,fadeIn:.3,fadeOut:.5,cam:F0.cam,draw:(t,c,s,u)=>F0.draw(pw(t,NEWT,ORIG),c,s,u),plants:()=>({})}}
