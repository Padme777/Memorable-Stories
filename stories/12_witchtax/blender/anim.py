# #12 animation: builds a shot (same scene code as the stills) and keyframes its motion over the shot's VO duration.
#   cloud preview:  python3 anim.py <shot> preview      -> /tmp/anim_<shot>/####.png  (low res, every 2nd frame)
#   PC final:       blender -b -P anim.py -- <shot> final <outdir>   -> GPU (HIP) Cycles frames at 1080x1920, 30 fps
# Every motion has a cause (bible): stamp slam -> door shakes, bolt travels -> hits, etc.
import bpy, sys, os, math, re
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SHOT = argv[0]; MODE = argv[1] if len(argv) > 1 else 'preview'; OUTDIR = argv[2] if len(argv) > 2 else f'/tmp/anim_{SHOT}'
HERE = os.path.dirname(os.path.abspath(__file__)); STORY = os.path.dirname(HERE)
FPS = 30

# shot timing from the shot list (start of this shot -> start of the next)
starts = {}
for ln in open(os.path.join(STORY, 'shotlist.md'), encoding='utf-8'):
    m = re.match(r'\|\s*(\d+)\s*\|\s*([\d.]+)–([\d.]+)', ln)
    if m: starts[int(m.group(1))] = (float(m.group(2)), float(m.group(3)))
n = int(SHOT); t0 = 0.0 if n == 1 else starts[n][0]
t1 = starts[n + 1][0] if n + 1 in starts else 69.6
NF = max(1, round((t1 - t0) * FPS))

# build the scene with the still's code, without rendering
scale = 0.25 if MODE == 'preview' else 1.0
script = os.path.join(HERE, 'frame0.py' if n == 1 else 'shots.py')
src = open(script, encoding='utf-8').read()
src = src.replace("bpy.ops.render.render(write_still=True); print('wrote', out)", "").replace("bpy.ops.render.render(write_still=True)\nprint('wrote', out)", "")
sys.argv = [script, '/tmp/_unused.png', str(scale)] if n == 1 else [script, f'{n:02d}', '/tmp/_unused.png', str(scale)]
__file__ = script; exec(src)
from mathutils import Vector
O = bpy.data.objects
sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF

def F(sec): return 1 + round(sec * FPS)                       # seconds within the shot -> frame
KEYED = set()
def key(obj, path, sec, val, interp='BEZIER'):
    KEYED.add((obj.name, path))
    setattr(obj, path, val) if not isinstance(val, tuple) else setattr(obj, path, val)
    obj.keyframe_insert(path, frame=F(sec))
    if obj.animation_data and obj.animation_data.action:
        for fc in getattr(obj.animation_data.action, 'fcurves', []):
            for kp in fc.keyframe_points:
                if kp.co[0] == F(sec): kp.interpolation = interp
def push_in(cam, metres=0.25):                               # every shot moves a little (no dead frames): dolly along the view axis
    a = cam.location.copy(); fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    key(cam, 'location', 0, tuple(a)); key(cam, 'location', (t1 - t0), tuple(a + fwd * metres))

cam = sc.camera

# ---------------- per-shot motion
if n == 1:   # stamp THUNK on frame 0 -> the door post shakes -> she leans out, eyes narrowing
    arm = O['T_shR']; key(arm, 'rotation_euler', 0, (-2.9, 0, 0.2)); key(arm, 'rotation_euler', 0.12, (-1.2, 0, 0.2), 'CONSTANT'); key(arm, 'rotation_euler', 0.5, (-1.35, 0, 0.2))
    body = O['Q_body']; key(body, 'rotation_euler', 0, (-0.38, 0, 0)); key(body, 'rotation_euler', 0.3, (-0.38, 0, 0)); key(body, 'rotation_euler', 1.0, (-0.02, 0, 0)); key(body, 'rotation_euler', 1.3, (-0.06, 0, 0))   # starts back in the doorway, leans out at us
    head = O['Q_head']; key(head, 'rotation_euler', 0.3, (0.0, 0, 0.1)); key(head, 'rotation_euler', 1.2, (0.12, 0, -0.1))
    for sx in (1, -1):                                          # eyes narrow as she sizes him up
        ew = O.get(f'Q_eyeW{sx}')
        if ew: key(ew, 'scale', 0.6, (1, 1, 1.6)); key(ew, 'scale', 1.5, (1, 1, 1.0))
    push_in(cam, 0.35)
elif n == 2:  # the curse bolt shoots across the sky and slams into the colossal parliament
    segs = sorted([o for o in O if o.name.startswith('BOLT_')], key=lambda o: int(o.name.split('_')[1]))
    dur = 0.18
    for i, o in enumerate(segs):                                # each segment draws itself from its start point (bolt travels, then hits)
        L = o.scale.z if False else o.dimensions.z; axis = o.matrix_world.to_quaternion() @ Vector((0, 0, 1)); mid = o.location.copy(); start = mid - axis * L / 2
        s0 = 0.2 + i * dur; full = tuple(o.scale)
        key(o, 'scale', 0, (full[0], full[1], 0.001), 'CONSTANT'); key(o, 'location', 0, tuple(start))
        key(o, 'scale', s0, (full[0], full[1], 0.001), 'LINEAR'); key(o, 'location', s0, tuple(start), 'LINEAR')
        key(o, 'scale', s0 + dur, full); key(o, 'location', s0 + dur, tuple(mid))
    hit = segs[-1].location.copy() + (segs[-1].matrix_world.to_quaternion() @ Vector((0, 0, 1))) * segs[-1].dimensions.z / 2
    sp = flat('E_hit', '#f0c8ff', 4.0); th = 0.2 + len(segs) * dur
    for k in range(10):                                         # impact burst on the tower
        ang = k * 0.628; o = cube(f'HIT{k}', C, tuple(hit), (1.4, 1.4, 6.0), sp, rot=(0, ang, 0), outl=0)
        key(o, 'scale', 0, (0.001, 0.001, 0.001), 'CONSTANT'); key(o, 'scale', th, (0.001, 0.001, 0.001)); key(o, 'scale', th + 0.12, (1, 1, 1)); key(o, 'scale', th + 0.6, (0.001, 0.001, 0.001))
        key(o, 'location', th, tuple(hit)); key(o, 'location', th + 0.6, tuple(hit + Vector((math.cos(ang), -0.5, math.sin(ang))) * 3.5))
    push_in(cam, 0.6)
