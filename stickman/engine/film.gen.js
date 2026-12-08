// Generated stickman mini-movie for @getnearapp (owner, Dec 8: "each one is a new mini movie, new concept, setting, people, races,
// ethnicities, stop looping"). pipeline/stickgen.mjs writes SPEC (setting, cast, 9 beats with camera + who does what) and TIMES
// (voice line starts); this file draws it on the stickman engine.
const SPEC=/*SPEC*/{setting:'coffee',night:false,cast:[],beats:[],rows:[]};
const TIMES=/*TIMES*/[0,1,2,3,4,5,6,7,8,9,10];
const G=1350, POS=[330,660,880,140,520];
const beatAt=t=>{let b=0;for(let i=0;i<9;i++)if(t>=TIMES[i])b=i;return b};
const uOf=t=>{const b=beatAt(t);return clamp((t-TIMES[b])/((TIMES[b+1]-TIMES[b])||1))};
// ---- cast: colors → engine character objects
const lum=h=>{const n=parseInt(h.slice(1),16);return ((n>>16)&255)*.3+((n>>8)&255)*.59+(n&255)*.11};
const CH=SPEC.cast.map(c=>{const dark=lum(c.skin)<110;return {skin:c.skin,hand:c.skin,cloth:c.cloth,hood:c.hood||shade(c.cloth),leg:c.leg||'#2C2A49',shoe:'#17141F',
  face:dark?'#FFF3E4':INK,finger:dark?'#3a2a20':INK,hair:c.hs==='none'?null:(c.hair||'#2a1a14'),hs:c.hs}});
function shade(h){const n=parseInt(h.slice(1),16),f=v=>Math.max(0,Math.round(v*.78));return '#'+[f(n>>16&255),f(n>>8&255),f(n&255)].map(v=>v.toString(16).padStart(2,'0')).join('')}
// presence: who is on screen in each beat (walkaway leaves, arrive comes back)
const HERE=[];{let on=SPEC.cast.map(c=>!c.late);for(let b=0;b<9;b++){const bt=SPEC.beats[b]||{};const now=on.slice();
  for(const [id,a] of Object.entries(bt.acts||{})){const i=+id;if(a.act==='arrive')now[i]='arrive';if(a.act==='walkaway'&&on[i])now[i]='leave'}
  HERE.push(now);on=now.map(v=>v===true||v==='arrive')}}
const MOOD={neutral:{},happy:{mouth:.7,sad:-.2},laugh:{laugh:true,mouth:.9},awkward:{sad:.35,mouth:-.15,brow:.4},sad:{sad:.95,mouth:-.55},
  shock:{wide:1,brow:1.1,open:.3},cringe:{brow:1.2,mouth:-.4,sad:.4},smug:{mouth:.45,brow:-.3},angry:{brow:-.8,mouth:-.4},confused:{brow:.9,tilt:.12}};
function pose(i,t){const b=beatAt(t),u=uOf(t),bt=SPEC.beats[b]||{},a=(bt.acts||{})[i]||{},here=HERE[b][i];if(!here)return null;
  const s=i===0?.74:.7,face=POS[i]<540?1:-1;let x=POS[i];
  const p={x,y:standY(G,s),s,face:a.face?(a.face==='left'?-1:1):face,breath:t*2+i,blink:blinkAt(t,[1.3+i,4.2+i*.7,8.1+i,12.5+i*.3,17.3,22.1+i,27.4])};
  Object.assign(p,MOOD[a.mood||'neutral']||{});
  const look=a.look||'hero';if(look==='away')p.look=-p.face*.8;else if(look==='down')p.lookY=1;else if(look==='hero'&&i>0)p.look=(POS[0]-x)/Math.abs(POS[0]-x||1)*p.face*.6;else p.look=.4;
  const act=a.act||'idle',w=Math.sin(t*9);
  if(act==='talk'){p.open=talk(t,TIMES[b],TIMES[b+1]);p.hands={r:[110,80+w*18]};p.showH={r:true}}
  if(act==='laugh'){p.laugh=true;p.mouth=.9;p.headY=-Math.abs(Math.sin(t*10))*8}
  if(act==='phone'){p.hands={r:[46,70],l:[-6,80]};p.showH={r:true,l:true};p.lookY=1;p.phone=true}
  if(act==='wave'){p.hands={r:[150,-110+w*20]};p.showH={r:true}}
  if(act==='point'){p.hands={r:[210,30]};p.showH={r:true}}
  if(act==='facepalm'){p.hands={r:[14,-118]};p.showH={r:true};p.sad=.6}
  if(act==='crossarms'){p.hands={l:[50,120],r:[-50,120]};p.tuck={l:true,r:true}}
  if(act==='shrug'){p.hands={l:[-150,-10],r:[150,-10]};p.showH={l:true,r:true};p.brow=.8}
  if(act==='dance'){p.hands={l:[-140,-60+w*40],r:[140,-60-w*40]};p.showH={l:true,r:true};p.headY=-Math.abs(w)*10;p.mouth=.8}
  if(act==='hug'){p.hands={l:[90,60],r:[150,60]};p.showH={l:true,r:true};p.mouth=.8}
  if(here==='leave'||here==='arrive'){const k=ease(clamp(u/.7)),off=x<540?-420:1500;x=here==='leave'?lerp(POS[i],off,k):lerp(off,POS[i],k);
    p.face=here==='leave'?(off<0?-1:1):(off<0?1:-1);if(k>0&&k<1){p.walk=true;const ph=t*7,sw=Math.sin(ph);p.feet={l:[-48+sw*40,STANDY-Math.max(0,sw)*24],r:[48-sw*40,STANDY-Math.max(0,-sw)*24]};p.hands={l:[-96+sw*38,222],r:[96-sw*38,222]};p.headY=-Math.abs(sw)*6}}
  p.x=x;return p}
