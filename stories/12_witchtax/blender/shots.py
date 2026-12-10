# #12 key stills, one per shot (cloud preview with bpy 5.3, Cycles CPU).  python3 shots.py <shot> [out.png] [scale]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '../../..'))
FONT = os.path.join(REPO, 'brand/fonts/InterDisplay-Black.otf')
shot = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, f'shot{shot}.png'); scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open(os.path.join(REPO, 'brand/blk_helpers.py')).read())
exec(open(os.path.join(HERE, 'witch_build.py')).read())
OUTL_SCALE = 2.0
STYLE = os.environ.get('STYLE', 'lit')
C = col('S' + shot)
ink = flat('S_textink', '#2a1630'); red = flat('S_red', '#e8332c')

if shot == '03':   # inside the hut: $7 reading, cash
    hut_interior('IN', C)
    Q = queen_witch('Q', C, (0, 0.85, -0.55), mood='smug')                  # sits behind the table (robe hidden)
    Q['hands']['L'].rotation_euler = (-1.1, 0, 0.2); Q['hands']['R'].rotation_euler = (-1.1, 0, -0.2)
    K = client('K', C, (0.85, -1.3, -0.25), face=math.radians(205)); K['root'].scale = (0.85, 0.85, 0.85)       # over-the-shoulder, back to camera
    K['arms']['L'].rotation_euler = (-1.3, 0, 0)
    crystal_ball('BALL', C, (-0.35, 0.15, 1.27))
    for i, (x, r) in enumerate(((-0.1, 0.1), (0.15, -0.05), (0.4, 0.2))): tarot(f'CARD{i}', C, (x, -0.15, 1.02), (0, 0, r))
    money('BILL', C, (0.25, -0.38, 1.03), (0, 0, 0.25))
    camera('CAM', C, (1.05, -2.7, 2.35), (-0.05, 0.15, 1.2), lens=30, roll=math.radians(3))
    render_setup(int(1080 * scale), int(1920 * scale), samples=16, bg='#2a1a14')

elif shot == '04':  # "witch wasn't a real job": a busy tax office; she SLAMS her form down, the clerk SLAMS the reject stamp (NOT A JOB = 2D)
    closed_room('OFC', C, -4.5, 3.0, -5.0, 1.7, 4.0, toon('O_wall', '#a8b4a0', '#5e6a58'), toon('O_floorm', '#7a6a5a', '#3e342a'), toon('O_ceilm', '#c8c8b8', '#7a7a6a'), window=(1.4, 2.3, 1.6, 1.3))
    cube('O_outside', C, (1.4, 4.0, 1.5), (6, 0.2, 6), flat('O_sky', '#bfe3ee'), outl=0)
    for k in range(3): cube(f'O_bld{k}', C, (0.6 + k * 0.8, 3.5, 1.0 + 0.4 * k), (0.6, 0.4, 2.6 + 0.8 * k), toon('O_bldm', '#d8c8b0', '#8a7a64'), outl=0.01)
    deskm = toon('O_desk', '#8a6a4a', '#4a3424'); formm = toon('O_form', '#f6ead0', '#c8b48a'); cab = toon('O_cab', '#7a8a96', '#3e4a56')
    for k in range(4):                                     # filing cabinets behind the clerk, drawers half open, papers sticking out
        cube(f'O_cab{k}', C, (-0.2 + k * 0.75, 1.3, 0.8), (0.7, 0.6, 1.6), cab)
        for d in range(3): cube(f'O_drw{k}{d}', C, (-0.2 + k * 0.75, 0.99, 0.3 + d * 0.5), (0.5, 0.04, 0.06), toon('O_handle', '#c8ccd4', '#6a707a'), outl=0)
        cube(f'O_pap{k}', C, (-0.2 + k * 0.75 + 0.1, 1.15, 1.63), (0.3, 0.4, 0.06 + 0.04 * (k % 2)), formm, rot=(0, 0, 0.2 * k), outl=0.004)
    for k, (x, z, w, h, c_) in enumerate(((-1.6, 2.6, 0.8, 1.0, '#c84a3a'), (-0.6, 2.8, 0.6, 0.8, '#3a6ac8'), (-3.4, 2.4, 0.7, 0.9, '#e8b83a'))):
        cube(f'O_poster{k}', C, (x, 1.58, z), (w, 0.03, h), toon(f'O_post{k}', c_, '#3a2a2a'), outl=0.006)            # posters: colour only, no readable text
        cube(f'O_postin{k}', C, (x, 1.56, z), (w * 0.6, 0.01, h * 0.25), flat('O_postw', '#f4f0e8'), outl=0)
    cube('O_clock', C, (0.6, 1.58, 3.2), (0.5, 0.04, 0.5), flat('O_clockf', '#f4f0e8'), rot=(0, 0.785, 0), outl=0.006)
    cube('O_clockh', C, (0.6, 1.55, 3.25), (0.03, 0.01, 0.18), flat('W_pupil', '#1a0c14'), outl=0)
    cube('O_plant_pot', C, (2.4, 0.9, 0.25), (0.4, 0.4, 0.5), toon('O_pot', '#c86a3a', '#6a3418'))
    for k in range(5): cube(f'O_leaf{k}', C, (2.4, 0.9, 0.75 + k * 0.12), (0.12, 0.5, 0.5), toon('E_mleaf', '#5f9a3a', '#2e5418'), rot=(0.4 * math.cos(k * 1.3), 0.4 * math.sin(k * 1.3), k * 1.1), outl=0.006)
    cube('O_lamp', C, (-0.5, -0.5, 3.7), (1.6, 0.4, 0.12), flat('O_lampf', '#fff6e0', 1.5), outl=0.006)
    cube('O_counter', C, (0, 0.2, 0.55), (2.6, 0.7, 1.1), deskm, outl=0.016)
    for k, x in enumerate((0.55, 0.95)):                     # paper trays piled high
        cube(f'O_tray{k}', C, (x, 0.3, 1.16), (0.36, 0.46, 0.1), toon('O_traym', '#3a3a44', '#16161e'), outl=0.006)
        for j in range(3 + 2 * k): cube(f'O_stack{k}{j}', C, (x + 0.02 * (j % 2), 0.3, 1.2 + j * 0.035), (0.3, 0.4, 0.03), formm, rot=(0, 0, 0.08 * (j % 3 - 1)), outl=0.003)
    T = tax_man('T', C, (-0.45, 0.65, 0.0), face=math.radians(10), case=False); T['root'].scale = (1.2, 1.2, 1.2)
    T['arms']['R'].rotation_euler = (-1.55, 0, 0.1)
    SPOT = (-1.72, -0.18); STEP = (-1.15, -0.35)              # applicant stands at the counter's left end; the line trails off to the left and back
    for i, k in enumerate(('chef', 'fire', 'doc')): worker(f'WK{i}', C, (SPOT[0] + STEP[0] * i, SPOT[1] + STEP[1] * i, 0), math.radians(60), k)
    Q = queen_witch('Q', C, (SPOT[0] + STEP[0] * 3, SPOT[1] + STEP[1] * 3, 0), face=math.radians(60), mood='smug'); Q['root'].scale = (0.74, 0.74, 0.74)   # human-sized next to the humans
    cube('O_form', C, (-0.86, -0.05, 1.112), (0.36, 0.3, 0.012), formm, rot=(0, 0, 0.05), outl=0.005)
    camera('CAM', C, (-1.05, -4.2, 1.25), (-1.1, 0.1, 1.45), lens=34, roll=math.radians(-3))           # A: the booth, front-on: clerk and every applicant face us
    render_setup(int(1080 * scale), int(1920 * scale), samples=16, bg='#55626e')
    lit_setup(sun_dir=(-0.35, -1.0, 0.6), sun_power=2.6, fill=1.2)
    plight('L_room', C, (-0.9, -1.6, 3.5), '#fff2dc', 420, 1.5); plight('L_fill', C, (-1.0, -4.0, 1.8), '#e8eeff', 180, 2.0); plight('L_win', C, (1.3, 1.0, 2.4), '#dff0ff', 120, 1.0)   # closed room: its own lights

