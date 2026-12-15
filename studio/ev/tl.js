function dock(st,t,hh,mm,mood){ bg(st,"#C9CED6"); box(-10,1150,st.W+20,900,"#7A7F88");
  for(let k=0;k<3;k++){ box(60+k*340,560,300,560,"#9AA1AB",6,6); for(let j=0;j<7;j++) line([70+k*340,600+j*70,350+k*340,600+j*70],4,"#7d848e"); }
  truck(st.W/2+120,1330,1.05,0); clock(st.W/2,330+60,150,hh,mm);
  person(t,250,1600,1.75,{cap:"#E8562A",hood:"#2E4A7A",mood,ph:true,look:.4}); }
function s_eight(t,st){ dock(st,t,8,Math.min(0,t),"flat"); T(st,"8:00 AM",st.W/2,640,90); }
function s_noon(t,st){ const m=Math.min(240,t*160); dock(st,t,8+Math.floor(m/60),m%60,"sad"); T(st,"STILL WAITING",st.W/2,640,86,"#C21223"); }
function s_det(t,st){ dock(st,t,12,0,"angry"); const u=snap(t,.25,.3); at(st.W/2,760,Math.max(.01,u),-.18,()=>{ box(-380,-80,760,160,"#ffffffcc",10,10,"#C21223"); T(st,"DETENTION",0,30,120,"#C21223"); }); }
function s_money(t,st){ bg(st,"#2F6B4F"); const v=Math.min(1.3,1.3*ramp(t,.2,2.2));
  const r=createRng(9); for(let i=0;i<26;i++){ const x=r()*st.W, y=((r()*st.H+t*(300+r()*200))%st.H); at(x,y,1,r()*3+t,()=>{ box(-55,-28,110,56,"#7BC47F",4,6); oval(0,0,14,14,"#4E9A55",3); }); }
  T(st,"$"+v.toFixed(1)+" BILLION",st.W/2,700,130,white); T(st,"lost by drivers every year",st.W/2,820,60,"#E8FFE9",700);
  person(t,st.W/2,1560,1.9,{cap:"#E8562A",hood:"#2E4A7A",mood:"o"}); T(st,"U.S. DOT audit, 2018",st.W/2,1640,44,"#cfe",700); }
function s_crash(t,st){ bg(st,"#B4B4B4"); clock(st.W/2-230,560,130,12,Math.min(15,t*10)); T(st,"+15 MIN",st.W/2+190,580,110);
  const u=snap(t,1,.3); at(st.W/2,900,Math.max(.01,u),0,()=>T(st,"+6% CRASH RATE",0,0,110,"#C21223"));
  truck(st.W/2+60,1450,.95,t,"#E8562A"); }
function s_road(t,st){ city(st); const off=(t*500)%300; for(let k=-1;k<6;k++) box(k*300-off,st.H*.75,160,22,"#fff",0,4);
  truck(st.W/2+60,st.H*.72,1.0,t); clock(st.W/2,420,170,12,(t*120)%60); T(st,"THE REAL ENEMY",st.W/2,720,92,"#fff"); }
function s_end(t,st){ bg(st,"#0E1B2E"); person(t,st.W/2-180,1580,2.0,{cap:"#E8562A",hood:"#2E4A7A",mood:"smug",look:.7});
  at(st.W/2+170,1080,2.6,0,()=>{ box(-36,-62,72,124,ink,0,10); box(-30,-54,60,108,"#16273F",0,6); box(-24,-40,48,10,"#E8562A",0,3); box(-24,-24,48,6,"#5F7FA8",0,2); box(-24,-12,40,6,"#5F7FA8",0,2); box(-24,0,44,6,"#5F7FA8",0,2); });
  const a=ramp(t,.3,.4); c.save(); c.globalAlpha=a; T(st,"TRULOADER.COM",st.W/2,420,110,"#fff"); T(st,"check the broker first",st.W/2,540,60,"#E8562A",700); c.restore(); }
