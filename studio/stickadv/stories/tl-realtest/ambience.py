import numpy as np, wave
sr=48000; n=int(sr*10.2); t=np.arange(n)/sr; r=np.random.default_rng(3)
def band(x,lo,hi):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); return np.fft.irfft(F,len(x))
norm=lambda x:x/np.abs(x).max()
w=norm(band(r.standard_normal(n),180,900))*(.6+.4*np.sin(t*1.1+1)*np.sin(t*.53)) # wind
ph=2*np.pi*np.cumsum(10.5*(1+.02*np.sin(t*3)+.01*norm(band(r.standard_normal(n),.5,4))))/sr # idle: six uneven fires per turn
fire=sum(a*np.maximum(0,np.sin(ph*k+p))**8 for k,a,p in[(6,1,0),(3,.6,.7),(1,.35,1.9)]); idle=norm(band(fire*(1+.3*norm(band(r.standard_normal(n),200,1500)))+.15*band(r.standard_normal(n),60,700),35,420))
T=8.5; d=t-T; env=np.exp(-(np.where(d<0,d/.55,d/.9))**2); rpm=np.cumsum(38+14*np.clip(d+1,0,3))/sr*2*np.pi # the truck pulling away
pas=norm(band(sum(np.maximum(0,np.sin(rpm*k))**5*a for k,a in[(1,1),(2,.5),(.5,.5)])+.5*band(r.standard_normal(n),80,1800),40,1500))*env
pan=np.clip(d/1.2,-1,1)*.45
L=.10*w+.16*idle*1.0+.55*pas*(1-pan); R=.10*np.roll(w,900)+.13*idle+.55*pas*(1+pan)
f=np.minimum(1,np.minimum(t/.15,(t[-1]-t)/.2)); o=np.stack([L,R],1)*f[:,None]*.62
with wave.open('amb.wav','wb') as q: q.setnchannels(2);q.setsampwidth(2);q.setframerate(sr);q.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
print(np.sqrt((o**2).mean()))