elif shot == '05':  # the tax man, close: a receipt that keeps growing (16% / + HEALTH / + PENSION = 2D overlay cards)
    witch_hut_door('HUT', C, (0, 0.8, 0))
    Q = queen_witch('Q', C, (0.2, 0.55, 0), mood='furious')
    Q['hands']['L'].rotation_euler = (0, 0, 0.5); Q['hands']['R'].rotation_euler = (0, 0, -0.5)
    T = tax_man('T', C, (-0.1, -1.0, 0), face=math.radians(-8))
    for o in [o for o in bpy.data.objects if o.name.startswith('T_st')]: o.hide_render = True
    T['arms']['R'].rotation_euler = (-1.25, 0, 0.25); T['arms']['L'].rotation_euler = (-1.25, 0, -0.25)
    paper = toon('S_rcpt', '#fbf6ea', '#c8bea8')
    rc = piv('RCPT', C, (-0.1, -1.52, 0.8), rot=(0, 0, math.radians(-8)))
    cube('RCPT_hang', C, (0, 0, -0.38), (0.36, 0.01, 0.8), paper, rc, outl=0.006)            # hangs from his hands...
    cube('RCPT_floor', C, (0, -0.9, -0.765), (0.36, 1.8, 0.01), paper, rc, outl=0.006)        # ...and runs off across the ground
    for i in range(7): cube(f'RCPT_ln{i}', C, (-0.04 + 0.03 * (i % 2), -0.006, -0.08 - i * 0.1), (0.24 - 0.06 * (i % 2), 0.004, 0.025), flat('S_rl', '#8a7a6a'), rc, outl=0)
    camera('CAM', C, (0.35, -3.6, 1.35), (-0.1, -0.9, 1.25), lens=32, roll=math.radians(-3))
    render_setup(int(1080 * scale), int(1920 * scale), samples=16, bg='#e8a060')

SUNSET = dict(sun_dir=(0.85, -0.35, 0.3), sun_col='#ffb070', sun_power=3.6, sky_top='#5a6ab8', sky_hor='#ffb27a', fill=1.4)
if shot == '06':   # hero: Bratara on the riverbank rise at sunset
    danube_world('DW', C)
    cube('RISE', C, (0, -1.0, 0.25), (5, 4, 0.5), toon('E_bank', '#7aa040', '#3e5a20'), outl=0.012)
    Q = queen_witch('Q', C, (0, -0.8, 0.5), face=math.radians(15), mood='furious')
    Q['hands']['R'].rotation_euler = (0, 0, -0.35); Q['hands']['L'].rotation_euler = (-0.4, 0, 0.3)
    grass_field('G6_', C, -3, 3, -3.5, 3.5, 160)
    cam = camera('CAM', C, (0.9, -4.3, 0.75), (0.0, -0.7, 2.55), lens=28, roll=math.radians(-5))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**SUNSET); dof(cam, Q['head'], 2.8)
elif shot == '07':  # the march: a dozen witches in a line down to the river
    danube_world('DW', C)
    cols = ['#4a2a6a', '#2a4a3a', '#5a2a2a', '#2a3a5a', '#3a2a2a', '#4a3a1a']
    for i in range(12):
        x = 1.2 - i * 0.55 + 0.25 * (i % 2); y = 4.6 - i * 0.95
        W = queen_witch(f'W{i}', C, (x, y, 0), face=math.radians(160), mood='smug', cloak_hex=None if i == 0 else cols[i % 6], hat_hex=None if i == 0 else '#2a1a30')
        if i != 0: W['root'].scale = (0.8, 0.8, 0.8)
        W['hands']['L'].rotation_euler = (0.35 * (1 if i % 2 else -1), 0, 0); W['hands']['R'].rotation_euler = (-0.35 * (1 if i % 2 else -1), 0, 0)
    grass_field('G7_', C, -9, 9, -4, 5, 260)
    cam = camera('CAM', C, (3.6, -4.6, 1.7), (-1.4, -0.2, 1.35), lens=36, roll=math.radians(2))   # tighter: the column fills the frame   # side-on to the column: every witch readable, marching toward the river   # the whole line of witches in frame, river ahead of them
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**SUNSET); dof(cam, bpy.data.objects['W4_head'], 5.6)
elif shot == '08':  # slow-mo: the mandrake spins over the river
    danube_world('DW', C)
    M = mandrake('MAND', C, (0.15, 9.3, 1.25), rot=(0.35, 0.5, 2.9), s=1.0)   # flying toward the camera over the water
    # no splash yet (it hits the water on the next beat): a motion arc behind it + the witches small on the bank it came from
    trail = flat('E_trail', '#fff2d0', 1.0)
    for k in range(6): cube(f'TRAIL{k}', C, (0.15 - 0.12 * k, 9.0 - k * 0.5, 1.45 + k * 0.16 - 0.012 * k * k), (0.05, 0.3 - 0.03 * k, 0.05), trail, rot=(0.3, 0, 0), outl=0)
    for i in range(5):
        W = queen_witch(f'BW{i}', C, (-2.0 + i * 0.75, 4.6 - 0.1 * i, 0), face=math.radians(185), mood='furious', cloak_hex=None if i == 2 else '#2a3a5a', hat_hex=None if i == 2 else '#2a1a30')
        W['root'].scale = (0.75, 0.75, 0.75)
    cam = camera('CAM', C, (0.6, 11.4, 0.35), (-0.4, 6.0, 1.35), lens=30, roll=math.radians(-6))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**SUNSET); dof(cam, bpy.data.objects['MAND_body'], 2.0)
