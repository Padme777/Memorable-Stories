# #13 first 17 s, assembled: hook (Gotham close-up rook + Dragon Lore) -> tape rewind -> "when chess makes him nervous" (board,
# heartbeat) -> "he plays Counter-Strike" (Valve's official CS2 store clip, first-person) -> skins scenes. Output /home/claude/sindarov_first17.mp4
import math, os, subprocess, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, 'board2d'), os.path.join(HERE, 'skins')]
import gotham as G, demo2 as D, skins2d as K
W, H, FPS = 1080, 1920, 30
HOOK = G.SACS[0]
CS = '/mnt/user-data/uploads/Downloads/ms13_cs2_trailer.mp4'        # Valve's official CS2 store trailer (first-person AWP: raise, scope, shot)
CS_IN = 22.35
T_REW0, T_REW1, T_CS, T_SKINS = 3.40, 3.90, 4.94, 7.25
_cs = None
def cs_frame(tc):
    """Frame at trailer time tc; only the ~2.5 s we use are decoded (whole trailer would not fit in memory)."""
    global _cs
    if _cs is None:
        cap = cv2.VideoCapture(CS); cap.set(cv2.CAP_PROP_POS_MSEC, (CS_IN - 0.1) * 1000); _cs = []
        for _ in range(int(2.8 * 30)):
            ok, f = cap.read()
            if not ok: break
            h, w = f.shape[:2]; cw = int(h * 9 / 16); x0 = (w - cw) // 2 + 40
            _cs.append(cv2.resize(f[:, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC))
    return _cs[max(0, min(len(_cs) - 1, int((tc - CS_IN + 0.1) * 30)))].copy()
def caps_meter(im, t):
    for a, b, ws in CAPS:
        if a <= t < b: D.caption(im, ws); break
    mp = f'/tmp/mseq13/{int(round(t * 30)):05d}.png'
    if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
    return im
# captions for 3.6-7.25 (line 2 start) in the same style
w2 = [(w.split('(')[0].upper(), a, b) for w, a, b in json.load(open(os.path.join(HERE, 'vo_words.json')))[1]]
CAPS = [(3.6, 4.23, [('WHEN', 0), ('CHESS', 0), ('MAKES', 0)]), (4.23, 4.75, [('HIM', 0), ('NERVOUS', 2)]), (4.75, 5.18, [('HE', 0), ('PLAYS', 0)]),
        (5.18, 6.0, [('COUNTER-STRIKE', 1)]), (6.0, 6.77, [('AND', 0), ('EVERY', 0), ('BIG', 0)]), (6.77, 7.42, [('WIN', 0), ('TURNS', 0), ('INTO', 0)])]

def frame(t):
    if t < T_REW0: return HOOK.frame(t)
    if t < T_REW1:                                                   # tape rewind: the hook plays backwards fast, smeared, then lands
        k = (t - T_REW0) / (T_REW1 - T_REW0); src = HOOK.frame(T_REW0 - k * 2.3)
        a = np.asarray(src.convert('RGB'))[:, :, ::-1]; L = int(10 + 120 * math.sin(math.pi * k)); ker = np.ones((L, 1), np.float32) / L
        a = cv2.filter2D(a, -1, ker); a[::6] = (a[::6] * 0.7).astype(np.uint8)       # scanlines, no flash
        return caps_meter(Image.fromarray(a[:, :, ::-1]).convert('RGBA'), t) if False else _meter_only(Image.fromarray(a[:, :, ::-1]).convert('RGBA'), t)
    if t < T_CS:                                                     # nervous: dim board, heartbeat zoom + red pulse at the edges
        img, Mx = G.closeup(HOOK.full, (4.0, 4.0), (W - 60) / (8 * G.TEX_Q) * (1.05 + 0.03 * (t - T_REW1)), 0, G.handheld(t, 3))
        beat = max(0, math.sin((t - T_REW1) * 2 * math.pi * 1.6)) ** 6
        img = cv2.resize(img[int(beat * 18):H - int(beat * 18), int(beat * 10):W - int(beat * 10)], (W, H))
        img = G.spotlight(img, W / 2, H / 2 - 60, r=820, floor=0.55)
        red = np.zeros_like(img); red[:] = (30, 20, 190); m = np.clip((np.sqrt((G.XX - W / 2) ** 2 + (G.YY - H / 2) ** 2) - 600) / 500, 0, 1) * (0.25 + 0.45 * beat)
        img = (img * (1 - m[..., None]) + red * m[..., None]).astype(np.uint8)
        return caps_meter(Image.fromarray(img[:, :, ::-1]).convert('RGBA'), t)
    if t < T_SKINS:                                                  # Counter-Strike: hard cut into Valve's first-person clip, punch on "counter"
        img = cs_frame(CS_IN + (t - T_CS)); u = t - 5.18
        if u >= 0:
            z = 1 + 0.08 * math.exp(-u * 6); img = cv2.warpAffine(img, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
        if t > T_SKINS - 0.2:                                        # whip out into the skins
            L = int(8 + 150 * (t - (T_SKINS - 0.2)) / 0.2); img = cv2.filter2D(img, -1, np.ones((L, 1), np.float32) / L)
        return caps_meter(Image.fromarray(img[:, :, ::-1]).convert('RGBA'), t)
    im = K.frame_A(t) if t < 10.1 else K.frame_B(t)
    return K.overlay(im, t)
def _meter_only(im, t):
    mp = f'/tmp/mseq13/{int(round(t * 30)):05d}.png'
    if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
    return im

if __name__ == '__main__':
    FR = '/tmp/first17'; os.makedirs(FR, exist_ok=True); END = 16.95
    for i in range(int(END * FPS)):
        frame(i / FPS).convert('RGB').save(f'{FR}/{i:05d}.jpg', quality=90)
    S = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'brand/sfx')
    cues = json.load(open(os.path.join(HERE, 'sfx_plan.json')))['cues']
    extra = [['whoosh.wav', 1.08, -14], ['whoosh.wav', 4.92, -12], ['impact_slam.wav', 7.42, -10], ['whoosh.wav', 8.1, -14], ['whoosh.wav', 8.95, -14],
             ['impact_slam.wav', 13.04, -11], ['impact_slam.wav', 14.43, -11], ['impact_slam.wav', 15.4, -9]]
    ins = ['-i', os.path.join(HERE, 'vo.mp3')]; f = '[1:a]atrim=0:%.2f[vo];' % END; labs = ['[vo]']   # the CS2 store clip has no audio
    for j, c in enumerate([c for c in cues if c[1] < END] + extra):
        nm, at, db = c[:3]; idx = j + 2; ins += ['-i', f'{S}/{nm}']
        f += (f'[{idx}]atrim=0:2.0,adelay={int(at * 1000)}:all=1,afade=t=out:st=3.1:d=0.3,volume={db}dB[c{j}];' if nm == 'fire_loop.wav' else f'[{idx}]adelay={int(at * 1000)}:all=1,volume={db}dB[c{j}];')
        labs.append(f'[c{j}]')
    f += ''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.9[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{FR}/%05d.jpg'] + ins + ['-filter_complex', f, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-t', str(END), '/home/claude/sindarov_first17.mp4'], check=True)
    print('ok')
