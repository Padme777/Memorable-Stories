# #12 final comp: GPU shot clips (renders/12/shotNN.mp4, from RENDER_12.bat) -> one Short with captions, stamps,
# flashback grade, animated ABSURD-O-METER, VO + meter SFX.   python3 final_comp.py <clips_dir> [out.mp4]
# Missing shots fall back to the storyboard still (/tmp/sNN.png) so a rough cut works before every shot is rendered.
import os, sys, subprocess, json, re, random
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animatic as A                                     # shot timing, caption groups, stamp/caption drawing, SFX plan
CLIPS = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/renders/12'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/witchtax_final.mp4'
FPS = 30; END = A.END; NF = round(END * FPS); W, H = 1080, 1920
TMP = '/tmp/fc'; os.makedirs(TMP, exist_ok=True)

def shot_frames(s):
    t0 = 0.0 if s == 1 else A.starts[s]; nxt = [A.starts[x] for x in A.SHOTS if A.starts[x] > t0]; t1 = nxt[0] if nxt else END
    return round(t0 * FPS), round(t1 * FPS)

# 1) base video: each shot = its clip (flashback graded), or the still held, cut to exactly its frame count
parts = []
for s in A.SHOTS:
    f0, f1 = shot_frames(s); n = f1 - f0; clip = os.path.join(CLIPS, f'shot{s:02d}.mp4'); out = f'{TMP}/b{s:02d}.mp4'
    grade = ',colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,noise=alls=14:allf=t,drawbox=0:0:1080:140:black:fill,drawbox=0:1780:1080:140:black:fill' if s in A.FLASHBACK else ''
    if os.path.exists(clip):
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', clip, '-vf', f'scale={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration=2{grade}', '-frames:v', str(n)]
    else:
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', A.still_path(s), '-vf', f'scale={W}:{H},fps={FPS}{grade}', '-frames:v', str(n)]
    subprocess.run(cmd + ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', out], check=True)
    parts.append(out); print('shot', s, 'clip' if os.path.exists(clip) else 'STILL', n, 'frames')
open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-c', 'copy', f'{TMP}/base.mp4'], check=True)

# 2) overlay layer (RGBA PNG per frame): captions + stamps + meter (meter frames at 30 fps from brand/meter_seq.html)
MSEQ = '/tmp/mseq30'
def hook(im, t):                                          # frame-0 hook boxes (readable by 0.5 s), slam in; lower-middle band because the meter owns the top-left from frame 0
    for k, (txt, cy, fill, ink, rot) in enumerate((('ROMANIA TAXED A WITCH', 1160, (246, 234, 208, 255), (28, 19, 13), 2), ('SHE CURSED THEM BACK', 1300, (226, 48, 47, 255), (255, 255, 255), -2))):
        u = min(1.0, max(0.0, (t - k * 0.12) / 0.15))
        if u <= 0: continue
        F = ImageFont.truetype(A.FP, int(64 * (1.25 - 0.25 * u))); d = ImageDraw.Draw(im); w = d.textlength(txt, font=F); Wb, Hb = int(w + 64), int(104 * (1.25 - 0.25 * u))
        b = Image.new('RGBA', (Wb + 24, Hb + 24), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.rectangle([14, 14, Wb + 14, Hb + 14], fill=(28, 19, 13, 255)); bd.rectangle([4, 4, Wb + 4, Hb + 4], fill=fill, outline=(28, 19, 13), width=6)
        bd.text((36, int(18 * (1.25 - 0.25 * u))), txt, font=F, fill=ink)
        b = b.rotate(rot, expand=True, resample=Image.BICUBIC); im.alpha_composite(b, (int(540 - b.width / 2), int(cy - b.height / 2)))
def overlay(i):
    t = i / FPS; s = A.shot_at(t); s0 = A.starts[s] if s != 1 else 0.0
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if s == 1: hook(im, t)
    if s in A.STAMPS and t - s0 > A.STAMP_AT.get(s, 0.25): A.stamp(im, A.STAMPS[s], (t - s0 - A.STAMP_AT.get(s, 0.25)) / 0.15)
    if s not in A.NO_CAPTION and not (s in A.STAMPS and t - s0 > A.STAMP_AT.get(s, 0.25)):
        for a, b, txt, key in A.CAPS:
            if a <= t < b: A.caption(im, txt, (255, 210, 58) if key else (255, 255, 255)); break
    mp = f'{MSEQ}/{i:05d}.png'
    if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
    im.save(f'{TMP}/ov/{i:05d}.png', compress_level=1)
os.makedirs(f'{TMP}/ov', exist_ok=True)
with Pool(os.cpu_count()) as p: p.map(overlay, range(NF), chunksize=16)

# 3) composite + audio (VO + beat SFX + fire payoff + quiet fire loop)
MUSIC = os.environ.get('MUSIC') or (sys.argv[3] if len(sys.argv) > 3 else None)
ins, f = A.audio_plan(first_input=2, music=MUSIC)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{TMP}/base.mp4', '-framerate', str(FPS), '-i', f'{TMP}/ov/%05d.png'] + ins +
               ['-filter_complex', '[0:v][1:v]overlay=0:0:format=auto[v];' + f, '-map', '[v]', '-map', '[a]', '-r', str(FPS),
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(END), '-movflags', '+faststart', OUT], check=True)
print('wrote', OUT)