elif n == 3:  # tarot cards flip one by one, then the $7 bill slides over on "cash"
    for i in range(3):
        c_ = O[f'CARD{i}']; r0 = tuple(c_.rotation_euler); t = 0.25 + i * 0.35
        key(c_, 'rotation_euler', 0, (r0[0], math.pi, r0[2])); key(c_, 'rotation_euler', t, (r0[0], math.pi, r0[2])); key(c_, 'rotation_euler', t + 0.22, r0)
        z0 = c_.location.z; key(c_, 'location', t, tuple(c_.location)); key(c_, 'location', t + 0.11, (c_.location.x, c_.location.y, z0 + 0.12)); key(c_, 'location', t + 0.22, (c_.location.x, c_.location.y, z0))
    b = O['BILL']; e = b.location.copy(); key(b, 'location', 0, (e.x + 0.15, e.y - 0.55, e.z)); key(b, 'location', 2.3, (e.x + 0.15, e.y - 0.55, e.z)); key(b, 'location', 2.75, tuple(e))
    for sd, z in (('L', 0.2), ('R', -0.2)):
        h = O[f'Q_sh{sd}']; key(h, 'rotation_euler', 2.7, (-1.1, 0, z)); key(h, 'rotation_euler', 3.0, (-1.3, 0, z * 0.4))   # she reaches for the cash
    push_in(cam, 0.2)
elif n == 4:  # the job parade: chef, firefighter, doctor each get a GREEN stamp + badge... then the witch gets the RED one
    def look(loc, tgt, roll=0.0):
        q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); q.rotate_axis('Z', roll); return tuple(q)
    def burst(name, at, t, n_=10, size=1.0, col='#fff6d0'):
        m = flat('E_burst' + col, col, 2.5)
        for k in range(n_):
            ang = k * 2 * math.pi / n_; o = cube(f'{name}{k}', C, at, (0.035 * size, 0.01, 0.22 * size), m, rot=(0, -ang, 0), outl=0)
            off = Vector((math.cos(ang + math.pi / 2), 0, math.sin(ang + math.pi / 2)))
            key(o, 'scale', 0, (0.001, 0.001, 0.001), 'CONSTANT'); key(o, 'scale', t, (0.001, 0.001, 0.001)); key(o, 'scale', t + 0.05, (1, 1, 1)); key(o, 'scale', t + 0.28, (0.001, 0.001, 0.001))
            key(o, 'location', t, tuple(Vector(at) + off * 0.15 * size)); key(o, 'location', t + 0.28, tuple(Vector(at) + off * 0.5 * size))
    def shake(t, amp=0.035):
        c0 = cam.location.copy()
        for k, d in enumerate((0, amp, -amp * 0.8, amp * 0.5, -amp * 0.3, 0)): key(cam, 'location', t + k * 0.035, (c0.x + d, c0.y, c0.z - d * 0.6))
    SX, SY = -0.85, -0.62; HIT = (-0.86, -0.12, 1.16)
    green = (0.12, 0.52, 0.92); red = 1.55
    # stamp arm + upright stamp: a quick green rhythm (bap... bap... bap...) then a big wind-up for the red one
    keys = [(0, -1.55, 0.1)]
    for t in green: keys += [(t - 0.12, -2.4, -0.25), (t, -1.5, 0.1), (t + 0.08, -1.58, 0.1)]
    keys += [(1.3, -1.58, 0.1), (1.45, -2.95, -0.55), (red, -1.48, 0.1), (red + 0.1, -1.6, 0.1)]   # wind-ups swing out to his side
    ar = O['T_shR']; st_ = O['T_stamp']
    for t, th, z in keys: key(ar, 'rotation_euler', t, (th, 0, z)); key(st_, 'rotation_euler', t, (-th, 0, 0))
    for t in green: burst(f'BG{int(t * 100)}', HIT, t, n_=8, size=0.9, col='#7aff8a')
    burst('BR', HIT, red, n_=14, size=1.5, col='#ff5a4a')
    tr = O['T']; key(tr, 'scale', 1.45, (1.2, 1.2, 1.26)); key(tr, 'scale', red + 0.02, (1.28, 1.28, 1.08)); key(tr, 'scale', red + 0.2, (1.2, 1.2, 1.2))
    hd = O['T_head']; key(hd, 'rotation_euler', 1.25, (0, 0, 0)); key(hd, 'rotation_euler', 1.35, (0.15, 0, 0)); key(hd, 'rotation_euler', 1.5, (-0.1, 0, 0))   # looks her up and down
    for k, z in enumerate((0, 0.32, -0.32, 0.3, -0.25, 0.1, 0)): key(hd, 'rotation_euler', 1.85 + k * 0.13, (-0.1, 0, z))
    mo = O.get('T_mouth')
    if mo: key(mo, 'scale', 1.75, (1, 1, 1)); key(mo, 'scale', 1.9, (1.3, 1, 2.2))
    # the line: stamped at the spot -> badge pops + arm pump -> walks off toward camera-left; everyone behind steps up one slot
    SP = Vector((-1.72, -0.18, 0)); ST = Vector((-1.15, -0.35, 0)); EXIT = Vector((-2.9, -2.6, 0))
    def slot(k): return SP + ST * k
    actors = [O['WK0'], O['WK1'], O['WK2'], O['Q']]
    for a_i, r in enumerate(actors):
        k = a_i; key(r, 'location', 0, tuple(slot(k)))
        for j, t in enumerate(green):
            if k == 0 and a_i == j:                               # this one is stamped now -> leaves
                key(r, 'location', t + 0.1, tuple(slot(0))); mid = (slot(0) + EXIT) / 2; key(r, 'location', t + 0.22, (mid.x, mid.y, 0.08)); key(r, 'location', t + 0.4, tuple(EXIT))
                key(r, 'rotation_euler', t + 0.08, (0, 0, math.radians(60))); key(r, 'rotation_euler', t + 0.2, (0, 0, math.radians(-30)))
                k = -1; break
            if k > 0:                                             # step up one slot with a little hop
                a0, a1 = slot(k), slot(k - 1); m = (a0 + a1) / 2
                key(r, 'location', t + 0.12, tuple(a0)); key(r, 'location', t + 0.24, (m.x, m.y, 0.07)); key(r, 'location', t + 0.36, tuple(a1)); k -= 1
    for i, t in enumerate(green):
        bd = O[f'WK{i}_badge']; key(bd, 'scale', t, (0.001, 0.001, 0.001)); key(bd, 'scale', t + 0.06, (1.4, 1.4, 1.4)); key(bd, 'scale', t + 0.16, (1, 1, 1))
        h = O[f'WK{i}_shL']; key(h, 'rotation_euler', t, (0, 0, 0)); key(h, 'rotation_euler', t + 0.08, (-2.7, 0, 0)); key(h, 'rotation_euler', t + 0.3, (0, 0, 0))
        hd_ = O[f'WK{i}_head']; key(hd_, 'rotation_euler', t, (0, 0, 0)); key(hd_, 'rotation_euler', t + 0.08, (-0.2, 0, 0)); key(hd_, 'rotation_euler', t + 0.25, (0, 0, 0))
    q = O['Q']
    QS = 0.74; key(q, 'scale', red, (QS, QS, QS)); key(q, 'scale', red + 0.04, (QS * 1.05, QS * 1.05, QS * 0.9)); key(q, 'scale', red + 0.18, (QS, QS, QS))
    bdq = O['Q_body']; key(bdq, 'rotation_euler', red, (0, 0, 0)); key(bdq, 'rotation_euler', red + 0.06, (0.18, 0, 0)); key(bdq, 'rotation_euler', red + 0.35, (0.05, 0, 0))
    hq = O['Q_head']; key(hq, 'rotation_euler', 1.9, (0, 0, 0)); key(hq, 'rotation_euler', 2.15, (0, 0, -0.9))      # turns her glare straight at us
    for sx in (1, -1):
        br = O.get(f'Q_brow{sx}')
        if br: r0 = br.rotation_euler.copy(); key(br, 'rotation_euler', red, tuple(r0)); key(br, 'rotation_euler', red + 0.08, (r0.x, sx * 0.42, r0.z))
    # camera: A (the line, slow push, small shakes on each green) -> cut B at 1.28 (tight two-shot) -> big shake on red
    A_loc, A_tgt = (-1.05, -4.2, 1.25), (-1.1, 0.1, 1.45); B_loc, B_tgt = (-1.3, -3.15, 1.5), (-1.25, 0.15, 1.65)
    key(cam, 'location', 0, A_loc); key(cam, 'rotation_euler', 0, look(A_loc, A_tgt, math.radians(-3)))
    for t in green: cam.location = Vector(A_loc) + Vector((0.08, 0.1, 0)) * (t / 1.2); shake(t, 0.018)
    cam.location = Vector(A_loc) + Vector((0.08, 0.1, 0)); key(cam, 'location', 1.26, tuple(cam.location)); key(cam, 'rotation_euler', 1.26, look(A_loc, A_tgt, math.radians(-3)), 'CONSTANT')
    key(cam, 'location', 1.28, B_loc, 'CONSTANT'); key(cam, 'rotation_euler', 1.28, look(B_loc, B_tgt, math.radians(3)), 'CONSTANT')
    cam.location = B_loc; key(cam, 'location', 1.5, (B_loc[0] + 0.04, B_loc[1] + 0.05, B_loc[2])); cam.location = (B_loc[0] + 0.04, B_loc[1] + 0.05, B_loc[2]); shake(red, 0.05)
    key(cam, 'location', (t1 - t0), (B_loc[0] + 0.15, B_loc[1] + 0.25, B_loc[2] - 0.02))
