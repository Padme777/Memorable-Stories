# Synthesized, claim-free SFX for #11 The Great Emu War, timed to words.json (locked VO, 47.77 s).
# Output: sfx.wav (48 kHz stereo). Then mix.py ducks it under the voice, mix_song.py adds the phonk bed.
import numpy as np, soundfile as sf, json
from scipy.signal import lfilter
SR=48000; DUR=47.77; N=int(SR*(DUR+.5)); out=np.zeros((N,2))
rng=np.random.default_rng(11)
WD=json.load(open('words.json')); wt=lambda k: WD[k][0]
def env(n,a=.005,r=.2):
    t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/max(r,1e-4))
def place(x,t,g=1.0,pan=0.0):
    i=int(t*SR); x=x[:max(0,N-i)]
    if i>=N or len(x)==0: return
    out[i:i+len(x),0]+=x*g*np.sqrt(.5*(1-pan)); out[i:i+len(x),1]+=x*g*np.sqrt(.5*(1+pan))
def noise(n): return rng.standard_normal(n)
def lp(x,c): a=np.exp(-2*np.pi*c/SR); return lfilter([1-a],[1,-a],x)
def hp(x,c): return x-lp(x,c)
def bp(x,lo,hi): return hp(lp(x,hi),lo)
def tt(d): return np.arange(int(d*SR))/SR
def sweep(f0,f1,d): t=tt(d); f=np.geomspace(f0,f1,len(t)); return np.sin(2*np.pi*np.cumsum(f)/SR)
# --- building blocks ---
def whoosh(d=.35,up=True):
    n=int(d*SR); x=noise(n); e=np.sin(np.linspace(0,np.pi,n))**2; c=np.linspace(400,3000,n) if up else np.linspace(3000,400,n)
    y=np.zeros(n); a=0
    for i in range(0,n,256): seg=x[i:i+256]; y[i:i+256]=bp(seg,c[i]*.5,c[i]*1.5) if len(seg)>10 else 0
    return y*e*1.6
def thud(d=.35,f=55):  # stamp slam: low sine drop + paper slap
    t=tt(d); body=np.sin(2*np.pi*np.cumsum(np.geomspace(f*2.2,f,len(t)))/SR)*np.exp(-t/.12)
    slap=bp(noise(len(t)),800,5000)*np.exp(-t/.018)*.6; return np.tanh(2*(body+slap))
def boom(d=1.6):
    t=tt(d); x=np.sin(2*np.pi*np.cumsum(np.geomspace(90,32,len(t)))/SR)*np.exp(-t/.5)+lp(noise(len(t)),300)*np.exp(-t/.25)*.6; return np.tanh(1.8*x)
def screech(d=.9):  # cartoon bird shriek: FM chirps
    t=tt(d); f=1500+700*np.sin(2*np.pi*7*t)+np.linspace(300,-500,len(t)); x=np.sin(2*np.pi*np.cumsum(f)/SR)
    x+=.4*np.sin(2*np.pi*np.cumsum(f*2.01)/SR); return np.tanh(2*x)*env(len(t),.02,.4)*.6
def emu_drum(d=.6):  # emus' low thrum (they really make a drumming sound)
    t=tt(d); return np.sin(2*np.pi*70*t)*(.5+.5*np.sin(2*np.pi*11*t))*env(len(t),.05,.25)
def step(v=1): t=tt(.08); return (lp(noise(len(t)),900)*np.exp(-t/.02)+np.sin(2*np.pi*80*t)*np.exp(-t/.03))*v
def stampede(t0,t1,rate=22,g=.5,pan=0):
    k=t0
    while k<t1: place(step(.6+.4*rng.random()),k,g,pan+(rng.random()-.5)*.6); k+=1/rate*(.6+.8*rng.random())
