# #13 Sindarov: blocky chess assets (board, pieces, championship stage, the champion).
# exec() after brand/blk_helpers.py (and witch_build.py for client()). New pieces go to the shared library later.
import math

SQ = 0.14   # board square size (m; oversized vs real for readability); pieces are sized for it

def chessboard(pre, c, loc=(0, 0, 0), sq=SQ):
    """8x8 board with a wooden frame. a1 is at -x/-y. Square (f,r) centre: sq_pos(f,r)."""
    root = piv(pre, c, loc)
    lt = toon('CB_light', '#f0d9b0', '#b8946a'); dk = toon('CB_dark', '#a8683a', '#6a3a1c')
    for f in range(8):
        for r in range(8):
            m = lt if (f + r) % 2 else dk
            cube(f'{pre}_{f}{r}', c, ((f - 3.5) * sq, (r - 3.5) * sq, 0.0), (sq, sq, 0.04), m, root, outl=0)
    fr = toon('CB_frame', '#5a3218', '#2e180a')
    for sx in (1, -1):
        cube(f'{pre}_fx{sx}', c, (sx * 4.25 * sq, 0, -0.005), (0.5 * sq, 9 * sq, 0.06), fr, root)
        cube(f'{pre}_fy{sx}', c, (0, sx * 4.25 * sq, -0.005), (8 * sq, 0.5 * sq, 0.06), fr, root)
    return root

def sq_pos(f, r, sq=SQ, z=0.02):
    """file f 0..7 (a..h), rank r 0..7 (1..8) -> local board coordinates (on top of the square)."""
    return ((f - 3.5) * sq, (r - 3.5) * sq, z)

def _pmat(white):
    return toon('PW', '#f6ecd8', '#c4a888') if white else toon('PB', '#3a2c44', '#17101e')

def piece(kind, pre, c, loc, white=True, parent=None, s=1.0):
    """Blocky Staunton-ish piece made of stacked boxes; origin at the base centre. kind: p r n b q k."""
    m = _pmat(white); acc = toon('PACC', '#e8b84a', '#9a6a1a')   # gold rim on royal pieces
    root = piv(pre, c, loc, parent); root.scale = (s, s, s)
    u = SQ
    cube(pre + '_base', c, (0, 0, 0.06 * u), (0.62 * u, 0.62 * u, 0.12 * u), m, root)
    cube(pre + '_base2', c, (0, 0, 0.16 * u), (0.48 * u, 0.48 * u, 0.08 * u), m, root)
    if kind == 'p':
        cube(pre + '_body', c, (0, 0, 0.32 * u), (0.3 * u, 0.3 * u, 0.26 * u), m, root)
        cube(pre + '_head', c, (0, 0, 0.56 * u), (0.32 * u, 0.32 * u, 0.24 * u), m, root)
    elif kind == 'r':
        cube(pre + '_body', c, (0, 0, 0.5 * u), (0.4 * u, 0.4 * u, 0.6 * u), m, root)
        cube(pre + '_top', c, (0, 0, 0.86 * u), (0.56 * u, 0.56 * u, 0.14 * u), m, root)
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1), (1, 0), (-1, 0), (0, 1), (0, -1)):   # battlements
            cube(pre + f'_bt{dx}{dy}', c, (dx * 0.2 * u, dy * 0.2 * u, 1.0 * u), (0.14 * u, 0.14 * u, 0.14 * u), m, root)
    elif kind == 'n':
        cube(pre + '_body', c, (0, 0, 0.46 * u), (0.38 * u, 0.3 * u, 0.5 * u), m, root)
        cube(pre + '_neck', c, (0, -0.06 * u, 0.8 * u), (0.3 * u, 0.3 * u, 0.3 * u), m, root, rot=(0.35, 0, 0))
        cube(pre + '_snout', c, (0, -0.24 * u, 0.86 * u), (0.24 * u, 0.3 * u, 0.18 * u), m, root)
        cube(pre + '_mane', c, (0, 0.12 * u, 0.86 * u), (0.12 * u, 0.12 * u, 0.36 * u), m, root)
    elif kind == 'b':
        cube(pre + '_body', c, (0, 0, 0.5 * u), (0.3 * u, 0.3 * u, 0.6 * u), m, root)
        cube(pre + '_mitre', c, (0, 0, 0.94 * u), (0.36 * u, 0.36 * u, 0.3 * u), m, root, rot=(0, 0, math.pi / 4))
        cube(pre + '_tip', c, (0, 0, 1.14 * u), (0.12 * u, 0.12 * u, 0.12 * u), m, root)
    elif kind in 'qk':
        h = 1.0 if kind == 'q' else 1.08
        cube(pre + '_body', c, (0, 0, 0.56 * u * h), (0.36 * u, 0.36 * u, 0.76 * u * h), m, root)
        cube(pre + '_collar', c, (0, 0, 0.98 * u * h), (0.52 * u, 0.52 * u, 0.1 * u), acc, root, outl=0.006)
        cube(pre + '_crownb', c, (0, 0, 1.1 * u * h), (0.44 * u, 0.44 * u, 0.14 * u), m, root)
        if kind == 'q':   # crown of little cubes + a gold bead on top
            for i in range(8):
                a = i * math.pi / 4
                cube(pre + f'_cr{i}', c, (math.cos(a) * 0.2 * u, math.sin(a) * 0.2 * u, 1.24 * u), (0.1 * u, 0.1 * u, 0.12 * u), m, root)
            cube(pre + '_bead', c, (0, 0, 1.3 * u), (0.14 * u, 0.14 * u, 0.14 * u), acc, root, outl=0.006)
        else:             # the cross
            cube(pre + '_cv', c, (0, 0, 1.36 * u), (0.1 * u, 0.1 * u, 0.36 * u), acc, root, outl=0.006)
            cube(pre + '_ch', c, (0, 0, 1.4 * u), (0.28 * u, 0.1 * u, 0.1 * u), acc, root, outl=0.006)
    return root