elif n == 5:  # the receipt keeps unrolling across the ground; she fumes
    f_ = O['RCPT_floor']; e = f_.location.copy()
    for t, sc_ in ((0, 0.12), (1.6, 0.45), (2.9, 0.75), (4.1, 1.0)):
        key(f_, 'scale', t, (1, sc_, 1)); key(f_, 'location', t, (e.x, -0.9 * sc_ - 0.05, e.z))
    hd = O['Q_head']
    for k, z in enumerate((0, 0.06, -0.06, 0.05, -0.05, 0.0)): key(hd, 'rotation_euler', 1.4 + k * 0.5, (0, 0, z))
    push_in(cam, 0.35)
elif n == 6:  # hero: the wind catches the hat tip, she turns her head to the river
    for k in range(3, 6):
        sg = O[f'Q_hseg{k}']; r0 = sg.rotation_euler.copy()
        for j in range(6): key(sg, 'rotation_euler', j * 0.4, (r0.x + 0.12 * math.sin(j * 1.7 + k), r0.y - 0.08 * math.sin(j * 1.3 + k), r0.z))
    hd = O['Q_head']; key(hd, 'rotation_euler', 0, (0, 0, 0.25)); key(hd, 'rotation_euler', 1.4, (0, 0, -0.05))
    push_in(cam, 0.5)
elif n == 7:  # a dozen witches march down to the river (step bob + arm swing)
    for i in range(12):
        r = O[f'W{i}']; e = r.location.copy(); d = Vector((math.sin(math.radians(160)), -math.cos(math.radians(160)), 0))
        for j in range(8):
            t = j * 0.27; p = e + d * (t * 0.55); key(r, 'location', t, (p.x, p.y, p.z + (0.06 if (j + i) % 2 else 0)))
        for sd, sg in (('L', 1), ('R', -1)):
            h = O[f'W{i}_sh{sd}']
            for j in range(8): key(h, 'rotation_euler', j * 0.27, (0.4 * sg * (1 if (j + i) % 2 else -1), 0, 0))
    push_in(cam, 0.8)
elif n == 8:  # slow-mo: the mandrake tumbles over the water toward the camera, screaming
    for k in range(6): O[f'TRAIL{k}'].hide_render = True
    m = O['MAND']; r0 = m.rotation_euler.copy()
    for j, t in enumerate((0, 0.7, 1.4, 2.1)):
        u = t / 2.1; key(m, 'location', t, (-0.3 + 0.5 * u, 6.6 + 3.2 * u, 1.5 + 0.9 * math.sin(math.pi * (0.3 + 0.6 * u)) - 0.4 * u), 'LINEAR')
        key(m, 'rotation_euler', t, (r0.x + 1.6 * u, r0.y + 0.8 * u, r0.z + 3.0 * u), 'LINEAR')
    push_in(cam, 0.15)