elif shot == '09':  # the curse flows downriver toward the parliament
    danube_world('DW', C)
    glow = flat('E_curse', '#b05aff', 2.5)
    for k in range(22): cube(f'CURSE{k}', C, (-6 + k * 0.85, 10.0 + 0.8 * math.sin(k * 0.7), -0.12), (0.9, 0.9 + 0.5 * (k % 2), 0.05), glow, outl=0)
    cam = camera('CAM', C, (-14.0, -9.0, 6.5), (4.0, 34.0, 10.0), lens=24, roll=math.radians(3))   # glow leads the eye down the river to the colossal parliament
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**SUNSET)

if shot == '02':  # "so she cursed the entire government": a purple bolt slams into the colossal parliament
    danube_world('DW', C)
    pts = [(-14.0, 6.0, 9.0), (-8.0, 14.0, 22.0), (-1.0, 24.0, 30.0), (3.0, 32.0, 38.0), (6.0, 40.0, 44.5)]
    curse_bolt('BOLT', C, pts, w=0.5, mat=flat('E_curse2', '#c070ff', 2.6))
    cam = camera('CAM', C, (-1.5, -2.0, 1.4), (5.0, 40.0, 17.0), lens=24, roll=math.radians(-4))     # low angle: the building towers
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**SUNSET)

INDOOR = dict(sun_dir=(-0.35, -1.0, 0.38), sun_power=1.6, fill=1.0)
if shot == '10':   # "Then she announced her next spell": she holds up the spell book over the cauldron
    hut_interior('IN', C)
    cauldron('CAUL', C, (0.0, -0.3, 0.0))
    Q = queen_witch('Q', C, (0.0, 0.7, 0.0), mood='smug')
    Q['hands']['L'].rotation_euler = (-1.2, 0, 0.3); Q['hands']['R'].rotation_euler = (-1.2, 0, -0.3)
    bk = piv('BK', C, (0, 0.2, 1.45), rot=(1.25, 0, 0))   # held at chest height: never over her face
    cube('BK_cover', C, (0, 0, 0), (0.9, 0.62, 0.06), toon('S_cover', '#5a2a6a', '#2a1034'), bk)
    for sx in (1, -1): cube(f'BK_page{sx}', C, (sx * 0.22, 0, -0.04), (0.42, 0.56, 0.04), toon('S_page', '#f6ead0', '#c8b48a'), bk, outl=0.004)
    cube('BK_rune', C, (0, 0, 0.035), (0.16, 0.16, 0.01), flat('X_rune', '#ffd23a', 1.4), bk, rot=(0, 0, 0.785), outl=0)
    cam = camera('CAM', C, (0.5, -3.3, 1.5), (0.0, 0.3, 1.85), lens=30, roll=math.radians(4))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**INDOOR)
elif shot == '11':  # "cat poop and a dead dog": two jars slam onto the table
    hut_interior('IN', C)
    jar('JP', C, (-0.42, -0.3, 1.01), 'poop'); jar('JD', C, (0.42, -0.25, 1.01), 'dog')
    Q = queen_witch('Q', C, (0, 0.85, -0.55), mood='smug')
    Q['hands']['L'].rotation_euler = (-1.0, 0, 0.3); Q['hands']['R'].rotation_euler = (-1.0, 0, -0.3)
    cam = camera('CAM', C, (0.15, -2.3, 2.2), (0.0, 0.3, 1.45), lens=32, roll=math.radians(-3))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**INDOOR); dof(cam, bpy.data.objects['JP_glass'], 2.8)
