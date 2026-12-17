# #13 key stills, one per shot (cloud preview, bpy 5.3, Cycles CPU).  python3 shots.py <NN> [out.png] [scale]
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '../../..'))
shot = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else f'/tmp/s13_{shot}.png'; scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.35
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open(os.path.join(REPO, 'brand/blk_helpers.py')).read())
exec(open(os.path.join(REPO, 'stories/12_witchtax/blender/witch_build.py')).read())
exec(open(os.path.join(HERE, 'chess_build.py')).read())
import chess
from mathutils import Vector
OUTL_SCALE = 1.4; STYLE = 'lit'
C = col('S' + shot)
POS = json.load(open(os.path.join(HERE, '..', 'positions.json')))
SAMPLES = 10

def board_scene(fen, skip=(), opp=False, sin=True, sin_loc=(0.45, 0.85, 0.0)):
    champ_stage('STG', C)
    B = chessboard('BRD', C, (0, 0, 1.08))
    bd = chess.Board(fen)
    for sqi, pc in bd.piece_map().items():
        f, r = chess.square_file(sqi), chess.square_rank(sqi)
        if (f, r) in skip: continue
        piece(pc.symbol().lower(), f'PC{sqi}', C, sq_pos(f, r), pc.color == chess.WHITE, B)
    S = champion('SIN', C, sin_loc, face=0.2) if sin else None
    O = opponent('OPP', C, (-0.1, -0.85, 0.0), face=math.pi) if opp else None
    return B, S, O

def sin_face(S, mood='determined'):
    m = bpy.data.objects['SIN_mouth']
    if mood == 'determined': m.scale = (1.5, 1, 0.5)
    elif mood == 'grin': m.scale = (2.2, 1, 1.4)
    elif mood == 'sad': m.scale = (1.2, 1, 0.4); m.location.z -= 0.02
    elif mood == 'blow': m.scale = (0.8, 1, 1.0)
    if mood in ('determined',):
        cube('SIN_browL', C, (0.1, -0.21, 0.32), (0.13, 0.01, 0.03), flat('W_pupil', '#1a0c14'), S['head'], rot=(0, -0.25, 0), outl=0)
        cube('SIN_browR', C, (-0.1, -0.21, 0.32), (0.13, 0.01, 0.03), flat('W_pupil', '#1a0c14'), S['head'], rot=(0, 0.25, 0), outl=0)
    if mood == 'nervous':
        cube('SIN_sweat', C, (0.2, -0.2, 0.36), (0.04, 0.01, 0.07), flat('X_sweat', '#8fd0ff'), S['head'], outl=0)
        for sx in (1, -1): cube(f'SIN_brow{sx}', C, (sx * 0.1, -0.21, 0.34), (0.13, 0.01, 0.03), flat('W_pupil', '#1a0c14'), S['head'], rot=(0, sx * 0.3, 0), outl=0)

def arm_to(S, target_obj_name, hide=True):
    S['arms']['R'].hide_render = True
    for ch in S['arms']['R'].children_recursive: ch.hide_render = True
    bpy.context.view_layer.update()
    sh = S['arms']['R'].matrix_world.translation.copy(); wr = bpy.data.objects[target_obj_name].matrix_world.translation.copy()
    el = sh.lerp(wr, 0.5) + Vector((0.05, 0, -0.1)); slv = toon('CH_sleeve2', '#1a2038', '#0a0e1c')
    limb('SIN_upper', C, sh, el, 0.15, slv); limb('SIN_fore', C, el, wr, 0.12, slv); cube('SIN_elbow', C, el, (0.16, 0.16, 0.16), slv)
    limb('SIN_cuff', C, wr.lerp(el, 0.06), wr, 0.115, toon('CH_cuff', '#f4f2ec', '#b8b4aa'), outl=0.004)

def stage_lights(warm=True):
    plight('SPOT', C, (0.0, -0.3, 3.2), '#ffd9a8' if warm else '#9ab8ff', 260, r=0.6)
    plight('FACE', C, (1.2, -0.2, 1.7), '#ffe2c0' if warm else '#a8c0ff', 45, r=0.5)
    plight('RIM', C, (0.0, 2.2, 2.2), '#7fa8ff', 140, r=0.4)

