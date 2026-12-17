# #13 full assembly: /tmp/first17 (0-16.95 s, first17.py) + /tmp/full13 (16.95-56.95 s, rest.py) + VO + synthesized SFX only.
# usage: python3 full.py  ->  /home/claude/sindarov_full.mp4
import os, json, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'brand/sfx')
import sys; sys.path.insert(0, HERE)
END = 56.95; ALL = '/tmp/all13'; os.makedirs(ALL, exist_ok=True)
for i in range(int(round(END * 30))):
    src = f'/tmp/first17/{i:05d}.jpg' if i < 508 else f'/tmp/full13/{i:05d}.jpg'
    dst = f'{ALL}/{i:05d}.jpg'
    if os.path.lexists(dst): os.remove(dst)
    os.symlink(src, dst)
T_SHOT = 6.80
cues = json.load(open(os.path.join(HERE, 'sfx_plan.json')))['cues']
extra = [['awp_shot.wav', T_SHOT, -4], ['whoosh.wav', 1.08, -14], ['whoosh.wav', 4.92, -12], ['scope.wav', 5.33, -8], ['awp_shot.wav', 5.99, -6], ['dink.wav', 6.03, -11], ['whoosh.wav', 6.22, -15], ['dink.wav', 6.84, -9], ['impact_slam.wav', 7.42, -10], ['whoosh.wav', 8.1, -14], ['whoosh.wav', 8.95, -14],
         ['impact_slam.wav', 13.04, -11], ['impact_slam.wav', 14.43, -11], ['impact_slam.wav', 15.4, -9],
         # 17-57 s
         ['whoosh.wav', 16.92, -13], ['whoosh.wav', 18.30, -14], ['impact_slam.wav', 18.70, -8], ['impact_slam.wav', 19.93, -12],
         ['whoosh.wav', 20.48, -14], ['impact_slam.wav', 21.32, -7], ['impact_slam.wav', 22.92, -13], ['whoosh.wav', 26.18, -14],
         ['rewind.wav', 29.45, -10], ['whoosh.wav', 31.2, -14], ['impact_slam.wav', 33.35, -12], ['impact_slam.wav', 34.0, -10],
         ['whoosh.wav', 36.15, -17], ['whoosh.wav', 36.4, -17], ['whoosh.wav', 36.86, -17], ['whoosh.wav', 37.22, -17],
         ['impact_slam.wav', 38.84, -13], ['impact_slam.wav', 41.0, -14], ['whoosh.wav', 42.55, -12],
         ['whoosh.wav', 43.08, -12], ['impact_slam.wav', 44.6, -10], ['impact_slam.wav', 45.96, -12], ['impact_slam.wav', 47.45, -13],
         ['whoosh.wav', 49.25, -12], ['impact_slam.wav', 50.30, -6], ['whoosh.wav', 55.9, -14], ['halo_ding.wav', 54.55, -10], ['whoosh.wav', 7.08, -12], ['whoosh.wav', 30.43, -13], ['whoosh.wav', 31.15, -15]]
ins = ['-i', os.path.join(HERE, 'vo.mp3')]; f = '[1:a]apad,atrim=0:%.2f[vo];' % END; labs = ['[vo]']
for j, c in enumerate(cues + extra):
    nm, at, db = c[:3]; idx = j + 2; ins += ['-i', f'{S}/{nm}']
    f += (f'[{idx}]atrim=0:2.0,adelay={int(at * 1000)}:all=1,afade=t=out:st=3.1:d=0.3,volume={db}dB[c{j}];' if nm == 'fire_loop.wav' else f'[{idx}]adelay={int(at * 1000)}:all=1,volume={db}dB[c{j}];')
    labs.append(f'[c{j}]')
f += ''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.9,loudnorm=I=-11.7:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.70:attack=1:release=40:level=false[a]'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{ALL}/%05d.jpg'] + ins + ['-filter_complex', f, '-map', '0:v', '-map', '[a]',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', str(END), '/home/claude/sindarov_full.mp4'], check=True)
print('ok')
