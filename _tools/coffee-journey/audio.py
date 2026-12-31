"""20 s soundtrack: original music plus effects timed to scene.py's frames (24 fps)."""
import numpy as np, wave
SR=48000; D=20.0; N=int(SR*D); rng=np.random.default_rng(5); mus=np.zeros((N,2)); fx=np.zeros((N,2))
def add(b,t,s,g=1,pan=0):
    i=int(t*SR); s=s[:max(0,N-i)]; b[i:i+len(s),0]+=s*g*(1-pan)**.5; b[i:i+len(s),1]+=s*g*(1+pan)**.5
def filt(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/hi)**6)*(1-1/(1+(f/max(lo,1))**4)); return np.fft.irfft(X,len(x))
hz=lambda m:440*2**((m-69)/12)
def tm(d): return np.arange(int(SR*d))/SR
def keys(m,d=1.6):
    t=tm(d); w=2*np.pi*hz(m); return (np.sin(w*t+1.1*np.exp(-3*t)*np.sin(w*t))+.25*np.sin(2*w*t)*np.exp(-5*t))*np.exp(-2.4*t)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.05)
def bass(m,d=.5):
    t=tm(d); w=2*np.pi*hz(m); return (np.sin(w*t)+.3*np.sin(2*w*t))*np.exp(-3*t)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.03)
def kick(): t=tm(.3); return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*30))/3))*np.exp(-11*t)
def noise(d,lo,hi,dec): t=tm(d); n=filt(rng.normal(size=len(t)),lo,hi); return n/np.abs(n).max()*np.exp(-dec*t)
# 96 bpm, 32 beats = 20 s
B=60/96; prog=[(50,[65,69,72,76]),(55,[65,69,71,74]),(48,[64,67,71,74]),(57,[64,67,72,76])]
for bar in range(8):
    r,ch=prog[bar%4]; t0=bar*4*B
    if bar==7: r,ch=48,[64,67,71,74]
    for k,(bt,v) in enumerate([(0,.9),(1.5,.6),(2.5,.7)] if bar<7 else [(0,1)]):
        for j,m in enumerate(ch): add(mus,t0+bt*B+j*.012,keys(m,2.4),.085*v,(j-1.5)*.25)
    for bt in ([0,1.5,2,3.5] if bar<7 else [0]): add(mus,t0+bt*B,bass(r-12 if r>52 else r,.55),.26)
    if bar and bar<7:
        for bt in (0,2,2.5): add(mus,t0+bt*B,kick(),.42)
        for bt in (1,3): add(mus,t0+bt*B,noise(.18,900,6500,24),.17)
        for h in range(8): add(mus,t0+(h+.12*(h%2))*B/2,noise(.06,7000,15000,70),.05 if h%2 else .08,.3)
    if bar>1:
        for bt,m in [[(0,76),(.75,74),(1.5,72),(3,69)],[(.5,71),(1.5,74),(2.5,76)],[(0,79),(.75,76),(1.5,74),(3,71)],[(.5,72),(1.5,76),(2.5,81)]][bar%4][:4 if bar<7 else 1]: add(mus,t0+bt*B,keys(m+12,.9),.055,-.3)
def env(a,b,fi=.35,fo=.45):
    t=np.arange(N)/SR; return np.clip((t-a+fi)/fi,0,1)*np.clip((b+fo-t)/fo,0,1)
F=lambda f:f/24
def grains(a,b,rate,lo,hi,g):
    for t in np.arange(max(0,a),b,1/rate): add(fx,min(D-.1,t+rng.random()/rate),noise(.035,lo,hi,rng.uniform(90,190)),g*rng.uniform(.3,1),rng.uniform(-.6,.6))
def bed(a,b,lo,hi,g,fn=None):
    x=filt(rng.normal(size=N),lo,hi); x/=x.std(); x*=env(a,b)*g
    if fn is not None: x*=fn(np.arange(N)/SR)
    fx[:,0]+=x; fx[:,1]+=np.roll(x,400)