def finish(cam, bg='#1d1626', sun=(-0.3, -0.6, 0.75), sun_col='#ffcf9a', power=2.2, top='#1e2a4a', hor='#3a2a50', fill=0.6, focus=None, fstop=2.4):
    render_setup(int(1080 * scale), int(1920 * scale), samples=SAMPLES, bg=bg)
    lit_setup(sun_dir=sun, sun_col=sun_col, sun_power=power, sky_top=top, sky_hor=hor, fill=fill)
    bpy.context.scene.cycles.samples = SAMPLES
    if focus: dof(cam, focus, fstop)
    bpy.context.scene.render.filepath = out; bpy.ops.render.render(write_still=True); print('wrote', out)

def bedroom(pre, kid_room=True, night=True):
    wall = toon(pre + 'w', '#4a5a8a' if night else '#c8b89a', '#22284a' if night else '#7a6a50')
    closed_room(pre, C, -2.2, 2.2, -2.6, 1.6, 2.7, wall, toon(pre + 'f', '#6a5240', '#33261a'), toon(pre + 'c', '#3a4466', '#1a1e30'), window=(-1.0, 1.55, 1.1, 0.9))
    night_city(pre + 'CITY', C, 2.2) if night else cube(pre + 'sky', C, (0, 4, 1.5), (10, 0.2, 6), flat(pre + 'skym', '#bfe3ee'), outl=0)
    for k in range(3): cube(f'{pre}poster{k}', C, (0.4 + k * 0.62, 1.48, 1.75 - 0.08 * k), (0.48, 0.02, 0.62), toon(f'{pre}pm{k}', ('#e8402e', '#2fb58a', '#6a4adf')[k], '#2a1a2a'), outl=0.004)

R2 = sq_pos  # alias
s = shot
if s == '01':
    raise SystemExit('shot 01 = frame0.py')

elif s in ('02', '25'):   # 02: the rook has morphed into the gold dragon rifle; 25: hand lifting the rook (loop into frame 0)
    B, S, O = board_scene(POS['g6_after'] if s == '02' else POS['g6_before'], skip={(5, 2)} if s == '02' else {(5, 2)})
    rx, ry, _ = sq_pos(5, 2)
    if s == '02':
        G = rifle('DL', C, (rx, ry, 1.08 + 0.22), rot=(0, 0.12, 0.5), style='dragon', s=0.42)
        plight('GLOW', C, (rx, ry - 0.1, 1.08 + 0.3), '#ffd27a', 40, r=0.2)
        for k in range(14):    # sparkles
            a = k / 14 * math.tau; cube(f'SP{k}', C, (rx + math.cos(a) * 0.26, ry + math.sin(a) * 0.12, 1.08 + 0.22 + math.sin(k * 1.7) * 0.1), (0.014,) * 3, flat('SPK', '#fff2b0', 3.0), outl=0)
        sin_face(S, 'grin'); tgt = (rx + 0.02, ry + 0.25, 1.08 + 0.18)
        cam = camera('CAM', C, (rx - 0.2, ry - 1.05, 1.08 + 0.75), tgt, lens=45, roll=math.radians(-3)); stage_lights(); finish(cam, focus=G, fstop=2.6)
    else:
        Rk = piece('r', 'ROOK', C, (rx, ry + 0.42, 1.08 + 0.2), False)          # lifted, still above his side of the board
        H = badge_hand('HAND', C, (0.0, 0.03, 0.2), parent=Rk, rot=(-0.15, 0, 0.45), sleeve_on=False); H.scale = (0.75,) * 3
        arm_to(S, 'HAND_wrist'); sin_face(S, 'determined')
        tgt = (rx, ry + 0.2, 1.08 + 0.06)
        cam = camera('CAM', C, (rx - 0.25, ry - 1.45, 1.08 + 1.15), tgt, lens=50, roll=math.radians(4)); stage_lights(); finish(cam, focus=Rk)

