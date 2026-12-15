import json,re
src=open('styles/rich-vs-broke-cashflow/demo/index.html').read()
T=json.load(open('/home/user/miami-reels/studio/stickadv/stories/near-scroller/timing.json'))
starts=[round(l['start'],2) for l in T['lines']]; dur=round(T['video_end'],2)
heads=[("SCROLLER","SAYS HI"),("ONE FRIDAY","TWO PATHS"),("SCROLLING","ISOLATED"),("50 HOURS","CASUAL FRIEND"),("200 HOURS","CLOSE FRIEND"),("THE LIKING GAP","THEY LIKED YOU"),("WHICH PATH?","OPEN NEAR")]
words=[(round(w['s'],2),round(w['e'],2),w['w']) for l in T['lines'] for w in l['words']]
cues=[]
for i in range(0,len(words),3):
    ch=words[i:i+3]; cues.append({"start":ch[0][0],"end":ch[-1][1]+.05,"text":" ".join(c[2] for c in ch)})
shots="const shots = [\n"+",\n".join(f'  [{s}, {json.dumps(a)}, {json.dumps(b)}, ""]' for s,(a,b) in zip(starts,heads))+"\n];"
src=re.sub(r"const shots = \[.*?\n\];",shots,src,flags=re.S)
src=src.replace("end: shots[i+1]?.[0] ?? 24","end: shots[i+1]?.[0] ?? "+str(dur))
src=src.replace("const captions = chapters.map(({start,end},i) => ({start,end,text:shots[i][3]}));","const captions = "+json.dumps(cues)+";")
src=src.replace('id:"rich-vs-broke-cashflow", title:"Two routes for one paycheck",\n  duration:24,','id:"near-scroller", title:"Scroller vs Says Hi",\n  duration:'+str(dur)+',')
ev=[[s,"whoosh"] for s in starts]+[[starts[0],"sub_drop"],[starts[3]+.4,"chime"],[starts[4]+.3,"chime"],[starts[6],"sub_drop"]]
src=re.sub(r"events:\[\[0,\"sub_drop\"\].*?\]\.map",'events:'+json.dumps(ev)+'.map',src,flags=re.S)
src=src.replace("function word(text,bold) {","function word_old(text,bold) {")
src=src.replace("const titles=shots.map", open('/tmp/claude-0/word.js').read()+"\nconst titles=shots.map")
for f in ("coin(point,r,t,spin=0)","envelope(x,y,s,t)","car(x,y,s,t)","factory(t)"):
    src=src.replace("function "+f+" {","function _old_"+f+" {")
src=src.replace("// Animate along the visible portion", open('/tmp/claude-0/props.js').read()+"\n// Animate along the visible portion")
src=src.replace("function rail(points,green,t,count,r,start,end,offset=0) {","function rail(points,green,t,count,r,start,end,offset=0) {\n  RED=!green;")
src=src.replace("const frames=[cover,split,payment,shares,reinvest,comparison];","const frames=[cover,split,payment,shares,reinvest,cover,comparison];")
src=src.replace("[.941,1.045,15,-4], [.954,1.032,-7,-1], [.948,1.016,0,4]","[.941,1.045,15,-4], [.954,1.032,-7,-1], [.93,1.06,0,-4], [.948,1.016,0,4]")
src=src.replace("skylineZoom:[1,1.04,1.14,1.12,1.16,1.04][i]","skylineZoom:[1,1.04,1.14,1.12,1.16,1.02,1.04][i]")
src=src.replace("travel:[-13,9,-25,24,-14,12][i]","travel:[-13,9,-25,24,-14,-8,12][i]")
src=src.replace("const divide=[240,240,0,480,480,240][i];","const divide=[240,240,0,480,480,240,240][i];")
src=src.replace('i===5?"#25083221"','i===6?"#25083221"')
src=src.replace("  rect(0,0,st.W,st.H,texture);\n});","  rect(0,0,st.W,st.H,texture);\n  st.drawCaptions(t, st.meta.captions, {size: 76, y: st.H*0.74, bg: 'rgba(10,14,23,0.78)', accent: '#1769FF'});\n});")
open('styles/near-scroller/demo/index.html','w').write(src)
