// "This is why you get no women" — Wynwood, Saturday night. One street world + the hero's room + a phone insert.
// Voice lines start (film time): 0.5 hook · 2.56 Wynwood · 6.48 she looks · 10.48 boys crazy · 16.05 walks past ·
// 19.96 home · 23.99 your boy opens NEAR · 29.11 same girl · 33.01 be honest. Ends 35.8.
const HX=760, FX=500, WX=1280, S0=.66;                 // fixed street positions: hero, friend, woman
const sY=s=>standY(GY,s);
const pass=makeWalk({pts:[[WX,GY],[-400,GY+40]],t0:16.4,t1:19.6,steps:9,s:.7});
function hero(t){const p={x:HX,y:sY(S0),s:S0,face:1,breath:t*2.2,blink:blinkAt(t,[1.4,5.2,12.1,15.2,31,34.5])};
  p.look=kf(t,[[0,0],[6.4,.6],[8.6,.6],[8.7,.1],[10.4,.1],[16,.8],[19,-.6]]);
  p.lookY=kf(t,[[0,0],[8.6,0],[8.8,1],[10.3,1],[10.5,0]]);
  p.sad=kf(t,[[0,.4],[6,.2],[8.6,.6],[13,.3],[16,.5],[19,.9],[30,.9]]);
  p.brow=kf(t,[[0,0],[13.3,0],[13.5,1.2],[15.8,1.2],[16,.3]]);
  p.wide=kf(t,[[13.3,0],[13.5,1],[15.8,1],[16,0]]);
  p.mouth=kf(t,[[0,-.25],[6,-.1],[8.6,-.35],[13.4,-.1],[16,-.5],[30,-.55]]);
  p.open=kf(t,[[13.3,0],[13.5,.25],[15.6,.25],[15.9,0]]);
  p.tilt=kf(t,[[8.6,0],[8.8,.12],[10.3,.12],[10.6,0]]);
  if(t>28.5){p.x=420}
  return p}
function friend(t){
  if(t>28.5){return {x:960,y:sY(S0),s:S0,face:1,breath:t*2.4,laugh:t>30.5&&t<32,mouth:.8,look:.5,blink:blinkAt(t,[29.8,32.6])}}
  const hype=seg(t,10.3,10.8)*(1-seg(t,13.2,13.6));
  const p={x:FX,y:sY(S0),s:S0,face:1,breath:t*2.4,look:.7,mouth:kf(t,[[0,.5],[10.3,.5],[10.6,1],[13.3,1],[13.6,.5]]),blink:blinkAt(t,[3.3,7.4,17.6])};
  if(hype>0){const w=Math.sin(t*14)*.5+.5;p.open=.35+talk(t,10.4,13.3)*.8;p.brow=.8;p.hands={l:[-120-w*20,-120+w*30],r:[120+w*20,-140+(1-w)*30]};p.showH={l:true,r:true};p.headY=-Math.abs(Math.sin(t*9))*10}
  return p}
function woman(t){
  if(t>=16.4&&t<19.7){const w=pass.at(t),p={x:w.c[0],y:standY(w.c[1],w.s),s:w.s,face:-1,breath:t*2,look:0,mouth:.3,sad:-.1};return walkPose(p,w)}
  if(t>28.5){return {x:1150,y:sY(S0),s:S0,face:-1,breath:t*2,laugh:t>30.2&&t<31.6,mouth:.9,look:-.4,blink:blinkAt(t,[29.5,32.2])}}
  const p={x:WX,y:sY(S0),s:S0,face:-1,breath:t*2,look:kf(t,[[0,0],[6.3,0],[6.6,-.8],[10,-.8],[10.4,-.2]]),mouth:kf(t,[[0,.2],[6.5,.2],[6.9,.75],[9.8,.75],[10.2,.3]]),blink:blinkAt(t,[4.1,8.1,14.6]),sad:-.1};
  p.brow=kf(t,[[6.5,0],[7,.6],[9.8,.6],[10.2,0]]);return p}