elif s in ('03', '04', '05'):   # hotel room at night: nervous over chess lines -> Counter-Strike -> wall of skins
    bedroom('HR', kid_room=False)
    desk('DSK', C, (0, 0.6, 0))
    L = monitor('LAP', C, (-0.4, 0.6, 0.78), face=0.15, screen='#e8d8b8', w=0.5, h=0.32)
    for i in range(4):
        for j in range(3): cube(f'LAPsq{i}{j}', C, (-0.15 + i * 0.1, -0.026, 0.2 + j * 0.09), (0.09, 0.003, 0.08), flat('LSQ' + str((i + j) % 2), ('#8a5a3a', '#f4e4c4')[(i + j) % 2], 1.2), L, outl=0)
    M2 = monitor('MON', C, (0.45, 0.65, 0.78), face=-0.25, screen='#5a7a9a'); scope_view('SV', C, M2)
    chair('CHR', C, (0.1, 0.05, 0), face=(0.6 if s == '04' else 0.0))
    if s == '05': bpy.data.objects['CHR'].hide_render = True; [o.__setattr__('hide_render', True) for o in bpy.data.objects['CHR'].children]
    S = champion('SIN', C, (0.1, -0.05, 0.08), face=(0.6 if s == '04' else 0.0))
    S['root'].scale = (1, 1, 0.92)
    if s == '03':
        sin_face(S, 'nervous'); cube('PENCIL', C, (0.06, -0.24, 0.1), (0.16, 0.02, 0.02), toon('PNC', '#f2c24a', '#9a6a14'), S['head'], rot=(0, 0, 0.3), outl=0.003)
        S['arms']['L'].rotation_euler = (-1.4, 0, 0.3); S['arms']['R'].rotation_euler = (-1.0, 0, -0.2)
        cam = camera('CAM', C, (-0.5, -1.7, 1.45), (0.0, 0.2, 1.25), lens=35, roll=math.radians(3))
    elif s == '04':
        headset('HS', C, S['head']); sin_face(S, 'determined'); S['arms']['L'].rotation_euler = (-1.3, 0, 0.1); S['arms']['R'].rotation_euler = (-1.3, 0, -0.1)
        plight('MONGLOW', C, (0.35, 0.3, 1.2), '#7ab0ff', 30, r=0.3)
        cam = camera('CAM', C, (0.6, -1.6, 1.4), (0.2, 0.3, 1.2), lens=32, roll=math.radians(-3))
    else:
        cube('TROPHY', C, (-0.75, 0.55, 0.92), (0.14, 0.14, 0.28), toon('TRO', '#f2c24a', '#9a6a14'), outl=0.006)
        cube('TROPHYc', C, (-0.75, 0.55, 1.1), (0.26, 0.2, 0.14), toon('TRO', '#f2c24a', '#9a6a14'), outl=0.006)
        rack = cube('RACK', C, (0.15, 1.45, 1.65), (2.2, 0.06, 1.0), toon('RCK', '#2a2440', '#120e1c'), outl=0.006)
        for k in range(11): knife(f'KN{k}', C, (-0.82 + k * 0.19, 1.4, 1.82), parent=None, hue=k)
        for k in range(9): glove_pair(f'GP{k}', C, (-0.78 + k * 0.235, 1.4, 1.36), hue=k)
        sin_face(S, 'grin'); S['arms']['L'].rotation_euler = (-2.6, 0, 0.3)
        cam = camera('CAM', C, (0.2, -2.25, 1.55), (0.15, 0.6, 1.45), lens=30)
    plight('LAMP', C, (-0.9, 0.4, 1.6), '#ffcf8a', 45, r=0.3); plight('KEY', C, (0.6, -1.4, 2.0), '#ffe2c0', 60, r=0.6)
    finish(cam, top='#1a2244', hor='#2a2a4a', sun_col='#a8b8ff', power=0.8, fill=0.5, focus=bpy.data.objects['SIN_skull'], fstop=3.0)

elif s == '06':   # pins the dragon-rifle drawing above his chessboard
    bedroom('HR', night=False)
    desk('DSK', C, (0, 0.8, 0)); bd = chessboard('MINI', C, (0, 0.75, 0.79), sq=0.05)
    panel = cube('POSTER', C, (0, 1.47, 1.75), (1.1, 0.02, 0.6), toon('PST', '#fbf2dc', '#c8b48a'), outl=0.006)
    rifle('DLp', C, (0, 1.44, 1.75), rot=(math.pi / 2, 0, 0), style='dragon', s=0.55)
    S = champion('SIN', C, (0.85, 1.05, 0.0), face=-0.5); sin_face(S, 'grin')
    S['arms']['R'].rotation_euler = (-2.3, 0, -1.0)
    cam = camera('CAM', C, (-0.7, -1.8, 1.6), (0.1, 1.0, 1.55), lens=32, roll=math.radians(2))
    plight('KEY', C, (0.6, -1.0, 2.2), '#ffe2c0', 80, r=0.6)
    finish(cam, top='#9ac8f0', hor='#ffe0b0', power=2.5, fill=0.9, focus=bpy.data.objects['SIN_skull'], fstop=4)