def champ_stage(pre, c):
    """World-championship stage: dark navy room, raised stage, table with the board, two chairs, a clock,
    a back wall with a big generic crown sign (no real logos), rows of blocky spectators in the dark."""
    root = piv(pre, c)
    floor = toon('ST_floor', '#2a2440', '#14101e'); wall = toon('ST_wall', '#1e2a4a', '#0c1226')
    cube(pre + '_floor', c, (0, 2, -0.01), (14, 14, 0.02), floor, root, outl=0)
    cube(pre + '_stage', c, (0, 0.6, 0.15), (5.5, 3.6, 0.3), toon('ST_stage', '#3a3460', '#1c1830'), root)
    cube(pre + '_back', c, (0, 2.6, 2.5), (9, 0.2, 5), wall, root, outl=0)
    # back-wall panels + a big gold crown emblem (generic)
    gold = toon('ST_gold', '#f0c040', '#a07020')
    for i in (-3, -1.5, 1.5, 3): cube(pre + f'_pan{i}', c, (i, 2.48, 2.4), (1.2, 0.04, 3.2), toon('ST_pan', '#26365e', '#121c34'), root, outl=0)
    cube(pre + '_crownbar', c, (0, 2.46, 3.2), (1.0, 0.06, 0.24), gold, root, outl=0.01)
    for i, x in enumerate((-0.42, -0.14, 0.14, 0.42)): cube(pre + f'_crownp{i}', c, (x, 2.46, 3.48), (0.16, 0.06, 0.36 + 0.14 * (i in (1, 2))), gold, root, outl=0.01)
    # table
    wood = toon('ST_table', '#e8e2d6', '#9a9284')
    cube(pre + '_table', c, (0, 0, 1.02), (2.6, 1.3, 0.08), wood, root)
    cube(pre + '_tabfront', c, (0, -0.62, 0.66), (2.6, 0.04, 0.66), toon('ST_cloth', '#20346a', '#0e1a3a'), root)
    for sx in (1, -1): cube(pre + f'_tleg{sx}', c, (sx * 1.2, 0, 0.66), (0.08, 1.1, 0.66), wood, root)
    # chess clock (right of the board)
    clk = toon('ST_clock', '#2a2a32', '#101014')
    cube(pre + '_clock', c, (-0.95, 0.05, 1.16), (0.36, 0.16, 0.2), clk, root)
    for sx in (1, -1): cube(pre + f'_face{sx}', c, (-0.95 + sx * 0.085, -0.082, 1.17), (0.13, 0.01, 0.12), flat('ST_dial', '#f6f2e6'), root, outl=0)
    cube(pre + '_btn', c, (-0.865, 0.05, 1.29), (0.08, 0.08, 0.05), toon('ST_btn', '#e04040', '#801818'), root, outl=0.004)
    # spectators: dark rows in front of the stage, lit from behind (silhouettes with warm rims)
    import random; rnd = random.Random(13)
    for row in range(4):
        for k in range(14):
            x = -6.5 + k + rnd.uniform(-0.2, 0.2); y = -3.2 - row * 1.1
            h = rnd.uniform(0.9, 1.1)
            cube(pre + f'_sp{row}_{k}', c, (x, y, 0.55 * h), (0.5, 0.36, 1.1 * h), toon('ST_crowd', '#2c2440', '#120e1c'), root, outl=0)
            cube(pre + f'_sph{row}_{k}', c, (x, y, 1.25 * h), (0.36, 0.34, 0.36), toon('ST_crowdh', '#3a2e50', '#16101e'), root, outl=0)
    return root

