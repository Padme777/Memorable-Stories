import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, K = 720, 1280, 30, 2
FIRE = (255, 150, 50); WHITE = (245, 240, 230); DARK = (14, 10, 8)
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
ICON = "/mnt/user-data/uploads/4213f021-image.png"

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def ease_back(x):
    x = max(0, min(1, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# background: night gradient, stars, grass glow at the bottom
bg = Image.new("RGBA", (W * K, H * K)); d = ImageDraw.Draw(bg)
for y in range(H * K):
    t = y / (H * K)
    d.line((0, y, W * K, y), fill=(int(10 + 14 * t), int(8 + 6 * t), int(30 + 10 * t), 255))
r = random.Random(4)
STARS = [(r.uniform(0, W), r.uniform(0, H * 0.75), r.choice([1, 1, 1.5, 2]), r.uniform(0, 6.28)) for _ in range(110)]
gl = Image.new("RGBA", bg.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
gd.ellipse((-200 * K, 1110 * K, (W + 200) * K, 1500 * K), fill=(40, 120, 70, 90))
bg = Image.alpha_composite(bg, gl.filter(ImageFilter.GaussianBlur(60 * K)))
bg = bg.resize((W, H), Image.LANCZOS)

icon = Image.open(ICON).convert("RGBA")
S0 = 420
icon = icon.resize((S0 * 2, S0 * 2), Image.LANCZOS)
m = Image.new("L", icon.size, 0); ImageDraw.Draw(m).ellipse((0, 0, icon.size[0] - 1, icon.size[1] - 1), fill=255)
icon.putalpha(m)
icon = icon.resize((S0, S0), Image.LANCZOS)
ring = Image.new("RGBA", (S0 + 40, S0 + 40), (0, 0, 0, 0))
ImageDraw.Draw(ring).ellipse((6, 6, S0 + 34, S0 + 34), outline=FIRE + (255,), width=6)
ring_glow = ring.filter(ImageFilter.GaussianBlur(14))

def text_layer(txt, size, fill, y, alpha=1.0, dy=0):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(l)
    f = ImageFont.truetype(FONT, size); b = ld.textbbox((0, 0), txt, font=f)
    x = (W - (b[2] - b[0])) / 2 - b[0]
    ld.text((x + 3, y + dy + 5), txt, font=f, fill=(0, 0, 0, int(220 * alpha)))
    ld.text((x, y + dy), txt, font=f, fill=fill + (int(255 * alpha),))
    return l, (x, b)

def frame(t, dur):
    img = bg.copy()
    sd = ImageDraw.Draw(img)
    for x, y, z, ph in STARS:
        a = 0.5 + 0.5 * math.sin(t * 2.2 + ph)
        c = int(120 + 120 * a)
        sd.ellipse((x - z, y - z, x + z, y + z), fill=(c, c, min(255, c + 15)))
    # logo pop-in
    k = ease_back(t / 0.45)
    sc = max(0.01, 0.6 + 0.4 * k) * (1 + 0.012 * math.sin(t * 3))
    a = ease(t / 0.25)
    cx, cy = W // 2, 470
    pulse = 0.75 + 0.25 * math.sin(t * 4)
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(halo)
    R = 260 * sc
    hd.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(255, 130, 40, int(90 * a * pulse)))
    img = Image.alpha_composite(img, halo.filter(ImageFilter.GaussianBlur(50)))
    for src, extra in ((ring_glow, 1.0), (ring, 1.0), (icon, 1.0)):
        s = int(src.size[0] * sc)
        im = src.resize((s, s), Image.LANCZOS)
        if a < 1:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(im, (int(cx - s / 2), int(cy - s / 2)))
    # title
    t1 = ease((t - 0.3) / 0.35)
    if t1 > 0:
        l, _ = text_layer("MEMORABLE", 82, WHITE, 735, t1, int(24 * (1 - t1)))
        img = Image.alpha_composite(img, l)
        l, _ = text_layer("STORIES", 82, FIRE, 830, t1, int(24 * (1 - t1)))
        g = l.filter(ImageFilter.GaussianBlur(12))
        img = Image.alpha_composite(Image.alpha_composite(img, g), l)
    # follow pill
    t2 = ease_back((t - 0.6) / 0.4)
    if t2 > 0:
        l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(l)
        f = ImageFont.truetype(FONT, 40); txt = "FOLLOW FOR MORE STORIES"
        b = ld.textbbox((0, 0), txt, font=f); tw, th = b[2] - b[0], b[3] - b[1]
        s = max(0.01, t2)
        pw, ph = (tw + 70) * s, (th + 44) * s
        y0 = 990
        ld.rounded_rectangle((W / 2 - pw / 2, y0, W / 2 + pw / 2, y0 + ph), radius=int(ph / 2), fill=FIRE + (255,))
        if t2 > 0.6:
            ld.text(((W - tw) / 2 - b[0], y0 + 22 - b[1]), txt, font=f, fill=DARK + (255,))
        g = l.filter(ImageFilter.GaussianBlur(14))
        img = Image.alpha_composite(Image.alpha_composite(img, g), l)
    # rising embers
    er = random.Random(9)
    for i in range(10):
        x0 = cx + er.uniform(-120, 120); sp = er.uniform(40, 90); ph = er.uniform(0, 3)
        y = cy - 60 - ((t * sp + ph * 80) % 260)
        al = max(0, 1 - ((t * sp + ph * 80) % 260) / 260) * a
        z = 3 + 2 * al
        ed = ImageDraw.Draw(img)
        ed.ellipse((x0 + 10 * math.sin(t * 2 + i) - z, y - z, x0 + 10 * math.sin(t * 2 + i) + z, y + z),
                   fill=(255, 210, 120, int(255 * al)))
    return img.convert("RGB")

def render(path, dur):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        p.stdin.write(frame(i / FPS, dur).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        tiles = [frame(t, 3.2).resize((240, 427)) for t in (0.15, 0.4, 0.75, 1.5)]
        sh = Image.new("RGB", (960, 427)); [sh.paste(im, (i * 240, 0)) for i, im in enumerate(tiles)]
        sh.save("endbrand_sheet.png"); frame(1.5, 3.2).save("endbrand_full.png")
    else:
        render("v15_out/end_brand_long.mp4", 3.2)
        render("v15_out/end_brand.mp4", 2.2)
        print("ok")
