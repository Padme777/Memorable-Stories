# #13 the rest of the Short (16.95 -> 56.95 s), same edit look as first17.py:
#  A 16.95-20.50 game 6: Gotham close-up rook sac again (no fire, !! badge) + move counter 13 -> 25
#  B 20.50-23.60 game 11 lost: cold blurred board, his king topples, score 6-4 -> 6-5 "comeback"
#  C 23.60-29.30 birthday -> QUEEEN (gotham.SACS[1], already built)
#  D 29.30-43.10 "Here's the thing" sepia flashback: CS vs chess split, GM at 12, kids pass him, two pawns -> brother quits
#  E 43.10-50.80 the gift: $1,000,000+, BUY crossed out, DEC 10 -> DEC 12, our own trade card, $0 stamp
#  F 50.80-56.95 brother's pawn in warm light, then loop bridge into frame 0
import math, os, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, 'board2d'), os.path.join(HERE, 'skins'), HERE]
import gotham as G, demo2 as D, skins2d as K, first17 as F1, cs_monitor as CM
W, H, FPS = 1080, 1920, 30
END = 56.95
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
pop = K.pop
FONT = D.FONT
def font(s): return ImageFont.truetype(FONT, max(1, int(s)))
ZF = (W - 60) / (8 * G.TEX_Q)

# ---------------- captions from the VO words ----------------
VW = json.load(open(os.path.join(HERE, 'vo_words.json')))
GOLD = {'ROOK', 'TWENTY', 'FIVE', 'MOVES', 'GRANDMASTER', 'TWELVE', 'WORLD', 'CHAMPION', 'MILLION', 'DOLLARS', 'DRAGON', 'LORE', 'FREE', 'CASTER', "BROTHER'S", 'COUNTER', 'STRIKE', 'ONE'}
RED = {'LOST', 'ELEVEN', 'COMEBACK', 'QUIT', 'PASSED', 'DISTRACTED', 'NEVER', 'BUY', "WASN'T"}
def build_caps(lines):
    ws = [(w.split('(')[0].upper(), a, b, li) for li in lines for w, a, b in VW[li]]
    groups, g = [], []
    for i, (w, a, b, li) in enumerate(ws):
        g.append((w, a, b))
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        if len(g) == 3 or nxt is None or nxt[3] != li or nxt[1] - b > 0.22 or w.endswith('S') and w in ("BROTHER'S",) or (nxt and nxt[0] in ('DRAGON', 'GRANDMASTER', 'MILLION')):
            groups.append(g); g = []
    caps = []
    for i, g in enumerate(groups):
        a = g[0][1] - 0.05; b = min(groups[i + 1][0][1] - 0.05 if i + 1 < len(groups) else 99, g[-1][2] + 0.6)
        toks = [(w.replace('COUNTER', 'COUNTER-').replace('STRIKE', 'STRIKE') if False else w, 1 if w in GOLD else 2 if w in RED else 0) for w, _, _ in g]
        caps.append((a, b, toks))
    return caps
CAPS = build_caps([3, 4, 8, 9, 10, 11, 12, 13])
def fin(im, t, caps=True):
    if caps:
        for a, b, toks in CAPS:
            if a <= t < b: D.caption(im, toks); break
    mp = f'/tmp/mseq13/{int(round(t * 30)):05d}.png'
    if os.path.exists(mp): im.alpha_composite(Image.open(mp).convert('RGBA'), (0, 0))
    return im
