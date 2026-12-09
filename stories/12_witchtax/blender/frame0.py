# #12 frame 0 still: the tax man has just stamped her door; Bratara leans out, huge, eyes narrowing.
# Cloud preview:  python3 frame0.py [out.png] [scale]      (bpy 5.3 module, Cycles CPU)
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '../../..'))
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open(os.path.join(REPO, 'brand/blk_helpers.py')).read())
exec(open(os.path.join(HERE, 'witch_build.py')).read())
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'frame0.png'); scale = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5

OUTL_SCALE = 2.0
STYLE = os.environ.get('STYLE', 'lit')   # creator pick 2026-12-09: real light + shadows
C = col('F0')
witch_hut_door('HUT', C, (0, 0, 0))
Q = queen_witch('Q', C, (0.0, -0.25, 0.0), lean=-0.38, mood='smug')   # leans out of the doorway toward the tax man
Q['head'].rotation_euler = (0.12, 0, -0.1)
Q['hands']['L'].rotation_euler = (0.2, 0, 0.9)          # left hand grips the door post
T = tax_man('T', C, (-0.7, -1.45, 0.0), face=math.radians(160)); T['root'].scale = (0.8, 0.8, 0.8)
T['arms']['R'].rotation_euler = (-2.5, 0, 0.2)          # stamp raised: he just slapped it on
T['head'].rotation_euler = (-0.35, 0, 0)                # looking up at her
cam = camera('CAM', C, (0.35, -3.3, 1.25), (-0.2, -0.6, 2.05), lens=27, roll=math.radians(-5))
render_setup(int(1080 * scale), int(1920 * scale), samples=16, bg='#e8a060')
if STYLE == 'lit': lit_setup(sun_dir=(-0.35, -1.0, 0.38), sun_power=3.2, fill=1.3); dof(cam, Q['head'], 2.0)
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('wrote', out)