elif s in ('07', '08'):   # showroom: two cases light up (Dragon Lore + Wild Lotus); 08 adds coins
    closed_room('SR', C, -3, 3, -3, 2.0, 3.2, toon('SRw', '#2a2440', '#120e1c'), toon('SRf', '#1a1628', '#0a0810'), toon('SRc', '#14101e', '#08060c'))
    display_case('DCa', C, (-0.6, 0.6, 0), glow='#ffd27a'); display_case('DCb', C, (0.6, 0.6, 0), glow='#9affc8')
    rifle('DL', C, (-0.6, 0.6, 1.25), rot=(0, 0, 0.0), style='dragon', s=0.48)
    rifle('WL', C, (0.6, 0.6, 1.25), rot=(0, 0, 0.0), style='lotus', s=0.48)
    plight('Sa', C, (-0.6, 0.2, 2.6), '#ffd27a', 120, r=0.3); plight('Sb', C, (0.6, 0.2, 2.6), '#c8ffe0', 120, r=0.3)
    if s == '08':
        for k in range(7): coin_stack(f'CS{k}', C, (-1.2 + k * 0.4, -0.05, 0.0), n=4 + (k * 3) % 7)
    cam = camera('CAM', C, (0.0, -1.7, 1.4 if s == '07' else 1.05), (0.0, 0.6, 1.22 if s == '07' else 1.0), lens=48 if s == '07' else 34)
    finish(cam, top='#14101e', hor='#2a2440', power=0.3, fill=0.3, focus=bpy.data.objects['DL'], fstop=4)

elif s in ('09', '10', '11', '12', '13', '15'):
    fen = POS['g6_after'] if s in ('09', '10') else ('8/8/8/8/8/8/8/8 w - - 0 1' if s in ('11', '13') else POS['g12_after'])
    if s in ('11', '13'): fen = POS['g6_before']
    B, S, O = board_scene(fen, opp=True, sin=(s not in ('09', '10', '15')))
    rx, ry, _ = sq_pos(5, 2)
    if s == '09':   # opponent hits the clock, stares at the board (seen past Sindarov's shoulder, opponent faces camera)
        O['arms']['L'].rotation_euler = (-1.2, 0, -0.9); O['head'].rotation_euler = (0.35, 0, 0)
        cam = camera('CAM', C, (0.9, 1.9, 1.75), (-0.2, -0.75, 1.35), lens=34, roll=math.radians(3)); stage_lights(); finish(cam, focus=bpy.data.objects['OPP_skull'], fstop=3)
    elif s == '10':   # his jaw drops at the rook sac
        bpy.data.objects['OPP_mouth'].scale = (1.2, 1, 2.6); O['head'].rotation_euler = (-0.2, 0, 0.1)
        for sx in (1, -1): bpy.data.objects[f'OPP_eyeW{sx}'].scale = (1.3, 1, 1.4)
        cam = camera('CAM', C, (0.25, 1.2, 1.55), (-0.1, -0.85, 1.6), lens=40, roll=math.radians(-4)); stage_lights(); finish(cam, focus=bpy.data.objects['OPP_skull'], fstop=2.6)
    elif s == '11':   # his king tipped over, he slumps, light cools
        for o in [o for o in bpy.data.objects if o.name.startswith('PC') and o.type == 'EMPTY']:
            pass
        kq = [o for o in bpy.data.objects if o.name == f'PC{chess.G8}'][0]; kq.rotation_euler = (math.pi / 2, 0, 0.6); kq.location.z += 0.03
        sin_face(S, 'sad'); S['head'].rotation_euler = (0.45, 0, 0)
        cam = camera('CAM', C, (0.9, -0.9, 1.45), (0.2, 0.55, 1.3), lens=45); stage_lights(warm=False)
        finish(cam, sun_col='#9ab8ff', power=1.0, focus=kq, fstop=2.6)
    elif s == '12':   # opponent sits up with a small smile, crowd behind him leaning in (camera behind Sindarov's shoulder, his face out of frame)
        bpy.data.objects['OPP_mouth'].scale = (1.8, 1, 0.6); O['head'].rotation_euler = (0.05, 0, 0.1)
        cam = camera('CAM', C, (0.6, 0.6, 1.55), (-0.1, -0.9, 1.5), lens=45); stage_lights(warm=False)
        finish(cam, sun_col='#9ab8ff', power=1.0, focus=bpy.data.objects['OPP_skull'], fstop=2.4)
    elif s == '13':   # birthday cake next to the board, he blows the candles
        birthday_cake('CAKE', C, (0.85, 0.2, 1.06), candles=21); bpy.data.objects['CAKE'].scale = (0.5,) * 3
        sin_face(S, 'blow'); S['head'].rotation_euler = (0.2, 0, -0.5)
        cam = camera('CAM', C, (1.3, -1.0, 1.5), (0.6, 0.4, 1.3), lens=40); stage_lights(); finish(cam, focus=bpy.data.objects['CAKE'], fstop=2.8)
    elif s == '15':   # handshake over the board after 33...Qe2+
        wk = bpy.data.objects[f'PC{chess.C2}'] if f'PC{chess.C2}' in bpy.data.objects else None
        for o in bpy.data.objects:
            if o.name == f'PC{chess.C2}': o.rotation_euler = (math.pi / 2, 0, 0.4); o.location.z += 0.03
        O['arms']['R'].rotation_euler = (-1.5, 0, 0.2); bpy.data.objects['OPP_mouth'].scale = (1.5, 1, 0.5); O['head'].rotation_euler = (0.1, 0, 0)
        cam = camera('CAM', C, (0.6, 1.5, 1.6), (-0.15, -0.6, 1.4), lens=36); stage_lights(); finish(cam, focus=bpy.data.objects['OPP_skull'], fstop=3)

