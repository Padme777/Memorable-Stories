# Valve trailer footage shown WHOLE (16:9, no crop, ~1.5x instead of 2.7x upscale) on a floating screen in our edit world,
# with a camera that flies into it. Used by first17.py (AWP kill) and rest.py (CRT flashback).
import math
import numpy as np, cv2
W, H = 1080, 1920
CS = '/mnt/user-data/uploads/Downloads/ms13_cs2_trailer.mp4'; SW, SH, SFPS = 1280, 720, 60
_dec = {}
def frames(a, b):
    key = (a, b)
    if key not in _dec:
        cap = cv2.VideoCapture(CS); cap.set(cv2.CAP_PROP_POS_MSEC, a * 1000); out = []
        for _ in range(int((b - a) * SFPS) + 3):
            ok, f = cap.read()
            if not ok: break
            out.append(f)
        _dec[key] = out
    return _dec[key]
_GX, _GY = np.meshgrid(np.arange(SW, dtype=np.float32), np.arange(SH, dtype=np.float32)); _DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _fl = {}
def at(fr, key, x):
    """Source frame at fractional index x, optical-flow in-between (smooth slow-mo, no ghosting)."""
    i = max(0, min(len(fr) - 2, int(x))); k = min(1.0, max(0.0, x - i))
    if k < 0.03: return fr[i]
    if k > 0.97: return fr[i + 1]
    if (key, i) not in _fl:
        q = lambda f: cv2.cvtColor(cv2.resize(f, (SW // 4, SH // 4)), cv2.COLOR_BGR2GRAY); a, b = q(fr[i]), q(fr[i + 1])
        _fl[key, i] = [cv2.resize(_DIS.calc(p, r, None), (SW, SH)) * 4 for p, r in ((a, b), (b, a))]
    f01, f10 = _fl[key, i]
    w0 = cv2.remap(fr[i], _GX - f01[..., 0] * k, _GY - f01[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w1 = cv2.remap(fr[i + 1], _GX - f10[..., 0] * (1 - k), _GY - f10[..., 1] * (1 - k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(w0, 1 - k, w1, k, 0)

def screen_quad(cx, cy, w, tilt=0.0, rot=0.0):
    """Corners (tl, tr, br, bl) of a 16:9 screen centred at cx,cy; tilt>0 = turned (right edge nearer), rot in degrees."""
    h = w * 9 / 16; hl, hr = h * (1 - tilt), h * (1 + tilt); dx = w / 2 * (1 - 0.15 * abs(tilt))
    pts = np.float32([[-dx, -hl / 2], [dx, -hr / 2], [dx, hr / 2], [-dx, hl / 2]])
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); R = np.float32([[c, -s], [s, c]])
    return pts @ R.T + np.float32([cx, cy])
def put(dst, src, quad, alpha=1.0):
    """Warp the whole source frame onto quad (one warp straight from the source = as sharp as possible)."""
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [src.shape[1], 0], [src.shape[1], src.shape[0]], [0, src.shape[0]]]), quad)
    img = cv2.warpPerspective(src, Hm, (W, H), flags=cv2.INTER_CUBIC)
    m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, quad.astype(np.int32), 255, cv2.LINE_AA)
    m = (m.astype(np.float32) / 255 * alpha)[..., None]
    return (dst * (1 - m) + img * m).astype(np.uint8)
def bezel(dst, quad, grow=22, col=(18, 14, 22), glow_col=(60, 170, 255), glow=0.8):
    c = quad.mean(0); q = c + (quad - c) * (1 + grow / max(1, np.linalg.norm(quad[1] - quad[0]) / 2))
    cv2.fillConvexPoly(dst, q.astype(np.int32), col, cv2.LINE_AA)
    if glow > 0:
        L = np.zeros((H // 4, W // 4, 3), np.uint8); cv2.polylines(L, [(q / 4).astype(np.int32)], True, glow_col, 4, cv2.LINE_AA)
        L = cv2.resize(cv2.GaussianBlur(L, (0, 0), 6), (W, H)); dst[:] = cv2.add(dst, (L * glow).astype(np.uint8))
        cv2.polylines(dst, [q.astype(np.int32)], True, glow_col, 4, cv2.LINE_AA)
    return dst
def zoom_blur(img, amount, cx=W / 2, cy=H / 2, n=7):
    """Radial (zoom) blur, done at half size: copies scaled up around the centre, averaged."""
    if amount < 0.004: return img
    sm = cv2.resize(img, (W // 2, H // 2)).astype(np.float32); acc = np.zeros_like(sm)
    for j in range(n):
        s = 1 + amount * j / (n - 1); M = cv2.getRotationMatrix2D((cx / 2, cy / 2), 0, s)
        acc += cv2.warpAffine(sm, M, (W // 2, H // 2), borderMode=cv2.BORDER_REFLECT)
    bl = cv2.resize((acc / n).astype(np.uint8), (W, H)); k = min(1.0, amount * 6)
    return cv2.addWeighted(img, 1 - k, bl, k, 0)
def ease(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3
def ease_io(u): u = max(0.0, min(1.0, u)); return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