elif n == 9:  # the purple glow races downriver toward the parliament
    cs = sorted([o for o in O if o.name.startswith('CURSE')], key=lambda o: int(o.name[5:]))
    for k, o in enumerate(cs):
        t = 0.1 + k * 0.08; full = tuple(o.scale)
        key(o, 'scale', 0, (0.001, 0.001, 0.001), 'CONSTANT'); key(o, 'scale', t, (0.001, 0.001, 0.001)); key(o, 'scale', t + 0.2, (full[0] * 1.25, full[1] * 1.25, full[2])); key(o, 'scale', t + 0.5, full)
    push_in(cam, 1.5)
elif n == 10:  # "her next spell": she hoists the book up from the cauldron, bubbles rise
    bk = O['BK']; e = bk.location.copy(); key(bk, 'location', 0, (e.x, e.y + 0.1, e.z - 0.45)); key(bk, 'location', 0.45, (e.x, e.y, e.z + 0.05)); key(bk, 'location', 0.6, tuple(e))
    for sd, z in (('L', 0.3), ('R', -0.3)):
        h = O[f'Q_sh{sd}']; key(h, 'rotation_euler', 0, (-0.6, 0, z)); key(h, 'rotation_euler', 0.45, (-1.2, 0, z))
    for k in range(3):
        b = O[f'CAUL_bub{k}']; e = b.location.copy()
        for j in range(4): key(b, 'location', j * 0.5, (e.x, e.y, e.z + 0.12 * ((j + k) % 2)))
    push_in(cam, 0.25)
elif n == 11:  # two jars SLAM onto the table (squash on impact, everything jolts)
    for nm, t in (('JP', 0.12), ('JD', 0.45)):
        j = O[nm]; e = j.location.copy()
        sx_ = -1 if nm == 'JP' else 1; key(j, 'location', 0, (e.x + sx_ * 1.1, e.y - 0.3, e.z + 1.0), 'CONSTANT'); key(j, 'location', t - 0.12, (e.x + sx_ * 1.1, e.y - 0.3, e.z + 1.0)); key(j, 'location', t, tuple(e))   # swing in from the sides, never past her face
        key(j, 'scale', t, (1, 1, 1)); key(j, 'scale', t + 0.05, (1.15, 1.15, 0.8)); key(j, 'scale', t + 0.16, (1, 1, 1))
    c0 = cam.location.copy()
    for k, d in enumerate((0, 0.03, -0.025, 0.015, 0)): key(cam, 'location', 0.45 + k * 0.04, (c0.x + d, c0.y, c0.z - d))
elif n == 12:  # "My curses always work." the wink lands, the cauldron burps a big bubble
    hd = O['Q_head']; key(hd, 'rotation_euler', 0, (0.0, 0.0, 0.0)); key(hd, 'rotation_euler', 0.5, (0.05, 0.08, 0.1))
    b = O['CAUL_bub0']; e = b.location.copy(); s0 = tuple(b.scale)
    key(b, 'scale', 0, s0); key(b, 'scale', 1.3, (s0[0] * 1.5, s0[1] * 1.5, s0[2] * 1.5)); key(b, 'scale', 1.42, (0.001, 0.001, 0.001), 'CONSTANT')
    key(b, 'location', 0, tuple(e)); key(b, 'location', 1.3, (e.x + 0.35, e.y - 0.1, e.z + 0.05))   # burps off to the side, below her chin
    push_in(cam, 0.2)
elif n == 13:  # "nobody laughed": three officials slowly rise to peek over the desk, one after another
    for i in range(3):
        r = O[f'OF{i}']; e = r.location.copy(); t = 0.3 + i * 0.45
        key(r, 'location', 0, (e.x, e.y, e.z - 0.55)); key(r, 'location', t, (e.x, e.y, e.z - 0.55)); key(r, 'location', t + 0.5, tuple(e))
        sw = O.get(f'OF{i}_sweat')
        if sw: z = sw.location.z; key(sw, 'location', t + 0.6, tuple(sw.location)); key(sw, 'location', 2.9, (sw.location.x, sw.location.y, z - 0.2))
    push_in(cam, 0.25)
elif n == 14:  # the referee whips his arm out to the penalty spot; the crowd behind him
    ar = O['REF_shR']; key(ar, 'rotation_euler', 0, (0, 0.15, 0)); key(ar, 'rotation_euler', 0.5, (0, 0.15, 0)); key(ar, 'rotation_euler', 0.68, (0, 1.6, 0)); key(ar, 'rotation_euler', 0.85, (0, 1.45, 0))
    hd = O['REF_head']; key(hd, 'rotation_euler', 0.4, (0, 0, 0)); key(hd, 'rotation_euler', 0.75, (0, 0, -0.35))
    push_in(cam, 0.3)
elif n == 15:  # he blows with everything he has... cheeks inflate... nothing ("pfff")
    hd = O['REF_head']
    for sx in (1, -1):
        ck = O[f'REF_cheek{sx}']; key(ck, 'scale', 0, (0.5, 0.5, 0.5)); key(ck, 'scale', 0.8, (1.15, 1.1, 1.0)); key(ck, 'scale', 1.6, (1.3, 1.2, 1.0))   # puff outward, never over the eyes; key(ck, 'scale', 1.9, (0.7, 0.7, 0.7))
    for k in range(8): key(hd, 'rotation_euler', 0.6 + k * 0.12, (-0.1 + 0.03 * (-1) ** k, 0, 0.02 * (-1) ** k))   # straining shake
    key(hd, 'rotation_euler', 1.9, (0.15, 0, 0)); key(hd, 'rotation_euler', 2.4, (0.2, 0, 0))                   # then the sad droop
    push_in(cam, 0.2)