elif s == '14':   # QUEEEN: 33...Qe2+ from White's side, shockwave ring
    B, S, O = board_scene(POS['g12_after'], skip={(4, 1)})
    qx, qy, _ = sq_pos(4, 1)
    Q = piece('q', 'QUEEN', C, (qx, qy, 1.08 + 0.02), False); Q.scale = (1.12, 1.12, 0.84)
    H = badge_hand('HAND', C, (0.0, 0.03, 0.2), parent=Q, rot=(-0.15, 0, 0.3), sleeve_on=False); H.scale = (0.75 / 1.12, 0.75 / 1.12, 0.75 / 0.84)
    arm_to(S, 'HAND_wrist'); sin_face(S, 'determined')
    ring = flat('SHOCK', '#fff0c8', 2.2)
    for k in range(28):
        a = k / 28 * math.tau; cube(f'SW{k}', C, (qx + math.cos(a) * 0.32, qy + math.sin(a) * 0.32, 1.1), (0.05, 0.012, 0.012), ring, rot=(0, 0, a + math.pi / 2), outl=0)
    cam = camera('CAM', C, (qx - 0.3, qy - 1.0, 1.08 + 0.85), (qx + 0.05, qy + 0.45, 1.08 + 0.12), lens=42, roll=math.radians(-5))
    stage_lights(); finish(cam, focus=Q, fstop=2.4)

elif s == '16':   # night blue: empty stage, single spotlight on the board
    B, S, O = board_scene(POS['g12_after'], sin=False)
    plight('SPOT', C, (0.0, 0.0, 3.0), '#cfe0ff', 220, r=0.3)
    cam = camera('CAM', C, (0.0, -4.2, 2.4), (0.0, 0.3, 1.2), lens=35)
    finish(cam, sun_col='#5a7aff', power=0.3, top='#0a1230', hor='#141e44', fill=0.25, focus=B, fstop=6)

