# #13 frame 0 still: the champion's hand slams the black rook onto the board (squash + dust), opponent blurred behind.
# Cloud preview:  python3 frame0.py [out.png] [scale]      (bpy 5.3 module, Cycles CPU)
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '../../..'))
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open(os.path.join(REPO, 'brand/blk_helpers.py')).read())
exec(open(os.path.join(REPO, 'stories/12_witchtax/blender/witch_build.py')).read())
exec(open(os.path.join(HERE, 'chess_build.py')).read())
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'frame0.png'); scale = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
OUTL_SCALE = 1.4
STYLE = os.environ.get('STYLE', 'lit')
C = col('F0')
champ_stage('STG', C)
B = chessboard('BRD', C, (0, 0, 1.08))
# REAL position: game 6 after 13...Rxf3 (Gukesh-Sindarov), seen from WHITE's side (white = near the camera)
import json, chess
FEN = json.load(open(os.path.join(HERE, '..', 'positions.json')))['g6_after']
bd = chess.Board(FEN); ROOK_SQ = (5, 2)                 # f3
for sqi, pc in bd.piece_map().items():
    f, r = chess.square_file(sqi), chess.square_rank(sqi)
    if (f, r) == ROOK_SQ: continue
    piece(pc.symbol().lower(), f'PC{sqi}', C, sq_pos(f, r), pc.color == chess.WHITE, B)
R = piece('r', 'ROOK', C, sq_pos(*ROOK_SQ), False, B)
R.scale = (1.1, 1.1, 0.86)                             # squash on impact
H = badge_hand('HAND', C, (0.0, 0.03, 0.2), parent=R, rot=(-0.15, 0.0, 0.45), sleeve_on=False)   # releasing; sleeve runs back to him
H.scale = (0.75 / 1.1, 0.75 / 1.1, 0.75 / 0.86)
N = piece('n', 'KNIGHT', C, (0.2, -0.06, 0.18), True, R, s=1.0)   # the captured white knight flying off toward camera-right
N.rotation_euler = (0.6, -0.9, 0.4); N.scale = (1 / 1.1, 1 / 1.1, 1 / 0.86)
dust = flat('X_dust', '#f3e2c4', 1.0)
import random; rnd = random.Random(4)
for i in range(10):
    a_ = i / 10 * math.tau + rnd.uniform(-.2, .2); r0 = rnd.uniform(0.05, 0.085)
    o = cube(f'DUST{i}', C, (math.cos(a_) * r0, math.sin(a_) * r0, 0.02 + rnd.uniform(0, .03)), (0.016,) * 3, dust, R, outl=0)
    o.rotation_euler = (rnd.random(), rnd.random(), rnd.random())
# Sindarov across the board, facing the camera (stylized), right arm hidden behind the sleeve
S = champion('SIN', C, (0.45, 0.85, 0.0), face=0.2)
S['head'].rotation_euler = (0.18, 0, -0.1); m_=bpy.data.objects['SIN_mouth']; m_.scale=(1.5, 1, 0.5); m_.location.x += 0.03; m_.rotation_euler=(0, 0.18, 0)   # confident smirk
cube('SIN_browL', C, (0.1, -0.21, 0.32), (0.13, 0.01, 0.03), flat('W_pupil', '#1a0c14'), S['head'], rot=(0, -0.25, 0), outl=0); cube('SIN_browR', C, (-0.1, -0.21, 0.32), (0.13, 0.01, 0.03), flat('W_pupil', '#1a0c14'), S['head'], rot=(0, 0.25, 0), outl=0)   # determined brows
S["arms"]["R"].rotation_euler = (-1.3, 0, 0.15); S['arms']['L'].rotation_euler = (-0.3, 0, 0.1)
# real arm: his right shoulder -> elbow -> the hand on the rook (one continuous sleeve)
S['arms']['R'].hide_render = True
for ch in S['arms']['R'].children_recursive: ch.hide_render = True
bpy.context.view_layer.update()
from mathutils import Vector
shoulder = S['arms']['R'].matrix_world.translation.copy()
wrist = bpy.data.objects['HAND_wrist'].matrix_world.translation.copy()
elbow = shoulder.lerp(wrist, 0.5) + Vector((0.05, 0.0, -0.1))
slv = toon('CH_sleeve2', '#1a2038', '#0a0e1c')
limb('SIN_upper', C, shoulder, elbow, 0.15, slv); limb('SIN_fore', C, elbow, wrist, 0.12, slv)
cube('SIN_elbow', C, elbow, (0.16, 0.16, 0.16), slv)
limb('SIN_cuff', C, wrist.lerp(elbow, 0.06), wrist, 0.115, toon('CH_cuff', '#f4f2ec', '#b8b4aa'), outl=0.004)
plight('SPOT', C, (0.0, -0.3, 3.2), '#ffd9a8', 260, r=0.6)
plight('FACE', C, (1.2, -0.2, 1.7), '#ffe2c0', 45, r=0.5)             # soft key on his face
plight('RIM', C, (0.0, 2.2, 2.2), '#7fa8ff', 140, r=0.4)
rx, ry, _ = sq_pos(*ROOK_SQ)
tgt = (rx + 0.0, ry + 0.0, 1.08 + 0.08)
cam = camera('CAM', C, (rx - 0.25, ry - 1.45, 1.08 + 1.15), (tgt[0] + 0.0, tgt[1] + 0.2, tgt[2] - 0.02), lens=50, roll=math.radians(4))
render_setup(int(1080 * scale), int(1920 * scale), samples=24, bg='#1d1626')
if STYLE == 'lit':
    lit_setup(sun_dir=(-0.3, -0.6, 0.75), sun_col='#ffcf9a', sun_power=2.2, sky_top='#1e2a4a', sky_hor='#3a2a50', fill=0.6)
    dof(cam, R, 2.2)
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('wrote', out)
