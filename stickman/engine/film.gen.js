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
  shock:{wide:1,brow:1.1,open:.3},cringe:{brow:1.2,mouth:-.4,sad:.4},smug:{mouth:.45,brow:-.3},angry:{brow:-.8,mouth:-.4},confused:{brow:.9,tilt:.12},sleep:{blink:1,tilt:.28,mouth:.1,headY:14}};
function pose(i,t){const b=beatAt(t),u=uOf(t),bt=SPEC.beats[b]||{},a=(bt.acts||{})[i]||{},here=HERE[b][i];if(!here)return null;
  const s=i===0?.74:.7,face=POS[i]<540?1:-1;let x=POS[i];
  const p={x,y:standY(G,s),s,face:a.face?(a.face==='left'?-1:1):face,breath:t*2+i,blink:blinkAt(t,[1.3+i,4.2+i*.7,8.1+i,12.5+i*.3,17.3,22.1+i,27.4])};
  Object.assign(p,MOOD[a.mood||'neutral']||{});
  const look=a.look||'hero';if(look==='away')p.look=-p.face*.8;else if(look==='down')p.lookY=1;else if(look==='hero'&&i>0)p.look=(POS[0]-x)/Math.abs(POS[0]-x||1)*p.face*.6;else p.look=.4;
  const act=a.act||'idle',w=Math.sin(t*9);
  if(a.item){p.item=a.item;if(act==='idle'||act==='crossarms'){p.hands={...(p.hands||{}),r:[80,70]};p.showH={...(p.showH||{}),r:true};if(p.tuck)p.tuck.r=false}}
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
  if(SPEC.setting==='cab'&&i===0){p.noLegs=true;p.s=.95;p.y=standY(G+120,.95);x=540}
  if(SPEC.setting==='cab'&&i>0)return null;
  p.x=x;return p}
// ---- the 12 settings
const PAL={coffee:['#6B4A3A','#C9A27E'],gym:['#2E3440','#6C7A89'],beach:['#7EC8E3','#F2D7A0'],office:['#DDE3EA','#9AA6B2'],party:['#2A1E44','#3B2A55'],
  grocery:['#EDEBE4','#BFC6C2'],campus:['#9FD0F0','#86B86A'],park:['#A8DAF5','#7DBB5C'],rooftop:['#F7A86B','#5A5A66'],restaurant:['#5B2D35','#8E6B54'],
  library:['#7A5A44','#A68A6D'],gas:['#9FD0F0','#6E6E78'],diner:['#B8473F','#D9C7A6'],shop:['#5E6470','#4A4E57'],restarea:['#A8DAF5','#7DBB5C'],cab:['#1d1830','#2a2440'],dock:['#C9C2B0','#7d786c'],club:['#140F2C','#241A3E'],mall:['#F1EDE6','#CFC7BB'],dogpark:['#A8DAF5','#79B85A']};
