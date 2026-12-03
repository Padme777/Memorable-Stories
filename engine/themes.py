"""Memorable Stories - theme presets.

A theme is the per-video "visual world": palette, background, caption look, camera and
transitions. The brand constants (caption font, accent = win / red = pain, channel icon)
never change. Everything here SHOULD change from video to video (see variety.py).

A story picks a theme in story.py:
    THEME = "diner_red"                       # a preset name
    THEME = dict(base="circuit_green", cap_style="boxed")   # a preset + overrides

lib.py reads the active theme ONCE at import, so set it before importing lib
(render.py does this for you from the story).
"""
import os, importlib, sys

PAIN = (242, 52, 62)          # brand constant: red always means loss / pain

PRESETS = {
    # --- what Colonel Sanders used: dark room, dot grid, hanging lamp, red hero
    "diner_red": dict(
        acc=(242, 52, 62), acc_l=(255, 168, 160), acc_d=(120, 12, 22),
        ink=(240, 240, 245), bg=(10, 10, 14), bg_style="darkroom",
        floor=((36, 32, 38), (10, 10, 14)), grey=((74, 76, 86), (26, 27, 32)),
        light=(255, 248, 235), cap_style="pop", cap_y=120,
        camera="push", transition="cut"),
    # --- Jensen Huang look, upgraded: navy night sky, green neon
    "circuit_green": dict(
        acc=(70, 235, 125), acc_l=(170, 255, 200), acc_d=(14, 90, 44),
        ink=(232, 238, 240), bg=(10, 9, 30), bg_style="nightsky",
        floor=((24, 20, 44), (10, 9, 26)), grey=((60, 66, 92), (20, 22, 40)),
        light=(220, 255, 235), cap_style="pop", cap_y=120,
        camera="drift", transition="punch"),
    # --- blueprint: engineers, inventors, architects, car makers
    "blueprint": dict(
        acc=(255, 196, 60), acc_l=(255, 228, 160), acc_d=(130, 90, 10),
        ink=(225, 238, 255), bg=(12, 36, 74), bg_style="blueprint",
        floor=((22, 52, 98), (10, 30, 64)), grey=((60, 92, 140), (20, 44, 86)),
        light=(210, 230, 255), cap_style="boxed", cap_y=150,
        camera="static", transition="wipe"),
    # --- warm sepia: old-era stories (1900s-1960s), founders, immigrants
    "sepia_gold": dict(
        acc=(255, 176, 70), acc_l=(255, 214, 160), acc_d=(120, 70, 20),
        ink=(246, 232, 210), bg=(26, 18, 12), bg_style="sepia",
        floor=((52, 38, 26), (22, 15, 10)), grey=((96, 78, 60), (40, 30, 22)),
        light=(255, 226, 180), cap_style="type", cap_y=130,
        camera="push", transition="iris"),
    # --- dusk gradient: sports, music, comeback stories
    "dusk_violet": dict(
        acc=(255, 92, 170), acc_l=(255, 180, 215), acc_d=(120, 20, 70),
        ink=(245, 238, 250), bg=(22, 12, 38), bg_style="dusk",
        floor=((46, 24, 60), (18, 10, 30)), grey=((86, 70, 110), (34, 24, 50)),
        light=(255, 225, 240), cap_style="pop", cap_y=110,
        camera="handheld", transition="flash"),
    # --- chalkboard: scientists, teachers, math/finance stories
    "chalk_teal": dict(
        acc=(90, 225, 215), acc_l=(180, 250, 245), acc_d=(20, 90, 86),
        ink=(236, 240, 232), bg=(20, 34, 30), bg_style="chalk",
        floor=((34, 52, 46), (16, 28, 24)), grey=((70, 92, 86), (28, 42, 38)),
        light=(230, 255, 245), cap_style="boxed", cap_y=140,
        camera="drift", transition="wipe"),
}

BG_STYLES = ["darkroom", "nightsky", "blueprint", "sepia", "dusk", "chalk"]
CAP_STYLES = ["pop", "boxed", "type", "label"]
CAMERAS = ["push", "drift", "static", "handheld"]
TRANSITIONS = ["cut", "punch", "flash", "wipe", "iris"]


def resolve(spec):
    if spec is None: spec = "diner_red"
    if isinstance(spec, str):
        if spec not in PRESETS: raise KeyError(f"unknown theme {spec!r}; presets: {list(PRESETS)}")
        return dict(PRESETS[spec], name=spec)
    spec = dict(spec); base = spec.pop("base", "diner_red")
    th = dict(PRESETS[base]); th.update(spec); th["name"] = f"{base}+custom"
    return th


def load():
    """theme of the active story (env MS_STORY = story folder), or env MS_THEME, or default."""
    if os.environ.get("MS_THEME"): return resolve(os.environ["MS_THEME"])
    sd = os.environ.get("MS_STORY")
    if sd:
        if sd not in sys.path: sys.path.insert(0, sd)
        st = importlib.import_module("story")
        return resolve(getattr(st, "THEME", None))
    return resolve(None)


if __name__ == "__main__":
    for k, v in PRESETS.items():
        print(f"{k:14s} bg={v['bg_style']:9s} caps={v['cap_style']:6s} camera={v['camera']:8s} transition={v['transition']}")