def to_im(bgr): return Image.fromarray(bgr[:, :, ::-1]).convert('RGBA')
def to_bgr(im): return np.asarray(im.convert('RGB'))[:, :, ::-1].copy()
def cam(bgr, t, z0=1.0, zr=0.03, t0=0.0, amp=6, rot=0.4, cx=W / 2, cy=H / 2):
    """Every still layout keeps moving: slow push-in + handheld drift."""
    sx, sy, _ = G.handheld(t, amp); M = cv2.getRotationMatrix2D((cx, cy), rot * math.sin(t * 0.8), z0 + zr * (t - t0))
    M[0, 2] += sx; M[1, 2] += sy
    return cv2.warpAffine(bgr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def text_c(im, txt, cx, cy, size, col, stroke=12, anchor='mm', alpha=255):
    d = ImageDraw.Draw(im); d.text((cx, cy), txt, font=font(size), fill=col + (alpha,), anchor=anchor, stroke_width=stroke, stroke_fill=(28, 19, 13, alpha))

# ---------------- A: game 6 ----------------
SEG6 = dict(a=16.95, b=20.5, caps=[])
G6 = G.Sac(SEG6, 6, 30, G.P['g6_before'], (5, 5), (5, 2), t_cut=18.30, hit=18.70, col=(220, 230, 40), blast=False)
def scene_A(t):
    im = G6.frame(t)
    if t >= 19.12:                                   # move counter races 13 -> 25 on "won in twenty-five moves"
        k = smooth((t - 19.30) / 0.63); n = 13 + int(round(12 * k))
        step_t = 19.30 + 0.63 * (n - 13) / 12; z = 1 + 0.18 * math.exp(-max(0, t - step_t) * 14) if n > 13 else 1
        app = pop(t - 19.12, 0.25); s = 120 * app * z
        if s > 4:
            text_c(im, 'MOVE', 760, 300, s * 0.55, (240, 236, 228), 8); text_c(im, str(n), 760, 400, s * 1.25, (255, 205, 60) if n < 25 else (242, 52, 62), 16)
        if t >= 19.93: K.stamp(im, 'WON', 760, 530, pop(t - 19.93, 0.22), (255, 205, 60), 120, -8)
    return fin(im, t)

# ---------------- B: game 11 lost ----------------
_cold = None
def cold_bg():
    global _cold
    if _cold is None:
        img, _ = G.closeup(G.SACS[0].full, (4.0, 4.0), ZF * 1.35, -4, (0, 0))
        img = cv2.GaussianBlur(img, (0, 0), 14); hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 0.25; hsv[..., 2] *= 0.55
        img = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32); img = img * np.array([1.25, 1.0, 0.8]); _cold = np.clip(img, 0, 255).astype(np.uint8)
    return _cold
def clean(spr):
    spr = spr.copy(); m = int(spr.shape[0] * 0.06); spr[:m, :, 3] = 0; spr[-m:, :, 3] = 0; spr[:, :m, 3] = 0; spr[:, -m:, 3] = 0; return spr
KING = clean(cv2.resize(G.sprite(6, (6, 7)), (640, 640), interpolation=cv2.INTER_LANCZOS4))       # his black king (g8), from the creator's recording
def paste_rot(dst_bgr, spr, x0, y0, ang, piv, alpha=1.0):
    can = np.zeros((H, W, 4), np.uint8); h, w = spr.shape[:2]; xa, ya = max(0, x0), max(0, y0)
    can[ya:min(H, y0 + h), xa:min(W, x0 + w)] = spr[ya - y0:min(H, y0 + h) - y0, xa - x0:min(W, x0 + w) - x0]
    if ang: can = cv2.warpAffine(can, cv2.getRotationMatrix2D(piv, ang, 1.0), (W, H))
    al = can[:, :, 3:4].astype(np.float32) / 255 * alpha
    return (dst_bgr * (1 - al) + can[:, :, :3] * al).astype(np.uint8)
