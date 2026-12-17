# #13: lay a YouTube Audio Library track under the finished cut. Track's biggest build lands on QUEEEEN (26.56 s),
# ducked under the voice (sidechain), dips for "Here's the thing" + the flashback, fades out into the loop.
import subprocess, sys, re, os
V = '/home/claude/sindarov_full.mp4'; VO = '/home/claude/memorable-stories/stories/13_sindarov/vo.mp3'; END = 56.95
TR = [('Dark_Tranquility', '/mnt/user-data/uploads/35a6f060-Anno_Domini_Beats_-_Dark_Tranquility.mp3', 107.44),
      ('Heaven_and_Hell', '/mnt/user-data/uploads/4800556b-Jeremy_Blake_-_Heaven_and_Hell.mp3', 158.44),
      ('The_Awakening', '/mnt/user-data/uploads/f5535ece-Patrick_Patrikios_-_The_Awakening.mp3', 33.54),
      ('Strange_Stuff', '/mnt/user-data/uploads/8ce3628e-Matt_Harris_-_Strange_Stuff.mp3', 8.0)]
def lufs(f, a, d):
    o = subprocess.run(['ffmpeg', '-ss', str(a), '-t', str(d), '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
def ramp(a, b, v0, v1):   # linear v0->v1 between a and b (expression)
    return f"if(lt(t,{a}),{v0},if(gt(t,{b}),{v1},{v0}+({v1}-{v0})*(t-{a})/({b}-{a})))"
# gain envelope (linear): full -> near-silent on "Here's the thing" -> low flashback -> back up for the gift -> lower for the brother -> fade
env = (f"({ramp(29.2, 29.6, 1, 0.18)})*({ramp(30.4, 31.0, 1, 2.8)})*({ramp(42.9, 43.3, 1, 1.85)})"
       f"*({ramp(50.7, 51.3, 1, 0.6)})*({ramp(55.5, END, 1, 0)})")
for name, f, off in TR:
    g = -18.0 - lufs(f, off, END)               # music alone ~-21 LUFS: ~5 dB under the voice, a few dB more while she speaks (ducking)
    out = f'/home/claude/sindarov_{name}.mp4'
    fc = (f"[2:a]atrim=start={off}:duration={END},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
          f"volume={g:.2f}dB,volume=eval=frame:volume='{env}'[m];"
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:{END}[k];"
          f"[m][k]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350:makeup=1[md];"
          f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v];[v][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.66:attack=1:release=40:level=false[a]")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', V, '-i', VO, '-i', f, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', out], check=True)
    o = subprocess.run(['ffmpeg', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print(name, f'gain {g:+.1f} dB', re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1], 'LUFS, peak', re.findall(r'Peak:\s+(-?[\d.]+)', o)[-1])