elif shot == '12':  # "My curses always work." close-up wink, cauldron glow from below
    hut_interior('IN', C)
    cauldron('CAUL', C, (0.0, -0.9, 0.0))
    Q = queen_witch('Q', C, (0.0, 0.2, 0.0), mood='wink'); Q['head'].rotation_euler = (0.05, 0.08, 0.1)
    cam = camera('CAM', C, (0.25, -2.6, 1.95), (0.0, 0.2, 1.6), lens=40, roll=math.radians(-5))   # face in the upper half, above the caption band
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**INDOOR); dof(cam, Q['head'], 2.8)
elif shot == '13':  # "nobody laughed": three officials hide behind a desk, peeking over it, sweating
    wm = toon('O_wall2', '#7a6a8a', '#3e3450')
    cube('C_wall', C, (0, 1.4, 4.0), (12, 0.2, 8.0), wm, outl=0); cube('C_floor', C, (0, -1, -0.03), (12, 8, 0.06), toon('O_carpet', '#8a2a3a', '#4a1020'), outl=0)
    cube('C_window', C, (1.6, 1.28, 2.6), (1.4, 0.05, 1.6), flat('O_night', '#3a4a8a'), outl=0.012)
    cube('C_flag', C, (-1.9, 1.2, 1.6), (0.05, 0.05, 3.2), toon('O_pole', '#c8a050', '#7a5a20'))
    shelf = toon('I_shelf', '#9a6232', '#5a3418'); books = [('#c84a3a', '#6a1a10'), ('#3a6ac8', '#1a2e6a'), ('#e8b83a', '#8a6414'), ('#4a9a5a', '#1e4a2a'), ('#8a4ac8', '#3e1a6a')]
    for row in range(3):                                         # bookcase behind them
        cube(f'C_shelf{row}', C, (-0.9, 1.15, 0.9 + row * 0.75), (1.8, 0.4, 0.06), shelf, outl=0.006)
        for b in range(9): cube(f'C_book{row}{b}', C, (-1.65 + b * 0.19, 1.15, 1.13 + row * 0.75), (0.15, 0.3, 0.38 + 0.08 * ((b + row) % 3)), toon(f'C_bk{(b + row) % 5}', *books[(b + row) % 5]), outl=0.004)
    for k, x in enumerate((0.6, 1.45)):                          # framed portraits (no faces, just shapes)
        cube(f'C_frame{k}', C, (x, 1.28, 2.0), (0.6, 0.05, 0.75), toon('X_gold', '#e8b83a', '#8a6414'), outl=0.006)
        cube(f'C_canvas{k}', C, (x, 1.25, 2.0), (0.48, 0.02, 0.63), toon(f'C_cv{k}', ('#3a5a7a', '#6a3a3a')[k], '#1a2a3a'), outl=0)
        cube(f'C_bust{k}', C, (x, 1.235, 1.9), (0.2, 0.01, 0.3), toon('C_bustm', '#2a2a34', '#14141a'), outl=0)
    cube('C_lamp', C, (0.95, 0.05, 1.2), (0.08, 0.08, 0.4), toon('V_metal', '#b8b8c0', '#5a5a64'), outl=0.004)
    cube('C_shade', C, (0.95, 0.05, 1.45), (0.3, 0.3, 0.2), flat('C_shadef', '#ffe6a8', 1.4), outl=0.004)
    for k in range(4): cube(f'C_paper{k}', C, (-0.9 + k * 0.25, -0.15, 1.005 + k * 0.004), (0.3, 0.38, 0.006), toon('O_form', '#f6ead0', '#c8b48a'), rot=(0, 0, 0.2 * (k - 1.5)), outl=0.003)
    cube('C_desk', C, (0, 0.0, 0.5), (2.6, 0.9, 1.0), toon('O_desk2', '#6a3e22', '#341c0e'), outl=0.016)
    for i, x in enumerate((-0.75, 0.0, 0.75)):
        o = official(f'OF{i}', C, (x, 0.75, -0.12 + 0.06 * (i % 2)), face=math.radians(0), sweat=True)
        for sd in 'LR': o['arms'][sd].rotation_euler = (-1.6, 0, 0)          # fingers gripping the desk edge
    cam = camera('CAM', C, (0.3, -2.3, 1.3), (0.0, 0.6, 1.5), lens=34, roll=math.radians(4))   # tighter on the three peeking faces
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(sun_dir=(-0.5, -1.0, 0.6), sun_power=2.0, fill=1.0)
elif shot == '14':  # "a Swiss referee cost Romania a big football match": he points to the spot
    stadium('ST', C)
    R = referee('REF', C, (0.3, 3.5, 0), face=math.radians(-15))
    R['arms']['R'].rotation_euler = (0, 1.45, 0); R['head'].rotation_euler = (0, 0, -0.35)   # arm straight out to the spot: penalty!
    cam = camera('CAM', C, (0.9, 1.0, 0.75), (0.25, 3.6, 1.35), lens=30, roll=math.radians(-6))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(sun_dir=(0.5, -0.8, 0.7), sun_col='#fff2dc', sun_power=3.0, sky_top='#4a7ad8', sky_hor='#cfe2ff', fill=1.4)
    dof(cam, R['head'], 4.0)
elif shot == '15':  # "so he could never whistle again": he blows, cheeks puffed, nothing comes out
    stadium('ST', C)
    R = referee('REF', C, (0, 3.5, 0), face=math.radians(-10), puff=True)
    R['arms']['R'].rotation_euler = (-0.4, 0, 0.2); R['arms']['L'].rotation_euler = (-0.4, 0, -0.2); R['head'].rotation_euler = (-0.1, 0, 0)   # fists clenched, whistle in his mouth (no arm in front of the face)
    cam = camera('CAM', C, (-0.2, 1.9, 1.35), (-0.12, 3.5, 1.08), lens=40, roll=math.radians(3))   # face above the caption band
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(sun_dir=(0.5, -0.8, 0.7), sun_col='#fff2dc', sun_power=3.0, sky_top='#4a7ad8', sky_hor='#cfe2ff', fill=1.4)
    dof(cam, R['head'], 2.8)

# ---- 16-21: "Here's the thing" -> night blue; flashback 19-21 gets sepia + bars in comp
NIGHT = dict(sun_dir=(0.4, -0.7, 0.5), sun_col='#7a96ff', sun_power=0.7, sky_top='#060a20', sky_hor='#1e2c66', fill=0.45)
def office(C):
    closed_room('OFF', C, -4, 4, -4, 2.5, 4.2, toon('N_wall', '#3a4470', '#1a2040'), toon('N_carpet', '#2a2e52', '#12142a'), toon('N_ceil', '#2a3058', '#10142a'), window=(0.4, 2.3, 3.0, 2.2))
    night_city('CITY', C, 3.2)
    cube('OFF_desk', C, (-2.4, 1.2, 0.45), (1.6, 0.8, 0.9), toon('O_desk2', '#6a3e22', '#341c0e'), outl=0.012)
    cube('OFF_flagpole', C, (2.9, 2.0, 1.5), (0.05, 0.05, 3.0), toon('O_pole', '#c8a050', '#7a5a20'))
    plight('L_cool', C, (1.5, -2.5, 3.6), '#7a9aff', 120, 1.5)
