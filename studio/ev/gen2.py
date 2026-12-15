import json,re
src=open('/tmp/claude-0/ev/styles/cgpgrey-stick-logic/demo/index.html').read()
T=json.load(open('/home/user/miami-reels/studio/stickadv/stories/near-gofirst/timing.json'))
st=[round(l['start'],2) for l in T['lines']]; dur=round(T['video_end'],2)
names=["party","thinking","train","predict","result","waiting","first"]
ends=st[1:]+[dur]
scenes="const scenes = [\n"+",\n".join(f'  {{ start: {a}, end: {b}, title: "{n}", draw: {n} }}' for a,b,n in zip(st,ends,names))+"\n];"
src=re.sub(r"const scenes = \[.*?\n\];",scenes,src,flags=re.S)
words=[(w['s'],w['e'],w['w']) for l in T['lines'] for w in l['words']]
cues=[{"start":words[i][0],"end":words[min(i+2,len(words)-1)][1]+.05,"text":" ".join(x[2] for x in words[i:i+3])} for i in range(0,len(words),3)]
ev=[[s,"whoosh",.6] for s in st]+[[st[2]+.2,"stamp",.7],[st[3]+.4,"pop",.7],[st[4]+.05,"marker",.7],[st[4]+1.4,"chime",.7],[st[6]+.7,"pop",.8],[st[6]+1.8,"chime",.8]]
src=re.sub(r"const events = \[.*?\]\.map\(\(\[t,sfx,gain=\.7\]\) => \(\{t,sfx,gain\}\)\);","const events = "+json.dumps(ev)+".map(([t,sfx,gain]) => ({t,sfx,gain}));",src,flags=re.S)
src=src.replace('id: "cgpgrey-stick-logic", title: "Who Gets the Hat?", duration: 24, fps,','id: "near-gofirst", title: "Who Goes First", duration: '+str(dur)+', fps, captions: '+json.dumps(cues)+',')
src=src.replace("stage.start((t,st)=>{",open('/tmp/claude-0/gofirst.js').read()+"\nstage.start((t,st)=>{")
src=src.replace("  c.fillRect(0,0,st.W,st.H);\n  c.restore();\n});","  c.fillRect(0,0,st.W,st.H);\n  c.restore();\n  st.drawCaptions(t, st.meta.captions, {size: 72, y: st.H*0.9, bg: 'rgba(10,14,23,0.8)', accent: '#1769FF'});\n});")
open('/tmp/claude-0/ev/styles/near-gofirst/demo/index.html','w').write(src)
