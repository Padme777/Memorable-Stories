# voice+sfx premix (mix_pre.wav) + music bed: bed sits ~6 dB under the speech, dips 3 dB more while he talks, then -14 LUFS
import numpy as np, soundfile as sf, subprocess, json, sys
from scipy.signal import lfilter
from scipy.ndimage import uniform_filter1d
SR=48000; song=sys.argv[1]; out=sys.argv[2]
subprocess.run(['ffmpeg','-v','error','-y','-i',song,'-ar',str(SR),'-ac','2','/tmp/song48.wav'],check=True)
M,_=sf.read('mix_pre.wav'); V,_=sf.read('vo48.wav'); S,_=sf.read('/tmp/song48.wav')
n=len(M); B=np.zeros((n,2)); B[:min(n,len(S))]=S[:n]
rms=lambda x:np.sqrt(uniform_filter1d((x**2).mean(1),int(SR*.4))+1e-12)
vr=rms(V); speech=np.percentile(vr[vr>vr.max()*.1],60)
br=np.sqrt((B[int(14*SR):int(43*SR)]**2).mean())   # bed level in the main drop
B*=speech*10**(-7/20)/br
Vp=np.zeros((n,2));Vp[:min(n,len(V))]=V[:n];e=np.abs(Vp).mean(1); a=np.exp(-1/(SR*.15)); env=lfilter([1-a],[1,-a],e); env/=np.percentile(env,95)
B*=(1-.3*np.clip(env*1.5,0,1))[:,None]
X=M+B; sf.write('/tmp/mixsong.wav',X.astype(np.float32),SR)
r=subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/mixsong.wav','-af','loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True)
j=json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}')+1])
af=f"loudnorm=I=-14:TP=-2.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/mixsong.wav','-af',af,'-ar','48000','-c:a','aac','-b:a','256k',out],check=True)
print('done',out)