def scene_B(t):
    u = t - 20.95; T_THUD = 21.32
    bg = cam(cold_bg(), t, 1.02, 0.02, 20.5, 5)
    if t < T_THUD: ang = -95 * (smooth(u / 0.37) ** 1.6) if u > 0 else 0
    else: v = t - T_THUD; ang = -90 - 6 * math.exp(-v * 9) * math.cos(v * 30)
    x0, y0 = -90, 560; piv = (x0 + 470, y0 + 600)
    sh = (0, 0)
    if t >= T_THUD:
        v = t - T_THUD; sh = (22 * math.exp(-v * 9) * math.sin(v * 60), 18 * math.exp(-v * 9) * math.cos(v * 47))
    img = bg.copy(); cv2.ellipse(img, (x0 + 330, y0 + 610), (260, 40), 0, 0, 360, (12, 10, 14), -1, cv2.LINE_AA)
    img = cv2.addWeighted(bg, 0.45, img, 0.55, 0)
    img = paste_rot(img, KING, x0, y0, ang, piv)
    if sh != (0, 0): M = np.float32([[1, 0, sh[0]], [0, 1, sh[1]]]); img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    if t >= T_THUD:                                  # red edges after the loss
        m = np.clip((np.sqrt((G.XX - W / 2) ** 2 + (G.YY - H / 2) ** 2) - 560) / 520, 0, 1) * (0.25 + 0.3 * math.exp(-(t - T_THUD) * 3))
        red = np.zeros_like(img); red[:] = (30, 20, 190); img = (img * (1 - m[..., None]) + red * m[..., None]).astype(np.uint8)
    im = to_im(img)
    if t >= 21.40: K.stamp(im, 'GAME 11: LOST', 580, 480, pop(t - 21.40, 0.22), (242, 52, 62), 104, -6)
    if t >= 21.95:                                   # score: 6-4 -> 6-5 on "comeback"
        k = pop(t - 21.95, 0.25); F = font(84 * max(k, 0.01)); d = ImageDraw.Draw(im)
        if k > 0.05:
            gk = 5 if t >= 22.92 else 4; z = 1 + 0.5 * math.exp(-(t - 22.92) * 10) if t >= 22.92 else 1
            d.rounded_rectangle((180, 1260, 900, 1495), radius=26, fill=(20, 16, 26, 225), outline=(90, 80, 110, 255), width=4)
            d.text((230, 1320), 'SINDAROV', font=F, fill=(240, 236, 228), anchor='lm'); d.text((850, 1320), '6', font=F, fill=(255, 205, 60), anchor='rm')
            d.text((230, 1435), 'GUKESH', font=F, fill=(240, 236, 228), anchor='lm')
            d.text((850, 1435), str(gk), font=font(84 * z), fill=(242, 52, 62) if gk == 5 else (240, 236, 228), anchor='rm')
    return fin(im, t)

# ---------------- D: sepia flashback ----------------
SEPIA = np.array([[0.131, 0.534, 0.272], [0.168, 0.686, 0.349], [0.189, 0.769, 0.393]], np.float32)   # BGR -> BGR
VIG = np.clip(1.0 - ((G.XX - W / 2) ** 2 / (W * 0.62) ** 2 + (G.YY - H / 2) ** 2 / (H * 0.6) ** 2) * 0.55, 0.35, 1).astype(np.float32)[..., None]
def sepia(bgr, k=1.0, warm=0.0):
    s = cv2.transform(bgr, SEPIA * (1 + 0.12 * warm)); s = np.clip(s, 0, 255).astype(np.uint8)
    out = cv2.addWeighted(bgr, 1 - k, s, k, 0) if k < 1 else s
    out = (out.astype(np.float32) * (VIG * k + (1 - k))).astype(np.uint8); out[::4] = (out[::4] * (1 - 0.12 * k)).astype(np.uint8)
    return out
_cache = {}
def board_flat(n=6):
    if n not in _cache: _cache[n] = G.closeup(G.tex(n), (4.0, 4.0), ZF * 1.06, 0, (0, 0))[0]
    return _cache[n]
_csf = {}
def cs_still(t):                                     # Valve trailer, quiet first-person stretch (real speed, 60 fps source)
    if 'f' not in _csf: _csf['f'] = F1._decode(F1.CS_IN, F1.CS_IN + 2.2)
    fr = _csf['f']; return fr[min(len(fr) - 1, int((t - 29.3) * 60 * 0.5))]
