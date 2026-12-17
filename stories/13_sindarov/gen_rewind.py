# Tape-rewind SFX for the meter cold open (0.5 s squeal sweeping up + hiss + end clunk) -> brand/sfx/rewind.wav
import numpy as np, wave
sr=44100; d=0.5; t=np.arange(int(sr*d))/sr; u=t/d
f=700+2600*u**1.5+180*np.sin(2*np.pi*23*t)                     # warbling squeal, pitch rising
ph=2*np.pi*np.cumsum(f)/sr; sq=0.55*np.sin(ph)+0.25*np.sin(2*ph)+0.12*np.sign(np.sin(3*ph))
rng=np.random.default_rng(13); hiss=np.convolve(rng.standard_normal(len(t)),np.ones(6)/6,'same')*0.25
env=np.minimum(1,t/0.02)*np.minimum(1,(d-t)/0.05)
y=(sq+hiss)*env*(0.6+0.4*np.sin(2*np.pi*31*t)**2)
cl=np.zeros(int(sr*0.12)); tc=np.arange(len(cl))/sr; cl=0.9*np.sin(2*np.pi*90*tc)*np.exp(-tc*45)   # clunk
y=np.concatenate([y,cl]); y=y/np.max(np.abs(y))*0.8
w=wave.open('brand/sfx/rewind.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
