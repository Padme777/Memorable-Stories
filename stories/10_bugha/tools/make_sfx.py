# Synthesized, claim-free SFX for the Caine film, timed to the locked VO (52.17 s).
# Output: sfx.wav (48 kHz stereo). Then mix.py ducks it under the voice and writes audio_master.m4a at -14 LUFS.
import numpy as np, soundfile as sf
SR=48000; DUR=51.1; N=int(SR*DUR); out=np.zeros((N,2))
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

# ---------- timeline (Bugha, locked VO 51.1 s) ----------
def siren(d):
    n=int(d*SR); t=np.arange(n)/SR; f=750+350*np.sin(2*np.pi*.55*t)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,t/.8)*np.minimum(1,(d-t)/.6)*.12
def roar(d): n=int(d*SR); t=np.arange(n)/SR; return lp(hp(noise(n),250),2200)*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6)*.5
def crowd(d,excite=1.0):  # stadium crowd: soft murmur bed + dozens of "whoo" voices + claps, rounded off (no hiss)
    n=int(d*SR); t=np.arange(n)/SR; y=lp(lp(noise(n),700),900)*1.2*(0.8+0.2*np.sin(2*np.pi*0.7*t))
    for k in range(int(28*d*excite)):
        st=rng.random()*max(.01,d-.8); L=int((.35+rng.random()*.6)*SR); i=int(st*SR)
        if i+L>n: continue
        tt=np.arange(L)/SR; f0=220+rng.random()*320; f=f0*(1+.35*np.minimum(1,tt/.25))+8*np.sin(2*np.pi*6*tt)
        v=np.sin(2*np.pi*np.cumsum(f)/SR)+.3*np.sin(4*np.pi*np.cumsum(f)/SR); v=lp(v,1500)*np.sin(np.pi*tt/(L/SR))**1.5
        y[i:i+L]+=v*(.08+.06*rng.random())
    y+=applause(d,90*excite)*1.1
    return y*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.7)
def keys(d):
    y=np.zeros(int(d*SR))
    for k in range(int(d*14)): i=int((k/14+rng.random()*.03)*SR); c=tick(); y[i:i+len(c)]+=c*.5
    return y
def sting(f0=523):
    y=np.zeros(int(1.4*SR))
    for k,m in enumerate([1,1.25,1.5,2]): p=tone(f0*m,1.4-k*.1,.6,(1,2,3))*.18; i=int(k*.06*SR); y[i:i+len(p)]+=p[:len(y)-i]
    return y
def wah(): n=int(1.2*SR); t=np.arange(n)/SR; f=330-120*t; s=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)); return lp(s,1200)*env(n,.02,.6)*.14
def boing(): n=int(.5*SR); t=np.arange(n)/SR; f=220+500*np.exp(-t*6)*np.abs(np.sin(t*40)); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.005,.25)*.25
def click(): n=int(.05*SR); return hp(noise(n),2500)*env(n,.0003,.006)*1.0
for tt in [4.78,11.6,13.42,20.14,23.08,30.08,43.71,47.05,50.85]: place(swish(.3,1200),tt-.15,.35,-.2)
place(crowd(1.3,.6),0.0,.35); place(shimmer(1.0),0.05,.5); place(thud(),0.45,.8)
place(boing(),4.18,.8)
place(crowd(3.6),4.65,.55)
for tt in [9.3,10.15,11.0]: place(ping(1320),tt,.5)
place(sting(523),11.95,.9)
for k in range(9): place(ping(880+k*60),13.5+k*.33,.45,(k%2-.5)*.4)
place(boing(),14.0,.4)
place(wah(),18.2,.9)
for tt in np.arange(20.25,21.2,.05): place(tick(),tt,.4)
place(bell(1560,1.0),21.0,.5); place(thud(),22.5,.6)
for k in range(26): place(ping(1800+rng.random()*800),23.15+k*.12,.25,(rng.random()-.5)*.6)
place(bell(1320,1.0),26.5,.35); place(boing(),29.4,.5)
place(keys(1.3),30.1,.8); place(creak(.5),31.3,.6); place(siren(2.6),32.0,.8,.3)
for tt in [32.9,33.05,33.2,33.35,33.5]: place(click(),tt,.8,(rng.random()-.5)*.6)
place(rumble(2.6,80,.5),33.9,1.0)
for k in range(8): place(ping(2000),34.2+k*.25,.25)
place(ping(1760),37.5,.6); place(sting(659),39.95,.6); place(crowd(1.2,.5),40.0,.25)
for k in range(4): place(ping(1500),41.4+k*.5,.3)
place(shimmer(1.2),47.3,.7); place(bell(1047,1.4),47.6,.4)
sf.write('sfx.wav',out.astype(np.float32),SR)
print('sfx.wav written')