def pop(): t=tt(.12); return np.sin(2*np.pi*np.cumsum(np.geomspace(300,900,len(t)))/SR)*np.exp(-t/.04)
def clank(f=900): t=tt(.5); return sum(np.sin(2*np.pi*f*m*t)*np.exp(-t/(.18/m)) for m in (1,2.76,5.4))*.5+bp(noise(len(t)),2000,8000)*np.exp(-t/.01)*.5
def click(): t=tt(.06); return bp(noise(len(t)),2000,9000)*np.exp(-t/.006)+np.sin(2*np.pi*2500*t)*np.exp(-t/.01)*.5
def gunshot(): t=tt(.14); return np.tanh(3*(lp(noise(len(t)),2500)*np.exp(-t/.02)+np.sin(2*np.pi*120*t)*np.exp(-t/.03)))
def hiss(d=1.0): t=tt(d); return hp(noise(len(t)),3000)*env(len(t),.01,.35)*.5
def peck(): t=tt(.05); return bp(noise(len(t)),1200,4000)*np.exp(-t/.008)
def ratchet(d=.5,rate=28):
    y=np.zeros(int(d*SR))
    for i in range(int(d*rate)): c=click()*.6; j=int(i/rate*SR); y[j:j+len(c)]+=c[:len(y)-j]
    return y
def engine(d,f0=38,f1=60,rough=.3):
    t=tt(d); f=np.linspace(f0,f1,len(t))+np.sin(2*np.pi*3*t)*3; ph=2*np.cumsum(f)/SR*np.pi
    x=np.sign(np.sin(ph))*.5+np.sin(2*ph)*.3+lp(noise(len(t)),400)*rough; return lp(x,900)*env(len(t),.15,d)
def crash():
    t=tt(1.3); metal=sum(np.sin(2*np.pi*f*t+rng.random()*6)*np.exp(-t/(.3+rng.random()*.4)) for f in (420,610,880,1270,1730,2410))*.25
    return np.tanh(2*(metal+lp(noise(len(t)),3000)*np.exp(-t/.12)+boom(1.3)*.7))
def boing(): t=tt(.6); f=220+180*np.sin(2*np.pi*9*t)*np.exp(-t/.3); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.25)
def wahwah():  # sad trombone, synthesized brass
    y=np.array([])
    for m,d in ((58,.35),(57,.35),(56,.35),(55,1.0)):
        t=tt(d); f=440*2**((m-69)/12)*(1+.012*np.sin(2*np.pi*5*t)*(t>.2)); ph=2*np.pi*np.cumsum(f)/SR
        x=sum(np.sin(k*ph)/k**1.1 for k in range(1,9)); x=lp(x,1800)*env(len(t),.03,d*.8); y=np.concatenate([y,x])
    return y*.5
def bell(f=1100,d=1.6): t=tt(d); return sum(np.sin(2*np.pi*f*m*t)*np.exp(-t/(d/m*.6))/m for m in (1,2.4,3.9,5.3))
def ding(f=1760): t=tt(1.2); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.01*t))*np.exp(-t/.4)
def tick(): t=tt(.03); return bp(noise(len(t)),3000,9000)*np.exp(-t/.004)
def heartbeat(): t=tt(.5); b=np.sin(2*np.pi*48*t)*np.exp(-t/.08); return b+np.roll(b,int(.18*SR))*.7
def crank(d): t=tt(d); return bp(noise(len(t)),500,2500)*(.5+.5*np.sign(np.sin(2*np.pi*14*t)))*.4*env(len(t),.05,d)
def rustle(d=.6): t=tt(d); return bp(noise(len(t)),1500,6000)*env(len(t),.05,.25)*.5
def type_clicks(t0,t1):
    k=t0
    while k<t1: place(click(),k,.5,(rng.random()-.5)*.5); k+=.06+rng.random()*.05

