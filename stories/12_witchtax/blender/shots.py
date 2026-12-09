# #12 key stills, one per shot (cloud preview with bpy 5.3, Cycles CPU).  python3 shots.py <shot> [out.png] [scale]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '../../..'))
FONT = os.path.join(REPO, 'brand/fonts/InterDisplay-Black.otf')
shot = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, f'shot{shot}.png'); scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open(os.path.join(REPO, 'brand/blk_helpers.py')).read())
exec(open(os.path.join(HERE, 'witch_build.py')).read())
OUTL_SCALE = 2.0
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

elif shot == '04':  # the book of official jobs: no WITCH
    hut_interior('IN', C)
    Q = queen_witch('Q', C, (0.9, 1.0, 0), mood='smug')
    Q['hands']['L'].rotation_euler = (0, 0, 2.0); Q['hands']['R'].rotation_euler = (0, 0, -2.0)   # shrug
    Q['head'].rotation_euler = (0, 0.18, 0)
    book = piv('BOOK', C, (-0.1, -0.55, 1.12), rot=(0.85, 0, 0.06))
    cover = toon('S_cover', '#7a2a2a', '#3e1010')
    cube('BOOK_cover', C, (0, 0, -0.04), (1.5, 1.0, 0.06), cover, book)
    for sx in (1, -1):
        cube(f'BOOK_page{sx}', C, (sx * 0.37, 0, 0.0), (0.72, 0.94, 0.05), toon('S_page', '#f6ead0', '#c8b48a'), book, rot=(0, sx * -0.06, 0), outl=0.006)
    text('BOOK_title', C, 'OFFICIAL JOBS', (-0.37, 0.36, 0.07), 0.07, ink, book, rot=(0, 0, 0), extrude=0.001, font=FONT)
    for i, job in enumerate(('BAKER', 'DRIVER', 'EMBALMER', 'VALET', 'DRIVING TEACHER')):
        text(f'BOOK_j{i}', C, job, (-0.37, 0.2 - i * 0.12, 0.07), 0.065, ink, book, rot=(0, 0, 0), extrude=0.001, font=FONT)
    text('BOOK_nowitch', C, 'WITCH?', (0.37, 0.05, 0.07), 0.12, red, book, rot=(0, 0, -0.15), extrude=0.001, font=FONT)
    text('BOOK_nope', C, 'NOT A JOB', (0.37, -0.12, 0.07), 0.08, red, book, rot=(0, 0, -0.15), extrude=0.001, font=FONT)
    camera('CAM', C, (-0.15, -3.3, 2.3), (-0.05, -0.1, 1.45), lens=30, roll=math.radians(-3))
    render_setup(int(1080 * scale), int(1920 * scale), samples=16, bg='#2a1a14')

elif shot == '05':  # the tax man is back: a receipt that never ends
    witch_hut_door('HUT', C, (0, 0, 0))
    Q = queen_witch('Q', C, (0.15, -0.2, 0), lean=-0.1, mood='furious')
    Q['hands']['L'].rotation_euler = (0, 0, 0.5); Q['hands']['R'].rotation_euler = (0, 0, -0.5)    # hands on hips
    T = tax_man('T', C, (-0.35, -1.55, 0), face=math.radians(-10)); T['root'].scale = (0.85, 0.85, 0.85)
    for o in [o for o in bpy.data.objects if o.name.startswith('T_st')]: o.hide_render = True        # stamp away, receipt out
    T['arms']['R'].rotation_euler = (-1.4, 0, 0); T['arms']['L'].rotation_euler = (-1.4, 0, 0)
    rc = piv('RCPT', C, (-0.4, -2.05, 0.55), rot=(0, 0, math.radians(-10)))
    paper = toon('S_rcpt', '#fbf6ea', '#c8bea8')
    cube('RCPT_top', C, (0, 0, 0.12), (0.44, 0.01, 0.3), paper, rc, outl=0.006)
    cube('RCPT_floor', C, (0, -0.85, -0.53), (0.44, 1.7, 0.01), paper, rc, rot=(0.0, 0, 0), outl=0.006)  # unrolled across the ground
    cube('RCPT_drop', C, (0, -0.02, -0.22), (0.44, 0.01, 0.6), paper, rc, outl=0.006)
    lines = (('TAX', '16%'), ('+ HEALTH', ''), ('+ PENSION', ''), ('+ ...', ''))
    for i, (a, b) in enumerate(lines):
        text(f'RCPT_l{i}', C, a, (-0.04, -0.3 - i * 0.4, -0.52), 0.13, ink, rc, rot=(0, 0, 0), extrude=0.001, font=FONT)
        if b: text(f'RCPT_r{i}', C, b, (0.15, -0.3 - i * 0.4, -0.52), 0.13, red, rc, rot=(0, 0, 0), extrude=0.001, font=FONT)
    camera('CAM', C, (0.9, -5.2, 2.6), (-0.1, -1.5, 0.95), lens=28, roll=math.radians(4))
    render_setup(int(1080 * scale), int(1920 * scale), samples=16, bg='#e8a060')

bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True); print('wrote', out)