// ---- the 12 settings
const PAL={coffee:['#6B4A3A','#C9A27E'],gym:['#2E3440','#6C7A89'],beach:['#7EC8E3','#F2D7A0'],office:['#DDE3EA','#9AA6B2'],party:['#2A1E44','#3B2A55'],
  grocery:['#EDEBE4','#BFC6C2'],campus:['#9FD0F0','#86B86A'],park:['#A8DAF5','#7DBB5C'],rooftop:['#F7A86B','#5A5A66'],restaurant:['#5B2D35','#8E6B54'],
  library:['#7A5A44','#A68A6D'],club:['#140F2C','#241A3E'],mall:['#F1EDE6','#CFC7BB'],dogpark:['#A8DAF5','#79B85A']};
function setting(x,t){const S=SPEC.setting,[wall,floor]=PAL[S]||PAL.coffee,N=SPEC.night;const r=rng(S.length*31);
  x.fillStyle=wall;x.fillRect(-2000,-2000,5000,2000+G-120);x.fillStyle=floor;x.fillRect(-2000,G-130,5000,2000);
  const out=['beach','campus','park','rooftop','dogpark'].includes(S);
  if(out){let g=x.createLinearGradient(0,0,0,G);g.addColorStop(0,N?'#120F2C':'#5FA8E8');g.addColorStop(1,N?'#3F3480':(S==='rooftop'?'#F7A86B':'#CDEBFA'));x.fillStyle=g;x.fillRect(-2000,-2000,5000,2000+G-130)}
  if(S==='beach'){x.fillStyle='#2F8FC4';x.fillRect(-2000,G-420,5000,300);x.fillStyle='rgba(255,255,255,.6)';for(let i=0;i<10;i++)x.fillRect(-200+i*150+Math.sin(t+i)*20,G-300+i%3*40,90,8);
    x.fillStyle='#FFD86B';x.beginPath();x.arc(860,520,110,0,7);x.fill();x.fillStyle='#E8505B';x.beginPath();x.arc(150,G-430,170,Math.PI,0);x.fill();x.fillStyle='#fff';x.fillRect(146,G-430,8,300)}
  if(S==='campus'){x.fillStyle='#E9E1D0';x.fillRect(100,520,880,G-650);x.fillStyle='#CFC4AE';x.beginPath();x.moveTo(60,520);x.lineTo(540,330);x.lineTo(1020,520);x.fill();for(let i=0;i<6;i++){x.fillStyle='#F5EFE2';x.fillRect(170+i*140,560,50,G-700)}}
  if(S==='park'||S==='dogpark'){for(const tx of [60,980,-200,1250]){x.fillStyle='#6B4A2E';x.fillRect(tx-18,G-520,36,400);x.fillStyle='#4E9A3F';x.beginPath();x.arc(tx,G-560,150,0,7);x.fill()}
    x.fillStyle='#D8C9A8';x.fillRect(-2000,G-150,5000,40);if(S==='dogpark'){x.strokeStyle='#8a8a8a';x.lineWidth=6;for(let i=-10;i<30;i++){x.beginPath();x.moveTo(i*60,G-300);x.lineTo(i*60,G-140);x.stroke()}x.beginPath();x.moveTo(-600,G-300);x.lineTo(1800,G-300);x.stroke()}}
  if(S==='rooftop'){for(let i=0;i<14;i++){x.fillStyle=N?'#241d48':'#7d6a8a';const bh=200+r()*500;x.fillRect(-300+i*110,G-300-bh,96,bh);if(N){x.fillStyle='rgba(255,220,150,.8)';for(let k=0;k<8;k++)x.fillRect(-290+i*110+r()*70,G-290-r()*bh,8,10)}}
    x.fillStyle='#3a3a44';x.fillRect(-2000,G-330,5000,16);for(let i=-20;i<40;i++)x.fillRect(i*50,G-330,6,200)}
  if(S==='coffee'||S==='restaurant'){x.fillStyle='#3A2A22';x.fillRect(560,G-420,700,290);x.fillStyle='#2b201a';x.fillRect(620,380,380,240);x.fillStyle='#F3E6C8';x.font='800 40px Arial';x.fillText(S==='coffee'?'MENU':'SPECIALS',690,440);
    for(let i=0;i<4;i++)x.fillRect(650,470+i*36,200+r()*80,8);for(let i=0;i<4;i++){x.strokeStyle='#E8C170';x.lineWidth=4;x.beginPath();x.moveTo(140+i*260,0);x.lineTo(140+i*260,300);x.stroke();x.fillStyle='#FFE29A';x.beginPath();x.arc(140+i*260,320,30,0,7);x.fill()}}
  if(S==='gym'){x.fillStyle='#B8C6D6';x.fillRect(80,300,920,560);x.fillStyle='rgba(255,255,255,.25)';x.fillRect(120,330,200,500);for(let i=0;i<5;i++){x.fillStyle='#1d1f26';x.fillRect(150+i*180,G-260,120,22);x.beginPath();x.arc(150+i*180,G-249,34,0,7);x.arc(270+i*180,G-249,34,0,7);x.fill()}
    x.fillStyle='#E4493F';x.font='900 70px Arial';x.fillText('NO EXCUSES',260,250)}
  if(S==='office'){for(let i=0;i<3;i++){x.fillStyle='#B0B8C4';x.fillRect(-60+i*420,G-330,330,26);x.fillStyle='#2b3140';x.fillRect(20+i*420,G-520,170,120);x.fillStyle='#5FA8E8';x.fillRect(30+i*420,G-510,150,100)}x.fillStyle='#fff';x.fillRect(300,240,480,260);x.fillStyle='#9AA6B2';for(let i=0;i<5;i++)x.fillRect(330,280+i*40,300+r()*100,10)}
  if(S==='party'||S==='club'){for(let i=0;i<16;i++){x.fillStyle=['#FF6B5E','#F6B73C','#2DB2AE','#7A56A0','#F0507F'][i%5];x.globalAlpha=.6+.4*Math.sin(t*4+i);x.beginPath();x.arc(i*80-40,180+Math.sin(i)*30,16,0,7);x.fill()}x.globalAlpha=1;
    x.fillStyle='#111';x.fillRect(40,G-560,150,420);x.fillRect(890,G-560,150,420);x.fillStyle='#333';for(const sx of [115,965]){x.beginPath();x.arc(sx,G-440,48,0,7);x.arc(sx,G-260,60,0,7);x.fill()}
    if(S==='club'){for(let i=0;i<6;i++){x.fillStyle=`rgba(${[240,45,180][i%3]},${[80,180,120][i%3]},255,.12)`;x.beginPath();x.moveTo(540,0);x.lineTo(i*220-100+Math.sin(t*2+i)*100,G);x.lineTo(i*220+20+Math.sin(t*2+i)*100,G);x.fill()}}}
  if(S==='grocery'||S==='mall'){for(let k=0;k<3;k++){x.fillStyle='#8a8f96';x.fillRect(-100+k*420,320,340,G-460);for(let row=0;row<5;row++)for(let c=0;c<6;c++){x.fillStyle=['#E4493F','#F6B73C','#2DB2AE','#7A56A0','#4E9A3F'][(row+c+k)%5];x.fillRect(-90+k*420+c*55,340+row*150,44,110)}}
    x.fillStyle='#2F6FDB';x.fillRect(300,180,480,90);x.fillStyle='#fff';x.font='900 56px Arial';x.fillText(S==='grocery'?'FRESH MARKET':'SALE 50% OFF',S==='grocery'?330:320,245)}
  if(S==='library'){for(let k=0;k<4;k++){x.fillStyle='#5a3f2c';x.fillRect(-60+k*300,260,260,G-400);for(let row=0;row<6;row++)for(let c=0;c<9;c++){x.fillStyle=['#8E3B46','#3A5C9A','#C9A227','#4E7A4E','#7A56A0'][(row*3+c+k)%5];x.fillRect(-50+k*300+c*27,280+row*150,22,120)}}}
  if(N&&!out){x.fillStyle='rgba(15,10,40,.35)';x.fillRect(-2000,-2000,5000,5000)}
  x.fillStyle='rgba(0,0,0,.12)';x.fillRect(-2000,G-130,5000,10)}
