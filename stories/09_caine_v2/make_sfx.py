# Synthesized, claim-free SFX for the Caine film, timed to the locked VO (52.17 s).
# Output: sfx.wav (48 kHz stereo). Then mix.py ducks it under the voice and writes audio_master.m4a at -14 LUFS.
import numpy as np, soundfile as sf
SR=48000; DUR=52.17; N=int(SR*DUR); out=np.zeros((N,2))
rng=np.random.default_rng(7)
def env(n,a=.005,r=.2):
    t=np.arange(n)/SR; e=np.minimum(1,t/max(a,1e-4))*np.exp(-t/max(r,1e-4)); return e
def place(x,t,g=1.0,pan=0.0):
    i=int(t*SR); x=x[:max(0,N-i)]
    if i>=N or len(x)==0: return
    l=np.sqrt(.5*(1-pan)); r=np.sqrt(.5*(1+pan)); out[i:i+len(x),0]+=x*g*l; out[i:i+len(x),1]+=x*g*r
def noise(n): return rng.standard_normal(n)
from scipy.signal import lfilter
def lp(x,c):  # one-pole low-pass
    a=np.exp(-2*np.pi*c/SR); return lfilter([1-a],[1,-a],x)
def hp(x,c): return x-lp(x,c)
def tone(f,d,dec=.3,h=(1,),a=.003):
    n=int(d*SR); t=np.arange(n)/SR; y=sum(np.sin(2*np.pi*f*k*t)/(i+1) for i,k in enumerate(h)); return y*env(n,a,dec)
def knock(d=.12):  # knuckle on a wooden door: body thump + woody click
    n=int(d*SR); t=np.arange(n)/SR
    body=np.sin(2*np.pi*(150*np.exp(-t*18)+70)*t)*env(n,.001,.035)
    click=lp(noise(n),2500)*env(n,.0005,.008)*3
    return (body+click)*.8
def creak(d=1.1):
    n=int(d*SR); t=np.arange(n)/SR; f=180+60*np.sin(2*np.pi*1.3*t)+40*t
    ph=2*np.pi*np.cumsum(f)/SR; saw=((ph/(2*np.pi))%1)*2-1
    gr=(np.sin(2*np.pi*23*t)>0.2).astype(float)*.6+.4
    return lp(saw*gr,1800)*np.sin(np.pi*t/d)**.7*.25
def swish(d=.24,c=1400):  # door-wipe air
    n=int(d*SR); t=np.arange(n)/SR; return lp(hp(noise(n),300),c)*np.sin(np.pi*t/d)**2*.35
def slam():
    n=int(.9*SR); t=np.arange(n)/SR
    boom=np.sin(2*np.pi*(90*np.exp(-t*6)+45)*t)*env(n,.001,.18)
    crack=lp(noise(n),4000)*env(n,.0003,.03)*2.5
    rattle=hp(noise(n),2000)*env(n,.02,.12)*.25*(np.sin(2*np.pi*31*t)>0)
    return (boom+crack+rattle)*.9
def ping(f): return tone(f,1.2,.35,(1,2.76,5.4))*.35
def clang(f=620): return tone(f,.9,.22,(1,1.48,2.3,3.9))*.5+lp(noise(int(.9*SR)),5000)[:int(.9*SR)]*env(int(.9*SR),.0005,.01)*.8
def bell(f=880,d=1.6): return tone(f,d,.5,(1,2.0,2.76,3.0,4.1))*.3
def clapper():
    n=int(.25*SR); return lp(noise(n),6000)*env(n,.0003,.012)*1.8+np.sin(2*np.pi*900*np.arange(n)/SR)*env(n,.0005,.02)*.4
def applause(d,dens=60):
    n=int(d*SR); y=np.zeros(n)
    for k in range(int(dens*d)):
        i=rng.integers(0,n-2000); c=lp(noise(1800),3000+rng.random()*3000)*env(1800,.0003,.006); y[i:i+1800]+=c*(.5+rng.random())
    t=np.arange(n)/SR; return y*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.8)*.35
def rumble(d,c=120,g=.5):
    n=int(d*SR); t=np.arange(n)/SR; return lp(noise(n),c)*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.4)*g*3
def wind(d):
    n=int(d*SR); t=np.arange(n)/SR; m=.6+.4*np.sin(2*np.pi*.3*t)
    return lp(hp(noise(n),200),900)*m*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.3)*.25
