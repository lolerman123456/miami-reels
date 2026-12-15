// ---- NEAR: Who Goes First ----
const NB="#1769FF";
function bg(st,col){ box(-100,-100,st.W+200,st.H+200,col); }
function lights(st,t){ for(let i=0;i<14;i++){ const x=i*st.W/13, y=st.safe.top+190+28*sin(i*.9);
  line([x-40,y-14,x+40,y-14],2.5,"#2a1a3a"); oval(x,y,9,12,(i+Math.floor(t*2))%3?"#FFD86B":"#FF7AA8"); } }
function phone(x,y,s,lit=true){ at(x,y,s,0,()=>{ box(-16,-28,32,56,ink,0,6); box(-12,-23,24,44,lit?"#9FC4FF":"#333",0,3); }); }
function crowd(t,st,{moods,look=0,phones=true,turn=0,front=-1,u=0}) {
  const p=st.isPortrait, mid=st.W/2;
  for(let i=0;i<9;i++){
    const row=Math.floor(i/3), s=1.25+(i%3-1)*.04;
    let x=mid+(i%3-1)*320-28, feet=830+row*430+[6,-4,10,-13,-9,15,-3,4,-11][i];
    if(i===front){ x=lerp(x,mid,u); feet=lerp(feet,1350,u); }
    const hand=phones&&i!==front?[[-30,96,-14,88],[35,102,63,145]]:undefined;
    pirate(t,x,feet-231*s,s,{id:8+i,bare:true,skirt:i===2||i===7,hair:i===7?"#DDAF24":"#211D1F",stance:(i%4-2)*5,
      look: i===front?0:(turn?-.5+ (i%3)*.5:look), gazeY: phones&&i!==front?.8:0, tilt:(i%3-1)*.06, mood:moods(i), arms:hand});
    if(hand) phone(x-14-28*0+0, feet-231*s+88*s, s*1.3);
  }
}
function party(t,st){ bg(st,"#5B3F8C"); lights(st,t); crowd(t,st,{moods:i=>i%3?"flat":"doubt"});
  if(t>.3) balloon(st,"Nobody knows anybody.",st.W/2-400,st.safe.top+20,800,120,st.W/2-30,st.safe.top+330,t-.3); }
function thinking(t,st){ bg(st,"#4A3577"); lights(st,t); crowd(t,st,{moods:i=>i%2?"sad":"doubt"});
  if(t>.6) balloon(st,"They don't want to talk to me.",st.W/2-440,st.safe.top+20,880,120,st.W/2+250,st.safe.top+330,t-.6); }
function train(t,st){ const p=st.isPortrait, mid=st.W/2;
  bg(st,"#9DB4C8"); const top=520, h=900;
  box(40,top,st.W-80,h,"#E8EEF3",6,40); for(let k=0;k<3;k++) box(90+k*320,top+60,260,230,"#26405A",5,18);
  const sh=(t*120)%320; for(let k=0;k<4;k++) line([90+((k*320-sh)%960+960)%960,top+70,140+((k*320-sh)%960+960)%960,top+280],8,"#ffffff33");
  line([mid,top+300,mid,top+h],10,"#8A9AAA");
  pirate(t,mid-230,top+h-231*1.3-10,1.3,{id:8,bare:true,look:.8,mood:t>2?"talk":"flat"});
  pirate(t,mid+230,top+h-231*1.3-10,1.3,{id:9,bare:true,skirt:true,hair:"#DDAF24",look:-.8,mood:t>2.6?"laugh":"o"});
  const a=ramp(t,.2,.4); c.save(); c.globalAlpha=a; st.drawText("CHICAGO, 2014",mid,st.safe.top+150,{size:96,weight:900,color:ink,family:lettering,align:"center"}); c.restore(); }
function predict(t,st){ const mid=st.W/2; bg(st,"#B4B4B4");
  pirate(t,mid,760,1.6,{id:10,bare:true,mood:"o",look:.2,tilt:-.1});
  st.drawText("PREDICTED:",mid,st.safe.top+150,{size:80,weight:900,color:ink,family:lettering,align:"center"});
  const u=snap(t,.4); at(mid,st.safe.top+290,Math.max(0,u),0,()=>st.drawText("AWKWARD",0,0,{size:120,weight:900,color:"#C21223",family:lettering,align:"center"})); }
function result(t,st){ const mid=st.W/2; bg(st,"#6C8F59");
  pirate(t,mid-220,720,1.45,{id:8,bare:true,look:.8,mood:"laugh"});
  pirate(t,mid+220,720,1.45,{id:9,bare:true,skirt:true,hair:"#DDAF24",look:-.8,mood:"smug"});
  if(t>.05&&t<1.4){ const u=snap(t,.05); at(mid,st.safe.top+260,u,-.12,()=>{ line([-260,0,260,0],0); st.drawText("AWKWARD",0,0,{size:120,weight:900,color:"#C21223",family:lettering,align:"center"}); line([-280,-50,280,50],16,ink);}); }
  if(t>1.4) { const u=snap(t,1.4); at(mid,st.safe.top+260,u,0,()=>st.drawText("BETTER TRIP",0,0,{size:110,weight:900,color:white,family:lettering,align:"center"})); }
  if(t>1.8) balloon(st,"Wait, you too?",mid-360,st.safe.top+380,720,120,mid-200,st.safe.top+600,t-1.8); }
function waiting(t,st){ bg(st,"#5B3F8C"); lights(st,t); crowd(t,st,{moods:i=>"flat"});
  const u=ramp(t,.4,1.2); c.save(); c.globalAlpha=u;
  for(let i=0;i<9;i++){ const x=st.W/2+(i%3-1)*320-28, y=830+Math.floor(i/3)*430-231*1.25-40; st.drawText("?",x+40,y-40,{size:80,weight:900,color:"#FFD86B",family:lettering,align:"center"}); }
  c.restore();
  if(t>1.6) balloon(st,"Who goes first?",st.W/2-330,st.safe.top+20,660,120,st.W/2,st.safe.top+330,t-1.6); }
function first(t,st){ bg(st,"#1769FF"); const u=Easing.easeOutCubic(ramp(t,0,.9));
  crowd(t,st,{moods:i=>i===4?"laugh":(t>1.4?"smug":"o"),phones:false,turn:t>1.2,front:4,u});
  if(t>.7&&t<1.9) balloon(st,"Hi!",st.W/2-150,1000,300,120,st.W/2-10,1100,t-.7);
  phone(st.W/2+120,1350-231*1.25+110,1.6,true);
  const a=ramp(t,1.8,.4); c.save(); c.globalAlpha=a;
  st.drawText("NEAR",st.W/2,st.safe.top+170,{size:150,weight:900,color:white,family:lettering,align:"center"});
  st.drawText("see who's around. say hi.",st.W/2,st.safe.top+290,{size:58,weight:700,color:white,family:lettering,align:"center"}); c.restore(); }