// phone insert (screen space): your boy's NEAR screen, the "Pin" turns pink at the tap
function phoneInsert(x,t){const k=seg(t,24,24.5),y0=lerp(2100,0,ease(k));x.save();x.translate(0,y0);
  let g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#2A1F48');g.addColorStop(1,'#140F2C');x.fillStyle=g;x.fillRect(0,0,W,H);
  const PX=150,PY=260,PW=780,PH=1420;x.fillStyle='#0d0b14';x.beginPath();x.roundRect(PX-22,PY-22,PW+44,PH+44,96);x.fill();x.fillStyle='#000';x.beginPath();x.roundRect(PX,PY,PW,PH,78);x.fill();
  x.fillStyle='#0d0b14';x.beginPath();x.roundRect(PX+PW/2-90,PY+26,180,48,24);x.fill();
  x.fillStyle='#fff';x.font='800 64px Arial';x.textAlign='left';x.fillText('Encounters',PX+50,PY+200);
  x.font='500 34px Arial';x.fillStyle='#ddd';x.fillText('You crossed paths with 31 people tonight',PX+50,PY+262);
  const rows=[['Wynwood Walls','9:41 PM'],['Panther Coffee','9:12 PM'],['NW 2nd Ave','8:55 PM'],['Wynwood Marketplace','8:30 PM']];
  rows.forEach((r,i)=>{const ry=PY+360+i*190;x.fillStyle=i===0?'#2a1530':'#111';x.beginPath();x.roundRect(PX+30,ry-70,PW-60,160,30);x.fill();
    x.fillStyle=i===0?'#2DB2AE':['#7A56A0','#3A5C9A','#B26AA6'][i-1];x.beginPath();x.arc(PX+110,ry+10,54,0,7);x.fill();
    x.fillStyle='#fff';x.font='700 40px Arial';x.fillText(i===0?'She was here too':'Someone nearby',PX+190,ry);x.font='500 32px Arial';x.fillStyle='#aaa';x.fillText(`${r[0]} · ${r[1]}`,PX+190,ry+50);
    if(i===0){const on=t>26.2;x.lineWidth=4;x.strokeStyle='#F0507F';x.fillStyle=on?'#F0507F':'rgba(0,0,0,0)';x.beginPath();x.roundRect(PX+PW-230,ry-30,170,76,38);x.fill();x.stroke();x.fillStyle=on?'#fff':'#F0507F';x.font='700 36px Arial';x.textAlign='center';x.fillText(on?'Pinned':'Pin',PX+PW-145,ry+20);x.textAlign='left'}});
  const tp=seg(t,25.7,26.2)*(1-seg(t,26.5,26.9));if(tp>0){x.fillStyle=`rgba(255,255,255,${.35*tp})`;x.beginPath();x.arc(PX+PW-145,PY+370,40+30*seg(t,26,26.5),0,7);x.fill()}
  x.fillStyle='#F0507F';x.beginPath();x.roundRect(PX+PW/2-120,PY+PH-150,240,84,42);x.fill();x.fillStyle='#fff';x.font='900 44px Arial';x.textAlign='center';x.fillText('NEAR',PX+PW/2,PY+PH-94);x.textAlign='left';
  x.restore()}