def tick(): n=int(.03*SR); return hp(noise(n),3000)*env(n,.0002,.004)*1.2
def scrub(d):
    n=int(d*SR); t=np.arange(n)/SR; m=(np.sin(2*np.pi*5*t)*.5+.5)**2
    return hp(lp(noise(n),3500),900)*m*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.15)*.28
def buzz():
    n=int(.45*SR); t=np.arange(n)/SR; s=np.sign(np.sin(2*np.pi*110*t))+.5*np.sign(np.sin(2*np.pi*165*t))
    return lp(s,1500)*env(n,.005,.3)*.2
def dial(): # rotary phone clicks
    y=np.zeros(int(1.2*SR))
    for k in range(9): i=int((.1+k*.09+(.25 if k>4 else 0))*SR); c=tick(); y[i:i+len(c)]+=c*.8
    return y
def splash():
    n=int(.18*SR); t=np.arange(n)/SR; f=600+1400*np.exp(-t*30)
    return (lp(noise(n),2500)*env(n,.001,.05)+np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.001,.03)*.3)*.35
def slide_whistle(d=.5):
    n=int(d*SR); t=np.arange(n)/SR; f=500+700*(t/d)**.6
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)*.12
def shimmer(d=1.0):
    y=np.zeros(int(d*SR))
    for k,f in enumerate([1568,1976,2349,2637,3136]): p=ping(f)[:len(y)]; i=int(k*.07*SR); y[i:]+=p[:len(y)-i]*.5
    return y
def thud(): n=int(.3*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(80*np.exp(-t*10)+50)*t)*env(n,.001,.07)*.7

# ---------- timeline (seconds in the locked VO) ----------
place(knock(),0.00,1.0,.1); place(knock(),0.16,.9,.1); place(creak(1.15),0.12,.8,.2)        # frame 0: knock + door creak
for i,t in enumerate([5.16,23.4,30.45,38.63,52.0]):
    if t<52: place(swish(.24,1100+200*(i%3)),t-.12,.55,-.3+.6*(i%2))                   # door-wipe air on every cut
place(ping(1568),4.25,.6,-.2); place(ping(1976),4.43,.6,.2)                                 # two gold stars
place(thud(),8.76,1.0)                                                                        # fish crate set down
place(scrub(1.15),9.35,.9,.15)                                                               # scrubbing brush
place(rumble(1.8,90,.6),10.5,1.0); place(thud(),10.95,.9); place(thud(),11.6,.6)              # distant bombs
place(bell(1320,1.2),12.3,.5)                                                                # school bell
place(wind(2.0),13.55,1.0); place(rumble(1.9,70,.35),13.6,.9,.3)                             # Korea wind + truck idle
place(rumble(1.4,200,.25),15.5,.8)                                                           # conveyor hum
for t in np.arange(16.95,17.8,.7): place(clang(640),t,.9,.25)                                # hammer + sparks
place(applause(1.5,25),18.3,.7)                                                              # tiny audience, polite
place(knock(),19.78,.9); place(knock(),19.92,.8); place(creak(.4),19.95,.6)                  # knock, door opens
place(slam(),21.42,1.2)                                                                      # "Give up" slam
place(slide_whistle(.35),22.0,.6)                                                            # tape measure
place(buzz(),22.62,.9)                                                                       # wrong accent
place(dial(),23.45,.8)                                                                       # rotary dial
place(shimmer(1.2),26.0,.7)                                                                  # the name lights up
place(slide_whistle(.45),28.6,.5)                                                            # comic beat on 101 Dalmatians
place(rumble(4.5,140,.35),30.45,.9)                                                          # the Tube (blue)
for t in np.arange(30.6,35.0,.48): place(tick(),t,.35)                                       # rail clacks
place(clapper(),35.08,1.0)                                                                   # clapperboard
place(shimmer(1.2),38.65,.8)                                                                 # gold door
for t in np.arange(39.6,40.8,.06): place(tick(),t,.5)                                        # counter
place(tone(2200,.6,.25,(1,2.4)),40.95,.35); place(tone(2200,.6,.25,(1,2.4)),41.3,.35)        # sword taps
place(applause(3.1,70),45.3,.9)                                                              # final-bow applause
place(swish(.9,700),47.2,.5)                                                                 # curtain
for t in np.arange(49.3,51.8,.16): place(splash(),t+rng.random()*.03,.6,(rng.random()-.5)*.4)  # paddling underneath
place(knock(),51.98,1.0,.1); place(knock(),52.12,.9,.1)                                      # loop back to the knock
sf.write('sfx.wav',out.astype(np.float32),SR)
print('sfx.wav written, peak',np.abs(out).max())
