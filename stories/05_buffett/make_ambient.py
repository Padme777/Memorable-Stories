"""Build ambient.wav from the AI clips' own audio, following the scene map (start, dur, clip, t0, speed)."""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
TOTAL = 36.38
S = [  # scene start, end, clip, clip t0, speed  (from render.py info)
    (0.00, 2.17, '04', 7.4, 1.0), (2.17, 5.40, '01', 0.0, 1.0), (5.40, 7.72, '02', 2.6, 1.0),
    (7.72, 11.09, '03', 3.33, 1.0), (11.09, 14.45, '04', 0.0, 1.15), (14.45, 16.65, '04', 5.9, 1.0),
    (16.65, 20.00, '05', 1.3, 1.1), (20.00, 23.59, '06', 1.5, 1.15), (23.59, 26.36, '07', 1.0, 1.0),
    (26.36, 29.14, '07', 3.78, 1.0), (29.14, 32.40, '08', 0.0, 1.0), (32.40, TOTAL, '08', 3.57, 1.0)]

def tempo(sp):  # atempo chain within 0.5..2
    out = []
    while sp < 0.5: out.append('atempo=0.5'); sp /= 0.5
    while sp > 2.0: out.append('atempo=2.0'); sp /= 2.0
    out.append('atempo=%.4f' % sp); return ','.join(out)

ins, fl, labs = [], [], []
for i, (a, b, c, t0, sp) in enumerate(S):
    d = b - a; ins += ['-i', os.path.join(HERE, 'veo', c + '.mp4')]
    fl.append('[%d:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=%.3f:%.3f,asetpts=N/SR/TB,%s,'
              'afade=t=in:d=0.06,afade=t=out:st=%.3f:d=0.12,adelay=%d|%d[s%d]'
              % (i, t0, t0 + d * sp, tempo(sp), max(d - 0.12, 0), a * 1000, a * 1000, i))
    labs.append('[s%d]' % i)
fl.append(''.join(labs) + 'amix=inputs=%d:normalize=0,atrim=0:%.2f,loudnorm=I=-29:TP=-6[o]' % (len(S), TOTAL))
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', '[o]', '-ar', '48000',
                os.path.join(HERE, 'ambient.wav')], check=True)
print('ambient ok')