# ======================= timeline =======================
# hook: boom + shriek + stampede rumble + wheat rustle
place(boom(),0,1.0); place(screech(),.05,.8); stampede(0,2.0,30,.35); place(rustle(1.8),0,.5)
place(clank(700),wt(6),.6,-.3); place(whoosh(.3),wt(6)-.15,.5)                # gun swings in
place(thud(),wt(12),.9); place(tick(),wt(12)+.05,.6)                           # scoreboard flip: EMUS 1
stampede(wt(13),wt(18),26,.45); place(emu_drum(1.2),wt(13),.6)
for k in range(14): place(tick(),wt(13)+k*.055,.35)                             # counter
for k in range(10): place(peck(),wt(18)+.1+k*.14,.5,(k%2-.5)*.4)                # pecking
place(thud(.4,45),wt(28),1.0); place(clank(1300),wt(28)+.02,.25,.3)            # fist + medals jangle
type_clicks(wt(33),wt(36)-.1); place(thud(),wt(36),.9)                          # telegram + stamp
for i in range(3): place(pop(),wt(43)+i*.12,.6,(i-1)*.5)                       # soldiers pop in
for i in range(2): place(clank(500),wt(45)+i*.15+.25,.7,(i-.5)*.6)              # guns drop
place(crank(1.6),wt(50),.6,.3); place(thud(.25,80),wt(55),.6)                   # camera + slate
place(thud(),wt(57),.9); place(screech(.5),wt(61),.4,.4); stampede(wt(66)-.3,wt(68),30,.55,.3)  # DAY 1, run off
place(rustle(.8),wt(68)+.2,.6)
stampede(wt(76),wt(84)-.2,12,.3); place(emu_drum(.8),wt(78),.5)
place(heartbeat(),wt(84),.6)                                                    # perfect shot
k=wt(88)
while k<wt(91): place(gunshot(),k,.55,(rng.random()-.5)*.3); k+=.075             # rat-tat-tat (misses)
place(click(),wt(92),1.0); place(click(),wt(92)+.18,.8); place(hiss(1.1),wt(92)+.1,.6); place(thud(),wt(92),.7)
place(ratchet(.45),wt(96),.6,.2); place(thud(),wt(93),.6)
place(engine(1.2,30,55,.5),wt(103)-.1,.8)                                       # engine roars
place(engine(5.3,48,62),wt(104),.55); stampede(wt(104),wt(117),28,.45,.4)
k=wt(113)
while k<wt(116)+.3: place(gunshot(),k,.35,(rng.random()-.5)*.6); k+=.11
place(thud(),wt(114),.6)
place(boing(),wt(119)+.25,.8); place(crash(),wt(124),1.0); place(thud(),wt(124),.6)
place(bell(2400,1.0),wt(124)+.4,.15,.5)                                         # hubcap ring
place(engine(2.4,40,30),wt(125)+.9,.4); place(wahwah(),wt(130)-.2,.7); place(thud(.3,90),wt(133),.6)
place(heartbeat(),wt(135)+.05,.8)                                               # here's the thing: silence + heartbeat
place(clank(400),wt(141),.6); place(thud(.5,40),wt(146),.9)                    # blueprint + TANK
place(whoosh(.5),wt(147),.6); place(thud(),wt(154),.6)                          # newspaper spin
place(bell(880,2.0),wt(159),.7)                                                 # ROUND 2 boxing bell
for i in range(10): place(clank(1800+i*60),wt(163)+(wt(168)+.3-wt(163))*(i*.07+.12),.25,(i%5-2)*.2)  # bullets clink
place(engine(1.6,40,25),wt(169),.35); place(thud(),wt(173),.7)
place(emu_drum(1.0),wt(174)+.2,.6); place(thud(.3,70),wt(178),.5)
place(ding(),wt(183),.6); place(ding(2637),wt(183)+.08,.4)                       # medal
place(whoosh(1.0,True),wt(187)+.1,.6); place(rustle(1.0),wt(187),.4)             # charge into the loop
# whips + other cuts
CUTS=[wt(k) for k in (13,40,57,84,93,104,159,187)]
for c in CUTS: place(whoosh(.3),c-.15,.5,(rng.random()-.5)*.6)
for k in (9,18,25,33,48,68,76,117,125,138,147,169,174,180): place(whoosh(.18),wt(k)-.09,.25,(rng.random()-.5)*.6)
out/=np.abs(out).max()*1.05
sf.write('sfx.wav',out[:int(SR*DUR)].astype(np.float32),SR); print('sfx ok')