// ---- NEAR phone insert
function phoneInsert(x,t){const b=beatAt(t),k=seg(t,TIMES[b],TIMES[b]+.45),y0=lerp(2100,0,ease(k));x.save();x.translate(0,y0);
  let g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#2A1F48');g.addColorStop(1,'#140F2C');x.fillStyle=g;x.fillRect(0,0,W,H);
  const PX=150,PY=260,PW=780,PH=1420;x.fillStyle='#0d0b14';x.beginPath();x.roundRect(PX-22,PY-22,PW+44,PH+44,96);x.fill();x.fillStyle='#000';x.beginPath();x.roundRect(PX,PY,PW,PH,78);x.fill();
  x.fillStyle='#fff';x.font='800 64px Arial';x.textAlign='left';x.fillText('Encounters',PX+50,PY+200);x.font='500 34px Arial';x.fillStyle='#ddd';x.fillText(`You crossed paths with ${SPEC.count||27} people today`,PX+50,PY+262);
  const rows=(SPEC.rows||[]).slice(0,4);while(rows.length<4)rows.push('Nearby');
  rows.forEach((r,i)=>{const ry=PY+360+i*190;x.fillStyle=i===0?'#2a1530':'#111';x.beginPath();x.roundRect(PX+30,ry-70,PW-60,160,30);x.fill();
    x.fillStyle=i===0?'#2DB2AE':['#7A56A0','#3A5C9A','#B26AA6'][i-1];x.beginPath();x.arc(PX+110,ry+10,54,0,7);x.fill();
    x.fillStyle='#fff';x.font='700 40px Arial';x.fillText(i===0?(SPEC.rowTitle||'Was here too'):'Someone nearby',PX+190,ry);x.font='500 32px Arial';x.fillStyle='#aaa';x.fillText(String(r).slice(0,28),PX+190,ry+50);
    if(i===0){const on=uOf(t)>.55;x.lineWidth=4;x.strokeStyle='#F0507F';x.fillStyle=on?'#F0507F':'rgba(0,0,0,0)';x.beginPath();x.roundRect(PX+PW-230,ry-30,170,76,38);x.fill();x.stroke();x.fillStyle=on?'#fff':'#F0507F';x.font='700 36px Arial';x.textAlign='center';x.fillText(on?'Sent':'Say hi',PX+PW-145,ry+20);x.textAlign='left'}});
  x.fillStyle='#F0507F';x.beginPath();x.roundRect(PX+PW/2-120,PY+PH-150,240,84,42);x.fill();x.fillStyle='#fff';x.font='900 44px Arial';x.textAlign='center';x.fillText('NEAR',PX+PW/2,PY+PH-94);x.textAlign='left';x.restore()}
