import json,re,sys
story,sid,title,jsf,names=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5].split(',')
src=open('/tmp/claude-0/ev/styles/cgpgrey-stick-logic/demo/index.html').read()
T=json.load(open(story+'/timing.json'))
st=[round(l['start'],2) for l in T['lines']]; dur=round(T['video_end'],2); ends=st[1:]+[dur]
scenes="const scenes = [\n"+",\n".join(f'  {{ start: {a}, end: {b}, title: "{n}", draw: {n} }}' for a,b,n in zip(st,ends,names))+"\n];"
src=re.sub(r"const scenes = \[.*?\n\];",scenes,src,flags=re.S)
cues=[]
for l in T['lines']:
    ws=l['words']
    for i in range(0,len(ws),3):
        ch=ws[i:i+3]; cues.append({"start":ch[0]['s'],"end":ch[-1]['e']+.08,"text":" ".join(w['w'] for w in ch)})
ev=[[s,"whoosh",.6] for s in st]+[[s+.3,"pop",.5] for s in st[1:]]
src=re.sub(r"const events = \[.*?\]\.map\(\(\[t,sfx,gain=\.7\]\) => \(\{t,sfx,gain\}\)\);","const events = "+json.dumps(ev)+".map(([t,sfx,gain]) => ({t,sfx,gain}));",src,flags=re.S)
src=src.replace('id: "cgpgrey-stick-logic", title: "Who Gets the Hat?", duration: 24, fps,',f'id: "{sid}", title: "{title}", duration: {dur}, fps, captions: '+json.dumps(cues)+',')
src=src.replace("stage.start((t,st)=>{",open('/tmp/claude-0/common.js').read()+"\n"+open(jsf).read()+"\nstage.start((t,st)=>{")
src=src.replace("  c.fillRect(0,0,st.W,st.H);\n  c.restore();\n});","  c.fillRect(0,0,st.W,st.H);\n  c.restore();\n  st.drawCaptions(t, st.meta.captions, {size: 72, y: st.H*0.9, bg: 'rgba(10,14,23,0.8)', accent: '#1769FF'});\n});")
import os; os.makedirs(f'/tmp/claude-0/ev/styles/{sid}/demo',exist_ok=True)
open(f'/tmp/claude-0/ev/styles/{sid}/demo/index.html','w').write(src)
