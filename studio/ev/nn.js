function partyBg(st,t){ bg(st,"#5B3F8C"); for(let i=0;i<14;i++){ const x=i*st.W/13, y=st.safe.top+200+28*sin(i*.9); oval(x,y,9,12,(i+Math.floor(t*2))%3?"#FFD86B":"#FF7AA8"); } box(-10,1500,st.W+20,600,"#3E2A63"); }
const A={hood:"#E25A7A",mood:"laugh"}, B={hood:"#2E7A5A",skirt:true,hair:"#DDAF24",mood:"smug"};
function n_talk(t,st){ partyBg(st,t); person(t,st.W/2-230,1560,2.05,{...A,look:.8}); const lx=st.W/2+240+Math.max(0,t-1.7)*600;
  person(t,lx,1560,2.05,{...B,look:t>1.7?.9:-.8,mood:t>1.7?"flat":"laugh"}); if(t<1.7) balloon(st,"Great talk!",st.W/2-300,st.safe.top+330,600,120,st.W/2-230,st.safe.top+560,t); }
function n_name(t,st){ partyBg(st,t); person(t,st.W/2,1560,2.25,{...A,mood:"sad"}); const u=snap(t,.2,.3);
  at(st.W/2,640,Math.max(.01,u),-.08,()=>{ box(-300,-150,600,300,"#E63946",6,20); T(st,"HELLO",0,-80,70,white); T(st,"my name is",0,-20,44,white,700); box(-260,20,520,110,white,0,10); T(st,"???",0,105,90,ink); }); }
function n_busy(t,st){ bg(st,"#B4B4B4"); person(t,st.W/2,1560,2.25,{...A,mood:"o",look:.2});
  const r=createRng(3); for(let i=0;i<8;i++){ const a=i*TAU/8+t; T(st,["?","!","...","uh","hm","?","so","wait"][i],st.W/2+330*cos(a),760+180*sin(a),70,"#333"); } T(st,"BRAIN: BUSY",st.W/2,st.safe.top+200,100,"#C21223"); }
function n_next(t,st){ partyBg(st,t); person(t,st.W/2-240,1560,2.05,{...A,mood:"o",look:.8}); person(t,st.W/2+240,1560,2.05,{...B,mood:"talk",look:-.8});
  const fade=1-ramp(t,1.2,.8); c.save(); c.globalAlpha=Math.max(.15,fade); balloon(st,"Hi, I'm Maya!",st.W/2+20,st.safe.top+480,520,120,st.W/2+200,st.safe.top+700,9); c.restore();
  balloon(st,"What do I say next?",st.W/2-480,st.safe.top+260,620,120,st.W/2-240,st.safe.top+700,t-.3);
  const a=ramp(t,2,.4); c.save(); c.globalAlpha=a; T(st,"NEXT-IN-LINE EFFECT",st.W/2,st.safe.top+150,78,"#FFD86B"); c.restore(); }
function n_fix(t,st){ partyBg(st,t); person(t,st.W/2-240,1560,2.05,{...A,mood:"laugh",look:.8}); person(t,st.W/2+240,1560,2.05,{...B,mood:"laugh",look:-.8});
  balloon(st,"Nice to meet you, Maya.",st.W/2-450,st.safe.top+300,820,120,st.W/2-240,st.safe.top+700,t-.2); }
function n_near(t,st){ bg(st,NB); person(t,st.W/2-230,1560,2.15,{...A,mood:"smug",look:.7});
  at(st.W/2+190,1060,2.8,0,()=>{ box(-36,-62,72,124,ink,0,10); box(-30,-54,60,108,"#3D86FF",0,6); for(const [px,py] of [[-12,-25],[10,-5],[-5,20],[14,30]]) { oval(px,py,6,6,white); oval(px,py,2.5,2.5,NB); } });
  const a=ramp(t,.3,.4); c.save(); c.globalAlpha=a; T(st,"NEAR",st.W/2,420,170,white); T(st,"see who was in the room",st.W/2,540,60,white,700); c.restore(); }