FILM={dur:36.4,cuts:[0,75,192,258,312,402,480,597,717,870,987,1092],fadeIn:.3,fadeOut:.6,
 cam(s,u,t){return [
   {x:HX,y:lerp(520,500,u),z:lerp(2.5,2.9,ease(u)),b:[10,6,0]},
   {x:lerp(880,900,u),y:lerp(760,740,u),z:1.28,b:[3,1.5,0]},
   {x:WX-20,y:510,z:lerp(2.6,2.8,u),b:[12,7,0]},
   {x:HX,y:lerp(560,620,ease(u)),z:2.7,b:[12,7,0]},
   {x:FX+60,y:520,z:lerp(2.1,2.3,u),b:[10,6,0]},
   {x:HX,y:500,z:lerp(2.8,3.3,ease(u)),b:[12,7,0]},
   {x:lerp(1050,640,ease(u)),y:760,z:1.3,b:[3,1.5,0]},
   {x:650,y:lerp(560,540,u),z:lerp(1.9,2.1,u),b:[6,3,0]},
   {x:540,y:960,z:1,b:[0,0,0]},
   {x:lerp(790,800,u),y:760,z:1.28,b:[3,1.5,0]},
   {x:420,y:lerp(520,490,u),z:lerp(2.5,3.1,ease(u)),b:[12,7,0]}][s]},
 draw(t,cam,s){
  if(s===8){const x=layer('ins',null);phoneInsert(x,t);comp([['ins']]);return}
  if(s===7){let x=layer('room',cam);drawRoom(x,true,t,0);const h=layer('hero',cam);
    actor(h,'hero',HERO,{x:650,y:560,s:1,face:1,noLegs:true,breath:t*1.6,look:.1,lookY:-1,sad:.9,mouth:-.5,blink:blinkAt(t,[21.2,23.2]),tilt:-.08},cam);
    const f=layer('fg',cam);drawRoomTable(f,[[690,838]],[860]);comp([['room',cam.b[0]],['hero',0],['fg',0]]);return}
  let x=layer('sky',cam,.35);x.fillStyle='#3F3480';x.fillRect(-1500,-1500,4500,1200);streetSky(x,.2);x=layer('bld',cam,.65);streetBuildings(x);x=layer('gnd',cam);streetGround(x,.2);x.fillStyle='#231B3A';x.fillRect(-900,1290,3600,1400);
  const a=layer('act',cam);
  for(const c of [[1820,.6,GUEST_A],[-120,.6,GUEST_B]])actor(a,'g'+c[0],c[2],{x:c[0],y:sY(c[1]),s:c[1],face:c[0]>900?-1:1,breath:t*2+c[0],mouth:.5,look:.3},cam);
  const fp=friend(t),hp=hero(t),wp=woman(t);
  for(const p of [fp,hp,wp])softShadow(a,p.x,GY+4,110*p.s,12*p.s);
  actor(a,'friend',FRIEND,fp,cam);actor(a,'hero',HERO,hp,cam);
  if(!(t>19.7&&t<28.5))actor(a,'woman',WOMAN,wp,cam,'rgba(160,255,240,1)',-1);
  comp([['sky',cam.b[0]],['bld',cam.b[1]],['gnd',0],['act',cam.b[2]]]);reflect('act',GY+30,cam,.16,8)},
 plants(){return {woman:pass.plants()}}};
say(26.2,'tap');say(13.45,'freeze');say(24.05,'whoosh');

// ---- auto timing (pipeline/stickfilm.mjs): the story above was cut to the original voice; each new voiceover re-times it.
// ORIG = the original line starts (+ end), NEW = this film's line starts (+ end). Picture time maps piecewise between them.
const ORIG=[0,0.5,2.56,6.48,10.48,16.05,19.96,23.99,29.11,33.01,35.77,36.4],NEWT=/*NEW*/ORIG;
const pw=(t,a,b)=>{for(let i=1;i<a.length;i++)if(t<=a[i])return b[i-1]+(b[i]-b[i-1])*(t-a[i-1])/((a[i]-a[i-1])||1);return b[b.length-1]};
{const F0=FILM,oc=F0.cuts.map(f=>f/30),d=NEWT[NEWT.length-1];const cuts=oc.map(t=>Math.round(pw(t,ORIG,NEWT)*30));cuts[cuts.length-1]=Math.round(d*30);
 FILM={dur:d,cuts,fadeIn:.3,fadeOut:.6,cam:F0.cam,draw:(t,c,s,u)=>F0.draw(pw(t,NEWT,ORIG),c,s,u),plants:()=>({})}}
