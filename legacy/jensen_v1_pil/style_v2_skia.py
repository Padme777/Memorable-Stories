import skia, numpy as np, subprocess, math, sys

W, H, FPS = 720, 1280, 30
DUR = 4.5
ACC = (60, 230, 120)          # story accent (green for Nvidia)
FONT = skia.Typeface('DejaVu Sans', skia.FontStyle.Bold())
try:
    import glob
    fp = [f for f in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Montserrat' in f and 'ExtraBold' in f]
    if not fp:
        fp = [f for f in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Black' in f or 'ExtraBold' in f]
    if fp: FONT = skia.Typeface.MakeFromFile(fp[0])
except Exception: pass


def col(c, a=255): return skia.Color(c[0], c[1], c[2], a)
def ease_out_back(x, s=1.7):
    x = min(max(x, 0), 1) - 1
    return 1 + x * x * ((s + 1) * x + s)
def ease(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)


def paint(c=(255, 255, 255), a=255, stroke=0, blur=0, cap=True):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def glow_path(cv, path, c, w, g=10, a=255):
    cv.drawPath(path, paint(c, int(a * .55), w + 4, blur=g))
    cv.drawPath(path, paint(c, a, w))


def shaded_rect(cv, r, rad=10, top=(70, 72, 80), bot=(28, 29, 34), rim=(235, 235, 240), rw=3):
    """grey-filled object with vertical gradient, white rim and an inner top highlight"""
    sh = skia.GradientShader.MakeLinear([(r.left(), r.top()), (r.left(), r.bottom())], [col(top), col(bot)])
    p = skia.Paint(AntiAlias=True, Shader=sh)
    rr = skia.RRect.MakeRectXY(r, rad, rad)
    cv.drawRRect(rr, p)
    hl = skia.Rect.MakeLTRB(r.left() + rw * 2, r.top() + rw * 2, r.right() - rw * 2, r.top() + r.height() * .18)
    cv.drawRRect(skia.RRect.MakeRectXY(hl, rad * .6, rad * .6), paint((255, 255, 255), 22))
    cv.drawRRect(rr, paint(rim, 70, rw + 5, blur=6))
    cv.drawRRect(rr, paint(rim, 255, rw))


def background(cv, t):
    cv.clear(col((10, 10, 14)))
    # faint dot grid
    p = paint((255, 255, 255), 18)
    for y in range(20, H, 40):
        for x in range(20, W, 40):
            cv.drawCircle(x, y, 1.3, p)


def wall_layer(t):
    """background stalls + tiles, drawn then blurred for depth"""
    s = skia.Surface(W + 400, H)
    cv = s.getCanvas(); cv.clear(skia.ColorTRANSPARENT)
    tile = paint((255, 255, 255), 16, 1.5)
    for y in range(380, 930, 46):
        cv.drawLine(0, y, W + 400, y, tile)
    for x in range(0, W + 400, 46):
        cv.drawLine(x, 380, x, 930, tile)
    for i in range(6):
        x0 = 40 + i * 190
        r = skia.Rect.MakeLTRB(x0, 470, x0 + 150, 930)
        shaded_rect(cv, r, 6, (46, 47, 54), (20, 21, 25), (150, 150, 160), 2)
        cv.drawCircle(x0 + 128, 700, 5, paint((200, 200, 210)))
    img = s.makeImageSnapshot()
    return img


WALL = None


def toilet(cv, x, y, sweep):
    # tank
    shaded_rect(cv, skia.Rect.MakeLTRB(x + 70, y - 250, x + 150, y - 110), 10)
    # bowl (path)
    pth = skia.Path()
    pth.moveTo(x - 30, y - 120); pth.lineTo(x + 150, y - 120)
    pth.cubicTo(x + 150, y - 40, x + 110, y - 20, x + 80, y - 10)
    pth.lineTo(x + 92, y); pth.lineTo(x + 20, y); pth.lineTo(x + 30, y - 12)
    pth.cubicTo(x - 10, y - 30, x - 30, y - 70, x - 30, y - 120); pth.close()
    sh = skia.GradientShader.MakeLinear([(x, y - 120), (x, y)], [col((80, 82, 90)), col((26, 27, 31))])
    cv.drawPath(pth, skia.Paint(AntiAlias=True, Shader=sh))
    # moving light sweep clipped to the shape
    cv.save(); cv.clipPath(pth, doAntiAlias=True)
    sx = x - 120 + sweep * 360
    sh2 = skia.GradientShader.MakeLinear([(sx - 40, y - 120), (sx + 40, y)],
                                         [col((255, 255, 255), 0), col(ACC, 120), col((255, 255, 255), 0)])
    cv.drawPaint(skia.Paint(Shader=sh2))
    cv.restore()
    cv.drawPath(pth, paint((235, 235, 240), 70, 8, blur=6))
    cv.drawPath(pth, paint((235, 235, 240), 255, 3))
    # seat line
    cv.drawLine(x - 24, y - 108, x + 146, y - 108, paint((235, 235, 240), 200, 2))


def hero(cv, x, y, t, s=1.0):
    """solid, glowing character in the story colour"""
    sw = math.sin(t * 6.5)
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    lw = 17
    body = skia.Path(); body.moveTo(0, -170); body.lineTo(0, -80)
    legs = skia.Path(); legs.moveTo(0, -80); legs.lineTo(-30, 0); legs.moveTo(0, -80); legs.lineTo(30, 0)
    ang = 0.5 + 0.25 * sw
    hx, hy = 70 * math.cos(ang), -150 + 70 * math.sin(ang)
    arms = skia.Path(); arms.moveTo(0, -150); arms.lineTo(hx * .55 + 8, hy + 22); arms.lineTo(hx, hy)
    arms.moveTo(0, -150); arms.lineTo(hx * .6 - 4, hy + 34); arms.lineTo(hx - 8, hy + 18)
    # mop
    mtop = (hx - 40, hy - 70); mbot = (hx + 60 + 30 * sw, -4)
    mop = skia.Path(); mop.moveTo(*mtop); mop.lineTo(*mbot)
    cv.drawPath(mop, paint((235, 235, 240), 255, 6))
    for k in range(-3, 4):
        cv.drawLine(mbot[0], mbot[1], mbot[0] + k * 9, mbot[1] + 6, paint((235, 235, 240), 230, 4))
    for pth in (legs, body, arms):
        glow_path(cv, pth, ACC, lw, 14)
    # head: filled gradient with dark eyes
    sh = skia.GradientShader.MakeRadial((-12, -228), 70, [col((150, 255, 190)), col(ACC), col((20, 120, 60))])
    cv.drawCircle(0, -215, 52, paint(ACC, 150, blur=18))
    cv.drawCircle(0, -215, 48, skia.Paint(AntiAlias=True, Shader=sh))
    for ex in (-17, 17):
        cv.drawOval(skia.Rect.MakeXYWH(ex - 6, -226, 12, 16), paint((8, 20, 12)))
        cv.drawCircle(ex + 2, -222, 2.5, paint((255, 255, 255)))
    for k, a in enumerate((-0.45, 0, 0.45)):
        hp = skia.Path(); hp.moveTo(18 * math.sin(a), -258); hp.lineTo(30 * math.sin(a) * 1.6, -290 - (6 if k == 1 else 0))
        glow_path(cv, hp, ACC, 7, 8)
    cv.restore()


def spotlight(cv, x, t):
    cv.save(); cv.translate(0, 230)
    fl = 0.9 + 0.1 * math.sin(t * 23) * math.sin(t * 7)
    cv.drawLine(x, -400, x, 250, paint((180, 180, 190), 255, 2))
    lamp = skia.Path(); lamp.moveTo(x - 46, 290); lamp.lineTo(x - 18, 250); lamp.lineTo(x + 18, 250); lamp.lineTo(x + 46, 290); lamp.close()
    cv.drawPath(lamp, paint((60, 60, 66))); cv.drawPath(lamp, paint((235, 235, 240), 255, 3))
    cone = skia.Path(); cone.moveTo(x - 40, 290); cone.lineTo(x + 40, 290); cone.lineTo(x + 260, 700); cone.lineTo(x - 260, 700); cone.close()
    sh = skia.GradientShader.MakeLinear([(x, 290), (x, 700)], [col((255, 250, 235), int(70 * fl)), col((255, 250, 235), 0)])
    p = skia.Paint(AntiAlias=True, Shader=sh); p.setBlendMode(skia.BlendMode.kPlus)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
    cv.drawPath(cone, p)
    cv.drawOval(skia.Rect.MakeLTRB(x - 260, 675, x + 260, 725), paint((255, 250, 235), int(40 * fl), blur=20))
    # dust in the beam
    rng = np.random.default_rng(3)
    for i in range(40):
        u, v, sp = rng.random(3)
        yy = 300 + ((v * 640 + t * (12 + sp * 20)) % 630)
        half = 40 + (yy - 290) / 640 * 290
        xx = x + (u - .5) * 2 * half + 6 * math.sin(t * 1.3 + i)
        if yy < 700: cv.drawCircle(xx, yy, 1.2 + sp * 1.6, paint((255, 250, 235), int(90 + 80 * sp)))
    cv.restore()


def caption(cv, t):
    lines = [([("HE", (255, 255, 255), 0.05), ("CLEANED", (255, 255, 255), 0.25)], 70, 170),
             ([("TOILETS.", ACC, 0.6)], 118, 290)]
    for words, size, y in lines:
        f = skia.Font(FONT, size)
        widths = [f.measureText(w + " ") for w, _, _ in words]
        x = (W - sum(widths) + f.measureText(" ")) / 2
        for (w, c, t0), ww in zip(words, widths):
            k = (t - t0) / 0.22
            if k <= 0: x += ww; continue
            a = int(255 * ease(k)); sc = 0.6 + 0.4 * ease_out_back(k)
            cx = x + ww / 2
            cv.save(); cv.translate(cx, y - size * .35); cv.scale(sc, sc); cv.translate(-cx, -(y - size * .35))
            if c != (255, 255, 255):
                cv.drawString(w, x, y, f, paint(c, int(a * .8), blur=18))
            cv.drawString(w, x + 3, y + 5, f, paint((0, 0, 0), int(a * .6)))
            cv.drawString(w, x, y, f, paint(c, a))
            cv.restore(); x += ww


def vignette(cv):
    sh = skia.GradientShader.MakeRadial((W / 2, H * .52), H * .62, [col((0, 0, 0), 0), col((0, 0, 0), 0), col((0, 0, 0), 220)], [0, .55, 1])
    cv.drawPaint(skia.Paint(Shader=sh))


def frame(t):
    global WALL
    if WALL is None: WALL = wall_layer(0)
    s = skia.Surface(W, H); cv = s.getCanvas()
    background(cv, t)
    z = 1.0 + 0.06 * ease(t / DUR)
    pan = -110 * ease(t / DUR)
    # background layer: slower parallax + blur
    cv.save(); cv.translate(W / 2, H / 2); cv.scale(z, z); cv.translate(-W / 2, -H / 2)
    bp = skia.Paint(); bp.setImageFilter(skia.ImageFilters.Blur(3.2, 3.2))
    cv.drawImage(WALL, -200 + pan * .45, 0, skia.SamplingOptions(skia.FilterMode.kLinear), bp)
    cv.restore()
    # foreground layer
    cv.save(); cv.translate(W / 2, 930); cv.scale(z * 1.18, z * 1.18); cv.translate(-W / 2 + pan, -930)
    cv.translate(0, -0)
    floor = skia.GradientShader.MakeLinear([(0, 930), (0, 1280)], [col((34, 30, 36)), col((10, 10, 14))])
    cv.drawRect(skia.Rect.MakeLTRB(-300, 930, W + 400, H + 200), skia.Paint(Shader=floor))
    cv.drawLine(-300, 930, W + 400, 930, paint((200, 200, 210), 160, 2))
    spotlight(cv, 360, t)
    def actors():
        toilet(cv, 470, 930, (t * 0.45) % 1.4)
        shaded_rect(cv, skia.Rect.MakeLTRB(130, 860, 200, 930), 8)
        hero(cv, 300, 930, t, 1.05)
    cv.saveLayerAlpha(None, 40); cv.translate(0, 1860); cv.scale(1, -1); actors(); cv.restore()
    fade = skia.GradientShader.MakeLinear([(0, 930), (0, 1180)], [col((10, 10, 14), 0), col((10, 10, 14), 255)])
    cv.drawRect(skia.Rect.MakeLTRB(-300, 932, W + 400, H + 200), skia.Paint(Shader=fade))
    actors()
    # floor reflection of hero (subtle)
    cv.restore()
    vignette(cv)
    caption(cv, t)
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    if mode == 'stills':
        from PIL import Image
        for tt in (0.5, 1.5, 3.5):
            Image.fromarray(frame(tt)).save(f'/home/claude/up/still_{tt}.png')
    else:
        out = '/home/claude/up/style_test.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            p.stdin.write(np.ascontiguousarray(frame(i / FPS)).tobytes())
        p.stdin.close(); p.wait()