def scene_D1(t):                                     # 29.3-32.6: queen board fades to sepia -> CS takes over the frame
    if t < 30.45:
        if 'q' not in _cache:                       # the queen board after the pull-back, without captions/meter
            S = G.SACS[1]; img, Mx = G.closeup(S.land, (4.0, 4.0), ZF * 1.05, 0, (0, 0)); _cache['q'] = G.bloom(img)
        base = _cache['q']
        k = smooth((t - 29.45) / 0.5); img = cam(sepia(base, k), t, 1.0, 0.05, 29.3, 3)
        if 29.45 < t < 30.0:                         # tape-rewind smear into the past (no flash)
            L = int(6 + 90 * math.sin(math.pi * (t - 29.45) / 0.55)); img = cv2.filter2D(img, -1, np.ones((L, 1), np.float32) / L)
        return fin(to_im(img), t)
    # the old CRT in a kid's room (Valve's trailer opening) rises over the sepia board; on "cost him chess" we fly into its screen
    sharp = cam(sepia(_cache['q']), t, 1.0, 0.05, 29.3, 3); blur = cv2.resize(cv2.GaussianBlur(cv2.resize(sharp, (W // 4, H // 4)), (0, 0), 3), (W, H))
    kb = CM.ease((t - 30.45) / 0.3); bg = cv2.addWeighted(sharp, 1 - kb, (blur * 0.45).astype(np.uint8), kb, 0)
    u = t - 30.45; rise = CM.ease(u / 0.34)
    fly = CM.ease_io((t - 31.15) / (32.45 - 31.15))                  # push into the CRT screen
    s0 = 1.0 + 0.04 * u; s = s0 * (1 + 2.0 * fly)
    crt = np.float32([630, 324]); w = 1000 * s                       # CRT screen centre in the source frame
    off = (crt / np.float32([1280, 720]) - 0.5) * np.float32([w, w * 9 / 16]) * fly    # keep the CRT centred as we fly in
    q = CM.screen_quad(540 - off[0], 900 + 1500 * (1 - rise) - off[1], w, 0.08 * (1 - CM.ease(u / 1.1)), 3 * (1 - CM.ease(u / 0.9)))
    img = CM.bezel(bg, q, col=(30, 26, 22), glow_col=(120, 190, 230), glow=0.6 * (1 - fly))
    fr = CM.frames(0.25, 2.7); src = sepia(cv2.resize(CM.at(fr, 'crt', u * 60), (W, H)), 0.75)
    img = CM.put(img, cv2.resize(src, (1280, 720)), q)
    if rise < 1: k = int(2 + 70 * (1 - rise)); img = cv2.filter2D(img, -1, np.ones((k, 1), np.float32) / k)
    zb = CM.ease((t - 32.2) / 0.4)
    if zb > 0: img = CM.zoom_blur(img, 0.3 * zb, W / 2, 900)
    return fin(to_im(img), t)
def scene_D2(t):                                     # 32.6-34.55: "grandmaster at twelve"
    img = sepia(cam(board_flat(), t, 1.08, 0.04, 32.6, 5))
    zb = 1 - CM.ease((t - 32.6) / 0.35)                               # land out of the CRT's zoom blur onto the board
    if zb > 0: img = CM.zoom_blur(img, 0.3 * zb, W / 2, 900)
    im = to_im(img)
    if t >= 33.35: K.stamp(im, 'GRANDMASTER', 540, 760, pop(t - 33.35, 0.25), (255, 205, 60), 128, -6)
    if t >= 34.0: K.stamp(im, 'AT 12', 560, 960, pop(t - 34.0, 0.22), (255, 255, 255), 190, -4)
    return fin(im, t)
# FIDE Top 100 Juniors, February 2022 (ChessBase, fide-ratings-february-2022): everyone born 2004-06 rated above him
KIDS = [(3, 'KEYMER', 'GER', 2664), (4, 'NIHAL SARIN', 'IND', 2656), (6, 'ABDUSATTOROV', 'UZB', 2651),
        (11, 'SADHWANI', 'IND', 2616), (12, 'GUKESH', 'IND', 2614), (14, 'PRAGGNANANDHAA', 'IND', 2612)]
ME = (15, 'SINDAROV', 'UZB', 2609)
def flag(d, x, y, code, w=66, h=44):
    if code == 'GER':
        for i, c in enumerate(((20, 20, 20), (221, 0, 0), (255, 206, 0))): d.rectangle((x, y + i * h / 3, x + w, y + (i + 1) * h / 3), fill=c)
    elif code == 'IND':
        for i, c in enumerate(((255, 153, 51), (255, 255, 255), (19, 136, 8))): d.rectangle((x, y + i * h / 3, x + w, y + (i + 1) * h / 3), fill=c)
        d.ellipse((x + w / 2 - 7, y + h / 2 - 7, x + w / 2 + 7, y + h / 2 + 7), outline=(0, 0, 128), width=2)
    elif code == 'UZB':
        for i, c in enumerate(((0, 153, 181), (255, 255, 255), (30, 181, 58))): d.rectangle((x, y + i * h / 3, x + w, y + (i + 1) * h / 3), fill=c)
        for yy in (y + h / 3, y + 2 * h / 3): d.line((x, yy, x + w, yy), fill=(206, 17, 38), width=2)
        d.ellipse((x + 6, y + 3, x + 18, y + 13), fill=(255, 255, 255)); d.ellipse((x + 9, y + 3, x + 21, y + 13), fill=(0, 153, 181))
    d.rectangle((x, y, x + w, y + h), outline=(28, 19, 13), width=2)
def scene_D3(t):                                     # 34.55-37.55: games distract him; kids his age drop in above him (real Feb 2022 list)
    img = sepia(cam(board_flat(), t, 1.10, 0.06, 34.5, 9, rot=1.2)); img = (img * 0.4).astype(np.uint8); im = to_im(img); d = ImageDraw.Draw(im)
    drops = [36.0, 36.2, 36.4, 36.65, 36.86, 37.05]     # "kids his age passed him"
    RH, Y0 = 138, 520
    n_in = sum(smooth((t - p) / 0.22) for p in drops)
    text_c(im, 'TOP JUNIORS · FIDE · FEB 2022', 540, 455, 46, (225, 215, 195), 7)
    def row(y, rk, name, code, elo, me, al=255, dx=0):
        x0, x1 = 70 + dx, 1010 + dx
        d.rounded_rectangle((x0, y, x1, y + RH - 16), radius=20, fill=(110, 84, 30, al) if me else (52, 44, 34, int(al * 0.94)),
                            outline=(255, 205, 60, al) if me else (150, 132, 100, al), width=6 if me else 3)
        d.text((x0 + 28, y + (RH - 16) / 2), f'#{rk}', font=font(44), fill=(200, 190, 170, al), anchor='lm')
        flag(d, x0 + 130, y + (RH - 16) / 2 - 22, code)
        d.text((x0 + 222, y + (RH - 16) / 2), name, font=font(50 if len(name) < 13 else 42), fill=(255, 220, 120, al) if me else (235, 228, 212, al), anchor='lm')
        d.text((x1 - 28, y + (RH - 16) / 2), str(elo), font=font(54), fill=(255, 205, 60, al) if me else (235, 228, 212, al), anchor='rm')
    for j, (rk, name, code, elo) in enumerate(KIDS):     # each kid drops in from above to its slot over him
        k = smooth((t - drops[j]) / 0.22)
        if k <= 0: continue
        slot = Y0 + j * RH; y = slot - (1 - k) * 120
        row(y, rk, name, code, elo, False, int(255 * k))
    bob = 10 * math.sin(t * 2.6)
    my = Y0 + n_in * RH + bob * (1 - n_in / 6)                   # his row gets pushed down, one slot per kid
    shake = 10 * math.sin(t * 40) * math.exp(-(t - 34.85) * 3) if t > 34.85 else 0
    row(my, 9 + int(n_in + 0.5), *ME[1:4], True, dx=shake)            # his rank drops #9 -> #15 as each kid passes
    if t > 34.85:                                   # distraction: a crosshair glued to his row
        a = min(1, (t - 34.85) / 0.2); cx, cy, r = 700 + shake, my + (RH - 16) / 2, 40
        col = (242, 52, 62, int(255 * a)); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=7)
        for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1)): d.line((cx + dx_ * 18, cy + dy_ * 18, cx + dx_ * 56, cy + dy_ * 56), fill=col, width=7)
    return fin(im, t)
PAWN = clean(cv2.resize(G.sprite(6, (1, 1)), (520, 520), interpolation=cv2.INTER_LANCZOS4))       # a white pawn (b2) from the recording
CROWN = None
def crown(im, cx, cy, s, a):
    d = ImageDraw.Draw(im); col = (255, 205, 60, int(255 * a)); w = s; h = s * 0.62
    pts = [(cx - w / 2, cy + h / 2), (cx - w / 2, cy - h / 2), (cx - w / 4, cy), (cx, cy - h / 2 - 10), (cx + w / 4, cy), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2)]
    d.polygon(pts, fill=col, outline=(28, 19, 13, int(255 * a)), width=8)
