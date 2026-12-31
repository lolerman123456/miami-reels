import sys,subprocess,numpy as np
# whole-picture movement: how far the background shifts per second, in % of frame width (phase correlation on 3x4 blocks, median)
def go(f,W=180,H=320,fps=15):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'fps={fps},scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,W).astype(np.float32)
    B=64; w=np.outer(np.hanning(B),np.hanning(B)); P=[(y,x) for y in (6,70,134,180) for x in (0,58,116)]; o=[]
    for i in range(1,len(a)):
        d=[]
        for y,x in P:
            p,q=a[i-1,y:y+B,x:x+B],a[i,y:y+B,x:x+B]
            if p.std()<4: continue
            F=np.fft.fft2((p-p.mean())*w)*np.conj(np.fft.fft2((q-q.mean())*w)); c=np.fft.ifft2(F/(abs(F)+1e-3)).real; k=np.unravel_index(c.argmax(),c.shape); d.append(np.hypot(*[(v+B//2)%B-B//2 for v in k]))
        o.append(np.median(d) if d else 0)
    o=np.array(o)*fps/W*100; return f"{f:24s} avg {o.mean():5.0f}  median {np.median(o):5.0f}  calm share {np.mean(o<17)*100:4.0f}%  fast share {np.mean(o>100)*100:4.0f}%"
print(go(sys.argv[1]))