elif n == 16:  # she narrows her eyes on the TV -> all three DUCK at once -> slowly peek back up
    NARROW, DUCK = 1.35, 1.55
    for sx in (1, -1):                                                     # the glare
        for nm in (f'TVW_eyeW{sx}', f'TVW_eyeP{sx}'):
            e_ = O.get(nm)
            if e_: s0 = tuple(e_.scale); key(e_, 'scale', NARROW - 0.05, s0); key(e_, 'scale', NARROW + 0.12, (s0[0], s0[1], s0[2] * 0.4))
        br = O.get(f'TVW_brow{sx}')
        if br: r0 = br.rotation_euler.copy(); key(br, 'rotation_euler', NARROW - 0.05, tuple(r0)); key(br, 'rotation_euler', NARROW + 0.12, (r0.x, sx * 0.45, r0.z))
    th = O['TVW_head']; key(th, 'rotation_euler', NARROW - 0.1, (0, 0, 0)); key(th, 'rotation_euler', NARROW + 0.15, (-0.12, 0, 0))   # leans in at them
    bg = O['TV_bg']
    for i in range(3):
        r = O[f'OF{i}']; e = r.location.copy()
        for j in range(int(DUCK / 0.1)): key(r, 'location', j * 0.1, (e.x + 0.01 * (-1) ** (j + i), e.y, e.z + 0.008 * (-1) ** j))   # trembling peek
        key(r, 'location', DUCK, tuple(e)); key(r, 'location', DUCK + 0.1, (e.x, e.y, e.z - 0.7))                                   # DUCK (all at once)
        key(r, 'scale', DUCK + 0.08, (1, 1, 1)); key(r, 'scale', DUCK + 0.12, (1.06, 1.06, 0.9)); key(r, 'scale', DUCK + 0.25, (1, 1, 1))
        key(r, 'location', 2.3 + 0.12 * i, (e.x, e.y, e.z - 0.7)); key(r, 'location', 2.9 + 0.12 * i, (e.x, e.y, e.z - 0.12))         # slowly peek back: eyes only
    push_in(cam, 0.3)
elif n == 17:  # he knots the purple tie; the purple suits sway on the rail
    for sd, z in (('L', -0.6), ('R', 0.6)):
        h = O[f'OF0_sh{sd}']
        for j in range(5): key(h, 'rotation_euler', j * 0.45, (-0.75 - 0.15 * (j % 2), 0, z))
    for k in range(5):
        su = O[f'SU{k}']
        for j in range(4): key(su, 'rotation_euler', j * 0.6, (0, 0.05 * math.sin(j * 1.8 + k), 0))
    push_in(cam, 0.25)
elif n == 18:  # the curse bolt strikes... and bounces off the purple suit
    segs = sorted([o for o in O if o.name.startswith('BOLT_')], key=lambda o: int(o.name.split('_')[1]))
    bnc = sorted([o for o in O if o.name.startswith('BOUNCE_')], key=lambda o: int(o.name.split('_')[1]))
    def grow(seq, t0, dur=0.1):
        for i, o in enumerate(seq):
            L = o.dimensions.z; ax = o.matrix_world.to_quaternion() @ Vector((0, 0, 1)); mid = o.location.copy(); st = mid - ax * L / 2; full = tuple(o.scale); t = t0 + i * dur
            key(o, 'scale', 0, (full[0], full[1], 0.001), 'CONSTANT'); key(o, 'location', 0, tuple(st))
            key(o, 'scale', t, (full[0], full[1], 0.001), 'LINEAR'); key(o, 'location', t, tuple(st), 'LINEAR')
            key(o, 'scale', t + dur, full); key(o, 'location', t + dur, tuple(mid))
    grow(segs, 0.2); th = 0.2 + len(segs) * 0.1; grow(bnc, th + 0.05)
    for k in range(10):
        sp = O[f'SPARK{k}']; full = tuple(sp.scale)
        key(sp, 'scale', 0, (0.001, 0.001, 0.001), 'CONSTANT'); key(sp, 'scale', th, (0.001, 0.001, 0.001)); key(sp, 'scale', th + 0.08, full); key(sp, 'scale', th + 0.6, (0.001, 0.001, 0.001))
    r = O['OF0']; e = r.location.copy(); key(r, 'location', th, tuple(e)); key(r, 'location', th + 0.08, (e.x, e.y + 0.06, e.z)); key(r, 'location', th + 0.4, tuple(e))
    push_in(cam, 0.25)
elif n == 19:  # flashback: young Bratara, chin up
    hd = O['Q_head']; key(hd, 'rotation_euler', 0, (0.12, 0, 0.1)); key(hd, 'rotation_euler', 1.2, (-0.05, 0, -0.05))
    push_in(cam, 0.35)
elif n == 20:  # the dictator's shadow walks out; she rattles the bars
    d = O['DIC']; e = d.location.copy()
    for j in range(8): key(d, 'location', j * 0.33, (e.x + 0.02 * j, e.y - 0.05 + 0.16 * j, e.z + (0.04 if j % 2 else 0)))   # cap + shoulder at the frame edge, slowly walks out; never over her face
    for sd in ('L', 'R'):
        h = O[f'Q_sh{sd}']; r0 = h.rotation_euler.copy()
        for j in range(8): key(h, 'rotation_euler', 0.4 + j * 0.1, (r0.x + 0.06 * (-1) ** j, r0.y, r0.z))
    push_in(cam, 0.2)
elif n == 21:  # the curtains part: the same shadow, secretly getting a tarot reading
    for nm, x0 in (('CURT_L', -0.4), ('CURT_R', 0.45)):
        c_ = O[nm]; e = c_.location.copy(); key(c_, 'location', 0, (x0, e.y, e.z)); key(c_, 'location', 0.15, (x0, e.y, e.z)); key(c_, 'location', 0.75, tuple(e))
    cd = O['CARD1']; r0 = tuple(cd.rotation_euler); key(cd, 'rotation_euler', 0.9, (r0[0], math.pi, r0[2])); key(cd, 'rotation_euler', 1.15, r0)
    push_in(cam, 0.25)
elif n == 22:  # the giant scroll rolls down the senate steps toward us
    segs = sorted([o for o in O if re.match(r'SCR_seg\d+$', o.name)], key=lambda o: int(o.name[7:]))
    for i, o in enumerate(segs):
        full = tuple(o.scale); t = 0.1 + i * 0.28
        key(o, 'scale', 0, (full[0], 0.001, full[2]), 'CONSTANT'); key(o, 'scale', t, (full[0], 0.001, full[2])); key(o, 'scale', t + 0.28, full)
    rl = O['SCR_roll']; e = rl.location.copy(); st = segs[0].location.copy()
    key(rl, 'location', 0, (e.x, st.y + 0.3, st.z + 0.2)); key(rl, 'location', 0.1 + len(segs) * 0.28, tuple(e))
    key(rl, 'rotation_euler', 0, (0, 0, 0)); key(rl, 'rotation_euler', 0.1 + len(segs) * 0.28, (-12.0, 0, 0))
    push_in(cam, 0.6)