def champion(pre, c, loc=(0, 0, 0), face=0.0, kid=False):
    """The champion (stylized, not a likeness): young, short black hair, dark suit, white shirt. kid=True -> smaller, hoodie."""
    o = client(pre, c, loc, face, coat='#1c2238' if not kid else '#3a7a5a', coat_s='#0a0e1c' if not kid else '#1c4a32')
    hair = toon('CH_hair', '#1e1612', '#0a0605')
    for n in ('_hair', '_hairback'):
        ob = bpy.data.objects[pre + n]; ob.data.materials[0] = hair
    cube(pre + '_fringe', c, (0.06, -0.19, 0.38), (0.3, 0.06, 0.08), hair, o['head'], outl=0.004)
    skin = toon('CH_skin', '#e2b48c', '#9a6a52')
    for n in ('_skull', '_handL', '_handR', '_ear1', '_ear-1'):
        ob = bpy.data.objects.get(pre + n)
        if ob: ob.data.materials[0] = skin
    if not kid:
        cube(pre + '_shirt', c, (0, -0.165, 1.05), (0.16, 0.01, 0.3), flat('CH_shirt', '#f4f2ec'), o['root'], outl=0)
    else:
        o['root'].scale = (0.72, 0.72, 0.72)
    return o

def badge_hand(pre, c, loc, rot=(0, 0, 0), parent=None, sleeve_on=True):
    """Hand pressing a piece down from above: palm flat on top, 4 fingers curled over the front edge, sleeve rising
    up and back out of frame. Origin = palm underside centre."""
    root = piv(pre, c, loc, parent, rot)
    skin = toon('CH_skin', '#e2b48c', '#9a6a52'); sleeve = toon('CH_sleeve', '#1c2238', '#0a0e1c')
    cube(pre + '_palm', c, (0, 0.01, 0.03), (0.13, 0.14, 0.05), skin, root)
    for i, x in enumerate((-0.045, -0.015, 0.015, 0.045)):
        cube(pre + f'_f{i}', c, (x, -0.07, 0.0), (0.026, 0.035, 0.08), skin, root, outl=0.003)
    cube(pre + '_thumb', c, (0.075, -0.01, 0.0), (0.03, 0.06, 0.06), skin, root, outl=0.003)
    if sleeve_on: cube(pre + '_sleeve', c, (0, 0.2, 0.14), (0.12, 0.12, 0.42), sleeve, root, rot=(-1.05, 0, 0))
    piv(pre + '_wrist', c, (0, 0.07, 0.04), root)   # where the forearm attaches
    return root

def limb(name, c, p0, p1, w, m, outl=0.008):
    """A box from world point p0 to p1 (w = thickness): connects a shoulder to a hand that lives on another rig."""
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1); d = b - a
    o = cube(name, c, (a + b) / 2, (w, w, d.length + w * 0.6), m, outl=outl)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

# ---------- #13 props beyond the board ----------
def rifle(pre, c, loc, rot=(0, 0, 0), parent=None, style='dragon', s=1.0):
    """Our own blocky sniper/AK designs (never Valve art). style 'dragon' = gold body + jade dragon scales; 'lotus' = green + red flowers."""
    root = piv(pre, c, loc, parent, rot); root.scale = (s, s, s)
    if style == 'dragon': body = toon('RF_gold', '#f2c24a', '#9a6a14'); acc = toon('RF_jade', '#2fb58a', '#126048'); acc2 = toon('RF_red', '#e8402e', '#7a1410')
    else: body = toon('RF_green', '#2f9a5a', '#145a2e'); acc = toon('RF_flower', '#ff4a5a', '#8a1424'); acc2 = toon('RF_leaf', '#9ad04a', '#4a7a1a')
    dark = toon('RF_dark', '#2a2430', '#120e16')
    cube(pre + '_body', c, (0, 0, 0), (0.9, 0.09, 0.14), body, root)
    cube(pre + '_stock', c, (-0.6, 0, -0.03), (0.34, 0.08, 0.18), body, root)
    cube(pre + '_barrel', c, (0.75, 0, 0.02), (0.65, 0.04, 0.04), dark, root)
    cube(pre + '_grip', c, (-0.25, 0, -0.14), (0.08, 0.07, 0.18), dark, root, rot=(0, 0.3, 0))
    if style == 'dragon':
        cube(pre + '_scope', c, (0.05, 0, 0.13), (0.42, 0.07, 0.07), dark, root)
        for k in range(7): cube(pre + f'_sc{k}', c, (-0.35 + k * 0.12, -0.05, 0.01 + 0.03 * (k % 2)), (0.07, 0.01, 0.06), acc if k % 3 else acc2, root, outl=0.003)
        cube(pre + '_eye', c, (0.38, -0.05, 0.03), (0.05, 0.01, 0.04), acc2, root, outl=0.003)
    else:
        cube(pre + '_mag', c, (0.1, 0, -0.16), (0.1, 0.07, 0.2), dark, root, rot=(0, -0.25, 0))
        for k in range(5): cube(pre + f'_fl{k}', c, (-0.35 + k * 0.17, -0.05, 0.0 + 0.03 * (k % 2)), (0.06, 0.01, 0.06), acc if k % 2 == 0 else acc2, root, rot=(0, 0.78, 0), outl=0.003)
    return root

