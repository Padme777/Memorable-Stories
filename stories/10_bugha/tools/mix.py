# voice + SFX: SFX ducked under speech (-62% while speaking), extra low under the hook, then -14 LUFS / -1 dBTP
import numpy as np, soundfile as sf, subprocess, json
from scipy.signal import lfilter
SR=48000
subprocess.run(['ffmpeg','-v','error','-y','-i','vo.mp3','-ar',str(SR),'-ac','2','vo48.wav'],check=True)
v,_=sf.read('vo48.wav');s,_=sf.read('sfx.wav')
n=max(len(v),len(s));V=np.zeros((n,2));S=np.zeros((n,2));V[:len(v)]=v;S[:len(s)]=s
S/=np.abs(S).max();S*=10**(-6/20)*np.abs(V).max()
e=np.abs(V).mean(1);a=np.exp(-1/(SR*.08));env=lfilter([1-a],[1,-a],e);env/=np.percentile(env,95)
duck=1-.62*np.clip(env*1.6,0,1)
t=np.arange(n)/SR;duck*=np.where(t<2.6,.55,1.0)
M=V+S*duck[:,None]
sf.write('mix_pre.wav',M.astype(np.float32),SR)
r=subprocess.run(['ffmpeg','-hide_banner','-i','mix_pre.wav','-af','loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True)
j=json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}')+1])
af=f"loudnorm=I=-14:TP=-2.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_pre.wav','-af',af,'-ar','48000','-c:a','aac','-b:a','256k','audio_master.m4a'],check=True)
r=subprocess.run(['ffmpeg','-hide_banner','-i','audio_master.m4a','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True)
j=json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}')+1]);print('final LUFS',j['input_i'],'TP',j['input_tp'])
