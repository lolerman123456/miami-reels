const NB="#1769FF";
function rr(x,y,w,h,r,c){g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill();}
let RED=false;
function txt(s,x,y,size,c){g.fillStyle=c; g.font="900 "+size+"px Arial"; g.textAlign="center"; g.textBaseline="middle"; g.fillText(s,x,y);}
function coin(point,r,t,spin=0) {
  const [x,y]=screen(point);
  at(x,y,r/20,.15*sin(t*3+spin),()=>{
    if(RED){ oval(0,0,20,20,"#B0152A"); oval(0,0,17,17,"#FF3B4E"); txt("!",0,1,22,"#fff"); return; }
    rr(-22,-15,44,30,12,"#0B3FB0"); rr(-21,-18,42,29,11,"#FFFFFF"); path("M-8 9L-14 20L2 9Z","#FFFFFF");
    txt("hi",0,-4,16,NB);
  });
}
function phoneShape(w,h,fill){ rr(-w/2-5,-h/2-5,w+10,h+10,18,"#0E0E16"); rr(-w/2,-h/2,w,h,14,fill); rr(-14,-h/2+5,28,6,3,"#0E0E16"); }
function envelope(x,y,s,t) {
  at(x,y,s,-.05+.05*sin(t*1.9),()=>{
    glow(0,0,100,"#5C9BFF66");
    phoneShape(84,150,gradient(0,-75,0,75,"#3D86FF","#1769FF","#0B3FB0"));
    for(let i=0;i<3;i++){ const a=t*1.3+i*2.1; const px=26*cos(a), py=-14+26*sin(a*1.3); oval(px,py,6,6,"#FFFFFF"); oval(px,py,3,3,NB); }
    path("M0 -32C-14 -32 -22 -22 -22 -10C-22 6 0 24 0 24C0 24 22 6 22 -10C22 -22 14 -32 0 -32Z","#FFFFFF");
    oval(0,-11,8,8,NB);
    txt("NEAR",0,50,20,"#fff");
  });
}
function car(x,y,s,t) {
  at(x,y,s,0,()=>{
    oval(0,82,70,7,"#2D0B3680");
    phoneShape(90,150,"#1C1C28");
    const off=(t*60)%46;
    g.save(); g.beginPath(); g.rect(-45,-75,90,150); g.clip();
    for(let i=-1;i<5;i++){ const yy=-75+i*46-off+46; rr(-38,yy,76,38,6,"#3A3A4E"); rr(-32,yy+6,20,20,4,"#6A6A86"); rect(-6,yy+9,36,5,"#8A8AA6"); rect(-6,yy+19,24,5,"#6A6A86"); }
    g.restore();
    oval(38,-70,12,12,"#FF3B4E"); txt("99",38,-70,12,"#fff");
  });
}
function factory(t) {
  for(const [dx,c] of [[-13,"#FFD51B"],[13,"#FF7AA8"]]){
    oval(dx,12,11,12,c); oval(dx,-9+1.5*sin(t*4+dx),10,10,"#FFF3E0");
    line(`M${dx-4} -7Q${dx} -3 ${dx+4} -7`,"#222",1.6); oval(dx-3.5,-12,1.3,1.3,"#222"); oval(dx+3.5,-12,1.3,1.3,"#222");
  }
}
