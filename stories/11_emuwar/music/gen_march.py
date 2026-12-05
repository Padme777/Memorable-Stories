# Intense, claim-free "war trap" bed for #11 Emu War: 150 BPM, taiko + distorted 808 + brass stabs + staccato strings.
# Locked to the VO: drive from "With machine guns", tension build at the ambush, cut to silence on "jams",
# DROP on "New plan", silence at "Here's the thing", DROP 2 on "The army tries again", strip for "Honestly", final hit.
import numpy as np, soundfile as sf, json
from scipy.signal import lfilter, fftconvolve, butter, sosfilt
SR=44100; TOTAL=47.77; N=int((TOTAL+2.5)*SR)
WD=json.load(open('../words.json')); wt=lambda k: WD[k][0]
T_IN, T_BUILD, T_JAM, T_DROP, T_BRK0, T_RISE, T_DROP2, T_STRIP, T_FIN = wt(6), wt(68), wt(89), wt(93), wt(135), wt(147), wt(159), wt(180), 47.67
BEAT=60/150; S16=BEAT/4; BAR=BEAT*4
rng=np.random.default_rng(3)
bus={k:np.zeros((N,2)) for k in ('drums','bass','music')}
def tt(d): return np.arange(max(1,int(d*SR)))/SR
def filt(x,lo=None,hi=None):
    if lo and hi: sos=butter(2,[lo,hi],'band',fs=SR,output='sos')
    elif lo: sos=butter(2,lo,'high',fs=SR,output='sos')
    else: sos=butter(2,hi,'low',fs=SR,output='sos')
    return sosfilt(sos,x)
def add(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0 or i>=N: return
    x=x[:N-i]; bus[b][i:i+len(x),0]+=x*g*np.sqrt(.5*(1-pan)); bus[b][i:i+len(x),1]+=x*g*np.sqrt(.5*(1+pan))
hz=lambda m:440*2**((m-69)/12)
def kick(): t=tt(.35); f=np.geomspace(160,42,len(t)); return np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.16))
def taiko(f=95): t=tt(.9); body=np.sin(2*np.pi*np.cumsum(np.geomspace(f*1.6,f,len(t)))/SR)*np.exp(-t/.28); skin=filt(rng.standard_normal(len(t)),200,1500)*np.exp(-t/.04); return np.tanh(1.6*(body+.5*skin))
def snare(): t=tt(.22); return np.tanh(2*(filt(rng.standard_normal(len(t)),1500,9000)*np.exp(-t/.07)+np.sin(2*np.pi*190*t)*np.exp(-t/.05)*.8))
def hat(v=1): t=tt(.05); return filt(rng.standard_normal(len(t)),7000,None)*np.exp(-t/.012)*v
def b808(m,d,glide=None):
    t=tt(d); f=np.full(len(t),hz(m))
    if glide: f=np.interp(t,[0,d*.7,d],[hz(m),hz(m),hz(glide)])
    x=np.sin(2*np.pi*np.cumsum(f)/SR); return np.tanh(3.2*x)*np.minimum(1,t/.004)*np.exp(-t/max(.25,d*.9))
def saw(f,t,nh=14): return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,nh))
def brass(chord,d=.32):
    t=tt(d); x=sum(saw(hz(m)*(1+.003*i),t) for i,m in enumerate(chord)); env=np.minimum(1,t/.012)*np.exp(-t/.16)
    return np.tanh(1.5*filt(x,None,2600))*env*.35
def strings16(m,d=S16*.9):
    t=tt(d); x=saw(hz(m),t,10)+saw(hz(m)*1.004,t,10); return filt(x,None,3500)*np.minimum(1,t/.005)*np.exp(-t/.06)*.18
def riser(d): t=tt(d); n=filt(rng.standard_normal(len(t)),800,None); s=np.sin(2*np.pi*np.cumsum(np.geomspace(200,1600,len(t)))/SR)*.3; return (n*.5+s)*(t/d)**2
def impact(): t=tt(2.2); return np.tanh(2*(np.sin(2*np.pi*np.cumsum(np.geomspace(110,30,len(t)))/SR)*np.exp(-t/.7)+filt(rng.standard_normal(len(t)),None,500)*np.exp(-t/.3)))
def drone(m,d): t=tt(d); x=sum(np.sin(2*np.pi*hz(m)*k*t)/k**1.5 for k in (1,2,3)); return x*np.minimum(1,t/1.5)*np.minimum(1,(d-t)/.3)*.25
PROG=[(50,(62,65,69)),(46,(58,62,65)),(48,(60,64,67)),(45,(61,64,69))]   # Dm Bb C A
def timp(m,v=1): t=tt(1.4); f=hz(m)*(1+.04*np.exp(-t/.05)); x=np.sin(2*np.pi*np.cumsum(f)/SR)+.35*np.sin(2*np.pi*np.cumsum(f*1.5)/SR); return np.tanh(1.3*(x*np.exp(-t/.55)+filt(rng.standard_normal(len(t)),100,800)*np.exp(-t/.03)*.6))*v
def msnare(v=1): t=tt(.18); return (filt(rng.standard_normal(len(t)),1800,7000)*np.exp(-t/.05)+np.sin(2*np.pi*230*t)*np.exp(-t/.03)*.6)*v
def roll(t0,d,v0,v1):
    k=t0
    while k<t0+d: add('drums',msnare(.5+.5*rng.random()),k,v0+(v1-v0)*(k-t0)/d,(rng.random()-.5)*.2); k+=1/28
