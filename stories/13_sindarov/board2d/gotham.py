# #13 board v4, "GothamChess" style for the two sacs: hard cut to an EXTREME close-up (~3 squares wide), the piece slides
# its whole path with eased motion + motion blur while the camera tracks it, lands ON the spoken word, then a handheld shake
# + zoom pulse hold. After ~0.9 s it cross-fades into the floating/inclined board of demo3 (fire on the hook, blast on the queen).
# Piece sprite = the creator's own chess.com recording (cut from the 'before' frame, keyed off its square).
import math, os, random, subprocess, sys
import numpy as np, cv2, chess
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import demo2 as D, demo3 as M
W, H = 1080, 1920; FPS = 30; REC_Q = 870 / 8
PX = 340                                               # screen pixels per square in the close-up (~3.2 squares across)
TEX_Q = PX                                             # texture square size = screen size (no further scaling)
_tex = {}
def rec_np(n):
    return cv2.imread(f'/tmp/recframes_{n:04d}.png')  # BGR 870x870
def tex(n, erase=None, fill=None):
    """Board frame n upscaled so one square = TEX_Q px. erase: square to blank (copying `fill` square)."""
    key = (n, erase, fill)
    if key not in _tex:
        a = rec_np(n)
        if erase is not None:
            (ef, er), (ff, fr) = erase, fill
            x0, y0 = int(ef * REC_Q), int((7 - er) * REC_Q); x1, y1 = int(ff * REC_Q), int((7 - fr) * REC_Q); s = int(REC_Q) + 1
            a = a.copy(); a[y0:y0 + s, x0:x0 + s] = a[y1:y1 + s, x1:x1 + s]
        b = cv2.resize(a, (TEX_Q * 8, TEX_Q * 8), interpolation=cv2.INTER_LANCZOS4)
        bl = cv2.GaussianBlur(b, (0, 0), 2.0); b = cv2.addWeighted(b, 1.5, bl, -0.5, 0)       # unsharp: the upscale stays crisp
        hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 0.75; hsv[..., 2] = np.clip(hsv[..., 2] * 0.88, 0, 255)   # lighter grade (creator: v6 too dark)
        b = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)                             # edit grade: dark, low saturation -> glows pop
        _tex[key] = b
    return _tex[key]
def sprite(n, sq):
    """Piece on square sq of frame n, keyed off its square colour -> BGRA at TEX_Q size."""
    a = rec_np(n); f, r = sq; x0, y0 = int(f * REC_Q), int((7 - r) * REC_Q); s = int(REC_Q)
    cell = a[y0:y0 + s, x0:x0 + s].astype(np.float32); bgc = cell[3:8, 3:8].reshape(-1, 3).mean(0)
    dist = np.linalg.norm(cell - bgc, axis=2); alpha = np.clip((dist - 18) / 30, 0, 1)
    rgba = np.dstack([cell, alpha * 255]).astype(np.uint8)
    rgba[..., :3] = np.clip(rgba[..., :3].astype(np.float32) * 0.9, 0, 255).astype(np.uint8)
    return cv2.resize(rgba, (TEX_Q, TEX_Q), interpolation=cv2.INTER_LANCZOS4)
def empty_same_colour(fen, sq):
    bd = chess.Board(fen); f, r = sq
    for ff in range(8):
        for rr in range(8):
            if ff > 0 and rr > 0 and (ff + rr) % 2 == (f + r) % 2 and bd.piece_at(chess.square(ff, rr)) is None and (ff, rr) != sq: return (ff, rr)   # skip a-file / rank 1 (coordinate labels)
smooth = lambda u: u * u * (3 - 2 * u)
def ease_io(u): u = max(0, min(1, u)); return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
NOISE = [(random.Random(k).uniform(0.6, 1.7), random.Random(k + 50).uniform(0, 6.28)) for k in range(6)]
def handheld(t, amp):
    x = sum(math.sin(t * f * 6 + p) for f, p in NOISE[:3]) / 3; y = sum(math.sin(t * f * 6 + p) for f, p in NOISE[3:]) / 3
    return x * amp, y * amp, (x - y) * 0.6 * amp / 12             # px, px, degrees