elif s in ('17', '18', '19'):   # flashback: the 12-year-old grandmaster and his PC
    bedroom('KR', night=(s != '19'))
    desk('DSK', C, (-1.6, 0.2, 0), w=0.7, d=1.2); M = monitor('MON', C, (-1.7, 0.2, 0.78), face=-math.pi / 2, screen='#5a7a9a'); scope_view('SV', C, M)
    shelf = cube('SHELF', C, (0.4, 1.4, 1.2), (0.9, 0.3, 0.04), toon('SHF', '#6a4a34', '#33221a'))
    chessboard('DUSTY', C, (0.4, 1.4, 1.23), sq=0.06)
    for k in range(10): cube(f'DUST{k}', C, (0.1 + k * 0.07, 1.35 + (k % 3) * 0.05, 1.27), (0.03, 0.03, 0.005), flat('DST', '#cfc8b8'), outl=0)
    chair('CHR', C, (-0.8, 0.2, 0), face=-math.pi / 2 + 1.25)
    K = champion('KID', C, (-0.85, 0.2, 0.25), face=-math.pi / 2 + 1.25, kid=True)
    K['arms']['L'].rotation_euler = (-1.3, 0, 0.1); K['arms']['R'].rotation_euler = (-1.3, 0, -0.1)
    if s == '18':
        K['root'].rotation_euler = (0, 0, -0.2); certificate('CERT', C, (0.0, -0.35, 0.95), rot=(0, 0, -0.2), parent=K['root']); bpy.data.objects['KID_mouth'].scale = (2.2, 1, 1.4)
        K['arms']['L'].rotation_euler = (-2.2, 0, 0.4); K['arms']['R'].rotation_euler = (-2.2, 0, -0.4)
    if s == '19':
        for k in range(4):
            kid = champion(f'RUN{k}', C, (-1.6 + k * 0.45, 2.5 + 0.2 * k, 0.0), face=-math.pi / 2 + 0.3, kid=True)
            kid['arms']['L'].rotation_euler = (0.8, 0, 0); kid['arms']['R'].rotation_euler = (-0.8, 0, 0)
            chessboard(f'RB{k}', C, (0.12, -0.05, 0.8), sq=0.03); bpy.data.objects[f'RB{k}'].parent = kid['root']; bpy.data.objects[f'RB{k}'].rotation_euler = (math.pi / 2, 0, 0)
        cube('TRACK', C, (0, 2.8, 0.01), (8, 1.4, 0.02), toon('TRK', '#c8603a', '#7a3018'), outl=0)
    cam = camera('CAM', C, (0.9, -1.7, 1.2), (-0.9, 0.3, 1.0), lens=30)
    plight('KEY', C, (0.8, -1.0, 1.9), '#ffe2c0', 60, r=0.6); plight('MONGLOW', C, (-1.3, 0.2, 1.1), '#7ab0ff', 30, r=0.3)
    finish(cam, top='#1a2244' if s != '19' else '#9ac8f0', hor='#2a2a4a' if s != '19' else '#ffe0b0', power=0.8 if s != '19' else 2.2, fill=0.5 if s != '19' else 0.9, focus=bpy.data.objects['KID_skull'], fstop=4)