elif n in (23, 24):  # pouring rain outside; 24: the cuff SNAPS shut round the ball
    for o in [o for o in O if o.name.startswith('RW_rain')]:
        e = o.location.copy(); key(o, 'location', 0, (e.x, e.y, e.z + 0.8), 'LINEAR'); key(o, 'location', (t1 - t0), (e.x - 0.15, e.y, e.z - 0.8), 'LINEAR')   # short fall: the window never empties
    si = O['SUN_ICON']; s0 = tuple(si.scale)
    for j in range(6): key(si, 'scale', j * 0.35, tuple(v * (1.15 if j % 2 else 1.0) for v in s0))
    if n == 24:
        ca = O['CUFF_cuffA']; e = ca.location.copy(); key(ca, 'location', 0, (e.x, e.y, e.z + 0.7), 'CONSTANT'); key(ca, 'location', 0.05, (e.x, e.y, e.z + 0.7)); key(ca, 'location', 0.2, tuple(e))
        key(ca, 'scale', 0.2, (1.15, 1.15, 1)); key(ca, 'scale', 0.32, (1, 1, 1))
        c0 = cam.location.copy()
        for k, d in enumerate((0, 0.02, -0.015, 0.01, 0)): key(cam, 'location', 0.2 + k * 0.04, (c0.x + d, c0.y, c0.z + d))
    else:
        push_in(cam, 0.12)
elif n == 25:  # the printer spits out an endless receipt over the table edge
    hg = O['PRN_hang']; e = hg.location.copy()
    for t, sc_ in ((0, 0.05), (0.5, 0.3), (1.0, 0.65), (1.4, 1.0)):
        key(hg, 'scale', t, (1, 1, sc_)); key(hg, 'location', t, (e.x, e.y, -0.48 * sc_))
    led = O['PRN_led']
    for j in range(8): key(led, 'scale', j * 0.18, (1, 1, 1) if j % 2 else (0.3, 0.3, 0.3))
    push_in(cam, 0.2)
elif n == 26:  # she calmly sips her tea (meter burning above)
    cp = O['CUP']; e = cp.location.copy(); key(cp, 'location', 0, tuple(e)); key(cp, 'location', 0.5, (e.x + 0.03, e.y - 0.02, e.z + 0.08)); key(cp, 'location', 1.1, tuple(e))
    for k in range(3): O[f'CUP_steam{k}'].hide_render = True          # steam drifted over her face: off
    hd = O['Q_head']; key(hd, 'rotation_euler', 0.3, (0.08, 0, -0.06)); key(hd, 'rotation_euler', 0.6, (-0.06, 0, -0.06)); key(hd, 'rotation_euler', 1.1, (0.08, 0, -0.06))
    push_in(cam, 0.15)
elif n == 27:  # she flicks a tarot card; it spins straight at the camera
    fc = O['FLYCARD']; e = fc.location.copy(); r0 = fc.rotation_euler.copy()
    e = Vector((0.42, -1.7, 1.1))                                     # ends big near the lens, lower-right: beside her face, never over it
    key(fc, 'location', 0, (0.0, 0.1, 1.35)); key(fc, 'location', 0.3, (0.0, 0.1, 1.35)); key(fc, 'location', 1.4, tuple(e), 'LINEAR')
    key(fc, 'rotation_euler', 0.3, (r0.x, r0.y, r0.z - 6.0)); key(fc, 'rotation_euler', 1.4, tuple(r0), 'LINEAR')
    key(fc, 'scale', 0, (1, 1, 1)); key(fc, 'scale', 1.4, tuple(fc.scale))
    hr = O['Q_shR']; key(hr, 'rotation_euler', 0, (-1.0, 0, 0.1)); key(hr, 'rotation_euler', 0.3, (-1.5, 0, 0.35))
    for k in range(3): O[f'SWOOSH{k}'].hide_render = True
    push_in(cam, 0.2)
elif n == 28:  # he sweats, glancing at us; too many candles flicker behind his back
    for k in range(2):
        sw = O[f'K_sweat{k}']; e = sw.location.copy(); key(sw, 'location', 0.2, tuple(e)); key(sw, 'location', 1.6, (e.x, e.y, e.z - 0.18))
    hd = O['K_head']; key(hd, 'rotation_euler', 0, (0, 0, 1.1)); key(hd, 'rotation_euler', 0.6, (0, 0, 1.3)); key(hd, 'rotation_euler', 1.2, (0, 0, 1.15))
    for o in [o for o in O if o.name.startswith('CAKE_fl')]:
        for j in range(6): key(o, 'scale', j * 0.3, (1, 1, 1.3 if (j + hash(o.name)) % 2 else 0.8))
    push_in(cam, 0.2)
elif n == 29:  # the cheerful witch bounces with joy, hearts float up
    r = O['CW']; e = r.location.copy()
    for j in range(9): key(r, 'location', j * 0.5, (e.x, e.y, e.z + (0.08 if j % 2 else 0)))
    for k in range(3):
        h = O[f'HEART{k}']; e2 = h.location.copy(); key(h, 'location', 0, (e2.x, e2.y, e2.z - 0.4)); key(h, 'location', 4.4, (e2.x, e2.y, e2.z + 0.5))
    push_in(cam, 0.35)
elif n == 30:  # pull back from the campfire: flames dance, embers rise
    for k in range(3):
        f_ = O[f'FIRE_flame{k}']; s0 = tuple(f_.scale)
        for j in range(8): key(f_, 'scale', j * 0.2, (s0[0] * (1.1 if (j + k) % 2 else 0.9), s0[1] * (0.9 if (j + k) % 2 else 1.1), s0[2] * (1.2 if (j + k) % 2 else 0.85)))
    for k in range(5):
        em = O[f'FIRE_ember{k}']; e = em.location.copy(); key(em, 'location', 0, tuple(e)); key(em, 'location', 1.4, (e.x + 0.1, e.y, e.z + 1.2))
    push_in(cam, -0.6)
else:
    push_in(cam, 0.25)


# ================= CRAFT PASS (bible: animation craft rules) =================
def burst(name, at, t, n_=10, size=1.0, col='#fff6d0', face_cam=True):
    """Impact burst: radial lines that pop out and fly apart, in a plane facing the camera."""
    m = flat('E_burst' + col, col, 2.5); at = Vector(at)
    cq = cam.matrix_world.to_quaternion() if face_cam else None
    for k in range(n_):
        ang = k * 2 * math.pi / n_
        local = Vector((math.cos(ang), math.sin(ang), 0))
        off = (cq @ local) if face_cam else Vector((math.cos(ang), 0, math.sin(ang)))
        o = cube(f'{name}{k}', C, tuple(at), (0.035 * size, 0.01, 0.22 * size), m, outl=0)
        o.rotation_euler = off.to_track_quat('Z', 'Y').to_euler()
        key(o, 'scale', 0, (0.001, 0.001, 0.001), 'CONSTANT'); key(o, 'scale', t, (0.001, 0.001, 0.001)); key(o, 'scale', t + 0.05, (1, 1, 1)); key(o, 'scale', t + 0.3, (0.001, 0.001, 0.001))
        key(o, 'location', t, tuple(at + off * 0.15 * size)); key(o, 'location', t + 0.3, tuple(at + off * 0.55 * size))