if shot == '16':  # "Here's the thing. The people in charge were scared of her too": Bratara glares from a TV, the officials cower behind a desk
    office(C)
    r45 = math.radians(45); rtv = math.radians(30); co, si = math.cos(rtv), math.sin(rtv)        # TV turned 30 deg: screen mostly toward the camera
    def tvw(x, y, cx=-0.55, cy=0.45): return (cx + x * co - y * si, cy + x * si + y * co)        # TV-local -> world (TV turned 45 deg toward the desk + camera)
    tv = piv('TV', C, (-0.55, 0.45, 0.0), rot=(0, 0, rtv)); body = toon('TV_body', '#2a2a34', '#0e0e14')
    W, Hh, D, Z0 = 1.5, 1.05, 0.75, 1.05                                                             # screen opening 1.5 x 1.05, bottom at z 1.05
    cube('TV_top', C, (0, 0.1, Z0 + Hh + 0.08), (W + 0.3, D + 0.2, 0.16), body, tv, outl=0.01)
    cube('TV_bot', C, (0, 0.1, Z0 - 0.08), (W + 0.3, D + 0.2, 0.16), body, tv, outl=0.01)
    for sx in (1, -1): cube(f'TV_side{sx}', C, (sx * (W / 2 + 0.08), 0.1, Z0 + Hh / 2), (0.16, D + 0.2, Hh + 0.32), body, tv, outl=0.01)
    cube('TV_back', C, (0, D / 2 + 0.15, Z0 + Hh / 2), (W + 0.3, 0.1, Hh + 0.32), body, tv, outl=0.01)
    cube('TV_stand', C, (0, 0.1, Z0 / 2 - 0.08), (0.3, 0.3, Z0 - 0.16), body, tv, outl=0.008)
    cube('TV_foot', C, (0, 0.1, 0.04), (0.9, 0.6, 0.08), body, tv, outl=0.008)
    cube('TV_led', C, (W / 2 - 0.05, -D / 2 + 0.03, Z0 - 0.08), (0.05, 0.02, 0.03), flat('X_led', '#4aff6a', 3.0), tv, outl=0)
    # the screen: a broadcast picture of Bratara (calm -> glare), two textures mixed by an animated value (no 3D doll in a box)
    scr = cube('TV_screen', C, (0, -D / 2 + 0.06, Z0 + Hh / 2), (W, 0.01, Hh), flat('TV_tmp', '#000000'), tv, outl=0)
    m = bpy.data.materials.new('TV_pic'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    texdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
    tc = nt.nodes.new('ShaderNodeTexImage'); tc.image = bpy.data.images.load(os.path.join(texdir, 'tv_calm.png'))
    tg = nt.nodes.new('ShaderNodeTexImage'); tg.image = bpy.data.images.load(os.path.join(texdir, 'tv_glare.png'))
    uv = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(uv.outputs['Generated'], mp.inputs['Vector'])
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Rotation'].default_value = (math.radians(90), 0, 0)   # cube's generated X/Z -> image U/V
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); com = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(uv.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['X'], com.inputs['X']); nt.links.new(sep.outputs['Z'], com.inputs['Y'])
    nt.links.new(com.outputs['Vector'], tc.inputs['Vector']); nt.links.new(com.outputs['Vector'], tg.inputs['Vector'])
    val = nt.nodes.new('ShaderNodeValue'); val.name = 'GLARE'; val.outputs[0].default_value = 0.0
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    nt.links.new(val.outputs[0], mix.inputs['Factor']); nt.links.new(tc.outputs['Color'], mix.inputs[6]); nt.links.new(tg.outputs['Color'], mix.inputs[7])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.25; nt.links.new(mix.outputs[2], em.inputs['Color'])
    out_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out_.inputs['Surface'])
    scr.data.materials.clear(); scr.data.materials.append(m)
    cube('TV_inner', C, (0, 0.1, Z0 + Hh / 2), (W, D, Hh), flat('TV_dark', '#05050a'), tv, outl=0)   # solid behind the screen
    plight('L_tvspill', C, (tvw(0, -1.0)[0], tvw(0, -1.0)[1], Z0 + 0.5), '#9a7aff', 140, 0.8)                       # screen light spills onto the officials
    # the desk they hide behind + the three officials crouched behind it, turned toward the TV
    c45, s45 = math.cos(r45), math.sin(r45); f = (-c45, -s45); p_ = (c45, -s45); c0 = (0.72, 0.55)
    cube('HIDE_desk', C, (0.85, 0.12, 0.5), (2.3, 0.6, 1.0), toon('O_desk2', '#6a3e22', '#341c0e'), outl=0.014)          # desk square to camera
    for k in range(3): cube(f'HIDE_paper{k}', C, (0.3 + k * 0.55, 0.1, 1.01), (0.3, 0.38, 0.008), toon('O_form', '#f6ead0', '#c8b48a'), rot=(0, 0, 0.2 * (k - 1)), outl=0.003)
    for i, x in enumerate((0.3, 0.85, 1.4)):                                                        # side by side (nobody hidden behind anybody), all turned to the TV
        o = official(f'OF{i}', C, (x, 0.62, -0.28), face=math.radians(-35), sweat=True)
        o['arms']['L'].rotation_euler = (-1.3, 0, 0.2); o['arms']['R'].rotation_euler = (-1.3, 0, -0.2)
    cam = camera('CAM', C, (0.1, -3.75, 1.8), (0.1, 0.45, 1.42), lens=31, roll=math.radians(-3))    # longer lens from further back: TV face + peeking officials packed together, little desk
    render_setup(int(1080 * scale), int(1920 * scale), samples=32); lit_setup(**NIGHT)
elif shot == '17':  # "known to wear purple": a rail of purple suits, he knots a purple tie
    office(C)
    cube('RAIL', C, (0, 0.9, 2.15), (2.8, 0.05, 0.05), toon('V_metal', '#b8b8c0', '#5a5a64'), outl=0.004)
    for sx in (1, -1): cube(f'RAILpost{sx}', C, (sx * 1.4, 0.9, 1.08), (0.05, 0.05, 2.16), toon('V_metal', '#b8b8c0', '#5a5a64'), outl=0.004)
    for k in range(5): suit_on_hanger(f'SU{k}', C, (-1.1 + k * 0.55, 0.9, 2.05), ('#6a2a9a', '#7a34aa')[k % 2], '#2e0e48')
    O = official('OF0', C, (0, -0.3, 0), coat='#eeeaf4', coat_s='#9a96a8', tie='#8a3ac8', tie_s='#3e1260')
    O['arms']['L'].rotation_euler = (-0.75, 0, -0.6); O['arms']['R'].rotation_euler = (-0.75, 0, 0.6)   # both hands at the knot
    cam = camera('CAM', C, (0.3, -2.7, 1.55), (0.0, 0.35, 1.6), lens=33, roll=math.radians(3))   # tighter: him + the purple rail, little floor
    plight('L_rail', C, (0, -0.6, 3.0), '#ffe2c0', 160, 0.6)
    render_setup(int(1080 * scale), int(1920 * scale), samples=32); lit_setup(**NIGHT); dof(cam, bpy.data.objects['OF0_head'], 4.0)