def knife(pre, c, loc, rot=(0, 0, 0), parent=None, hue=0):
    root = piv(pre, c, loc, parent, rot)
    blades = [('#d8dde6', '#7a8290'), ('#ff6ab0', '#8a2a5a'), ('#6ae0ff', '#1a6a8a'), ('#f2c24a', '#9a6a14')]
    b = toon(f'KN_bl{hue % 4}', *blades[hue % 4])
    cube(pre + '_blade', c, (0, 0, 0.16), (0.06, 0.012, 0.26), b, root, outl=0.004)
    cube(pre + '_tip', c, (0.01, 0, 0.31), (0.04, 0.012, 0.06), b, root, rot=(0, 0.5, 0), outl=0.004)
    cube(pre + '_guard', c, (0, 0, 0.03), (0.1, 0.03, 0.025), toon('KN_g', '#2a2430', '#120e16'), root, outl=0.003)
    cube(pre + '_handle', c, (0, 0, -0.06), (0.045, 0.035, 0.15), toon(f'KN_h{hue % 3}', ('#7a3a1a', '#1a1a22', '#3a4a8a')[hue % 3], '#140a06'), root, outl=0.003)
    return root

def glove_pair(pre, c, loc, parent=None, hue=0):
    root = piv(pre, c, loc, parent)
    cols = [('#e8402e', '#7a1410'), ('#2fb58a', '#126048'), ('#f2c24a', '#9a6a14'), ('#6a4adf', '#2a1a7a')]
    m = toon(f'GL_{hue % 4}', *cols[hue % 4])
    for sx in (1, -1):
        cube(pre + f'_p{sx}', c, (sx * 0.075, 0, 0), (0.1, 0.03, 0.12), m, root, outl=0.004)
        for k in range(4): cube(pre + f'_f{sx}{k}', c, (sx * 0.075 - 0.035 + k * 0.023, 0, 0.09), (0.018, 0.03, 0.06), m, root, outl=0.002)
        cube(pre + f'_cuff{sx}', c, (sx * 0.075, 0, -0.08), (0.1, 0.032, 0.04), toon('GL_cuff', '#2a2430', '#120e16'), root, outl=0.003)
    return root

def monitor(pre, c, loc, face=0.0, screen='#3a6ad8', w=0.62, h=0.38, parent=None):
    root = piv(pre, c, loc, parent, (0, 0, face)); k = toon('MN_case', '#1c1c24', '#08080c')
    cube(pre + '_case', c, (0, 0, h / 2 + 0.12), (w, 0.04, h), k, root)
    cube(pre + '_scr', c, (0, -0.022, h / 2 + 0.12), (w - 0.04, 0.005, h - 0.04), flat(pre + '_scrm', screen, 1.4), root, outl=0)
    cube(pre + '_neck', c, (0, 0.02, 0.06), (0.05, 0.04, 0.12), k, root); cube(pre + '_foot', c, (0, 0, 0.005), (0.24, 0.16, 0.02), k, root)
    return root

def scope_view(pre, c, mon_root, w=0.58, h=0.34):
    """Generic first-person scope picture on a monitor (blocky crates + a crosshair circle), no HUD, no logos."""
    for k, (x, z, s, hx) in enumerate(((-0.15, 0.2, 0.1, '#c89a5a'), (0.12, 0.17, 0.08, '#a87a3a'), (0.0, 0.26, 0.06, '#8a9ab0'))):
        cube(pre + f'_cr{k}', c, (x, -0.026, z), (s, 0.003, s), flat(pre + f'_crm{k}', hx, 1.2), mon_root, outl=0)
    for k, (x, z, sx, sz) in enumerate(((0, 0.31, 0.003, 0.36), (0, 0.31, 0.56, 0.003))):
        cube(pre + f'_x{k}', c, (x, -0.027, z), (sx, 0.002, sz), flat('SV_ink', '#101014', 1.0), mon_root, outl=0)