def closeup(canvas_bgr, center_sq_xy, zoom, rot_deg, shake):
    """Render the texture so board point center (in squares, x right / y down from a8) sits at screen centre."""
    cx, cy = center_sq_xy; s = zoom
    Mx = cv2.getRotationMatrix2D((0, 0), rot_deg, s)
    Mx[0, 2] = W / 2 + shake[0] - (Mx[0, 0] * cx * TEX_Q + Mx[0, 1] * cy * TEX_Q)
    Mx[1, 2] = H / 2 - 60 + shake[1] - (Mx[1, 0] * cx * TEX_Q + Mx[1, 1] * cy * TEX_Q)
    return cv2.warpAffine(canvas_bgr, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(38, 22, 29)), Mx


# ---------- "chess edit" look (dark spotlight, neon trail, square glow, bloom, ripple, burning tiles) ----------
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def spotlight(img, cx, cy, r=620, floor=0.6):
    d = np.sqrt((XX - cx) ** 2 + ((YY - cy) * 0.8) ** 2); m = np.clip(1 - (d - r * 0.35) / r, floor, 1.0)
    return (img * m[..., None]).astype(np.uint8)
def add_glow(img, layer_bgr, blur=28, gain=1.0):
    g = cv2.GaussianBlur(layer_bgr, (0, 0), blur)
    return cv2.add(img, cv2.convertScaleAbs(cv2.add(layer_bgr // 2, g), alpha=gain))
def bloom(img, thr=232, blur=22, gain=0.6):
    small = cv2.resize(img, (W // 4, H // 4)); hi = cv2.threshold(small, thr, 255, cv2.THRESH_TOZERO)[1]
    return cv2.addWeighted(img, 1.0, cv2.resize(cv2.GaussianBlur(hi, (0, 0), blur / 4), (W, H)), gain, 0)
def square_poly(Mx, sq):
    f, r = sq; c = [(f, 7 - r), (f + 1, 7 - r), (f + 1, 8 - r), (f, 8 - r)]
    return np.array([(Mx @ np.array([x * TEX_Q, y * TEX_Q, 1.0]))[:2] for x, y in c], np.int32)
def neon_trail(img, pts, col, width, alpha):
    if len(pts) < 2 or alpha <= 0: return img
    L = np.zeros_like(img); rng = np.random.default_rng(3)
    for k in range(3):                                   # three wobbling strands = smoky neon
        q = np.array([(x + 9 * math.sin(i * 0.9 + k * 2), y + 9 * math.cos(i * 0.7 + k)) for i, (x, y) in enumerate(pts)], np.int32)
        cv2.polylines(L, [q], False, tuple(int(c * alpha) for c in col), max(2, int(width * (1 - 0.3 * k))), cv2.LINE_AA)
    return add_glow(img, L, blur=26, gain=1.1)
def ripple(img, amp, t):
    if amp < 0.5: return img
    mx = XX + amp * np.sin(YY / 90 + t * 9); my = YY + amp * 0.6 * np.sin(XX / 110 + t * 7)
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def burning_tiles(img, Mx, t, strength):
    """Dark squares glow orange from inside (smooth, no strobe) - the board itself is on fire."""
    if strength <= 0: return img
    L = np.zeros_like(img)
    for f in range(8):
        for r in range(8):
            if (f + r) % 2 == 0:
                k = 0.55 + 0.45 * math.sin(t * 2.2 + f * 1.7 + r * 2.3)
                cv2.fillConvexPoly(L, square_poly(Mx, (f, r)), (int(30 * k), int(110 * k), int(255 * k)))
    return cv2.addWeighted(img, 1.0, cv2.GaussianBlur(L, (0, 0), 30), 0.85 * strength, 0)


SKIN = Image.open(os.path.join(D.ST, 'skins', 'dragon_lore.png')).convert('RGBA')
def skin_reveal(im, t, sx, sy, t_in=2.45, t_land=2.75, t_out=3.15):
    """The real AWP | Dragon Lore rises out of the sac square, spins in and lands big above the board with a gold glow,
    then gets sucked back down into the square for the rewind."""
    if t < t_in or t > t_out + 0.3: return im
    if t < t_land: k = smooth((t - t_in) / (t_land - t_in)); x, y = sx + (540 - sx) * k, sy + (720 - sy) * k; sc = 0.25 + 0.85 * k; ang = -200 * (1 - k) - 12
    elif t < t_out: u = t - t_land; x, y = 540, 720 + 10 * math.sin(u * 5); sc = 1.1 + 0.08 * math.exp(-u * 8); ang = -12 + 2 * math.sin(u * 3)
    else: k = smooth((t - t_out) / 0.3); x, y = 540 + (sx - 540) * k, 720 + (sy - 720) * k; sc = 1.1 * (1 - 0.9 * k); ang = -12 + 300 * k
    w = int(980 * sc); h = int(SKIN.height * w / SKIN.width); sk = SKIN.resize((max(1, w), max(1, h)), Image.LANCZOS).rotate(ang, expand=True, resample=Image.BICUBIC)
    glow = Image.new('RGBA', im.size); g = sk.copy(); g.putalpha(sk.getchannel('A'))
    gl = Image.new('RGBA', sk.size, (255, 200, 80, 0)); gl.putalpha(sk.getchannel('A')); gl = gl.resize((sk.width // 4, sk.height // 4)).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(9)).resize(sk.size)
    for _ in range(2): im.alpha_composite(gl, (int(x - sk.width / 2), int(y - sk.height / 2)))
    im.alpha_composite(sk, (int(x - sk.width / 2), int(y - sk.height / 2)))
    return im

def sq_xy(sq): f, r = sq; return f + 0.5, 7 - r + 0.5        # centre of a square in board-square units (a8 = 0,0)

class Sac:
    def __init__(self, seg, rec_pre, rec_land, fen_pre, frm, to, t_cut, hit, t_out=0.9, col=(230, 230, 60), check=None, blast=True):
        self.blast = blast
        self.seg, self.frm, self.to, self.t_cut, self.hit, self.t_out, self.col, self.check = seg, frm, to, t_cut, hit, t_out, col, check
        fill = empty_same_colour(fen_pre, frm)
        self.bg = tex(rec_pre, erase=frm, fill=fill); self.land = tex(rec_land); self.spr = sprite(rec_pre, frm); self.full = tex(rec_pre)
    def frame(self, t):
        u = t - self.hit
        ZF = (W - 60) / (8 * TEX_Q)                                        # zoom that fits the whole board
        if t < self.t_cut:                                                  # full flat board, same dark grade, slow push-in
            img, Mx = closeup(self.full, (4.0, 4.0), ZF * (1 + 0.04 * (t - self.seg['a']) / max(0.1, self.t_cut - self.seg['a'])), 0, handheld(t, 2))
            im = Image.fromarray(bloom(spotlight(img, W / 2, H / 2 - 60, r=950, floor=0.75))[:, :, ::-1]).convert('RGBA')
            for c0, c1, toks in self.seg['caps']:
                if c0 <= t < c1: D.caption(im, toks); break
            mp = f'/tmp/mseq13/{int(round(t * 30)):05d}.png'
            if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
            return im
        a, b = sq_xy(self.frm), sq_xy(self.to)
        if u < 0:                                                           # the slide: eased, camera trails slightly behind
            k = (t - self.t_cut) / (self.hit - self.t_cut); e = ease_io(k)
            cam = (a[0] + (b[0] - a[0]) * ease_io(k * 0.9), a[1] + (b[1] - a[1]) * ease_io(k * 0.9))
            zoom = 1.0 + 0.06 * k; rot = -2.5 * (1 - k); sh = handheld(t, 4)
            img, Mx = closeup(self.bg, cam, zoom, rot, sh)
            trail = [tuple(Mx @ np.array([(a[0] + (b[0] - a[0]) * e * j / 12) * TEX_Q, (a[1] + (b[1] - a[1]) * e * j / 12) * TEX_Q, 1.0])) for j in range(13)]
            img = neon_trail(img, trail, self.col, 30, 1.0)
            for j in range(5):                                              # motion blur: 5 sub-positions
                ej = ease_io(max(0, k - j * 0.03)); px_ = a[0] + (b[0] - a[0]) * ej; py_ = a[1] + (b[1] - a[1]) * ej
                lift = 1 + 0.18 * math.sin(math.pi * ej)
                sp = cv2.resize(self.spr, None, fx=zoom * lift, fy=zoom * lift)
                X, Y = Mx @ np.array([px_ * TEX_Q, py_ * TEX_Q, 1.0])
                x0, y0 = int(X - sp.shape[1] / 2), int(Y - sp.shape[0] / 2 - 20 * math.sin(math.pi * ej))
                xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + sp.shape[1]), min(H, y0 + sp.shape[0])
                if xb <= xa or yb <= ya: continue
                s_ = sp[ya - y0:yb - y0, xa - x0:xb - x0]; al = s_[:, :, 3:4] / 255.0 * (1.0 if j == 0 else 0.28)
                img[ya:yb, xa:xb] = (img[ya:yb, xa:xb] * (1 - al) + s_[:, :, :3] * al).astype(np.uint8)
            # edit look: board ripples while the piece flies, darkness around it, a neon trail behind it
            img = ripple(img, 7 * math.sin(math.pi * k), t)
            Xp, Yp = Mx @ np.array([(a[0] + (b[0] - a[0]) * e) * TEX_Q, (a[1] + (b[1] - a[1]) * e) * TEX_Q, 1.0])
            img = spotlight(img, Xp, Yp)
            img = bloom(img)
            im = Image.fromarray(img[:, :, ::-1]).convert('RGBA')
        else:                                                               # landed: chess.com's own frame (!! icon), punch + handheld shake
            punch = 1.0 + 0.16 * math.exp(-u * 7); sh = handheld(t, 9 + 26 * math.exp(-u * 6))
            k = smooth(min(1, max(0, (u - self.t_out) / 0.6)))                # pull back to the whole board, flat
            zoom = (1.06 * punch) * (1 - k) + ZF * 1.05 * k; cen = (b[0] + (4.0 - b[0]) * k, b[1] + (4.0 - b[1]) * k)
            img, Mx = closeup(self.land, cen, zoom, 0.8 * math.sin(u * 3) * (1 - k), (sh[0] * (1 - 0.7 * k), sh[1] * (1 - 0.7 * k)))
            X, Y = Mx @ np.array([b[0] * TEX_Q, b[1] * TEX_Q, 1.0])
            if self.seg is D.SEGS[0]: img = burning_tiles(img, Mx, t, min(1, u / 0.15))       # hook: the board catches fire
            img = spotlight(img, X, Y, r=760, floor=0.62)
            L = np.zeros_like(img); cv2.polylines(L, [square_poly(Mx, self.to)], True, self.col, 14, cv2.LINE_AA); cv2.fillConvexPoly(L, square_poly(Mx, self.to), tuple(c // 3 for c in self.col)); img = add_glow(img, L, 30, 0.9 * (0.6 + 0.4 * math.exp(-u * 3)))
            if self.check:                                                  # check: red light column on the king
                L = np.zeros_like(img); kp = square_poly(Mx, self.check); top = kp.copy(); top[[0, 1], 1] -= 900
                cv2.fillConvexPoly(L, np.array([top[0], top[1], kp[2], kp[3]]), (40, 30, 230)); img = add_glow(img, L, 40, 0.75)
            trail = [tuple(Mx @ np.array([(a[0] + (b[0] - a[0]) * j / 12) * TEX_Q, (a[1] + (b[1] - a[1]) * j / 12) * TEX_Q, 1.0])) for j in range(13)]
            img = neon_trail(img, trail, self.col, 26, max(0, 1 - u / 0.6))
            img = bloom(img)
            im = Image.fromarray(img[:, :, ::-1]).convert('RGBA')
            if self.seg is D.SEGS[0]:                                       # hook: fire rises from the bottom of the frame
                st = min(1, u / 0.12) * 1.1 + 0.6 * math.exp(-u * 3)
                f = M.fire_layer([(-40, H - 260), (W + 40, H - 260)], t, st * 0.7)
                if f: im = Image.alpha_composite(im, f)
            elif self.blast:
                ex = M.blast_layer(u, X, Y)
                if ex: im = Image.alpha_composite(im, ex)
            im = Image.alpha_composite(im, D.fx_layer(u, X, Y))
            D.big_badge(im, u, X, Y)
            if self.seg is D.SEGS[0]: im = skin_reveal(im, t, X, Y)
        for c0, c1, toks in self.seg['caps']:
            if c0 <= t < c1: D.caption(im, toks); break
        mp = f'/tmp/mseq13/{int(round(t * 30)):05d}.png'
        if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
        return im

P = __import__('json').load(open(os.path.join(D.ST, 'positions.json')))
SACS = [Sac(D.SEGS[0], 6, 30, P['g6_before'], (5, 5), (5, 2), t_cut=1.08, hit=1.41, col=(220, 230, 40)),
        Sac(D.SEGS[1], 399, 440, P['g12_before'], (4, 5), (4, 1), t_cut=26.18, hit=26.56, col=(220, 230, 40), check=(2, 1))]

if __name__ == '__main__':
    FR = '/tmp/b2demo4'; os.makedirs(FR, exist_ok=True); n = 0
    for sac in SACS:
        seg = sac.seg
        for i in range(int(round((seg['b'] - seg['a']) * FPS))):
            sac.frame(seg['a'] + i / FPS).convert('RGB').save(f'{FR}/{n:05d}.jpg', quality=90); n += 1
    vo = os.path.join(D.ST, 'vo.mp3'); d2 = 3.4 - 23.6; S = D.SFX
    f = ("[1]atrim=0:3.4,asetpts=PTS-STARTPTS[v1];[1]atrim=23.6:29.3,asetpts=PTS-STARTPTS[v2];[v1][v2]concat=n=2:v=0:a=1[vo];"
         "[2]adelay=1410:all=1,volume=-12dB[s1];[3]atrim=0:2.0,adelay=1410:all=1,afade=t=out:st=3.1:d=0.3,volume=-12dB[s2];"
         f"[4]adelay=1410:all=1,volume=-6dB[s3];[4]adelay={int((26.56 + d2) * 1000)}:all=1,volume=-6dB[s4];[5]adelay={int((26.56 + d2) * 1000)}:all=1,volume=-8dB[s5];"
         "[6]adelay=3100:all=1,volume=-9dB[s6];[7]adelay=1080:all=1,volume=-14dB[w1];[7]adelay=" + str(int((26.18 + d2) * 1000)) + ":all=1,volume=-14dB[w2];"
         "[vo][s1][s2][s3][s4][s5][s6][w1][w2]amix=inputs=9:normalize=0:duration=first,alimiter=limit=0.9[a]")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{FR}/%05d.jpg', '-i', vo, '-i', f'{S}/payoff_fire.wav', '-stream_loop', '1', '-i', f'{S}/fire_loop.wav',
                    '-i', f'{S}/impact_slam.wav', '-i', f'{S}/payoff_explode.wav', '-i', f'{S}/rewind.wav', '-i', f'{S}/whoosh.wav',
                    '-filter_complex', f, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '/home/claude/board_edit_v8.mp4'], check=True)
    print('ok', n)