elif shot == '18':  # "just to block evil energy": a curse bolt bounces off the purple suit
    office(C)
    O = official('OF0', C, (0.2, 0.2, 0), face=math.radians(-20), coat='#5a2a8a', coat_s='#24083e', tie='#9a4ad8', tie_s='#3e1260')
    O['arms']['L'].rotation_euler = (0, -0.35, 0); O['arms']['R'].rotation_euler = (0, 0.35, 0)        # chest out, arms back: bring it on
    hit = (0.13, -0.05, 0.95)
    curse_bolt('BOLT', C, [(-3.2, -0.6, 1.9), (-2.4, -0.3, 1.5), (-1.7, -0.5, 1.35), (-0.9, -0.15, 1.05), hit])
    curse_bolt('BOUNCE', C, [hit, (-0.5, -0.6, 0.75), (-0.8, -0.9, 0.95), (-1.6, -1.2, 0.55)], w=0.04)
    sp = flat('E_spark', '#fff0ff', 6.0)
    for k in range(10):
        a = k * 0.628; cube(f'SPARK{k}', C, (hit[0] - 0.05 + 0.3 * math.cos(a) * 0.3, hit[1] - 0.12, hit[2] + 0.3 * math.sin(a)), (0.05, 0.02, 0.16), sp, rot=(0, -a + 1.57, 0), outl=0)
    plight('L_hit', C, (hit[0] - 0.2, hit[1] - 0.35, hit[2]), '#e0a0ff', 40, 0.1)
    cam = camera('CAM', C, (0.05, -2.5, 1.3), (-0.3, 0.0, 1.2), lens=28, roll=math.radians(-5))
    render_setup(int(1080 * scale), int(1920 * scale), samples=32); lit_setup(**NIGHT)
elif shot == '19':  # flashback: "And Bratara had survived worse" (young Bratara; sepia + bars in comp)
    hut_interior('IN', C)
    Q = queen_witch('Q', C, (0.0, 0.2, 0.0), face=math.radians(-12), mood='smug', hair_hex='#5a3424', mole=False)
    Q['hands']['L'].rotation_euler = (0, 0, 0.55); Q['hands']['R'].rotation_euler = (0, 0, -0.55)
    crystal_ball('BALL', C, (-0.62, -0.25, 1.27))
    cam = camera('CAM', C, (0.3, -3.4, 1.7), (0.0, 0.2, 2.15), lens=30, roll=math.radians(-3))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**INDOOR); dof(cam, Q['head'], 3.5)
elif shot == '20':  # "a dictator once threw her in jail": she grips the bars, his shadow walks away toward the light
    jail('JAIL', C)
    Q = queen_witch('Q', C, (-1.75, 1.0, 0.0), face=math.radians(90), mood='furious', hair_hex='#5a3424', mole=False)
    Q['hands']['L'].rotation_euler = (-1.45, 0, 0.0); Q['hands']['R'].rotation_euler = (-1.45, 0, 0.0)   # hands gripping the bars
    silhouette_man('DIC', C, (0.15, 1.5, 0), face=math.radians(180))         # foreground shadow walking out of frame (toward the guard room)
    plight('L_guard', C, (0.2, 10.5, 2.4), '#ffcf8a', 400, 0.6)
    plight('L_face', C, (-0.2, 0.3, 2.3), '#9ab4ff', 70, 0.6); plight('L_cellb', C, (-3.0, 1.4, 2.6), '#9ab4ff', 50, 0.5)
    plight('L_rim', C, (0.6, 3.5, 1.8), '#ffcf8a', 120, 0.4)                 # warm spill from the far door rims his shoulder
    cam = camera('CAM', C, (1.25, 0.75, 1.7), (-1.75, 1.05, 2.05), lens=26, roll=math.radians(-3))
    render_setup(int(1080 * scale), int(1920 * scale), samples=32); lit_setup(**NIGHT); bpy.data.objects['SUN'].data.energy = 0.3
    dof(cam, Q['head'], 2.8)
elif shot == '21':  # "while he kept a personal witch of his own": peek behind a curtain, the same shadow at a tarot table
    closed_room('ROOM', C, -3, 3, -3.5, 2.5, 3.6, toon('R_wall', '#9a5e3a', '#4a2818'), toon('R_floor', '#4a2e1e', '#20120a'), toon('R_ceil', '#3a2418', '#1a0e08'))
    velvet_curtain('CURT_L', C, (-1.0, -1.6, 0), 0.9, 3.6, face=math.radians(10)); velvet_curtain('CURT_R', C, (1.0, -1.6, 0), 0.9, 3.6, face=math.radians(-12))
    cube('LAMPSHADE', C, (-1.0, 2.3, 1.75), (0.7, 0.3, 0.9), flat('R_shade', '#ffc878', 1.6), outl=0.006); plight('L_lamp', C, (-1.0, 2.0, 1.75), '#ffc070', 150, 0.4)   # glowing lamp behind his head: the shadow pops
    cube('CURT_rod', C, (0, -1.6, 3.45), (3.5, 0.06, 0.06), toon('V_wood', '#9a6232', '#5a3418'), outl=0.004)
    cube('TBL', C, (0, 0.35, 0.42), (1.1, 1.1, 0.84), toon('I_cloth', '#6a2a7a', '#341040'), outl=0.012)
    for i, (x, r) in enumerate(((-0.25, 0.15), (0.0, -0.1), (0.25, 0.2))): tarot(f'CARD{i}', C, (x, 0.2, 0.855), (0, 0, r))
    cube('CANDLE', C, (0.4, 0.6, 0.98), (0.08, 0.08, 0.26), toon('I_wax', '#f4eadc', '#b8a890'), outl=0.005); cube('FLAME', C, (0.4, 0.6, 1.17), (0.06, 0.06, 0.1), flat('I_flame', '#ffd04a', 1.0), outl=0)
    W = queen_witch('PW', C, (0.0, 1.25, -0.5), mood='smug', cloak_hex='#2a5a3a', hat_hex='#1e3a28', hair_hex='#c04a2a', mole=False)
    W['hands']['L'].rotation_euler = (-1.1, 0, 0.3); W['hands']['R'].rotation_euler = (-1.1, 0, -0.3)
    silhouette_man('DIC', C, (-0.75, 0.3, -0.3), face=math.radians(-90), sit=True)
    plight('L_candle', C, (0.4, 0.5, 1.4), '#ffb860', 90, 0.15); plight('L_warm', C, (0.5, -1.0, 2.8), '#ffcf9a', 120, 1.0)
    cam = camera('CAM', C, (0.1, -3.3, 1.55), (-0.2, 0.6, 1.45), lens=30, roll=math.radians(3))
    render_setup(int(1080 * scale), int(1920 * scale), samples=32); lit_setup(**NIGHT); dof(cam, bpy.data.objects['PW_head'], 3.0)

