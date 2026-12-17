# #13 first 17 s, assembled: hook (Gotham close-up rook + Dragon Lore) -> tape rewind -> "when chess makes him nervous" (board,
# heartbeat) -> "he plays Counter-Strike" (Valve's official CS2 store clip, first-person) -> skins scenes. Output /home/claude/sindarov_first17.mp4
import math, os, subprocess, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, 'board2d'), os.path.join(HERE, 'skins'), HERE]
import gotham as G, demo2 as D, skins2d as K, cs_monitor as CM
W, H, FPS = 1080, 1920, 30
HOOK = G.SACS[0]
CS = '/mnt/user-data/uploads/Downloads/ms13_cs2_trailer.mp4'        # Valve's official CS2 store trailer (first-person AWP: raise, scope, shot)
CS_IN = 22.35
T_REW0, T_REW1, T_CS, T_SKINS = 3.40, 3.90, 4.94, 7.42
_cs = {}
# fast AWP montage cut from Valve's trailer: (out start, out end, src start, src speed)
CS_CUT = [(4.94, 6.95, 46.00, 0.206),  # only the kill: scoped on the enemy, slow-mo (60 fps source, flow-interpolated)
          (6.95, 7.25, 46.415, 0.5)]   # THE SHOT (ammo 10->9) + 0.3 s of muzzle fire, then straight into the skins
