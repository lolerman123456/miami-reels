function word(text,bold) {
  const F=(bold?"900 ":"700 ")+"100px Arial Black, Arial, sans-serif";
  g.font=F; const width=g.measureText(text).width, height=100;
  return {ratio:width/height, draw(x,y,h) {
    const s=h/height; g.save(); g.translate(x,y); g.scale(s,s); g.font=F; g.textBaseline="top";
    g.fillStyle=bold?gold:"#FFFAFF"; g.fillText(text,0,0); g.restore();
    const px=st.W/480; st.frameTexts.push({role:"title",text,alpha:1,x0:x*px,x1:(x+width*s)*px,y0:y*px,y1:(y+h)*px});
  }};
}