# ---- 22-30: back to warm light; payoff, finale (meter fire at 24), campfire sign-off
WARM = dict(sun_dir=(-0.4, -1.0, 0.6), sun_col='#ffd2a0', sun_power=2.2, sky_top='#7a9ad8', sky_hor='#ffd2a0', fill=1.1)
if shot == '22':  # "So the Senate fought back with a new bill": the scroll rolls down the steps
    senate_chamber('SEN', C)
    import random; random.seed(3)
    for row in range(1, 4):
        for side in (1, -1):
            for k in (0, 2, 4):
                r = 4.0 + row * 1.3; a = math.radians(side * (14 + k * 11)); x, y = r * math.sin(a), r * math.cos(a) - 2.0
                official(f'SN{row}{side}{k}', C, (x, y + 0.25, row * 0.45 - 0.3), face=-a, coat=random.choice(['#4a4e5a', '#3a3e4a', '#5a4e44']))
    official('SPK', C, (0, -2.25, 0.24), face=0.0); bpy.data.objects['SPK_shL'].rotation_euler = (-1.3, 0, 0.2)
    scroll_unroll('SCR', C, (0, -3.05, 1.21), [(-0.3, -0.25), (-0.5, -0.7), (-0.9, -0.2), (-1.4, -0.02), (-1.2, -0.01)])
    cam = camera('CAM', C, (0.5, -6.6, 1.5), (0.0, 0.5, 2.1), lens=24, roll=math.radians(-3))
    plight('L_hall', C, (0, -3, 7.5), '#ffe0b0', 1100, 3.0); plight('L_hall2', C, (0, 3, 6.5), '#ffe0b0', 900, 3.0)
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**WARM)
elif shot in ('23', '24'):  # 23: ball says sunny, it pours outside (FINED = 2D stamp) / 24: handcuffs click on (meter -> ABSURD! fire)
    rainy_window_room('RW', C)
    ball = crystal_ball('BALL', C, (0, 0.55, 1.17), r=0.26)
    sun_icon('SUN_ICON', C, (0, 0.55 - 0.265, 1.19))
    for i, (x, r) in enumerate(((-0.5, 0.2), (0.48, -0.15))): tarot(f'CARD{i}', C, (x, 0.35, 0.905), (0, 0, r))
    if shot == '24': handcuffs('CUFF', C, (0, 0.55), 0.27, 1.12, (0.5, 0.15))
    plight('L_ball', C, (0.4, -0.6, 1.9), '#ffe6c0', 80, 0.5); plight('L_storm', C, (0, 2.6, 2.5), '#a8b8e0', 60, 1.5)
    cam = camera('CAM', C, (0.25, -1.25, 1.45), (0.0, 0.6, 1.4) if shot == '23' else (0.0, 0.6, 1.08), lens=40, roll=math.radians(3 if shot == '23' else -4))   # 24: ball + cuffs above the caption band
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(sun_dir=(0.3, -0.8, 0.5), sun_col='#c8d4f0', sun_power=1.0, sky_top='#5a6478', sky_hor='#8a94a8', fill=0.8)
    dof(cam, ball, 2.8)
elif shot == '25':  # "And she has to hand out receipts": printer by the cauldron spews a long receipt
    hut_interior('IN', C)
    cauldron('CAUL', C, (-0.9, -0.6, 0.0))
    receipt_printer('PRN', C, (0.25, -0.2, 1.01))
    Q = queen_witch('Q', C, (0.1, 0.85, -0.55), mood='smug')
    cam = camera('CAM', C, (0.75, -2.2, 1.55), (0.15, -0.1, 0.95), lens=34, roll=math.radians(4))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**INDOOR); dof(cam, bpy.data.objects['PRN_body'], 3.2)
elif shot == '26':  # "Bratara didn't flinch": calm sip of tea while the meter burns
    hut_interior('IN', C)
    Q = queen_witch('Q', C, (0.0, 0.3, 0.0), mood='smug'); Q['head'].rotation_euler = (0.08, 0, -0.06)
    Q['hands']['R'].rotation_euler = (-1.5, 0, 0.6)
    bpy.context.view_layer.update(); hp = bpy.data.objects['Q_handR'].matrix_world.translation
    teacup('CUP', C, (hp.x + 0.03, hp.y - 0.05, hp.z + 0.16))          # cup sits in her hand, under the chin
    cam = camera('CAM', C, (0.2, -2.3, 1.85), (0.0, 0.2, 1.75), lens=40, roll=math.radians(2))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**INDOOR); dof(cam, Q['head'], 2.8)