T_SHOT = 6.80
SRC_FPS = 60                                                         # the trailer is 60 fps
def _decode(a, b):
    cap = cv2.VideoCapture(CS); cap.set(cv2.CAP_PROP_POS_MSEC, a * 1000); out = []
    for _ in range(int((b - a) * SRC_FPS) + 3):
        ok, f = cap.read()
        if not ok: break
        h, w = f.shape[:2]; cw = int(h * 9 / 16); x0 = (w - cw) // 2 + 40
        out.append(cv2.resize(f[:, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC))
    return out
_DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _flow = {}
_GX, _GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def _interp(fr, key, i, k):
    """Optical-flow in-between of source frames i and i+1 at fraction k (no cross-fade ghosting)."""
    if k < 0.02: return fr[i]
    if k > 0.98: return fr[i + 1]
    if (key, i) not in _flow:
        q = lambda f: cv2.cvtColor(cv2.resize(f, (W // 4, H // 4)), cv2.COLOR_BGR2GRAY)
        a, b = q(fr[i]), q(fr[i + 1])
        _flow[key, i] = [cv2.resize(_DIS.calc(x, y, None), (W, H)) * 4 for x, y in ((a, b), (b, a))]
    f01, f10 = _flow[key, i]
    w0 = cv2.remap(fr[i], _GX - f01[..., 0] * k, _GY - f01[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w1 = cv2.remap(fr[i + 1], _GX - f10[..., 0] * (1 - k), _GY - f10[..., 1] * (1 - k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(w0, 1 - k, w1, k, 0)
def cs_frame(t):
    """Output time t -> the montage frame (only the needed windows are decoded)."""
    for o0, o1, s0, sp in CS_CUT:
        if o0 <= t < o1 or (o1 == CS_CUT[-1][1] and t >= o1):
            key = s0
            if key not in _cs: _cs[key] = _decode(s0, s0 + (o1 - o0) * sp + 0.1)
            fr = _cs[key]; x = (t - o0) * sp * SRC_FPS; i = max(0, min(len(fr) - 2, int(x))); k = min(1.0, max(0.0, x - i))
            return _interp(fr, key, i, k)
    return cs_frame(CS_CUT[0][0])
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

def nervous_bgr(t):
    img, Mx = G.closeup(HOOK.full, (4.0, 4.0), (W - 60) / (8 * G.TEX_Q) * (1.05 + 0.03 * (t - T_REW1)), 0, G.handheld(t, 3))
    beat = max(0, math.sin((t - T_REW1) * 2 * math.pi * 1.6)) ** 6
    img = cv2.resize(img[int(beat * 18):H - int(beat * 18), int(beat * 10):W - int(beat * 10)], (W, H))
    img = G.spotlight(img, W / 2, H / 2 - 60, r=820, floor=0.55)
    red = np.zeros_like(img); red[:] = (30, 20, 190); m = np.clip((np.sqrt((G.XX - W / 2) ** 2 + (G.YY - H / 2) ** 2) - 600) / 500, 0, 1) * (0.25 + 0.45 * beat)
    return (img * (1 - m[..., None]) + red * m[..., None]).astype(np.uint8)
SRC0 = 45.98; T_SHOT1 = 5.99; T_CUT2 = 6.24
def cs_src(t):
    """Output time -> (clip, trailer time). Real-speed AWP raise + scope on Dust2 (22.3-23.2), hard cut to the scope on the enemy,
    shot on "win" (kill), then the muzzle blast at half speed."""
    if t < T_CUT2: return 'awp1', 22.30 + (t - T_CS)                      # real speed: raise, scope, SHOT 1 through the doors (23.35), bolt
    return 'awp', (46.00 + (t - T_CUT2) * 0.74) if t < T_SHOT else 46.415 + (t - T_SHOT) * 0.5
def cs_scene(t):
    sharp = nervous_bgr(t); bg = cv2.resize(cv2.GaussianBlur(cv2.resize(sharp, (W // 4, H // 4)), (0, 0), 3), (W, H)); bg = (bg * 0.4).astype(np.uint8)
    u = t - T_CS; kb = CM.ease(u / 0.3); bg = cv2.addWeighted(sharp, 1 - kb, bg, kb, 0) if kb < 1 else bg; rise = CM.ease(u / 0.3)
    s = 1 + 1.05 * CM.ease_io((t - 5.05) / 0.75) + 0.04 * max(0.0, t - 5.8)       # fast push: the scope fills the frame by ~5.8
    if t >= T_CUT2: s *= 1 + 0.07 * math.exp(-(t - T_CUT2) * 10)                  # punch on the cut to the enemy
    out = CM.ease_io((t - 7.08) / 0.34); s *= 1 + 1.6 * out                          # after the kill: fly through into the skins
    q = CM.screen_quad(540, 960 + 1500 * (1 - rise), 960 * s, 0.10 * (1 - CM.ease(u / 0.8)), -4 * (1 - CM.ease(u / 0.7)))
    img = CM.bezel(bg.copy(), q, glow=0.9 * max(0.0, 1 - (s - 1) / 0.5))
    clip, st = cs_src(t); fr = CM.frames(22.28, 23.65) if clip == 'awp1' else CM.frames(SRC0, 46.8)
    img = CM.put(img, CM.at(fr, clip, (st - (22.28 if clip == 'awp1' else SRC0)) * 60), q)
    if rise < 1:                                                                     # it flies up: vertical motion blur
        k = int(2 + 70 * (1 - rise)); img = cv2.filter2D(img, -1, np.ones((k, 1), np.float32) / k)
    us = min((t - ts for ts in (T_SHOT1, T_SHOT) if t >= ts), default=-1)
    if us >= 0:                                                                      # the shot: punch + recoil shake, hitmarker
        z = 1 + 0.14 * math.exp(-us * 8); dx = 30 * math.exp(-us * 9) * math.sin(us * 70); dy = -40 * math.exp(-us * 10)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 1.5 * math.exp(-us * 8), z); M[0, 2] += dx; M[1, 2] += dy
        img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        if us < 0.35:
            al = 1 - us / 0.35; c = (40, 40, 235); Lr = np.zeros_like(img); r0, r1 = 26, 70
            for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                cv2.line(Lr, (int(W / 2 + sx * r0), int(H / 2 + sy * r0)), (int(W / 2 + sx * r1), int(H / 2 + sy * r1)), c, 12, cv2.LINE_AA)
            img = cv2.addWeighted(img, 1.0, Lr, al, 0)
    if out > 0:
        img = CM.zoom_blur(img, 0.35 * out)
        k = max(0.0, min(1.0, (t - 7.08) / 0.34))
        if k > 0: img = cv2.addWeighted(img, 1 - k, np.asarray(K.frame_A(t).convert('RGB'))[:, :, ::-1], k, 0)
    return img

def frame(t):
    if t < T_REW0: return HOOK.frame(t)
    if t < T_REW1:                                                   # tape rewind: the hook plays backwards fast, smeared, then lands
        k = (t - T_REW0) / (T_REW1 - T_REW0); src = HOOK.frame(T_REW0 - k * 2.3)
        a = np.asarray(src.convert('RGB'))[:, :, ::-1]; L = int(10 + 120 * math.sin(math.pi * k)); ker = np.ones((L, 1), np.float32) / L
        a = cv2.filter2D(a, -1, ker); a[::6] = (a[::6] * 0.7).astype(np.uint8)       # scanlines, no flash
        return caps_meter(Image.fromarray(a[:, :, ::-1]).convert('RGBA'), t) if False else _meter_only(Image.fromarray(a[:, :, ::-1]).convert('RGBA'), t)
    if t < T_CS:                                                     # nervous: dim board, heartbeat zoom + red pulse at the edges
        return caps_meter(Image.fromarray(nervous_bgr(t)[:, :, ::-1]).convert('RGBA'), t)
    if t < T_SKINS:                                                  # Counter-Strike on a floating screen over the same board; camera flies into the scope
        return caps_meter(Image.fromarray(cs_scene(t)[:, :, ::-1]).convert('RGBA'), t)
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
    extra = [['awp_shot.wav', T_SHOT, -4], ['whoosh.wav', 1.08, -14], ['whoosh.wav', 4.92, -12], ['impact_slam.wav', 7.42, -10], ['whoosh.wav', 8.1, -14], ['whoosh.wav', 8.95, -14],
             ['impact_slam.wav', 13.04, -11], ['impact_slam.wav', 14.43, -11], ['impact_slam.wav', 15.4, -9]]
    ins = ['-i', os.path.join(HERE, 'vo.mp3')]; f = '[1:a]atrim=0:%.2f[vo];' % END; labs = ['[vo]']   # no trailer audio, only our AWP shot
    for j, c in enumerate([c for c in cues if c[1] < END] + extra):
        nm, at, db = c[:3]; idx = j + 2; ins += ['-i', f'{S}/{nm}']
        f += (f'[{idx}]atrim=0:2.0,adelay={int(at * 1000)}:all=1,afade=t=out:st=3.1:d=0.3,volume={db}dB[c{j}];' if nm == 'fire_loop.wav' else f'[{idx}]adelay={int(at * 1000)}:all=1,volume={db}dB[c{j}];')
        labs.append(f'[c{j}]')
    f += ''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.9[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{FR}/%05d.jpg'] + ins + ['-filter_complex', f, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-t', str(END), '/home/claude/sindarov_first17.mp4'], check=True)
    print('ok')
