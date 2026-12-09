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

elif shot == '04':  # "witch wasn't a real job": she slaps a form on the counter, the clerk rejects it (NOT A JOB = 2D overlay)
    wallm = toon('O_wall', '#9aa8b0', '#55626e'); deskm = toon('O_desk', '#8a6a4a', '#4a3424'); formm = toon('O_form', '#f6ead0', '#c8b48a')
    cube('O_wall', C, (0, 1.6, 2.0), (8, 0.2, 4.0), wallm, outl=0)
    cube('O_floor', C, (0, -1, -0.03), (8, 6, 0.06), toon('O_floorm', '#6a6e78', '#3a3e48'), outl=0)
    cube('O_window', C, (-1.6, 1.48, 2.4), (1.2, 0.05, 1.0), flat('O_sky', '#bfe3ee'), outl=0.012)
    cube('O_cabinet', C, (1.9, 1.2, 0.8), (0.7, 0.6, 1.6), toon('O_cab', '#7a8a96', '#3e4a56'))
    cube('O_counter', C, (0, 0.2, 0.55), (2.6, 0.7, 1.1), deskm, outl=0.016)
    T = tax_man('T', C, (0.35, 0.65, 0.0), face=math.radians(10), case=False); T['root'].scale = (1.2, 1.2, 1.2)                       # behind the counter, stamp raised
    T['arms']['R'].rotation_euler = (-2.6, 0, 0.1); T['head'].rotation_euler = (-0.25, 0, 0)
    Q = queen_witch('Q', C, (-0.8, -0.3, 0), face=math.radians(-55), mood='smug')       # proud, slapping her form down
    Q['hands']['L'].rotation_euler = (-1.25, 0, -0.5)
    cube('O_form', C, (0.05, -0.02, 1.115), (0.42, 0.56, 0.012), formm, rot=(0, 0, 0.2), outl=0.005)
    cube('O_formline', C, (0.05, -0.02, 1.122), (0.28, 0.04, 0.004), flat('S_textink2', '#5a4a3a'), rot=(0, 0, 0.2), outl=0)
    camera('CAM', C, (0.3, -4.1, 1.8), (-0.25, 0.15, 1.6), lens=30, roll=math.radians(2))
    render_setup(int(1080 * scale), int(1920 * scale), samples=16, bg='#55626e')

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
    cube('RCPT_floor', C, (0, -0.9, -0.79), (0.36, 1.8, 0.01), paper, rc, outl=0.006)        # ...and runs off across the ground
    for i in range(7): cube(f'RCPT_ln{i}', C, (-0.04 + 0.03 * (i % 2), -0.006, -0.08 - i * 0.1), (0.24 - 0.06 * (i % 2), 0.004, 0.025), flat('S_rl', '#8a7a6a'), rc, outl=0)
    camera('CAM', C, (0.35, -3.6, 1.35), (-0.1, -0.9, 1.25), lens=32, roll=math.radians(-3))
    render_setup(int(1080 * scale), int(1920 * scale), samples=16, bg='#e8a060')

if STYLE == 'lit':
    lit_setup(sun_dir=(-0.35, -1.0, 0.38), sun_power=3.2, fill=1.3)
    if shot in ('03', '04'): bpy.data.objects['SUN'].data.energy = 2.0   # indoors: softer key, the room lamps carry it
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True); print('wrote', out)
