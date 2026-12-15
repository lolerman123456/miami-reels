const NB="#1769FF";
function bg(st,col){ box(-100,-100,st.W+200,st.H+200,col); }
function T(st,s,x,y,size,color=ink,w=900){ st.drawText(s,x,y,{size,weight:w,color,family:lettering,align:"center"}); }
function cap(x,y,s,col){ at(x,y,s,0,()=>{ path("M-40 -22 Q-38 -62 0 -62 Q38 -62 40 -22 Z",col,5); path("M10 -26 L70 -22 Q72 -14 60 -14 L8 -16Z",col,5); }); }
function hoodie(x,y,s,col){ at(x,y,s,0,()=>{ path("M-26 40 Q0 30 26 40 L32 120 L-32 120Z",col,5); }); }
function phone(x,y,s,lit="#9FC4FF"){ at(x,y,s,0,()=>{ box(-16,-28,32,56,ink,0,7); box(-12,-23,24,44,lit,0,4); }); }
function person(t,x,feet,s,o={}){ const y=feet-231*s; pirate(t,x,y,s,{bare:true,id:8,...o}); if(o.hood) hoodie(x,y,s,o.hood); if(o.cap) cap(x,y,s,o.cap); if(o.ph) phone(x+(o.phx??-40)*s,y+(o.phy??92)*s,s*.9); }
function truck(x,y,s,t,col="#E8562A"){ at(x,y,s,0,()=>{
  box(-330,-200,420,190,"#F2F2F2",6,8); line([-310,-150,60,-150],4,"#ccc");
  path("M100 -10 V-150 Q100 -175 125 -175 H190 Q230 -175 240 -130 L255 -70 V-10Z",col,6);
  box(130,-160,70,55,"#BFE3FF",5,8); box(240,-70,20,40,"#FFD86B",4,4);
  box(-330,-12,590,14,"#333",0,3);
  for(const wx of [-270,-200,150,220]){ at(wx,10,1,t*4,()=>{ oval(0,0,32,32,"#222",5); oval(0,0,13,13,"#aaa",3); line([-10,0,10,0],4,"#555"); }); }
}); }
function clock(x,y,r,h,m){ oval(x,y,r,r,white,8); for(let k=0;k<12;k++){ const a=k*TAU/12; line([x+.82*r*Math.sin(a),y-.82*r*Math.cos(a),x+.92*r*Math.sin(a),y-.92*r*Math.cos(a)],6); }
  const ha=(h%12+m/60)*TAU/12, ma=m*TAU/60; line([x,y,x+.5*r*Math.sin(ha),y-.5*r*Math.cos(ha)],12); line([x,y,x+.78*r*Math.sin(ma),y-.78*r*Math.cos(ma)],7,"#C21223"); oval(x,y,9,9); }
function city(st,col1="#8FB3D9",col2="#6E93BD"){ bg(st,col1); const r=createRng(5); for(let i=0;i<14;i++){ const w=90+r()*80, h=300+r()*500, x=i*st.W/12-40; box(x,st.H*.62-h,w,h,col2,0,4); for(let k=0;k<6;k++) box(x+18,st.H*.62-h+30+k*60,w-36,22,"#ffffff33",0,3);} box(-10,st.H*.62,st.W+20,st.H,"#5B5F66"); }
