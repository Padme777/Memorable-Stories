"""Voice sync (generic). Reads the active story (env MS_STORY).

Two modes:
  * VOICE mode  - story.VO points to a voiceover file. Speech segments come from ffmpeg
                  silencedetect (run automatically, cached in <story>/out/sil.txt).
  * TEXT mode   - story.VO is None or missing. Segments are faked from caption syllables
                  (READ_SPEED syllables/s), so you can preview / storyboard before the
                  voice exists, or ship a text-only video.

Everything (scenes, captions, SFX, music) is placed in RAW voice time and mapped to output
time with Timeline.out(T) for each cut (speed + capped pauses + title hold).

story.CAPS format: list of ((first_seg, last_seg), [group, group, ...])
  group: '|' splits lines, *word* = key word (accent, bigger), {n} = syllable weight override.
"""
import bisect, re, os, sys, subprocess, importlib

STORY_DIR = os.environ.get("MS_STORY")
if not STORY_DIR: sys.exit("set MS_STORY=/path/to/stories/<name>")
STORY_DIR = os.path.abspath(STORY_DIR)
if STORY_DIR not in sys.path: sys.path.insert(0, STORY_DIR)
ST = importlib.import_module("story")
OUT_ROOT = os.path.join(STORY_DIR, "out"); os.makedirs(OUT_ROOT, exist_ok=True)

PADA, PADB = 0.03, 0.06
READ_SPEED = getattr(ST, "READ_SPEED", 4.6)     # syllables per second in TEXT mode
CAPS = ST.CAPS
TITLE_SEG = getattr(ST, "TITLE_SEG", None)

CUTS = {
    # speed, max pause, hold after the name card, end/loop bridge length, caption lead
    "yt":   dict(SP=1.25, MAXGAP=0.16, TITLE=1.5, END=1.0, LEAD=0.12),
    "long": dict(SP=1.08, MAXGAP=0.32, TITLE=1.8, END=4.2, LEAD=0.12),
}
CUTS.update(getattr(ST, "CUTS", {}))

VOW = re.compile(r"[aeiouy]+")
def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w: return 1
    n = len(VOW.findall(w))
    if w.endswith("e") and n > 1 and not w.endswith("le"): n -= 1
    return max(1, n)

def parse(group):
    """-> lines: list of list of (text, key, weight)"""
    lines = []
    for ln in group.split("|"):
        words = []
        for tok in re.findall(r"\*[^*]+\*(?:\{\d+\})?|\S+", ln):
            key = tok.startswith("*")
            m = re.search(r"\{(\d+)\}$", tok)
            wt = int(m.group(1)) if m else None
            txt = re.sub(r"\{\d+\}$", "", tok).strip("*")
            words.append((txt, key, wt if wt else sum(syl(x) for x in txt.split())))
        lines.append(words)
    return lines

def _dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)

VO = getattr(ST, "VO", None)
if VO and not os.path.isabs(VO): VO = os.path.join(STORY_DIR, VO)
MODE = "voice" if (VO and os.path.exists(VO)) else "text"