grains(0,F(74),75,1500,6500,.16); bed(-1,F(72),1800,7000,.016)
bed(F(86),F(146),50,220,.05,lambda t:1+.3*np.sin(2*np.pi*3*t)); grains(F(86),F(148),38,900,4200,.13)
for f in (118,125,129,134,139,143): add(fx,F(f),noise(.05,1500,5000,80),.3,rng.uniform(-.4,.4))   # first crack
grains(F(158),F(204),65,1300,6000,.15)
t=np.arange(N)/SR; hum=sum(np.sin(2*np.pi*112*k*t+k)/k for k in (1,2,3,5))*env(F(216),F(264))*.028; fx+=hum[:,None]; bed(F(216),F(264),500,3500,.028,lambda t:1+.5*np.sin(2*np.pi*28*t))
bed(F(285),F(320),2200,9000,.03)
def whoosh(c,d=.8):
    x=filt(rng.normal(size=int(SR*d)),250,2600); add(fx,c-d/2,x/np.abs(x).max()*np.sin(np.pi*np.linspace(0,1,len(x)))**2,.2)
for f in (76,150,208,273,335,391): whoosh(F(f))
def thunk(f): t=tm(.25); add(fx,F(f),np.sin(2*np.pi*95*t)*np.exp(-22*t),.45); add(fx,F(f),noise(.12,600,3500,45),.2)
thunk(280); thunk(344); thunk(357); add(fx,F(359),noise(.45,3000,9000,7),.1)
def bell(m,d=1.5): t=tm(d); w=2*np.pi*hz(m); return (np.sin(w*t)*np.exp(-4*t)+.4*np.sin(2.76*w*t)*np.exp(-8*t))*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.05)
add(fx,F(360),bell(88),.12); 
for i,m in enumerate((76,79,84,88)): add(fx,F(408)+i*.07,bell(m+0),.09,(i-1.5)*.2)
for f in (6,90,162,220,286,348,410): t=tm(.09); add(fx,F(f),np.sin(2*np.pi*(500+2600*t)*t)*np.exp(-38*t),.16)
x=mus+fx*.95; x*=np.minimum(1,np.linspace(0,D,N)/.03)[:,None]*np.clip((D-t[:0].size-np.arange(N)/SR)/.9,0,1)[:,None]
x=np.tanh(x*1.25); x=x/np.abs(x).max()*.89
# opening shot: 56 frames of tension, then the music lands on the first factory frame
HK=56/24; main=x; N=int(SR*HK); D=HK; t=np.arange(N)/SR; fx=np.zeros((N,2))
def boom(f,g=1): q=tm(.9); add(fx,F(f),np.sin(2*np.pi*(42*q+14*(1-np.exp(-q*14))/2))*np.exp(-4.5*q),.95*g); add(fx,F(f),noise(.3,300,4000,16),.4*g)
boom(0,.75)
for f in (6,12,17,20,22): add(fx,F(f),noise(.03,2500,8000,130),.3)
q=np.arange(int(SR*F(24)))/SR; s=filt(rng.normal(size=len(q)),300,5000); add(fx,0,s/np.abs(s).max()*(q/q[-1])**3,.5)   # riser into the flip
boom(25,1.1); add(fx,F(26),bell(83,.9),.16); add(fx,F(28),bell(90,.8),.12)
for u in np.sort(rng.random(260))**.6: add(fx,F(28)+u*(HK-F(28)-.05),noise(.035,1500,6500,rng.uniform(80,160)),.10+.28*u*u,rng.uniform(-.7,.7))
s=filt(rng.normal(size=int(SR*(HK-F(30)))),500,6000); add(fx,F(30),s/np.abs(s).max()*np.linspace(0,1,len(s))**2,.55)
hk=np.tanh(fx*1.2); hk=hk/np.abs(hk).max()*.89; x=np.concatenate([hk,main])
w=wave.open('audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