def shake(t, amp=0.035):
    sc.frame_set(F(t)); c0 = cam.location.copy()                     # where the camera really is at that moment
    for k, d in enumerate((0, amp, -amp * 0.8, amp * 0.5, -amp * 0.3, 0)):
        sc.frame_set(F(t + k * 0.035)); base = cam.location.copy() if k == 5 else c0
        key(cam, 'location', t + k * 0.035, (base.x + d, base.y, base.z - d * 0.6))
def particles(name, origin, t0_, t1_, n_, vel, col, size=0.05, spread=0.3, seed=1, strength=1.6):
    import random as _r; _r.seed(seed); m = flat('E_pt' + col, col, strength)
    for k in range(n_):
        st = Vector(origin) + Vector((_r.uniform(-spread, spread), _r.uniform(-spread, spread), _r.uniform(-spread, spread) * 0.5))
        tb = t0_ + (t1_ - t0_) * k / max(1, n_); o = cube(f'{name}{k}', C, tuple(st), (size, size, size), m, rot=(_r.random(), _r.random(), _r.random()), outl=0)
        key(o, 'scale', 0, (0.001, 0.001, 0.001), 'CONSTANT'); key(o, 'scale', tb, (0.001, 0.001, 0.001)); key(o, 'scale', tb + 0.05, (1, 1, 1)); key(o, 'scale', tb + 0.8, (0.001, 0.001, 0.001))
        v = Vector(vel) + Vector((_r.uniform(-0.2, 0.2), _r.uniform(-0.2, 0.2), _r.uniform(-0.1, 0.2)))
        key(o, 'location', tb, tuple(st)); key(o, 'location', tb + 0.8, tuple(st + v))
def wp(nm, t=None):  # world position of an object at shot time t
    sc.frame_set(F(t) if t is not None else 1); bpy.context.view_layer.update(); return O[nm].matrix_world.translation.copy()
D = t1 - t0
if n == 1:
    burst('CB', wp('T_stamp', 0.12) + Vector((0, -0.05, 0)), 0.12, n_=10, size=1.1, col='#ffe08a'); shake(0.12, 0.04)
elif n == 2:
    shake(0.2 + 5 * 0.18, 0.05)
elif n == 3:
    burst('CB', wp('BILL', 2.75), 2.75, n_=8, size=0.6, col='#9fff8a')
    for sx in (1, -1):                                             # greedy brow raise when the cash lands
        br = O.get(f'Q_brow{sx}')
        if br: e = br.location.copy(); key(br, 'location', 2.6, tuple(e)); key(br, 'location', 2.8, (e.x, e.y, e.z + 0.05))
    if O.get('K_shL'): h = O['K_shL']; key(h, 'rotation_euler', 2.2, (-1.3, 0, 0)); key(h, 'rotation_euler', 2.6, (-1.6, 0, 0)); key(h, 'rotation_euler', 2.85, (-1.2, 0, 0))
elif n == 5:   # she fumes: cut to her face at 2.4 s, steam puffs from under the hat
    hp = wp('Q_head', 2.4) + Vector((0, 0, 0.1)); sc.frame_set(F(2.38)); c0 = cam.location.copy(); r0 = cam.rotation_euler.copy()
    B = hp + Vector((0.35, -3.1, -0.25)); qb = ((hp - Vector((0, 0, 0.35))) - B).to_track_quat('-Z', 'Y').to_euler()   # medium close-up: whole hat + steam in frame, face in the upper half
    key(cam, 'rotation_euler', 2.38, tuple(r0), 'CONSTANT'); key(cam, 'rotation_euler', 2.4, tuple(qb), 'CONSTANT')
    key(cam, 'location', 2.38, tuple(c0), 'CONSTANT'); key(cam, 'location', 2.4, tuple(B), 'CONSTANT'); key(cam, 'location', D, tuple(B + Vector((0, 0.3, 0))))
    for sx in (1, -1): particles(f'STM{sx}', wp('Q_head', 2.5) + Vector((sx * 0.5, -0.1, 0.45)), 2.5, 4.0, 12, (sx * 0.35, 0, 1.0), '#f4f4fa', size=0.14, spread=0.05, seed=3 + sx, strength=1.0)
elif n == 6:
    particles('LEAF', (-2.2, -2.6, 1.5), 0.0, 2.0, 16, (4.5, 0.3, 0.4), '#8ac04a', size=0.14, spread=0.9, seed=6, strength=1.0)
elif n == 10:
    if O.get('CAUL_glow'): O['CAUL_glow'].data.energy = 45
    particles('SPK', wp('BK_rune'), 0.4, 1.6, 12, (0, -0.2, 0.7), '#ffd23a', size=0.04, spread=0.15, seed=10, strength=3.0)
elif n == 11:
    burst('CB1', wp('JP_glass', 0.12), 0.12, n_=8, size=0.8); burst('CB2', wp('JD_glass', 0.45), 0.45, n_=8, size=0.8)
elif n == 12:
    if O.get('CAUL_glow'): O['CAUL_glow'].data.energy = 45
    burst('WINK', wp('Q_eyeW1', 0.45) + Vector((0.15, -0.1, 0.12)), 0.45, n_=6, size=0.5, col='#ffe08a')
elif n == 13:
    for i in range(3):
        sw = O.get(f'OF{i}_sweat')
        hd_ = O[f'OF{i}_head']; key(hd_, 'scale', 1.9, (1, 1, 1)); key(hd_, 'scale', 2.0, (1.0, 1.0, 0.9)); key(hd_, 'scale', 2.15, (1, 1, 1))   # gulp