if MODE == "voice":
    RAW_DUR = _dur(VO)
    silf = os.path.join(OUT_ROOT, "sil.txt")
    if not os.path.exists(silf) or os.path.getmtime(silf) < os.path.getmtime(VO):
        th = getattr(ST, "SIL_DB", -38); md = getattr(ST, "SIL_MIN", 0.12)
        log = subprocess.run(["ffmpeg", "-i", VO, "-af", f"silencedetect=noise={th}dB:d={md}", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        st_ = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
        en_ = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
        with open(silf, "w") as f:
            for a, b in zip(st_, en_):
                if a > 0.05: f.write(f"{a} {b}\n")
    sil = [tuple(map(float, l.split())) for l in open(silf) if l.strip()]
    SEGS, prev = [], 0.0
    for a, b in sil:
        SEGS.append((max(0.0, prev - PADA) if prev > 0 else 0.0, a + PADB))
        prev = b
    if RAW_DUR - prev > 0.15:
        SEGS.append((prev - PADA, RAW_DUR))
    SEGS[-1] = (SEGS[-1][0], min(RAW_DUR, SEGS[-1][1] + 0.08))
else:
    # TEXT mode: one fake segment per index used in CAPS (+ any up to N_SEGS)
    n = max(b for (a, b), _ in CAPS) + 1
    n = max(n, getattr(ST, "N_SEGS", 0), (TITLE_SEG or 0) + 1)
    w = [0.0] * n
    for (a, b), groups in CAPS:
        tot = sum(sum(x[2] for ln in parse(g) for x in ln) + 1.0 for g in groups)
        for k in range(a, b + 1): w[k] += tot / (b - a + 1)
    SEGS, pos = [], 0.0
    for k in range(n):
        d = max(0.7, w[k] / READ_SPEED) if w[k] else getattr(ST, "SILENT_SEG", 1.2)
        SEGS.append((pos, pos + d)); pos += d + 0.22
    RAW_DUR = SEGS[-1][1]
STARTS = [s for s, e in SEGS]

def raw_caption_words():
    """list of groups: (t_first_word_raw, [lines with (text,key,t_raw)])"""
    out = []
    for (a, b), groups in CAPS:
        if b >= len(SEGS): raise IndexError(f"CAPS uses segment {b} but the voice only has {len(SEGS)} segments "
                                            f"(check SIL_DB / SIL_MIN or the CAPS indices)")
        s0, s1 = SEGS[a][0] + PADA, SEGS[b][1] - PADB
        parsed = [parse(g) for g in groups]
        wts = [sum(w[2] for ln in p for w in ln) + 0.6 for p in parsed]
        tot, cum = sum(wts), 0.0
        for p, gw in zip(parsed, wts):
            cur = cum
            lines = []
            for ln in p:
                L = []
                for txt, key, wt in ln:
                    L.append((txt, key, s0 + (s1 - s0) * cur / tot)); cur += wt
                lines.append(L)
            out.append((lines[0][0][2], lines))
            cum += gw
    return out

class Timeline:
    def __init__(self, cut, min_scene=2.2, scene_starts=None):
        c = CUTS[cut]; self.cut = cut
        self.SP, self.MAXGAP, self.TITLE, self.END, self.LEAD = c["SP"], c["MAXGAP"], c["TITLE"], c["END"], c["LEAD"]
        self.gaps = []
        for i in range(len(SEGS) - 1):
            g = min(self.MAXGAP, max(0.0, SEGS[i + 1][0] - SEGS[i][1]))
            if TITLE_SEG is not None and i == TITLE_SEG: g = self.TITLE * self.SP
            self.gaps.append(g)
        self.extra = [0.0] * len(self.gaps)
        self._build()
        if scene_starts:      # pad gaps so every scene lasts >= min_scene
            for _ in range(5):
                changed = False
                b = [self.out_seg_start(s) for s in scene_starts] + [self.voice_end()]
                for k in range(len(scene_starts)):
                    d = b[k + 1] - b[k]
                    if d < min_scene - 1e-3 and k + 1 < len(scene_starts):
                        gi = scene_starts[k + 1] - 1
                        self.extra[gi] += (min_scene - d) * self.SP; changed = True
                if not changed: break
                self._build()

    def _build(self):
        self.ost, pos = [], 0.0
        for i, (s, e) in enumerate(SEGS):
            self.ost.append(pos); pos += e - s
            if i < len(self.gaps): pos += self.gaps[i] + self.extra[i]
        self.raw_total = pos

    def comp(self, T):
        i = bisect.bisect_right(STARTS, T) - 1
        if i < 0: return 0.0
        s, e = SEGS[i]
        if T <= e: return self.ost[i] + (T - s)
        g = (self.gaps[i] + self.extra[i]) if i < len(self.gaps) else 0
        return self.ost[i] + (e - s) + min(T - e, g)

    def out(self, T): return self.comp(T) / self.SP
    def out_seg_start(self, i): return self.ost[i] / self.SP
    def out_seg_end(self, i): return (self.ost[i] + SEGS[i][1] - SEGS[i][0]) / self.SP
    def voice_end(self): return self.raw_total / self.SP
    def speech(self):
        return [(self.out_seg_start(i), self.out_seg_end(i)) for i in range(len(SEGS))]

    def captions(self):
        """list of (t_out_show, lines with (text,key,t_out))"""
        res = []
        for t0, lines in raw_caption_words():
            L = [[(w, k, max(0.0, self.out(t) - self.LEAD)) for w, k, t in ln] for ln in lines]
            res.append((L[0][0][2], L))
        return res

    def audio_filter(self):
        parts, labels = [], []
        for i, (s, e) in enumerate(SEGS):
            parts.append(f"[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS[p{i}]"); labels.append(f"[p{i}]")
            if i < len(self.gaps):
                g = self.gaps[i] + self.extra[i]
                if g > 0.001:
                    parts.append(f"anullsrc=r=44100:cl=mono,atrim=0:{g:.4f}[g{i}]"); labels.append(f"[g{i}]")
        return ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=0:a=1,atempo={self.SP}[out]"

if __name__ == "__main__":
    print("mode:", MODE, "| segments:", len(SEGS), "| raw", round(RAW_DUR, 2), "s")
    for k, (s, e) in enumerate(SEGS): print(f"  seg {k:2d}  {s:6.2f} - {e:6.2f}")
    for cut in CUTS:
        T = Timeline(cut); print(cut, "voice", round(T.voice_end(), 2), "total", round(T.voice_end() + T.END, 2))
