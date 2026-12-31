"""Original music-box tune, 11 s = 6 bars of 4/4 at ~130.9 bpm, loops cleanly."""
import numpy as np, wave
SR=48000; DUR=11.0; BEAT=DUR/24; N=int(SR*DUR); L=np.zeros(N); Rr=np.zeros(N); rng=np.random.default_rng(3)
def add(t,s,g=1,pan=0):
    i=(int(t*SR)+np.arange(len(s)))%N; np.add.at(L,i,s*g*(1-pan)**.5); np.add.at(Rr,i,s*g*(1+pan)**.5)
f=lambda m:440*2**((m-69)/12)
def bell(m,d=1.3):
    t=np.arange(int(SR*d))/SR; w=f(m); return (np.sin(2*np.pi*w*t)*np.exp(-4*t)+.35*np.sin(2*np.pi*w*4*t)*np.exp(-11*t)+.12*np.sin(2*np.pi*w*9.2*t)*np.exp(-30*t))*np.minimum(1,t/.002)
def pluck(m,d=.35):
    t=np.arange(int(SR*d))/SR; w=f(m); return sum(np.sin(2*np.pi*w*k*t)/k**1.6*np.exp(-t*(9+4*k)) for k in range(1,7))*np.minimum(1,t/.003)
def bass(m):
    t=np.arange(int(SR*.4))/SR; return np.tanh(1.5*np.sin(2*np.pi*f(m)*t))*np.exp(-6*t)*np.minimum(1,t/.005)
def shaker(d=.06,k=60):
    t=np.arange(int(SR*d))/SR; return np.diff(rng.normal(size=len(t)+1))*np.exp(-k*t)
def kick():
    t=np.arange(int(SR*.22))/SR; return np.sin(2*np.pi*(50*t+4*(1-np.exp(-35*t))))*np.exp(-14*t)
def snap():
    t=np.arange(int(SR*.12))/SR; n=np.convolve(rng.normal(size=len(t)),np.ones(4)/4,'same'); return n*np.exp(-35*t)
# C | Am | F | G | F | G  (back to C on the loop)
CH=[(48,[64,67,72]),(45,[64,69,72]),(41,[65,69,72]),(43,[62,67,71]),(41,[65,69,72]),(43,[65,67,71])]
MEL=[[(0,79),(.5,76),(1,72),(1.5,76),(2,79),(3,84)],[(0,81),(.5,79),(1,76),(2,72),(2.5,76),(3,81)],[(0,77),(.5,81),(1,84),(2,81),(3,77)],
     [(0,79),(.5,83),(1,86),(1.5,83),(2,79),(3,74)],[(0,77),(.5,81),(1,84),(1.5,86),(2,84),(3,81)],[(0,83),(.5,79),(1,83),(1.5,86),(2,91),(3,86),(3.5,83)]]
for b,((r,c),mel) in enumerate(zip(CH,MEL)):
    T=b*4*BEAT
    for k in(0,2): add(T+k*BEAT,bass(r if k==0 else r+(7 if b!=1 else 7)),.42); add(T+k*BEAT,kick(),.5)
    for k in(1,3):
        add(T+k*BEAT,snap(),.12,.1)
        for i,m in enumerate(c): add(T+k*BEAT,pluck(m),.12,(-.4,0,.4)[i])
    for k in(.5,1.5,2.5,3.5):
        for i,m in enumerate(c): add(T+k*BEAT,pluck(m,.2),.06,(.4,0,-.4)[i])
    for k in range(8): add(T+k*.5*BEAT,shaker(),.035 if k%2 else .02,.35)
    for o,m in mel: add(T+o*BEAT,bell(m),.3,-.12); add(T+o*BEAT,bell(m+12,.6),.05,.3)
def gliss(t0,up=True):
    ns=[72,74,76,79,81,84,86,88,91,93,96]; 
    for i,m in enumerate(ns if up else ns[::-1]): add(t0+i*.035,bell(m,.7),.07,-.7+i*.14)
gliss(0); gliss(DUR/2); add(.0,shaker(.5,8),.03)
d=int(.19*SR)
for x in(1,2,3): g=.16*.5**(x-1); L,Rr=L+g*np.roll(Rr,d*x)*.6,Rr+g*np.roll(L,d*x)*.6
x=np.stack([L,Rr],1); x=np.tanh(x*1.1); x*=.8/np.abs(x).max()
w=wave.open('remotion/public/music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
