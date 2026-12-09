"""Anti-template check: compares the new story's META with the last 3 videos in the series bible.
    python3 engine/variety.py stories/<name>            # check (exit 1 if too similar)
    python3 engine/variety.py stories/<name> --log      # after publishing: append it to the bible

Each video must differ from EACH of the last 3 on at least MIN_DIFF of the AXES.
The bible keeps a machine-readable log in a ```json video-log``` block (bible_archive.md).
"""
import os, sys, json, re, importlib, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# Since 2026-12-09 the style (blocky 3D, mascot, captions, HUD) is FIXED on purpose = channel identity.
# Only the story axes must vary (see series_bible.md §1).
AXES = ["structure", "setting", "metaphor", "ending"]
MIN_DIFF = 3

ap = argparse.ArgumentParser(); ap.add_argument("story"); ap.add_argument("--log", action="store_true")
ap.add_argument("--bible", default=os.environ.get("MS_BIBLE"))
a = ap.parse_args()
story = os.path.abspath(a.story)
bible = a.bible or os.path.join(os.path.dirname(os.path.dirname(story)), "bible_archive.md")
os.environ["MS_STORY"] = story; sys.path.insert(0, story)
ST = importlib.import_module("story")
import themes
TH = themes.resolve(getattr(ST, "THEME", None))

meta = dict(getattr(ST, "META", {}))
meta.setdefault("camera", TH["camera"]); meta.setdefault("transitions", TH["transition"]); meta.setdefault("text_style", TH["cap_style"])
meta.setdefault("world", f"{TH['bg_style']} / {TH['name']}")
meta.setdefault("setting", meta.get("world"))
meta["id"] = meta.get("id", os.path.basename(story))
missing = [x for x in AXES if not meta.get(x)]

txt = open(bible).read() if os.path.exists(bible) else ""
m = re.search(r"```json video-log\n(.*?)```", txt, re.S)
log = json.loads(m.group(1)) if m else []

def norm(v): return re.sub(r"[^a-z0-9]+", " ", str(v).lower()).strip()
def same(x, y):
    a_, b_ = norm(x), norm(y)
    if not a_ or not b_: return False
    return a_ == b_ or (len(a_) > 3 and (a_ in b_ or b_ in a_))

if a.log:
    log = [e for e in log if e.get("id") != meta["id"]] + [{k: meta.get(k) for k in ["id", "person", "world", "character"] + AXES + ["length", "published"] if k in meta}]
    block = "```json video-log\n" + json.dumps(log, indent=1, ensure_ascii=False) + "\n```"
    txt = txt.replace(m.group(0), block) if m else txt + "\n\n## Machine log\n\n" + block + "\n"
    open(bible, "w").write(txt); print(f"logged {meta['id']} -> {bible}"); sys.exit(0)

prev = [e for e in log if e.get("id") != meta["id"]][-3:]
for e in prev: e.setdefault("setting", e.get("world", ""))  # old entries logged "world" only
print(f"Variety check for {meta['id']} vs last {len(prev)} video(s) in {os.path.basename(bible)}")
if missing: print("  META is missing:", ", ".join(missing), "(fill them in story.py)")
w = 13
print("  " + "axis".ljust(12) + "| " + "THIS VIDEO".ljust(28) + "".join(("| " + e.get("id", "?")[:w]).ljust(w + 3) for e in prev))
fail = False; diffs = []
for e in prev:
    diffs.append(sum(not same(meta.get(x, ""), e.get(x, "")) for x in AXES))
for x in AXES:
    row = "  " + x.ljust(12) + "| " + str(meta.get(x, "-"))[:27].ljust(28)
    for e in prev: row += ("| " + ("SAME" if same(meta.get(x, ""), e.get(x, "")) else "differs")).ljust(w + 3)
    print(row)
print("  " + "DIFFERENT".ljust(12) + "| " + "".ljust(28) + "".join(("| " + f"{d}/{len(AXES)}").ljust(w + 3) for d in diffs))
for e, d in zip(prev, diffs):
    if d < MIN_DIFF: fail = True; print(f"  TOO SIMILAR to {e.get('id')}: only {d} axes differ (need {MIN_DIFF})")
if missing: fail = True
print("  RESULT:", "FAIL - change more axes" if fail else "OK - different enough")
sys.exit(1 if fail else 0)