def bass_str(m,d):
    t=tt(d); vib=1+.004*np.sin(2*np.pi*5.2*t); x=saw(hz(m)*vib,t,12)+saw(hz(m)*1.003*vib,t,12)+.6*saw(hz(m-12)*vib,t,8)
    return filt(x,None,700)*np.minimum(1,t/.06)*np.clip((d-t)/.05,0,1)*.22
def spicc(m):
    d=S16*1.6; t=tt(d); x=saw(hz(m),t,9)+saw(hz(m)*1.005,t,9); return filt(x,180,2200)*np.minimum(1,t/.008)*np.exp(-t/.07)*.13
def horns(chord,d):
    t=tt(d); vib=1+.005*np.sin(2*np.pi*5*t)*np.minimum(1,t/.4); x=sum(saw(hz(m)*vib*(1+.002*i),t,10) for i,m in enumerate(chord))
    return np.tanh(1.2*filt(x,None,1600))*np.minimum(1,t/.25)*np.clip((d-t)/.2,0,1)*.22
grid=lambda t0,t1:[T_DROP+k*BEAT for k in range(-int((T_DROP-t0)/BEAT)-1,int((t1-T_DROP)/BEAT)+2) if t0-1e-6<=T_DROP+k*BEAT<t1]
SN=[1,0,0,1, 0,0,1,0, 1,0,1,1, 0,1,1,1]
def section(t0,t1,level):
    for b in grid(t0,t1):
        k=int(round((b-T_DROP)/BEAT)); bar=k//4; root,ch=PROG[bar%4]; pos=k%4
        if pos in (0,2): add('drums',taiko(),b,.7 if level==1 else .8,-.1)
        if level==2 and pos==0: add('drums',timp(root-12),b,.8)
        for h in range(4):
            if SN[pos*4+h]: add('drums',msnare(1 if h==0 else .6),b+h*S16,(.18 if level==1 else .3),.15)
        if pos==0: add('bass',bass_str(root-12,BAR),b,.9 if level==2 else .7)
        for h in range(0,4,2 if level==1 else 1): add('music',spicc(ch[(pos*2+h)%3]),b+h*S16,.8,.2*(1 if h%2 else -1))
        if level==2 and pos==0: add('music',horns(ch,BAR*.98),b,.9)
# 0 - hook: one huge hit + brass, then drive
add('drums',impact(),0,.7); add('music',brass((62,65,69,74),.8),0,1.0); add('drums',timp(38),0,.9)
section(T_IN,T_BUILD,1)
# build at the ambush: snare roll accelerating + riser, everything stops on "and the gun"
roll(T_BUILD,T_JAM-T_BUILD-.05,.06,.35)
for b in grid(T_BUILD,T_JAM):
    if int(round((b-T_DROP)/BEAT))%2==0: add('drums',taiko(),b,.7)
add('music',drone(38,T_JAM-T_BUILD),T_BUILD,.8); add('music',riser(T_JAM-T_BUILD),T_BUILD,.35)
# silence from "open fire... and the gun jams" until the DROP on "New plan"
add('drums',impact(),T_DROP,.6)
section(T_DROP,T_BRK0,2)
# pivot: silence, then a low drone builds back under the newspaper beat
add('music',drone(38,T_DROP2-T_RISE),T_RISE,.9); add('music',riser(T_DROP2-T_RISE),T_RISE,.3)
for b in grid(T_RISE,T_DROP2):
    if int(round((b-T_DROP)/BEAT))%4==0: add('drums',taiko(80),b,.6)
add('drums',impact(),T_DROP2,.7)
section(T_DROP2,T_STRIP,2)
# strip for "Honestly...": brass chord held soft + drone, riser into the final hit
add('music',drone(50,T_FIN-T_STRIP),T_STRIP,.8); add('music',riser(T_FIN-T_STRIP),T_STRIP,.25)
add('drums',impact(),T_FIN,.8); add('music',brass((50,62,65,69),1.4),T_FIN,1.0); add('drums',timp(38),T_FIN,1.0); add('bass',bass_str(38,1.8),T_FIN,.9)
# mix: sidechain music/bass to the kicks a little, reverb send, glue, soft clip
ir_t=tt(1.6); ir=rng.standard_normal(len(ir_t))*np.exp(-ir_t/.45); ir/=np.abs(ir).sum()**.5*8
mix=bus['drums']*1.0+bus['bass']*.9+bus['music']*1.0
wet=np.stack([fftconvolve(bus['music'][:,c]+bus['drums'][:,c]*.3,ir)[:N] for c in (0,1)],1)
mix=mix+wet*.35
mix=np.tanh(mix*1.4)/np.tanh(1.4)
end=int((T_FIN+2.2)*SR); fade=np.ones(N); fade[end-int(1.5*SR):end]=np.linspace(1,0,int(1.5*SR)); fade[end:]=0
mix*=fade[:,None]; mix/=np.abs(mix).max()*1.12
sf.write('song_march.wav',mix[:int(TOTAL*SR)].astype(np.float32),SR); print('saved song_march.wav')