function setting(x,t){const S=SPEC.setting,[wall,floor]=PAL[S]||PAL.coffee,N=SPEC.night;const r=rng(S.length*31);
  x.fillStyle=wall;x.fillRect(-2000,-2000,5000,2000+G-120);x.fillStyle=floor;x.fillRect(-2000,G-130,5000,2000);
  const out=['beach','campus','park','rooftop','dogpark','gas','restarea'].includes(S);
  if(out){let g=x.createLinearGradient(0,0,0,G);g.addColorStop(0,N?'#120F2C':'#5FA8E8');g.addColorStop(1,N?'#3F3480':(S==='rooftop'?'#F7A86B':'#CDEBFA'));x.fillStyle=g;x.fillRect(-2000,-2000,5000,2000+G-130)}
  if(S==='beach'){x.fillStyle='#2F8FC4';x.fillRect(-2000,G-420,5000,300);x.fillStyle='rgba(255,255,255,.6)';for(let i=0;i<10;i++)x.fillRect(-200+i*150+Math.sin(t+i)*20,G-300+i%3*40,90,8);
    x.fillStyle='#FFD86B';x.beginPath();x.arc(860,520,110,0,7);x.fill();x.fillStyle='#E8505B';x.beginPath();x.arc(150,G-430,170,Math.PI,0);x.fill();x.fillStyle='#fff';x.fillRect(146,G-430,8,300)}
  if(S==='gas'){x.fillStyle='#E9E4D8';x.fillRect(-300,200,1700,90);x.fillStyle='#E4493F';x.fillRect(-300,200,1700,24);for(const px of [120,960]){x.fillStyle='#ccc';x.fillRect(px-20,290,40,G-420)}
    for(const px of [300,780]){x.fillStyle='#2F6FDB';x.fillRect(px-60,G-560,120,430);x.fillStyle='#fff';x.fillRect(px-44,G-520,88,70);x.fillStyle='#111';x.font='800 34px Arial';x.fillText(N?'$4.29':'$3.99',px-46,G-470);x.fillStyle='#222';x.fillRect(px+60,G-460,14,180)}
    x.fillStyle='#F6B73C';x.font='900 64px Arial';x.fillText('DIESEL',400,270)}
  if(S==='diner'){x.fillStyle='#F3E6C8';x.fillRect(-200,G-430,1500,300);x.fillStyle='#8E2B2B';x.fillRect(-200,G-450,1500,30);for(let i=0;i<5;i++){x.fillStyle='#8E2B2B';x.fillRect(40+i*230,G-260,34,130);x.beginPath();x.arc(57+i*230,G-270,40,0,7);x.fill()}
    x.fillStyle='#2b201a';x.fillRect(240,300,600,220);x.fillStyle='#F3E6C8';x.font='800 50px Arial';x.fillText('TRUCKERS SPECIAL',270,380);x.font='600 36px Arial';x.fillText('Eggs + coffee $6.99',300,450)}
  if(S==='shop'){x.fillStyle='#3a3e46';x.fillRect(100,300,880,G-430);x.strokeStyle='#5a5e66';x.lineWidth=6;for(let i=0;i<9;i++){x.beginPath();x.moveTo(100,330+i*95);x.lineTo(980,330+i*95);x.stroke()}
    x.fillStyle='#F6B73C';x.font='900 60px Arial';x.fillText('DIESEL REPAIR',280,250);x.fillStyle='#E4493F';x.fillRect(60,G-300,180,170);x.fillStyle='#111';for(let i=0;i<5;i++)x.fillRect(70,G-290+i*32,160,8)}
  if(S==='restarea'){x.fillStyle='#8a7a66';x.fillRect(560,G-560,520,430);x.fillStyle='#6a5a48';x.beginPath();x.moveTo(520,G-560);x.lineTo(820,G-700);x.lineTo(1120,G-560);x.fill();x.fillStyle='#1d5a2a';x.fillRect(60,280,420,170);x.fillStyle='#fff';x.font='800 54px Arial';x.fillText('REST AREA',90,350);x.font='600 34px Arial';x.fillText('No overnight parking',90,410)}
  if(S==='dock'){for(let i=-2;i<4;i++){const dx=i*420+120;x.fillStyle='#7d786c';x.fillRect(dx,G-620,320,440);x.strokeStyle='rgba(40,40,40,.25)';x.lineWidth=5;for(let k=1;k<8;k++){x.beginPath();x.moveTo(dx,G-620+k*55);x.lineTo(dx+320,G-620+k*55);x.stroke()}}
    x.fillStyle='#1F3A6B';x.fillRect(260,200,560,110);x.fillStyle='#fff';x.font='900 66px Arial';x.fillText('RECEIVING',345,280)}
  if(S==='cab'){const off=(t*900)%400;let g=x.createLinearGradient(0,0,0,900);g.addColorStop(0,N?'#120F2C':'#5FA8E8');g.addColorStop(1,N?'#3F3480':'#CDEBFA');x.fillStyle=g;x.fillRect(-400,-400,1900,1300);
    x.fillStyle=N?'#1c1830':'#6a6a74';x.beginPath();x.moveTo(-400,900);x.lineTo(470,620);x.lineTo(610,620);x.lineTo(1500,900);x.fill();x.fillStyle='#F3E6A0';for(let i=0;i<5;i++){const k=((i*400+off)%2000)/2000,yy=620+k*280,w=4+k*26;x.fillRect(540-w/2,yy,w,10+k*50)}
    x.fillStyle='#1d1830';x.fillRect(-400,880,1900,1600);x.strokeStyle='#0d0b18';x.lineWidth=60;x.strokeRect(-30,-30,1140,950);x.fillStyle='#2a2440';x.fillRect(-400,G-300,1900,400);
    }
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
function truInsert(x,t){const b=beatAt(t),k=seg(t,TIMES[b],TIMES[b]+.45);x.save();x.translate(0,lerp(2100,0,ease(k)));x.fillStyle='#0B1220';x.fillRect(0,0,W,H);
  const PX=150,PY=280,PW=780,PH=1380;x.fillStyle='#0d0b14';x.beginPath();x.roundRect(PX-22,PY-22,PW+44,PH+44,96);x.fill();x.fillStyle='#0B1220';x.beginPath();x.roundRect(PX,PY,PW,PH,78);x.fill();
  x.fillStyle='#0066FF';x.beginPath();x.roundRect(PX+40,PY+110,PW-80,110,28);x.fill();x.fillStyle='#fff';x.font='900 58px Arial';x.textAlign='center';x.fillText('TruLoader',PX+PW/2,PY+186);x.textAlign='left';
  x.font='700 38px Arial';x.fillStyle='#9fb3d9';x.fillText('Loads near you · all boards',PX+50,PY+300);const L=(SPEC.rows||[]).slice(0,3);
  L.forEach((l,i)=>{const ly=PY+360+i*300,[lane,rate]=String(l).split('|');x.fillStyle=i===0?'#13254a':'#121a2e';x.beginPath();x.roundRect(PX+30,ly,PW-60,260,30);x.fill();
    x.fillStyle='#fff';x.font='800 42px Arial';x.fillText(lane||'',PX+70,ly+75);x.fillStyle='#FDC902';x.font='900 64px Arial';x.fillText(rate||'',PX+70,ly+160);x.fillStyle=i===0?'#3ddc84':'#9fb3d9';x.font='700 34px Arial';x.fillText('✓ Broker check',PX+70,ly+220)});
  const on=uOf(t)>.55;x.fillStyle=on?'#3ddc84':'#0066FF';x.beginPath();x.roundRect(PX+PW-300,PY+470,220,84,42);x.fill();x.fillStyle='#fff';x.font='800 40px Arial';x.textAlign='center';x.fillText(on?'Booked ✓':'Book',PX+PW-190,PY+526);x.textAlign='left';x.restore()}
function phoneInsert(x,t){if(SPEC.brand==='truloader')return truInsert(x,t);const b=beatAt(t),k=seg(t,TIMES[b],TIMES[b]+.45),y0=lerp(2100,0,ease(k));x.save();x.translate(0,y0);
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
  const i=c==='hero'?0:+c;const px=SPEC.setting==='cab'?540:(POS[i]??540),hy=SPEC.setting==='cab'?G-420:G-560;
  if(c==='two')return {x:(POS[0]+POS[1])/2,y:hy+120,z:1.5,b:[4,0,0]};
  return {x:px,y:hy+140,z:lerp(2.1,2.35,ease(u)),b:[6,0,0]}}
const cuts=[];for(let i=0;i<9;i++)cuts.push(Math.round(TIMES[i]*30));cuts.push(Math.round(TIMES[10]*30));
FILM={dur:TIMES[10],cuts,fadeIn:.25,fadeOut:.5,
 cam(s,u,t){return camFor(s,u)},
 draw(t,cam,s){const b=s;if((SPEC.beats[b]||{}).cam==='phone'){const x=layer('ins',null);phoneInsert(x,t);comp([['ins']]);return}
  let x=layer('set',cam);setting(x,t);const a=layer('act',cam);
  const ps=SPEC.cast.map((c,i)=>pose(i,t));ps.forEach((p,i)=>{if(p&&i>0)softShadow(a,p.x,G+4,110*p.s,12*p.s)});
  ps.forEach((p,i)=>{if(!p||i===0)return;actor(a,'c'+i,CH[i],p,cam);if(p.phone&&p._h)drawPhone(a,p);if(p.item&&p._h&&p._h.r)drawItem(a,p)});
  const h=ps[0];if(h){softShadow(a,h.x,G+4,110*h.s,12*h.s);actor(a,'hero',CH[0],h,cam);if(h.phone&&h._h)drawPhone(a,h);if(h.item&&h._h&&h._h.r)drawItem(a,h)}
  if(SPEC.setting==='cab'){a.fillStyle='#24203a';a.fillRect(-600,G-230,2300,1400);a.fillStyle='#3a3456';a.fillRect(-600,G-240,2300,30);a.strokeStyle='#0f0d18';a.lineWidth=34;a.beginPath();a.ellipse(560,G-250,230,80,0,Math.PI,0);a.stroke();a.fillStyle='#FDC902';a.fillRect(820,G-180,90,40)}
  comp([['set',cam.b[0]],['act',0]])},
 plants(){return {}}};
function drawPhone(x,p){const hx=p.x+p._h.r[0]*p.s,hy=p.y+p._h.r[1]*p.s;x.fillStyle='#111';x.beginPath();x.roundRect(hx-18,hy-60,40,72,8);x.fill();x.fillStyle='#F0507F';x.fillRect(hx-12,hy-52,28,52)}

// Dec 10 (owner: "a clipboard which showed no clipboard"): props in hand — beat acts {"item": "clipboard"|"coffee"|"cup"|"nozzle"|"wrench"|"receipt"|"can"|"keys"|"cash"|"bag"|"paper"}
function drawItem(x,p){const k=p.s,hx=p.x+p._h.r[0]*k,hy=p.y+p._h.r[1]*k,f=p.face||1;x.save();x.translate(hx,hy);x.scale(k*f*1.4,k*1.4);x.lineJoin='round';x.lineCap='round';
const R=(c,a,b,w,h,r=6)=>{x.fillStyle=c;x.beginPath();x.roundRect(a,b,w,h,r);x.fill()},L=(c,w,pts)=>{x.strokeStyle=c;x.lineWidth=w;x.beginPath();pts.forEach(([a,b],i)=>i?x.lineTo(a,b):x.moveTo(a,b));x.stroke()};
switch(p.item){
case 'clipboard':R('#8A5A2B',-6,-90,70,96,8);R('#FFFFFF',0,-80,58,80,3);R('#9AA3AD',18,-98,22,14,4);for(let i=0;i<4;i++)L('#7C8794',4,[[8,-62+i*16],[48,-62+i*16]]);break;
case 'paper':case 'receipt':R('#FFFFFF',-4,-80,48,86,3);for(let i=0;i<5;i++)L('#9AA3AD',4,[[4,-66+i*14],[36,-66+i*14]]);if(p.item==='receipt')L('#E2483D',5,[[4,-4],[36,-4]]);break;
case 'coffee':case 'cup':R('#FFFFFF',-8,-56,44,60,6);R('#6B4229',-8,-40,44,16,0);R('#2B2B2B',-12,-62,52,10,4);break;
case 'can':R('#1FA35C',-4,-60,34,66,8);R('#C9D1D9',-4,-64,34,8,4);R('#F6E14B',0,-36,26,14,3);break;
case 'nozzle':R('#2B2B2B',-10,-30,30,46,8);L('#2B2B2B',10,[[8,-24],[56,-44],[70,-40]]);L('#111',8,[[-2,14],[-40,60],[-60,140]]);R('#F6B73C',-6,-14,22,10,3);break;
case 'wrench':L('#9AA3AD',12,[[0,0],[70,-70]]);x.strokeStyle='#9AA3AD';x.lineWidth=12;x.beginPath();x.arc(80,-80,16,.6,5.6);x.stroke();break;
case 'keys':x.strokeStyle='#C9A227';x.lineWidth=6;x.beginPath();x.arc(10,-10,14,0,7);x.stroke();L('#C9A227',8,[[18,-2],[50,24]]);L('#C9A227',6,[[40,16],[46,8]]);break;
case 'cash':R('#4E9A3F',-6,-40,72,40,4);R('#7FC36A',2,-32,56,24,3);x.fillStyle='#2F6B24';x.font='bold 22px sans-serif';x.fillText('$',22,-12);break;
case 'bag':R('#C99068',-20,-10,60,70,6);L('#8A5A3B',6,[[-6,-10],[0,-30],[20,-30],[26,-10]]);break;}
x.restore()}