elif n in (14, 15):   # the crowd keeps moving (every third fan bobs) + 15: a sad little puff instead of a whistle
    fans = [o for o in O if o.name.startswith('ST_fan')][::3]
    for k, o in enumerate(fans):
        e = o.location.copy()
        for j in range(int(D / 0.3) + 1): key(o, 'location', j * 0.3, (e.x, e.y, e.z + (0.12 if (j + k) % 2 else 0)))
    if n == 14: burst('WHIP', wp('REF_handR', 0.68), 0.68, n_=6, size=0.6)
    else: particles('PUFF', wp('REF_whistle', 1.85) + Vector((0, -0.1, 0)), 1.85, 2.05, 5, (0, -0.25, 0.15), '#d8d8e0', size=0.05, spread=0.03, seed=15, strength=0.9)
elif n == 16:
    shake(1.57, 0.03)
elif n == 18:
    shake(0.2 + 5 * 0.1, 0.045)
elif n == 21:
    f_ = O.get('FLAME')
    if f_:
        for j in range(8): key(f_, 'scale', j * 0.25, (1, 1, 1.3 if j % 2 else 0.8))
elif n == 22:
    heads = [o for o in O if re.match(r'SN.*_head$', o.name)]
    for k, h in enumerate(heads): key(h, 'rotation_euler', 0, (0, 0, 0)); key(h, 'rotation_euler', 1.6, (0.25, 0, 0.1 * ((k % 3) - 1)))   # every senator watches the scroll roll down
elif n == 24:
    burst('CUFF', wp('BALL', 0.2), 0.2, n_=10, size=0.9, col='#ff5a4a')
elif n == 25:
    if O.get('CAUL_glow'): O['CAUL_glow'].data.energy = 45
    b = O['PRN']; e = b.location.copy()
    for j in range(10): key(b, 'location', j * 0.15, (e.x + 0.006 * (-1) ** j, e.y, e.z))
elif n == 27:
    burst('FLICK', wp('Q_handR', 0.3), 0.3, n_=6, size=0.5)
elif n == 29:
    burst('CERTB', wp('CERT'), 0.3, n_=10, size=1.0, col='#ffe08a'); particles('SPK', wp('CERT'), 0.4, 3.5, 14, (0, -0.1, 0.6), '#ffd23a', size=0.035, spread=0.4, seed=29, strength=3.0)

sc.frame_set(1)
# generic life: blinks, breathing, handheld camera (only where the shot didn't animate it already)
import random as _rr; _rr.seed(n)
for o in list(O):
    m = re.match(r'(.+)_eyeW(-?1)$', o.name)
    if m and (o.name, 'scale') not in KEYED:
        pre = m.group(1); pup = O.get(f'{pre}_eyeP{m.group(2)}'); ph = (hash(pre) % 100) / 100.0
        t = 0.4 + ph * 1.2
        while t < D - 0.2:
            for ob in (o, pup):
                if ob is None: continue
                s0 = tuple(ob.scale); key(ob, 'scale', t, s0); key(ob, 'scale', t + 0.05, (s0[0], s0[1], s0[2] * 0.1)); key(ob, 'scale', t + 0.11, s0)
            t += 2.0 + ph
for o in list(O):
    if o.type == 'EMPTY' and O.get(o.name + '_head') is not None and (o.name, 'scale') not in KEYED and not o.name.startswith(('SN', 'ST')):
        s0 = o.scale.copy(); ph = (hash(o.name) % 100) / 100.0
        for j in range(int(D / 0.8) + 2): key(o, 'scale', j * 0.8 + ph * 0.4, (s0.x, s0.y, s0.z * (1.012 if j % 2 else 1.0)))
if ('CAM', 'rotation_euler') not in KEYED and cam.name == 'CAM':
    r0 = cam.rotation_euler.copy()
    for j in range(int(D / 0.35) + 2):
        key(cam, 'rotation_euler', j * 0.35, (r0.x + _rr.uniform(-0.004, 0.004), r0.y + _rr.uniform(-0.003, 0.003), r0.z + _rr.uniform(-0.004, 0.004)))

QUALITY = os.environ.get('QUALITY', 'cycles')           # cycles | fast (cycles low spp + GPU denoise) | eevee
ONLY = os.environ.get('ONLY_FRAME')                       # speed tests: render a single frame
if MODE == 'preview':
    sc.cycles.samples = 12; sc.frame_step = 2
else:
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 100
    if QUALITY == 'eevee':                                  # creator pick 2026-12-09: Eevee, tuned toward the Cycles look
        sc.render.engine = 'BLENDER_EEVEE'; ee = sc.eevee
        for k, v in dict(taa_render_samples=48, use_shadows=True, shadow_ray_count=3, shadow_step_count=10, shadow_resolution_scale=1.0,
                         use_raytracing=True, ray_tracing_method='SCREEN', use_fast_gi=True, fast_gi_method='GLOBAL_ILLUMINATION',
                         fast_gi_quality=0.6, fast_gi_ray_count=4, fast_gi_step_count=8, fast_gi_distance=0.0, clamp_surface_indirect=10.0).items():
            try: setattr(ee, k, v)
            except Exception as e: print('eevee', k, e)
        FILL = float(os.environ.get('EEVEE_FILL', '0.4'))   # Eevee lifts dark corners more than Cycles: less sky fill, deeper shadows
        bg = sc.world.node_tree.nodes.get('Background') if sc.world and sc.world.node_tree else None
        if bg: bg.inputs['Strength'].default_value *= FILL
        for o in sc.objects:
            if o.type == 'LIGHT':
                o.data.use_shadow = True
                if o.data.type == 'SUN': o.data.angle = min(o.data.angle, math.radians(3)); o.data.energy *= float(os.environ.get('EEVEE_SUN', '1.3'))
    else:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'HIP'; p.refresh_devices() if hasattr(p, 'refresh_devices') else p.get_devices()
        for d in p.devices: d.use = (d.type == 'HIP')
        print('cycles devices:', [(d.name, d.type, d.use) for d in p.devices])
        sc.cycles.device = 'GPU'
        sc.cycles.samples = 64 if QUALITY == 'cycles' else 16
        sc.cycles.use_denoising = True
        try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu = True
        except Exception as e: print('denoise setting', e)
        sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
        sc.render.use_persistent_data = True            # keep BVH/textures between frames
    if ONLY: sc.frame_start = sc.frame_end = int(ONLY)
os.makedirs(OUTDIR, exist_ok=True)
sc.render.filepath = os.path.join(OUTDIR, '####'); sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(animation=True)
print('rendered', NF, 'frames ->', OUTDIR)