def headset(pre, c, head):
    m = toon('HS', '#222230', '#0a0a10'); acc = toon('HS_acc', '#ff9632', '#8a4a10')
    cube(pre + '_band', c, (0, 0, 0.47), (0.5, 0.08, 0.05), m, head, outl=0.004)
    for sx in (1, -1): cube(pre + f'_cup{sx}', c, (sx * 0.24, 0, 0.22), (0.07, 0.16, 0.18), m, head, outl=0.004); cube(pre + f'_ring{sx}', c, (sx * 0.28, 0, 0.22), (0.01, 0.1, 0.1), acc, head, outl=0)
    cube(pre + '_mic', c, (0.2, -0.16, 0.08), (0.03, 0.2, 0.03), m, head, rot=(0, 0, 0.6), outl=0.003)

def desk(pre, c, loc, w=1.6, d=0.75, h=0.75):
    root = piv(pre, c, loc); m = toon('DK_top', '#6a4a34', '#33221a')
    cube(pre + '_top', c, (0, 0, h), (w, d, 0.05), m, root)
    for sx in (1, -1):
        for sy in (1, -1): cube(pre + f'_leg{sx}{sy}', c, (sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), h / 2), (0.05, 0.05, h), m, root)
    return root

def chair(pre, c, loc, face=0.0, hexc='#2a2a3a'):
    root = piv(pre, c, loc, rot=(0, 0, face)); m = toon('CHR_' + hexc, hexc, '#0c0c14')
    cube(pre + '_seat', c, (0, 0, 0.48), (0.5, 0.5, 0.08), m, root); cube(pre + '_back', c, (0, 0.24, 0.85), (0.5, 0.06, 0.7), m, root)
    cube(pre + '_post', c, (0, 0, 0.24), (0.06, 0.06, 0.44), m, root); cube(pre + '_foot', c, (0, 0, 0.03), (0.5, 0.5, 0.04), m, root)
    return root

def display_case(pre, c, loc, glow='#ffd27a'):
    root = piv(pre, c, loc); fr = toon('DC_fr', '#e8e0d0', '#8a8478')
    cube(pre + '_base', c, (0, 0, 0.45), (0.9, 0.5, 0.9), toon('DC_base', '#2a2440', '#120e1c'), root)
    cube(pre + '_light', c, (0, 0, 0.92), (0.8, 0.4, 0.04), flat(pre + '_lm', glow, 3.0), root, outl=0)
    for sx in (1, -1):
        for sy in (1, -1): cube(pre + f'_post{sx}{sy}', c, (sx * 0.44, sy * 0.24, 1.3), (0.03, 0.03, 0.8), fr, root, outl=0.003)
    cube(pre + '_top', c, (0, 0, 1.72), (0.92, 0.52, 0.04), fr, root, outl=0.004)
    return root

def coin_stack(pre, c, loc, n=6, parent=None):
    root = piv(pre, c, loc, parent); m = toon('CN', '#f2c24a', '#9a6a14')
    for k in range(n): cube(pre + f'_{k}', c, (0.005 * (k % 2), 0, 0.012 + k * 0.024), (0.09, 0.09, 0.022), m, root, outl=0.002)
    return root

def opponent(pre, c, loc, face=math.pi):
    """Generic stylized opponent (not a likeness): grey blazer, black hair, round glasses."""
    o = client(pre, c, loc, face, coat='#5a6070', coat_s='#2a2e3a')
    hair = toon('CH_hair', '#1e1612', '#0a0605')
    for n in ('_hair', '_hairback'): bpy.data.objects[pre + n].data.materials[0] = hair
    skin = toon('OP_skin', '#c89068', '#7a4a34')
    for n in ('_skull', '_handL', '_handR', '_ear1', '_ear-1'):
        ob = bpy.data.objects.get(pre + n)
        if ob: ob.data.materials[0] = skin
    g = flat('OP_glass', '#1a0c14')
    for sx in (1, -1): cube(pre + f'_gl{sx}', c, (sx * 0.1, -0.215, 0.23), (0.15, 0.008, 0.15), toon('OP_lens', '#cfe8ff', '#7a9ab0'), o['head'], outl=0.006)
    cube(pre + '_bridge', c, (0, -0.216, 0.25), (0.06, 0.008, 0.02), g, o['head'], outl=0)
    return o