def pawns(t, warm=0.0, t0=37.55):                    # two pawns on the board: him (left) and his little brother (right)
    k_sep = 1 - warm
    base = cam(board_flat(), t, 1.15, 0.025, t0, 4)
    base = sepia(base, k_sep, warm) if k_sep > 0 else base
    if warm > 0:                                     # warm grade for the ending
        wl = base.astype(np.float32) * np.array([0.55, 0.85, 1.25]) * 0.8; base = cv2.addWeighted(base, 1 - warm, np.clip(wl, 0, 255).astype(np.uint8), warm, 0)
    img = (base * 0.55).astype(np.uint8)
    q = smooth((t - 42.55) / 0.6) if warm == 0 else 1.0                 # "quit": brother's pawn slides off and greys out
    bx = int(480 + 480 * q); bal = 1 - 0.75 * q
    if warm > 0:                                     # ending: his pawn is back beside him as a grey ghost, turns gold on "brother's"
        g = smooth((t - 54.5) / 0.5); q = 1 - g; bx = 480; bal = 0.55 + 0.45 * g
    spot_b = 0.0
    if warm == 0:
        spot_b = smooth((t - 40.3) / 0.3) * (1 - q)
        if t > 38.75 and t < 40.3: spot_b = 0
    else:
        spot_b = smooth((t - 54.5) / 0.5)
    spot_a = smooth((t - 38.75) / 0.3) if warm == 0 and t < 40.3 else (0.35 if warm == 0 else 0.25)
    for cx, s in ((260, spot_a), (bx + 260, spot_b)):  # spotlights
        if s > 0:
            m = np.clip(1 - np.sqrt(((G.XX - cx) / 330) ** 2 + ((G.YY - 1000) / 700) ** 2), 0, 1)[..., None] * s
            img = np.clip(img * (1 + 1.3 * m), 0, 255).astype(np.uint8)
    img = paste_rot(img, PAWN, 0, 720, 0, (0, 0))
    pb = PAWN.copy()
    if q > 0: g = cv2.cvtColor(cv2.cvtColor(pb[:, :, :3], cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); pb[:, :, :3] = cv2.addWeighted(pb[:, :, :3], 1 - q, g, q, 0)
    img = paste_rot(img, pb, bx, 720 + (int(60 * q) if warm == 0 else 0), -12 * q if warm == 0 else 0, (bx + 260, 1240), bal)
    if warm > 0 and spot_b > 0:                      # a saint's halo: thin gold ring over the brother's head, soft glow, no blow-out
        hk = pop(t - 54.55, 0.3); cx, cy = bx + 260, int(800 - 40 * (1 - min(1, (t - 54.55) / 0.3)))
        if hk > 0.02:
            L = np.zeros_like(img); cv2.ellipse(L, (cx, cy), (int(125 * hk), int(34 * hk)), 0, 0, 360, (90, 200, 255), 14, cv2.LINE_AA)
            img = G.add_glow(img, L, 18, 0.55)
            cv2.ellipse(img, (cx, cy), (int(125 * hk), int(34 * hk)), 0, 0, 360, (120, 215, 255), 9, cv2.LINE_AA)
            cv2.ellipse(img, (cx, cy - 2), (int(118 * hk), int(29 * hk)), 0, 190, 350, (200, 245, 255), 3, cv2.LINE_AA)     # highlight
            L2 = np.zeros_like(img); cv2.ellipse(L2, (cx, 1000), (190, 260), 0, 0, 360, (40, 110, 170), -1); img = G.add_glow(img, L2, 60, 0.18 * spot_b)
    return to_im(img), bx, q
def scene_D4(t):                                     # 37.55-43.10 family / one career / brother champion / quit
    im, bx, q = pawns(t)
    text_c(im, 'SINDAROV', 260, 1330, 66, (240, 230, 210), 10)
    text_c(im, 'ISLOMBEK', bx + 260, 1330, 72, (240, 230, 210), 10, alpha=int(255 * (1 - 0.6 * q)))
    if 38.75 <= t < 40.3: K.stamp(im, '1 CAREER', 540, 520, pop(t - 38.84, 0.22), (255, 205, 60), 130, -5)
    if t >= 41.0 and q < 0.98: crown(im, bx + 260, 620 - 30 * math.exp(-(t - 41.0) * 6), 200 * pop(t - 41.0, 0.25), 1 - q)
    if t >= 41.28 and q < 0.98:
        a = 1 - q; text_c(im, 'WORLD CHAMPION', bx + 260, 470, 58 * pop(t - 41.28, 0.22) + 0.1, (255, 205, 60), 9, alpha=int(255 * a))
    if t >= 42.55: K.stamp(im, 'QUIT', 760, 1060, pop(t - 42.55, 0.22), (242, 52, 62), 170, -10)
    return fin(im, t)

# ---------------- E: the gift ----------------
DL = K.IMG['dragon_lore']
def money(t):
    k = smooth((t - 43.62) / 0.98); v = int(round(1_000_000 * k ** 0.6))
    return f'${v:,}' + ('+' if k >= 1 else '')
def scene_E(t):
    im = K.bg(t)
    if t < 45.2:                                     # $0 -> $1,000,000+
        z = 1 + 0.2 * math.exp(-(t - 44.6) * 9) if t >= 44.6 else 1
        text_c(im, money(t), 540, 860, 150 * pop(t - 43.2, 0.25) * z + 0.1, (255, 205, 60), 16)
        text_c(im, 'PRIZE MONEY', 540, 1010, 70 * pop(t - 43.3, 0.25) + 0.1, (240, 236, 228), 10)
    elif t < 47.1:                                   # the Dragon Lore + a BUY button that gets crossed out
        u = t - 45.25; K.glow_paste(im, DL, 540, 760 + 10 * math.sin(t * 2.4), 860 * (0.85 + 0.15 * smooth(u / 0.3)), (255, 190, 50), -6, 1.1)
        if t >= 45.5:
            k = pop(t - 45.5, 0.25); d = ImageDraw.Draw(im); w, h = 420 * k, 150 * k
            if k > 0.05:
                d.rounded_rectangle((540 - w / 2, 1150 - h / 2, 540 + w / 2, 1150 + h / 2), radius=int(30 * k), fill=(60, 160, 90, 255), outline=(28, 19, 13, 255), width=8)
                d.text((540, 1150), 'BUY', font=font(90 * k), fill=(255, 255, 255), anchor='mm')
            if t >= 45.96:
                s = smooth((t - 45.96) / 0.15); d.line((540 - 260, 1150 + 110, 540 - 260 + 520 * s, 1150 + 110 - 220 * s), fill=(242, 52, 62), width=26)
    else:                                            # DEC 10 -> DEC 12, then our own trade card: caster -> champion, $0
        if t < 48.4:
            k = pop(t - 47.15, 0.25); day = 12 if t >= 47.45 else 10; z = 1 + 0.25 * math.exp(-(t - 47.45) * 10) if t >= 47.45 else 1
            d = ImageDraw.Draw(im); w, h = 520 * k, 560 * k
            if k > 0.05:
                d.rounded_rectangle((540 - w / 2, 860 - h / 2, 540 + w / 2, 860 + h / 2), radius=int(36 * k), fill=(245, 240, 232, 255), outline=(28, 19, 13, 255), width=8)
                d.rectangle((540 - w / 2 + 4, 860 - h / 2 + 4, 540 + w / 2 - 4, 860 - h / 2 + 150 * k), fill=(242, 52, 62, 255))
                d.text((540, 860 - h / 2 + 78 * k), 'DEC', font=font(84 * k), fill=(255, 255, 255), anchor='mm')
                d.text((540, 900), str(day), font=font(240 * k * z), fill=(28, 19, 13), anchor='mm')
            if t >= 47.88: K.stamp(im, '+2 DAYS', 800, 1220, pop(t - 47.88, 0.22), (255, 205, 60), 100, -8)
        else:
            d = ImageDraw.Draw(im); k = pop(t - 48.4, 0.25)
            if k > 0.05:
                d.rounded_rectangle((110, 540, 970, 1370), radius=30, fill=(30, 24, 40, 235), outline=(255, 190, 50, 255), width=6)
                d.text((540, 600), 'TRADE OFFER', font=font(74 * k), fill=(255, 255, 255), anchor='mm')
                d.text((280, 1300), 'CASTER', font=font(56), fill=(225, 215, 195), anchor='mm'); d.text((790, 1300), 'CHAMPION', font=font(56), fill=(255, 205, 60), anchor='mm')
                d.rounded_rectangle((220, 1140, 280, 1230), radius=28, fill=(200, 200, 210)); d.line((250, 1230, 250, 1265), fill=(200, 200, 210), width=10)    # mic
                d.arc((195, 1100, 305, 1240), 20, 160, fill=(200, 200, 210), width=8)
                crown(im, 790, 1185, 150, 1.0)
            m = smooth((t - 49.25) / 0.45); x = 300 + 480 * m       # skin slides caster -> champion on "gave him"
            K.glow_paste(im, DL, x, 880 + 8 * math.sin(t * 2.6), 620 - 120 * math.sin(math.pi * m), (255, 190, 50), -6, 1.0)
            if t >= 50.30: K.stamp(im, '$0', 540, 1000, pop(t - 50.30, 0.22), (60, 230, 120), 300, -8)
    pts = [43.1, 44.6, 45.96, 47.45, 49.4, 50.30]
    t0 = max(x for x in (43.1, 45.2, 47.1, 48.4) if x <= t)       # each sub-scene starts its own slow push-in
    return fin(K.camera(im, t, t0, pts), t)

# ---------------- F: ending + loop bridge ----------------
def scene_F(t):
    if t < 55.9:
        im, bx, q = pawns(t, warm=smooth((t - 50.8) / 0.6), t0=50.8)
        text_c(im, 'SINDAROV', 260, 1330, 66, (240, 230, 210), 10); text_c(im, 'ISLOMBEK', bx + 260, 1330, 72, (255, 205, 60) if t >= 54.6 else (200, 190, 170), 10)
        if t >= 54.69: text_c(im, "HIS BROTHER'S", bx + 260, 470, 78 * pop(t - 54.69, 0.25) + 0.1, (255, 205, 60), 11)
        return fin(im, t)
    k = smooth((t - 55.9) / 0.6)                     # loop bridge: settle into frame 0 (the full flat g6 board)
    if 'f0' not in _cache:                           # frame 0 without its caption: rebuild the flat board look
        _cache['f0'] = 1
    a, _, _ = pawns(t, warm=1.0, t0=50.8); a = to_bgr(a)
    img0, _ = G.closeup(G.SACS[0].full, (4.0, 4.0), ZF * (1 - 0.045 * (END - t)), 0, G.handheld(t - END, 2))   # pushes in until it IS frame 0
    img0 = G.bloom(G.spotlight(img0, W / 2, H / 2 - 60, r=950, floor=0.75))
    img = cv2.addWeighted(a, 1 - k, img0, k, 0)
    if 0.0 < k < 1: L = int(4 + 50 * math.sin(math.pi * k)); img = cv2.filter2D(img, -1, np.ones((L, 1), np.float32) / L)
    return fin(to_im(img), t)

def frame(t):
    if t < 20.5: return scene_A(t)
    if t < 23.6: return scene_B(t)
    if t < 29.3: return G.SACS[1].frame(t)
    if t < 32.6: return scene_D1(t)
    if t < 34.55: return scene_D2(t)
    if t < 37.55: return scene_D3(t)
    if t < 43.1: return scene_D4(t)
    if t < 50.8: return scene_E(t)
    return scene_F(t)

if __name__ == '__main__':
    import subprocess
    if len(sys.argv) > 1 and sys.argv[1] == 'strip':
        ts = [float(x) for x in sys.argv[2].split(',')]
        for i, t in enumerate(ts): frame(t).convert('RGB').resize((216, 384)).save(f'/tmp/rs_{i:02d}.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', f'/tmp/rs_{i:02d}.jpg'] for i in range(len(ts))], []) +
                       ['-filter_complex', f'hstack={len(ts)}', '/tmp/rest_strip.jpg'], check=True); sys.exit()
    FR = '/tmp/full13'; os.makedirs(FR, exist_ok=True)
    a, b = int(round(16.95 * FPS)), int(round(END * FPS))
    if len(sys.argv) > 2: a, b = int(sys.argv[1]), int(sys.argv[2])
    for i in range(a, b): frame(i / FPS).convert('RGB').save(f'{FR}/{i:05d}.jpg', quality=90)
    print('ok', a, b)