// ---- cameras
function camFor(b,u){const c=(SPEC.beats[b]||{}).cam||'wide';
  if(c==='wide')return {x:540,y:lerp(1060,1040,u),z:lerp(1.2,1.27,u),b:[2,0,0]};
  const i=c==='hero'?0:+c;const px=POS[i]??540,hy=G-560;
  if(c==='two')return {x:(POS[0]+POS[1])/2,y:hy+120,z:1.5,b:[4,0,0]};
  return {x:px,y:hy+140,z:lerp(2.1,2.35,ease(u)),b:[6,0,0]}}
const cuts=[];for(let i=0;i<9;i++)cuts.push(Math.round(TIMES[i]*30));cuts.push(Math.round(TIMES[10]*30));
FILM={dur:TIMES[10],cuts,fadeIn:.25,fadeOut:.5,
 cam(s,u,t){return camFor(s,u)},
 draw(t,cam,s){const b=s;if((SPEC.beats[b]||{}).cam==='phone'){const x=layer('ins',null);phoneInsert(x,t);comp([['ins']]);return}
  let x=layer('set',cam);setting(x,t);const a=layer('act',cam);
  const ps=SPEC.cast.map((c,i)=>pose(i,t));ps.forEach((p,i)=>{if(p&&i>0)softShadow(a,p.x,G+4,110*p.s,12*p.s)});
  ps.forEach((p,i)=>{if(!p||i===0)return;actor(a,'c'+i,CH[i],p,cam);if(p.phone&&p._h)drawPhone(a,p)});
  const h=ps[0];if(h){softShadow(a,h.x,G+4,110*h.s,12*h.s);actor(a,'hero',CH[0],h,cam);if(h.phone&&h._h)drawPhone(a,h)}
  comp([['set',cam.b[0]],['act',0]])},
 plants(){return {}}};
function drawPhone(x,p){const hx=p.x+p._h.r[0]*p.s,hy=p.y+p._h.r[1]*p.s;x.fillStyle='#111';x.beginPath();x.roundRect(hx-18,hy-60,40,72,8);x.fill();x.fillStyle='#F0507F';x.fillRect(hx-12,hy-52,28,52)}