elif s in ('20', '21'):   # family kitchen: one coin jar; the little brother packs his board
    closed_room('KT', C, -2.4, 2.4, -2.6, 1.8, 2.6, toon('KTw', '#e8c89a', '#9a7a4a'), toon('KTf', '#a87a4a', '#5a3a1a'), toon('KTc', '#f4e4c4', '#a8987a'), window=(1.2, 1.5, 0.9, 0.8))
    cube('KTsky', C, (1.2, 4.0, 1.5), (6, 0.2, 6), flat('KTskym', '#ffcf8a'), outl=0)
    tbl = toon('TBL', '#8a5a34', '#4a2e1a'); cube('TABLE', C, (0, 0.6, 0.74), (1.4, 0.8, 0.06), tbl); [cube(f'TL{k}', C, (sx * 0.62, 0.6 + sy * 0.32, 0.37), (0.06, 0.06, 0.74), tbl) for k, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
    cube('JAR', C, (0, 0.6, 0.88), (0.16, 0.16, 0.22), toon('JARm', '#bfe0e8', '#6a9aa8'), outl=0.004); coin_stack('JC', C, (0, 0.6, 0.78), n=2)
    P1 = client('DAD', C, (-0.5, 1.2, 0.0), face=0.3, coat='#5a6a4a', coat_s='#2a3424'); P2 = client('MOM', C, (0.5, 1.2, 0.0), face=-0.3, coat='#a84a5a', coat_s='#5a1e2a')
    for n in ('DAD', 'MOM'): bpy.data.objects[n].location.z -= 0.25
    A = champion('JAV', C, (-0.8, -0.3, 0.0), face=0.6, kid=True); I = champion('ISL', C, (0.5, -0.4, 0.0), face=-0.6, kid=True)
    for n, hx, sh in (('ISL', '#3a5aa8', '#1a2a5a'),): [bpy.data.objects[n + p].data.materials.__setitem__(0, toon('ISLc', hx, sh)) for p in ('_torso', '_armL', '_armR')]
    if s == '20':
        chessboard('FLB', C, (-0.15, -0.35, 0.02), sq=0.07)
        cam = camera('CAM', C, (0.0, -2.3, 1.5), (0.0, 0.4, 0.8), lens=30)
    else:
        box = cube('BOX', C, (0.1, -0.35, 0.12), (0.36, 0.26, 0.22), toon('BOXm', '#c8a06a', '#7a5a2e'), outl=0.006)
        chessboard('FLB', C, (0.1, -0.35, 0.25), sq=0.035)
        for k in range(2): cube(f'ITR{k}', C, (0.85 + k * 0.15, -0.6, 0.12), (0.08, 0.08, 0.22), toon('TRO', '#f2c24a', '#9a6a14'), outl=0.004)
        bpy.data.objects['ISL_mouth'].scale = (1.0, 1, 0.4); I['head'].rotation_euler = (0.35, 0, 0)
        cam = camera('CAM', C, (1.0, -2.3, 1.05), (0.4, -0.35, 0.55), lens=38)
    plight('KEY', C, (1.0, -1.2, 2.0), '#ffcf9a', 90, r=0.8)
    finish(cam, top='#ffd8a0', hor='#ffb870', sun_col='#ffcf9a', power=2.0, fill=0.8, focus=bpy.data.objects['ISL_skull'], fstop=4)

elif s in ('22', '23', '24'):   # payoff: trophy + confetti / glowing rifle / the two brothers
    champ_stage('STG', C)
    gold = toon('TRO', '#f2c24a', '#9a6a14')
    if s == '22':
        S = champion('SIN', C, (0.0, 0.6, 0.3), face=0.0); sin_face(S, 'grin')
        S['arms']['L'].rotation_euler = (-3.0, 0, 0.2); S['arms']['R'].rotation_euler = (-3.0, 0, -0.2)
        cube('TRO1', C, (0, 0.6, 2.15), (0.2, 0.2, 0.3), gold, outl=0.006); cube('TRO2', C, (0, 0.6, 2.35), (0.36, 0.26, 0.18), gold, outl=0.006)
        rnd = random.Random(2)
        for k in range(60): cube(f'CF{k}', C, (rnd.uniform(-1.6, 1.6), rnd.uniform(-0.6, 1.2), rnd.uniform(0.9, 3.0)), (0.05, 0.005, 0.03), flat(f'CF{k % 4}', ('#ff4a5a', '#ffd23a', '#2fb58a', '#6ab0ff')[k % 4], 1.2), rot=(rnd.random() * 3, rnd.random() * 3, rnd.random() * 3), outl=0)
        cam = camera('CAM', C, (0.0, -2.4, 1.7), (0.0, 0.6, 1.75), lens=32); focus = bpy.data.objects['SIN_skull']
    elif s == '23':
        G = rifle('DL', C, (0, 0, 1.6), rot=(0.1, 0.0, 0.35), style='dragon', s=0.9)
        plight('GLOW', C, (0, -0.4, 1.8), '#ffd27a', 120, r=0.3)
        cam = camera('CAM', C, (0.2, -2.0, 1.7), (0, 0, 1.6), lens=40); focus = G
    else:
        S = champion('SIN', C, (-0.28, 0.4, 0.3), face=0.15); sin_face(S, 'grin')
        I = champion('ISL', C, (0.3, 0.35, 0.3), face=-0.15); bpy.data.objects['ISL_mouth'].scale = (2.0, 1, 1.2)
        [bpy.data.objects['ISL' + p].data.materials.__setitem__(0, toon('ISLc', '#3a5aa8', '#1a2a5a')) for p in ('_torso', '_armL', '_armR')]
        I['root'].scale = (0.94,) * 3; I['arms']['L'].rotation_euler = (-1.7, 0, -0.5); I['arms']['R'].rotation_euler = (-1.7, 0, 0.5)
        cam = camera('CAM', C, (0.0, -1.9, 1.75), (0.0, 0.4, 1.6), lens=40); focus = bpy.data.objects['SIN_skull']
    stage_lights()
    finish(cam, sun_col='#ffcf8a', power=2.4, top='#2a2440', hor='#5a3a30', fill=0.7, focus=focus, fstop=3)
