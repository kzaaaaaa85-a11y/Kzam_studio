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
B=60/96; prog=[(48,[67,71,72,76]),(57,[67,69,72,76]),(53,[69,72,76,77]),(55,[67,71,74,77])]
for bar in range(8):
    r,ch=prog[bar%4]; t0=bar*4*B
    if bar==7: r,ch=48,[67,71,76,79]
    for k,(bt,v) in enumerate([(0,.9),(1.5,.6),(2.5,.7)] if bar<7 else [(0,1)]):
        for j,m in enumerate(ch): add(mus,t0+bt*B+j*.012,keys(m,2.4),.085*v,(j-1.5)*.25)
    for bt in ([0,1.5,2,3.5] if bar<7 else [0]): add(mus,t0+bt*B,bass(r-12 if r>52 else r,.55),.26)
    if bar and bar<7:
        for bt in (0,2,2.5): add(mus,t0+bt*B,kick(),.42)
        for bt in (1,3): add(mus,t0+bt*B,noise(.18,900,6500,24),.17)
        for h in range(8): add(mus,t0+(h+.12*(h%2))*B/2,noise(.06,7000,15000,70),.05 if h%2 else .08,.3)
    if bar>1:
        for bt,m in [[(0,79),(.75,76),(1.5,72),(2.5,74),(3,76)],[(.5,76),(1.5,81),(2.5,79)],[(0,77),(.75,76),(1.5,72),(3,69)],[(.5,71),(1.5,74),(2.5,79)]][bar%4][:4 if bar<7 else 1]: add(mus,t0+bt*B,keys(m+12,.9),.055,-.3)
def env(a,b,fi=.35,fo=.45):
    t=np.arange(N)/SR; return np.clip((t-a+fi)/fi,0,1)*np.clip((b+fo-t)/fo,0,1)
F=lambda f:f/24
def grains(a,b,rate,lo,hi,g):
    for t in np.arange(max(0,a),b,1/rate): add(fx,min(D-.1,t+rng.random()/rate),noise(.035,lo,hi,rng.uniform(90,190)),g*rng.uniform(.3,1),rng.uniform(-.6,.6))
def bed(a,b,lo,hi,g,fn=None):
    x=filt(rng.normal(size=N),lo,hi); x/=x.std(); x*=env(a,b)*g
    if fn is not None: x*=fn(np.arange(N)/SR)
    fx[:,0]+=x; fx[:,1]+=np.roll(x,400)
def bell(m,d=1.5): t=tm(d); w=2*np.pi*hz(m); return (np.sin(w*t)*np.exp(-4*t)+.4*np.sin(2.76*w*t)*np.exp(-8*t))*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.05)
def pop(f,g=.3,p=420): t=tm(.12); add(fx,F(f),np.sin(2*np.pi*(p*t+900*t*t))*np.exp(-30*t),g)
def splat(f,g=.3): add(fx,F(f),noise(.14,200,2600,28),g); t=tm(.16); add(fx,F(f),np.sin(2*np.pi*110*t)*np.exp(-26*t),g)
def crunch(f,g=.4):
    splat(f,g*.9)
    for k in range(26): add(fx,F(f)+rng.random()**1.6*.3,noise(.04,900,7000,rng.uniform(70,160)),g*rng.uniform(.3,1),rng.uniform(-.5,.5))
for f in (5,7,9,11): pop(f,.14,260)
crunch(16,.5); crunch(34,.3)                                                  # biscuits under the press
bed(F(100),F(136),250,1500,.04,lambda t:1+.4*np.sin(2*np.pi*9*t)); splat(101,.3); splat(139,.25)      # cream
bed(F(184),F(210),80,420,.05); bed(F(184),F(210),2500,8000,.01); add(fx,F(180),noise(.06,1500,7000,70),.25); add(fx,F(210),bell(93,1.4),.2); add(fx,F(214),bell(93,1.2),.14)   # oven and its timer
bed(F(244),F(266),300,1900,.05,lambda t:1+.5*np.sin(2*np.pi*13*t)); splat(245,.3)     # sauce
for f,g in ((308,.34),(316,.28),(323,.28),(331,.34)): splat(f,g); pop(f,.16,360)
def whoosh(c,d=.8):
    x=filt(rng.normal(size=int(SR*d)),250,2600); add(fx,c-d/2,x/np.abs(x).max()*np.sin(np.pi*np.linspace(0,1,len(x)))**2,.2)
for f in (16,74,102,132,157,225,291,345,398): whoosh(F(f))
def thunk(f): t=tm(.25); add(fx,F(f),np.sin(2*np.pi*95*t)*np.exp(-22*t),.45); add(fx,F(f),noise(.12,600,3500,45),.2)
add(fx,F(358),noise(.3,4000,14000,9),.16); thunk(365); splat(365,.3)
add(fx,F(376),bell(88),.12); 
for i,m in enumerate((76,79,84,88)): add(fx,F(410)+i*.07,bell(m+0),.09,(i-1.5)*.2)
for f in (22,88,172,240,304,358,412): t=tm(.09); add(fx,F(f),np.sin(2*np.pi*(500+2600*t)*t)*np.exp(-38*t),.16)
x=mus+fx*.95; x*=np.minimum(1,np.linspace(0,D,N)/.03)[:,None]*np.clip((D-t[:0].size-np.arange(N)/SR)/.9,0,1)[:,None]
x=np.tanh(x*1.25); x=x/np.abs(x).max()*.89
# opening shot: 60 frames of tension, then the music lands on the first factory frame
HK=60/24; main=x; N=int(SR*HK); D=HK; t=np.arange(N)/SR; fx=np.zeros((N,2))
def boom(f,g=1): q=tm(.9); add(fx,F(f),np.sin(2*np.pi*(42*q+14*(1-np.exp(-q*14))/2))*np.exp(-4.5*q),.95*g); add(fx,F(f),noise(.3,300,4000,16),.4*g)
boom(0,.75)
for f in (6,12,17,20,22): add(fx,F(f),noise(.03,2500,8000,130),.3)
q=np.arange(int(SR*F(24)))/SR; s=filt(rng.normal(size=len(q)),300,5000); add(fx,0,s/np.abs(s).max()*(q/q[-1])**3,.5)   # riser into the flip
boom(25,1.1); add(fx,F(26),bell(83,.9),.16); add(fx,F(28),bell(90,.8),.12)
for i,m in enumerate((72,76,79,84)): add(fx,F(29)+i*.09,bell(m,.8),.13)
for u in rng.random(70)**1.5: add(fx,F(26)+u*.9,noise(.03,3000,9000,140),.16,rng.uniform(-.7,.7))
s=filt(rng.normal(size=int(SR*F(12)))  ,250,4000); add(fx,F(48),s/np.abs(s).max()*np.linspace(0,1,len(s))**2,.7)
hk=np.tanh(fx*1.2); hk=hk/np.abs(hk).max()*.89; x=np.concatenate([hk,main])
for nm,bed_ in (('audio.wav',None),('audio_low.wav',.28)):
  y=x if bed_ is None else x*bed_
  w=wave.open(nm,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