elif shot == '27':  # "Don't blame the witch. Blame the cards": she flicks a card that spins at the camera
    hut_interior('IN', C)
    Q = queen_witch('Q', C, (0.15, 0.6, 0.0), face=math.radians(10), mood='smug')
    Q['hands']['R'].rotation_euler = (-1.5, 0, 0.35)
    card = tarot('FLYCARD', C, (-0.35, -1.0, 1.25), (1.2, 0.5, 0.7)); card.scale = (2.2, 2.2, 2.2)
    for k in range(3): cube(f'SWOOSH{k}', C, (-0.15 + k * 0.12, -0.6 + k * 0.15, 1.3 + k * 0.02), (0.18 - k * 0.04, 0.01, 0.015), flat('X_swoosh', '#ffffff', 1.2), rot=(0, 0, 0.5), outl=0)
    cam = camera('CAM', C, (0.05, -2.4, 1.55), (0.0, 0.3, 1.65), lens=34, roll=math.radians(-6))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**INDOOR); dof(cam, Q['head'], 4.0)
elif shot == '28':  # "and the clients who lie about their birthday": he hides a cake with far too many candles
    hut_interior('IN', C)
    for nm in ('IN_tabletop', 'IN_tablecloth', 'IN_candle1', 'IN_candle-1', 'IN_flame1', 'IN_flame-1'):   # clear floor: nothing may poke through the cake
        o = bpy.data.objects.get(nm)
        if o: bpy.data.objects.remove(o, do_unlink=True)
    K = client('K', C, (0.0, -0.3, 0), face=math.radians(-37)); K['head'].rotation_euler = (0, 0, 1.3)   # back half-turned to us, guilty look over the shoulder
    for k, (x, z, sz) in enumerate(((-0.16, 0.36, 0.08), (0.2, 0.31, 0.065))):
        cube(f'K_sweat{k}', C, (0, 0, 0), (sz * 0.5, 0.01, sz), flat('X_sweat', '#8fd0ff'), bpy.data.objects['K_head']).location = (x, -0.21, z)
    for sd in 'LR': K['arms'][sd].rotation_euler = (0.75, 0, 0)          # both hands behind his back, gripping the plate edges
    birthday_cake('CAKE', C, (0, 0, 0), K['root'], candles=18); ck = bpy.data.objects['CAKE']
    ck.location = (0, 0.5, 0.68); ck.scale = (1.15, 1.15, 1.15)            # plate rests between his hands, clear of the arms
    plight('L_candles', C, (0, 0, 0), '#ffb860', 45, 0.2).parent = K['root']; bpy.data.objects['L_candles'].location = (0, 0.5, 1.4)   # candle glow spills round him: the giveaway
    cam = camera('CAM', C, (1.85, -1.0, 1.5), (0.1, -0.05, 1.05), lens=30, roll=math.radians(3))
    plight('L_key', C, (1.2, -2.0, 2.6), '#ffe2c0', 120, 0.8)
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**INDOOR); dof(cam, K['head'], 4.0)
elif shot == '29':  # "another witch loved the new tax: finally, her magic was official": standing in her hut, she shows off the framed certificate
    hut_interior('IN', C)
    for nm in ('IN_tabletop', 'IN_tablecloth', 'IN_candle1', 'IN_candle-1', 'IN_flame1', 'IN_flame-1'):   # no table: she stands free, nothing clips
        o = bpy.data.objects.get(nm)
        if o: bpy.data.objects.remove(o, do_unlink=True)
    W = queen_witch('CW', C, (-0.25, 0.4, 0.0), face=math.radians(-12), mood='happy', cloak_hex='#2a7a8a', hat_hex='#1e4a5a', hair_hex='#f0c860', mole=False)
    W['hands']['L'].rotation_euler = (-1.2, 0, 0.15); W['hands']['R'].rotation_euler = (-0.3, 0, -0.2)
    bpy.context.view_layer.update(); hp = bpy.data.objects['CW_handL'].matrix_world.translation
    certificate('CERT', C, (hp.x + 0.15, hp.y - 0.1, hp.z + 0.35), rot=(0.1, 0, -0.12)); bpy.data.objects['CERT'].scale = (1.4, 1.4, 1.4)   # held up in her hand, beside (not over) her face
    cube('NAIL', C, (0.95, 1.52, 2.6), (0.05, 0.08, 0.05), toon('V_metal', '#b8b8c0', '#5a5a64'), outl=0.003)     # the empty nail waiting on the wall
    for k, (x, z) in enumerate(((-1.05, 2.75), (1.05, 2.95), (1.25, 2.45))):
        cube(f'HEART{k}', C, (x, 0.2, z), (0.13, 0.02, 0.13), flat('X_heart', '#ff5a7a', 1.4), rot=(0, 0.785, 0), outl=0.004)
    cam = camera('CAM', C, (0.3, -3.2, 1.55), (0.05, 0.3, 1.6), lens=30, roll=math.radians(-3))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(**INDOOR); dof(cam, W['head'], 3.5)
elif shot == '30':  # "...and that's a true story": pull back to the campfire with the witches around it
    danube_world('DW', C)
    campfire('FIRE', C, (0, 0, 0))
    ring = [(0, 1.7, 180, None), (-1.6, 0.7, 115, '#2a5a3a'), (1.6, 0.7, -115, '#2a7a8a'), (-2.0, -0.9, 60, '#6a2a3a'), (2.0, -0.85, -60, '#3a4a7a')]
    for i, (x, y, f, cl) in enumerate(ring):
        if i == 0: queen_witch('Q', C, (x, y, -0.25), face=math.radians(0), mood='smug')
        else: queen_witch(f'WX{i}', C, (x, y, -0.25), face=math.atan2(-x, y) if False else math.radians(f), mood='smug', cloak_hex=cl, mole=False, hair_hex=['#5a3424', '#f0c860', '#c04a2a', '#2a2a30'][i - 1])
    cam = camera('CAM', C, (0.5, -8.0, 5.6), (0.0, 0.5, 0.9), lens=30, roll=math.radians(2))
    render_setup(int(1080 * scale), int(1920 * scale), samples=24); lit_setup(sun_dir=(0.4, -0.6, 0.4), sun_col='#8a9ae0', sun_power=1.2, sky_top='#101a44', sky_hor='#4a4a80', fill=0.9)

if STYLE == 'lit' and shot in ('03', '05'):
    lit_setup(sun_dir=(-0.35, -1.0, 0.38), sun_power=3.2, fill=1.3)
    if shot in ('03', '04'): bpy.data.objects['SUN'].data.energy = 2.0   # indoors: softer key, the room lamps carry it
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True); print('wrote', out)
