# #12 witch tax: characters + sets (blocky house style). Run inside Blender after brand/blk_helpers.py.
import bpy, math, os
from mathutils import Vector

def queen_witch(pre, c, loc=(0, 0, 0), face=0.0, lean=0.0, mood='smug', cloak_hex=None, hat_hex=None, hair_hex=None, mole=True):
    """Bratara, queen of the witches. Faces -Y. Fantasy-witch look (pointed hat, cloak), no ethnic coding."""
    skin = toon('W_skin', '#efc4a0', '#b07272')
    cloak = toon('W_cloak' + (cloak_hex or ''), cloak_hex or '#4a2a6a', '#24123a'); hatm = toon('W_hat' + (hat_hex or ''), hat_hex or '#3a2050', '#1a0c28')
    band = toon('W_band', '#ff9632', '#b0501a'); hair = toon('W_hair' + (hair_hex or ''), hair_hex or '#e8e2f0', '#2a1a14' if hair_hex else '#9a8ab4'); white = flat('W_white', '#ffffff'); pupil = flat('W_pupil', '#1a0c14')
    gold = flat('W_gold', '#ffd23a'); lip = toon('W_lip', '#9a3a4a', '#5a1a2a')
    root = piv(pre, c, loc, rot=(0, 0, face))
    body = piv(pre + '_body', c, (0, 0, 0), root, rot=(lean, 0, 0))
    cube(pre + '_robe', c, (0, 0, 0.75), (0.95, 0.6, 1.5), cloak, body)
    cube(pre + '_shoulders', c, (0, 0, 1.45), (1.15, 0.66, 0.22), cloak, body)
    cube(pre + '_collar', c, (0, -0.02, 1.58), (0.62, 0.5, 0.12), toon('W_collar', '#6a3a8a', '#341a4a'), body, outl=0.008)
    head = piv(pre + '_head', c, (0, -0.04, 1.62), body)
    hs = 0.72
    cube(pre + '_skull', c, (0, 0, hs / 2), (hs, hs * 0.9, hs), skin, head)
    fy = -hs * 0.45 - 0.006
    # eyes: narrowed, suspicious
    eh = 0.05 if mood in ('smug', 'furious') else (0.09 if mood == 'wink' else 0.12)
    for sx in (1, -1):
        if mood == 'wink' and sx == 1:
            cube(pre + f'_eyeW{sx}', c, (sx * 0.16, fy, hs * 0.57), (0.18, 0.014, 0.025), pupil, head, rot=(0, -0.15, 0), outl=0)   # closed eye
            cube(pre + f'_brow{sx}', c, (sx * 0.16, fy - 0.012, hs * 0.66), (0.22, 0.02, 0.05), hair, head, rot=(0, 0.25, 0), outl=0.004)
            continue
        cube(pre + f'_eyeW{sx}', c, (sx * 0.16, fy, hs * 0.58), (0.17, 0.012, eh), white, head, outl=0.004)
        cube(pre + f'_eyeP{sx}', c, (sx * 0.15, fy - 0.008, hs * 0.58), (0.07, 0.012, min(eh, 0.07)), pupil, head, outl=0)
        tilt = sx * (0.32 if mood == 'furious' else 0.18)
        cube(pre + f'_brow{sx}', c, (sx * 0.16, fy - 0.012, hs * 0.69), (0.22, 0.02, 0.05), hair, head, rot=(0, tilt, 0), outl=0.004)
    # long hooked nose
    cube(pre + '_nose', c, (0, fy - 0.07, hs * 0.44), (0.1, 0.16, 0.2), skin, head, rot=(-0.25, 0, 0), outl=0.006)
    cube(pre + '_nosetip', c, (0, fy - 0.15, hs * 0.34), (0.09, 0.07, 0.07), skin, head, outl=0.005)
    # smug smirk + one gold tooth + chin mole
    if mood == 'happy':
        cube(pre + '_mouth', c, (0, fy - 0.004, hs * 0.2), (0.3, 0.012, 0.11), flat('W_mouthin', '#5a1a24'), head, outl=0.004)
        cube(pre + '_teeth', c, (0, fy - 0.008, hs * 0.24), (0.24, 0.012, 0.035), white, head, outl=0)
        for sx in (1, -1): cube(pre + f'_cheek{sx}', c, (sx * 0.24, fy - 0.003, hs * 0.33), (0.1, 0.01, 0.06), flat('W_blush', '#f08a8a'), head, outl=0)
    else:
        cube(pre + '_mouth', c, (0.03, fy - 0.004, hs * 0.2), (0.24, 0.012, 0.035), lip, head, rot=(0, -0.18, 0), outl=0)
    cube(pre + '_tooth', c, (0.07, fy - 0.01, hs * 0.18), (0.04, 0.012, 0.035), gold, head, outl=0)
    if mole: cube(pre + '_mole', c, (-0.13, fy - 0.006, hs * 0.1), (0.035, 0.012, 0.035), toon('W_mole', '#5a2a2a', '#2a1010'), head, outl=0)
    # silver hair sticking out under the hat
    for sx in (1, -1):
        for k in range(3):
            cube(pre + f'_hair{sx}{k}', c, (sx * (hs / 2 + 0.04), 0.02 + k * 0.08, hs * 0.7 - k * 0.16), (0.1, 0.2, 0.22), hair, head, rot=(0, sx * 0.2, 0), outl=0.006)
    # blocky pointed hat with a bent tip
    hat = piv(pre + '_hat', c, (0, 0.02, hs * 0.95), head, rot=(0, 0.05, 0))
    cube(pre + '_brim', c, (0, 0, 0), (1.5, 1.35, 0.07), hatm, hat)
    cube(pre + '_hband', c, (0, 0, 0.1), (0.78, 0.72, 0.12), band, hat, outl=0.008)
    prev = hat; w = 0.74
    for k in range(6):
        seg = piv(pre + f'_hseg{k}', c, (0, 0, 0.16 if k == 0 else 0.2), prev, rot=(0.0, -0.06 * k if k > 2 else 0, 0))
        cube(pre + f'_hcone{k}', c, (0, 0, 0.1), (w, w * 0.92, 0.22), hatm, seg, outl=0.01)
        prev = seg; w *= 0.72
    # hands
    hands = {}
    for sx, sd in ((1, 'L'), (-1, 'R')):
        sh = piv(pre + f'_sh{sd}', c, (sx * 0.62, 0, 1.42), body)
        cube(pre + f'_arm{sd}', c, (0, 0, -0.32), (0.24, 0.24, 0.64), cloak, sh)
        cube(pre + f'_hand{sd}', c, (0, 0, -0.7), (0.2, 0.2, 0.18), skin, sh)
        hands[sd] = sh
    return dict(root=root, body=body, head=head, hands=hands)

def tax_man(pre, c, loc=(0, 0, 0), face=0.0, case=True):
    """Small grey tax officer with glasses and a giant red TAX stamp. Faces -Y."""
    suit = toon('T_suit', '#7a7f8a', '#3e4250'); skin = toon('T_skin', '#f2c8a4', '#b07a6a'); shirt = toon('T_shirt', '#f4f0e8', '#a8a0b8')
    tie = toon('T_tie', '#c03a3a', '#6a1a2a'); glass = flat('T_glass', '#1a1a24'); red = toon('T_red', '#e8332c', '#8e1c17'); wood = toon('T_wood', '#9a6232', '#5a3418')
    root = piv(pre, c, loc, rot=(0, 0, face))
    cube(pre + '_legs', c, (0, 0, 0.32), (0.4, 0.26, 0.64), suit, root)
    cube(pre + '_shoes', c, (0, -0.04, 0.04), (0.44, 0.34, 0.08), toon('T_shoe', '#2a2222', '#100a0a'), root)
    cube(pre + '_torso', c, (0, 0, 0.9), (0.52, 0.3, 0.56), suit, root)
    cube(pre + '_shirt', c, (0, -0.152, 0.98), (0.16, 0.01, 0.36), shirt, root, outl=0)
    cube(pre + '_tie', c, (0, -0.16, 0.95), (0.06, 0.01, 0.3), tie, root, outl=0)
    head = piv(pre + '_head', c, (0, 0, 1.18), root)
    cube(pre + '_skull', c, (0, 0, 0.19), (0.38, 0.36, 0.38), skin, head)
    cube(pre + '_hair', c, (0, 0.02, 0.4), (0.4, 0.38, 0.06), toon('T_hairc', '#3a2a22', '#1a0e0a'), head, outl=0.006)
    for sx in (1, -1):
        cube(pre + f'_lens{sx}', c, (sx * 0.09, -0.185, 0.22), (0.12, 0.01, 0.09), glass, head, outl=0)
        cube(pre + f'_eye{sx}', c, (sx * 0.09, -0.19, 0.22), (0.05, 0.01, 0.05), flat('T_eyew', '#ffffff'), head, outl=0)
    cube(pre + '_bridge', c, (0, -0.19, 0.23), (0.07, 0.01, 0.02), glass, head, outl=0)
    cube(pre + '_mouth', c, (0, -0.186, 0.09), (0.14, 0.01, 0.03), flat('W_pupil', '#1a0c14'), head, outl=0)
    cube(pre + '_smileL', c, (0.08, -0.186, 0.11), (0.03, 0.01, 0.04), flat('W_pupil', '#1a0c14'), head, outl=0)
    cube(pre + '_smileR', c, (-0.08, -0.186, 0.11), (0.03, 0.01, 0.04), flat('W_pupil', '#1a0c14'), head, outl=0)
    arms = {}
    for sx, sd in ((1, 'L'), (-1, 'R')):
        sh = piv(pre + f'_sh{sd}', c, (sx * 0.34, 0, 1.12), root)
        cube(pre + f'_arm{sd}', c, (0, 0, -0.24), (0.15, 0.15, 0.48), suit, sh)
        cube(pre + f'_hand{sd}', c, (0, 0, -0.52), (0.13, 0.13, 0.12), skin, sh)
        arms[sd] = sh
    # giant stamp in the right hand (handle + red rubber block)
    st = piv(pre + '_stamp', c, (0, 0, -0.6), arms['R'])
    cube(pre + '_st_handle', c, (0, 0, 0.0), (0.09, 0.09, 0.3), wood, st)
    cube(pre + '_st_knob', c, (0, 0, 0.17), (0.16, 0.16, 0.1), wood, st)
    cube(pre + '_st_block', c, (0, 0, -0.2), (0.5, 0.36, 0.14), red, st)
    if case: cube(pre + '_briefcase', c, (0, 0, -0.12), (0.34, 0.1, 0.26), toon('T_case', '#5a3a22', '#2a1a10'), arms['L'], rot=(0, 0, 0))
    return dict(root=root, head=head, arms=arms, stamp=st)

def witch_hut_door(pre, c, loc=(0, 0, 0)):
    """Hut front: log wall, open wooden door with a fresh red TAX stamp, warm doorway glow."""
    log = toon('H_log', '#8a5a34', '#4a2a1a'); log2 = toon('H_log2', '#7a4c2a', '#3e2214'); door = toon('H_door', '#a86c3a', '#5e3418')
    frame = toon('H_frame', '#5e3a20', '#2e1a0e'); glow = flat('H_glow', '#ffb54a', 1.0); red = flat('H_stamp', '#e8332c')
    root = piv(pre, c, loc)
    for i in range(12):   # horizontal logs left and right of the doorway
        for sx in (1, -1):
            cube(pre + f'_log{sx}{i}', c, (sx * 2.1, 0.15, 0.17 + i * 0.34), (2.6, 0.34, 0.32), log if i % 2 else log2, root, outl=0.014)
    cube(pre + '_lintel', c, (0, 0.12, 4.15), (2.0, 0.44, 0.34), frame, root)   # tall witch door: the hat fits
    for sx in (1, -1): cube(pre + f'_post{sx}', c, (sx * 0.86, 0.1, 2.0), (0.22, 0.46, 4.0), frame, root)
    # a real room behind the doorway: back wall, side walls, ceiling, shelves, warm lamp (no sky visible through the door)
    roomw = toon('H_room', '#8a5a34', '#4a2a1a')
    cube(pre + '_rback', c, (0, 3.2, 2.2), (3.2, 0.12, 4.4), roomw, root, outl=0)
    for sx in (1, -1): cube(pre + f'_rside{sx}', c, (sx * 1.6, 1.8, 2.2), (0.12, 2.8, 4.4), roomw, root, outl=0)
    cube(pre + '_rceil', c, (0, 1.8, 4.35), (3.2, 2.8, 0.12), toon('H_ceil', '#5e3a20', '#2e1a0e'), root, outl=0)
    for row in range(2):
        cube(pre + f'_rshelf{row}', c, (0.6, 3.0, 1.8 + row * 0.8), (1.6, 0.3, 0.07), toon('I_shelf', '#9a6232', '#5a3418'), root, outl=0.008)
        for j in range(4): cube(pre + f'_rjar{row}{j}', c, (0.05 + j * 0.36, 2.98, 1.97 + row * 0.8), (0.2, 0.2, 0.3), toon(f'I_jar{(j + row) % 5}', ('#6fbf73', '#bf6fbf', '#e8c44a', '#6fa8d8', '#e8743a')[(j + row) % 5], '#3a2a4a'), root, outl=0.006)
    cube(pre + '_rlamp', c, (-0.7, 2.9, 2.4), (0.22, 0.22, 0.3), glow, root, outl=0.006)
    if STYLE == 'lit':
        ld = bpy.data.lights.new(pre + '_roomlight', 'POINT'); ld.energy = 180; ld.color = srgb('#ffb060'); ld.shadow_soft_size = 0.4
        lo = bpy.data.objects.new(pre + '_roomlight', ld); c.objects.link(lo); lo.location = (loc[0] - 0.3, loc[1] + 2.2, loc[2] + 2.8)
    cube(pre + '_floorin', c, (0, 0.8, 0.02), (1.5, 1.4, 0.04), toon('H_floor', '#6a4228', '#3a2214'), root, outl=0)
    # door swung open toward the camera on the left hinge
    dh = piv(pre + '_hinge', c, (-0.74, -0.1, 0), root, rot=(0, 0, 1.55))   # opened inward: the stamp goes on the wall where the camera sees it
    for k in range(5): cube(pre + f'_plank{k}', c, (0.15 + k * 0.3, 0, 1.95), (0.28, 0.1, 3.9), door, dh, outl=0.01)
    cube(pre + '_brace', c, (0.75, -0.06, 1.45), (1.4, 0.04, 0.14), frame, dh, rot=(0, 0.9, 0), outl=0.008)
    # tax notice nailed to the wall left of the doorway: cream paper, red rubber-stamped TAX, one nail
    note = piv(pre + '_notice', c, (-1.33, -0.05, 2.0), root, rot=(0, 0.12, 0))
    cube(pre + '_paper', c, (0, 0, 0), (0.62, 0.012, 0.78), toon('H_paper', '#f6ead0', '#c8b48a'), note, outl=0.006)
    cube(pre + '_paperline1', c, (0, -0.008, 0.27), (0.44, 0.004, 0.035), flat('H_ink', '#5a4a3a'), note, outl=0)
    cube(pre + '_paperline2', c, (-0.05, -0.008, 0.19), (0.34, 0.004, 0.03), flat('H_ink', '#5a4a3a'), note, outl=0)
    text(pre + '_TAX', c, 'TAX', (0, -0.012, -0.04), 0.3, red, note, rot=(math.pi / 2, -0.12, 0), extrude=0.002, font=os.path.join(REPO, 'brand/fonts/InterDisplay-Black.otf'))
    cube(pre + '_underline', c, (0, -0.011, -0.2), (0.46, 0.004, 0.04), red, note, rot=(0, -0.12, 0), outl=0)
    cube(pre + '_nail', c, (0, -0.02, 0.33), (0.05, 0.03, 0.05), toon('H_nail', '#9aa0a8', '#4a5058'), note, outl=0.004)
    # thatched roof overhang framing the doorway
    straw = toon('H_thatch', '#d9a64a', '#8a5e24'); straw2 = toon('H_thatch2', '#c8913a', '#7a4e1c')
    for sx in (1, -1):
        for k in range(4):
            cube(pre + f'_roof{sx}{k}', c, (sx * (0.9 + k * 0.05), -0.2 - k * 0.0, 5.1 - k * 0.12), (2.4, 2.2 - k * 0.1, 0.32), straw if k % 2 else straw2, root, rot=(0, sx * 0.55, 0), outl=0.016)
    for k in range(9):
        cube(pre + f'_fringe{k}', c, (-2.2 + k * 0.55, -1.25, 4.45 + 0.25 * (1 - abs(k - 4) / 4)), (0.42, 0.24, 0.38), straw2 if k % 2 else straw, root, rot=(0.25, 0, 0), outl=0.012)
    # ground, path, broom, a lantern
    cube(pre + '_ground', c, (0, -3, -0.05), (30, 14, 0.1), toon('H_ground', '#7a8a3a', '#3e4a1e'), root, outl=0)
    cube(pre + '_path', c, (0, -2.0, 0.005), (1.5, 4.0, 0.02), toon('H_path', '#c8a070', '#8a6040'), root, outl=0)
    br = piv(pre + '_broom', c, (1.25, -0.25, 0), root, rot=(0.1, -0.15, 0))
    cube(pre + '_broomstick', c, (0, 0, 1.0), (0.06, 0.06, 1.9), toon('H_stick', '#9a6a3a', '#5a3a1a'), br, outl=0.006)
    cube(pre + '_broomhead', c, (0, 0, 0.18), (0.36, 0.2, 0.36), toon('H_straw', '#e9c46a', '#a9863a'), br, outl=0.008)
    cube(pre + '_lantern', c, (1.3, -0.12, 2.6), (0.2, 0.2, 0.28), flat('H_lamp', '#ffd27a', 1.0), root, outl=0.008)
    return root

# ---------------- shots 3-5 additions
def client(pre, c, loc=(0, 0, 0), face=0.0, coat='#3a6a8a', coat_s='#1e3a54', legs_hex=None):
    """Generic blocky client (sits or stands). Faces -Y."""
    suit = toon(pre + '_coat', coat, coat_s); skin = toon('C_skin', '#f0c09a', '#a8706a')
    root = piv(pre, c, loc, rot=(0, 0, face))
    legc = toon(pre + '_legs', coat, coat_s) if legs_hex is None else toon(pre + '_legsx', legs_hex, '#14141a')
    for sx in (1, -1):   # every character stands on two legs (bible QC #3: no floating bodies)
        cube(pre + f'_leg{sx}', c, (sx * 0.12, 0, 0.32), (0.2, 0.26, 0.64), legc, root)
        cube(pre + f'_shoe{sx}', c, (sx * 0.12, -0.04, 0.04), (0.22, 0.34, 0.08), toon('T_shoe', '#2a2222', '#100a0a'), root)
    cube(pre + '_torso', c, (0, 0, 0.9), (0.56, 0.32, 0.6), suit, root)
    head = piv(pre + '_head', c, (0, 0, 1.2), root)
    cube(pre + '_skull', c, (0, 0, 0.2), (0.42, 0.4, 0.42), skin, head)
    cube(pre + '_hair', c, (0, 0.03, 0.43), (0.44, 0.42, 0.08), toon('C_hair', '#c8843a', '#7a4a1a'), head, outl=0.006)
    cube(pre + '_hairback', c, (0, 0.2, 0.28), (0.44, 0.06, 0.32), toon('C_hair', '#c8843a', '#7a4a1a'), head, outl=0.006)   # back of the head reads as hair, not a blank face
    for sx in (1, -1): cube(pre + f'_ear{sx}', c, (sx * 0.22, 0.02, 0.2), (0.04, 0.1, 0.12), skin, head, outl=0.004)
    for sx in (1, -1):
        cube(pre + f'_eyeW{sx}', c, (sx * 0.1, -0.205, 0.23), (0.11, 0.01, 0.12), flat('W_white', '#ffffff'), head, outl=0.003)
        cube(pre + f'_eyeP{sx}', c, (sx * 0.1, -0.212, 0.22), (0.05, 0.01, 0.06), flat('W_pupil', '#1a0c14'), head, outl=0)
    cube(pre + '_mouth', c, (0, -0.208, 0.09), (0.09, 0.01, 0.06), flat('W_pupil', '#1a0c14'), head, outl=0)
    arms = {}
    for sx, sd in ((1, 'L'), (-1, 'R')):
        sh = piv(pre + f'_sh{sd}', c, (sx * 0.36, 0, 1.14), root)
        cube(pre + f'_arm{sd}', c, (0, 0, -0.25), (0.16, 0.16, 0.5), suit, sh); cube(pre + f'_hand{sd}', c, (0, 0, -0.54), (0.14, 0.14, 0.12), skin, sh)
        arms[sd] = sh
    return dict(root=root, head=head, arms=arms)

def hut_interior(pre, c):
    """Cozy witch hut: plank walls, shelves of jars, hanging herbs, round table, candles."""
    wall = toon('I_wall', '#7a4a2a', '#3e2214'); wall2 = toon('I_wall2', '#6a3e22', '#341c0e'); floor = toon('I_floor', '#5a3a22', '#2e1a0e')
    root = piv(pre, c)
    for k in range(14): cube(pre + f'_back{k}', c, (-3.25 + k * 0.5, 1.6, 2.0), (0.48, 0.12, 4.0), wall if k % 2 else wall2, root, outl=0.01)
    cube(pre + '_floor', c, (0, -1, -0.03), (8, 6, 0.06), floor, root, outl=0)
    cube(pre + '_ceiling', c, (0, -1, 4.6), (9, 7, 0.12), toon('H_ceil', '#5e3a20', '#2e1a0e'), root, outl=0)   # closed room: no sky above the walls
    for sx in (1, -1): cube(pre + f'_sidewall{sx}', c, (sx * 3.6, -1, 2.3), (0.12, 7, 4.6), wall2, root, outl=0)
    for k in range(4): cube(pre + f'_beam{k}', c, (-2.4 + k * 1.6, -1, 4.45), (0.22, 7, 0.22), toon('I_beam', '#4a2c18', '#24140a'), root, outl=0.01)
    shelf = toon('I_shelf', '#9a6232', '#5a3418')
    jars = [('#6fbf73', '#2e6a32'), ('#bf6fbf', '#6a2e6a'), ('#e8c44a', '#8a6a1a'), ('#6fa8d8', '#2e5a8a'), ('#e8743a', '#8a3a1a')]
    for row in range(2):
        z = 2.2 + row * 0.75; cube(pre + f'_shelf{row}', c, (1.6, 1.45, z), (2.2, 0.3, 0.08), shelf, root, outl=0.01)
        for j in range(6):
            b, s = jars[(j + row) % 5]; h = 0.28 + 0.08 * ((j * 7 + row) % 3)
            cube(pre + f'_jar{row}{j}', c, (0.75 + j * 0.34, 1.42, z + 0.04 + h / 2), (0.22, 0.22, h), toon(f'I_jar{(j + row) % 5}', b, s), root, outl=0.008)
    herb = toon('I_herb', '#7a9a3a', '#3e5a1a')
    for k in range(5):
        cube(pre + f'_herb{k}', c, (-2.2 + k * 0.32, 1.3, 3.2 - 0.06 * (k % 2)), (0.16, 0.16, 0.5), herb, root, rot=(0, 0.1 * (k - 2), 0), outl=0.008)
    # round-ish table (octagon of blocks) with a purple cloth
    cloth = toon('I_cloth', '#6a2a7a', '#341040')
    cube(pre + '_tabletop', c, (0, 0, 0.95), (1.7, 1.2, 0.12), cloth, root, outl=0.014)
    cube(pre + '_tablecloth', c, (0, -0.01, 0.62), (1.6, 1.1, 0.62), cloth, root, outl=0.012)
    for sx in (1, -1):
        cube(pre + f'_candle{sx}', c, (sx * 0.68, 0.32, 1.13), (0.08, 0.08, 0.26), toon('I_wax', '#f4eadc', '#b8a890'), root, outl=0.005)
        cube(pre + f'_flame{sx}', c, (sx * 0.68, 0.32, 1.32), (0.06, 0.06, 0.1), flat('I_flame', '#ffd04a', 1.0), root, outl=0)
    return root

def crystal_ball(pre, c, loc, parent=None, r=0.22):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r); me = bpy.data.meshes.new(pre); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(pre, me); c.objects.link(o); me.materials.append(toon('I_ball', '#a8e0f0', '#5a8ab8')); o.location = loc; o.parent = parent; outline(o, 0.01)
    cube(pre + '_stand', c, (loc[0], loc[1], loc[2] - r - 0.04), (0.26, 0.26, 0.1), toon('I_stand', '#c89a3a', '#7a5a1a'), parent)
    return o

def tarot(pre, c, loc, rot, parent=None, face_up=True):
    o = cube(pre, c, loc, (0.16, 0.24, 0.012), toon('I_card', '#f4ead0', '#c8b48a') if face_up else toon('I_cardback', '#3a2a7a', '#1a1040'), parent, rot=rot, outl=0.004)
    if face_up: cube(pre + '_sym', c, (0, 0, 0.007), (0.07, 0.1, 0.003), flat('I_cardsym', '#c03a3a'), o, outl=0)
    return o

def money(pre, c, loc, rot, parent=None):
    o = cube(pre, c, loc, (0.34, 0.16, 0.01), toon('I_bill', '#9fd08a', '#4e8a4a'), parent, rot=rot, outl=0.004)
    text(pre + '_7', c, '$7', (0, 0, 0.008), 0.09, flat('I_billink', '#1e4a24'), o, rot=(0, 0, 0), extrude=0.001, font=os.path.join(REPO, 'brand/fonts/InterDisplay-Black.otf'))
    return o


# ---------------- Danube batch (shots 6-9): rich outdoor world
def blk_tree(pre, c, loc, s=1.0, hue=0):
    trunk = toon('E_trunk', '#7a4e2a', '#3e2414'); leaves = (toon('E_leaf0', '#5f9a3a', '#2e5418'), toon('E_leaf1', '#7aae42', '#3e6020'), toon('E_leaf2', '#4e8a34', '#22481a'))[hue % 3]
    r = piv(pre, c, loc); r.scale = (s, s, s)
    cube(pre + '_trunk', c, (0, 0, 0.9), (0.32, 0.32, 1.8), trunk, r, outl=0.012)
    for k, (x, y, z, w) in enumerate(((0, 0, 2.2, 1.6), (0.45, 0.2, 2.6, 1.1), (-0.4, -0.15, 2.7, 1.0), (0, 0, 3.2, 0.9))):
        cube(pre + f'_leaf{k}', c, (x, y, z), (w, w, w * 0.8), leaves, r, outl=0.014)
    return r

def grass_field(pre, c, x0, x1, y0, y1, n=220, seed=3):
    import random; random.seed(seed); g1 = toon('E_grass1', '#7aae42', '#3e6020'); g2 = toon('E_grass2', '#9ac454', '#4e7a2a')
    for i in range(n):
        h = random.uniform(0.12, 0.32); cube(f'{pre}{i}', c, (random.uniform(x0, x1), random.uniform(y0, y1), h / 2), (0.06, 0.06, h), g1 if i % 2 else g2, rot=(random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), random.uniform(0, 3)), outl=0)

def danube_world(pre, c, river_y=6.0):
    """Riverbank at sunset: grass bank, wide river, far bank with hills and a tiny parliament silhouette, trees, rocks."""
    root = piv(pre, c)
    cube(pre + '_bank', c, (0, river_y - 9, -0.1), (60, 18, 0.2), toon('E_bank', '#7aa040', '#3e5a20'), root, outl=0)
    cube(pre + '_mud', c, (0, river_y - 0.4, -0.08), (60, 1.2, 0.18), toon('E_mud', '#9a7a4a', '#5a4428'), root, outl=0)
    water = toon('E_water', '#3a7ab8', '#1e4a7a')
    cube(pre + '_river', c, (0, river_y + 6, -0.25), (80, 12, 0.1), water, root, outl=0)
    if STYLE == 'lit':
        m = bpy.data.materials['E_water']; b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Roughness'].default_value = 0.08
    cube(pre + '_farbank', c, (0, river_y + 13.5, 0.2), (80, 3, 0.8), toon('E_far', '#6a8a3a', '#34481e'), root, outl=0)
    cube(pre + '_farland', c, (0, river_y + 115, 0.27), (600, 200, 0.6), toon('E_farland', '#7a9a4a', '#4a6430'), root, outl=0)   # land all the way to the horizon
    cube(pre + '_nearland', c, (0, river_y - 110, -0.13), (600, 200, 0.2), toon('E_bank', '#7aa040', '#3e5a20'), root, outl=0)
    cube(pre + '_riverlong', c, (0, river_y + 6, -0.26), (600, 12, 0.1), toon('E_water', '#3a7ab8', '#1e4a7a'), root, outl=0)
    for i in range(14):   # distant tree line (lighter = farther, fakes haze)
        cube(pre + f'_far_tl{i}', c, (-70 + i * 11, river_y + 40, 2.0), (9, 3, 4.0), toon('E_treeline', '#9ab47a', '#6a8a5a'), root, outl=0)
    import random; random.seed(7)
    for i in range(9):
        w = random.uniform(8, 14); h = random.uniform(2, 5)
        cube(pre + f'_hill{i}', c, (-40 + i * 10, river_y + 22 + random.uniform(-2, 2), h / 2 + 0.3), (w, 6, h), toon('E_hill', '#8aa860', '#5a7a44'), root, outl=0.02)
    big_palace(pre + '_parl', c, (6, river_y + 34, 0.2), root)          # the colossal parliament dominates the far bank (creator: heaviest building in the world)
    for i, (x, y, s, h) in enumerate(((-6, river_y - 3, 1.3, 0), (6.5, river_y - 4, 1.1, 1), (-9, river_y + 14, 1.6, 2), (14, river_y + 14, 1.4, 1), (-14, river_y - 6, 1.5, 2))):
        blk_tree(pre + f'_tree{i}', c, (x, y, 0), s, h)
    rock = toon('E_rock', '#9a9aa4', '#5a5a68')
    for i, (x, y, w) in enumerate(((-2.5, river_y - 0.6, 0.5), (3.2, river_y - 0.5, 0.35), (1.0, river_y - 0.9, 0.25))): cube(pre + f'_rock{i}', c, (x, y, w / 3), (w, w * 0.8, w * 0.6), rock, root, outl=0.01)
    return root

def mandrake(pre, c, loc, rot=(0, 0, 0), s=1.0):
    """Mandrake root with a tiny screaming face + leafy top."""
    root_m = toon('E_mroot', '#c8a070', '#7a5a3a'); leaf = toon('E_mleaf', '#5f9a3a', '#2e5418'); blackm = flat('W_pupil', '#1a0c14')
    r = piv(pre, c, loc, rot=rot); r.scale = (s, s, s)
    cube(pre + '_body', c, (0, 0, 0), (0.32, 0.28, 0.5), root_m, r)
    for sx in (1, -1):
        cube(pre + f'_arm{sx}', c, (sx * 0.24, 0, 0.02), (0.18, 0.08, 0.08), root_m, r, rot=(0, sx * 0.6, 0), outl=0.006)
        cube(pre + f'_leg{sx}', c, (sx * 0.08, 0, -0.34), (0.08, 0.08, 0.22), root_m, r, rot=(0, sx * 0.25, 0), outl=0.006)
        cube(pre + f'_eye{sx}', c, (sx * 0.07, -0.145, 0.1), (0.05, 0.01, 0.05), blackm, r, outl=0)
    cube(pre + '_mouth', c, (0, -0.145, -0.04), (0.08, 0.01, 0.1), blackm, r, outl=0)
    for k in range(4): cube(pre + f'_leaf{k}', c, (0, 0, 0.32 + k * 0.02), (0.06, 0.06, 0.36), leaf, r, rot=(0.45 * math.cos(k * 1.6), 0.45 * math.sin(k * 1.6), 0), outl=0.006)
    return r


# ---------------- shots 10-15
def cauldron(pre, c, loc, bubble=True):
    iron = toon('X_iron', '#3a3a44', '#16161e'); goo = flat('X_goo', '#9a4aff', 1.6)
    r = piv(pre, c, loc)
    cube(pre + '_pot', c, (0, 0, 0.42), (1.0, 1.0, 0.7), iron, r, outl=0.014)
    cube(pre + '_rim', c, (0, 0, 0.8), (1.12, 1.12, 0.1), iron, r, outl=0.012)
    cube(pre + '_goo', c, (0, 0, 0.83), (0.9, 0.9, 0.04), goo, r, outl=0)
    for sx in (1, -1):
        for sy in (1, -1): cube(pre + f'_leg{sx}{sy}', c, (sx * 0.35, sy * 0.35, 0.05), (0.14, 0.14, 0.12), iron, r, outl=0.008)
    if bubble:
        for k, (x, y, z, s) in enumerate(((0.1, -0.1, 1.05, 0.22), (-0.2, 0.15, 1.0, 0.14), (0.25, 0.2, 0.95, 0.1))): cube(pre + f'_bub{k}', c, (x, y, z), (s, s, s), goo, r, outl=0.006)
    if STYLE == 'lit':
        ld = bpy.data.lights.new(pre + '_glow', 'POINT'); ld.energy = 120; ld.color = srgb('#b06aff'); lo = bpy.data.objects.new(pre + '_glow', ld); c.objects.link(lo); lo.location = (loc[0], loc[1], loc[2] + 1.3)
    return r

def jar(pre, c, loc, kind):
    """Ingredient jar, no text: 'poop' = brown swirl inside, 'dog' = a cartoon bone with x-x eyes sticker."""
    glass = toon('X_glass', '#cfe8ef', '#7aa0b0'); lid = toon('X_lid', '#8a5a2a', '#4a2a10')
    r = piv(pre, c, loc)
    cube(pre + '_glass', c, (0, 0, 0.22), (0.34, 0.34, 0.44), glass, r, outl=0.008)
    cube(pre + '_lid', c, (0, 0, 0.47), (0.38, 0.38, 0.07), lid, r, outl=0.006)
    if kind == 'poop':   # lid off, the swirl piles up out of the jar so it reads from any angle
        br = toon('X_poop', '#7a4a22', '#3e220e')
        for k, w in enumerate((0.3, 0.24, 0.17, 0.1)): cube(pre + f'_swirl{k}', c, (0, 0, 0.5 + k * 0.08), (w, w, 0.08), br, r, outl=0.005)
        bpy.data.objects[pre + '_lid'].location = (0.32, -0.05, 0.04); bpy.data.objects[pre + '_lid'].rotation_euler = (0, 0.3, 0)
    else:
        bone = toon('X_bone', '#f4eedc', '#b8ae98')
        cube(pre + '_bone', c, (0, 0, 0.62), (0.06, 0.06, 0.34), bone, r, rot=(0, 0.35, 0), outl=0.005)   # a bone sticks out of the open jar
        for sz in (1, -1): cube(pre + f'_knob{sz}', c, (0.06 * sz, 0, 0.62 + 0.16 * sz), (0.11, 0.08, 0.08), bone, r, rot=(0, 0.35, 0), outl=0.005)
        bpy.data.objects[pre + '_lid'].location = (-0.32, -0.05, 0.04); bpy.data.objects[pre + '_lid'].rotation_euler = (0, -0.3, 0)
        for sx in (1, -1):   # x-x eyes sticker
            for d in (1, -1): cube(pre + f'_x{sx}{d}', c, (sx * 0.07, -0.175, 0.36), (0.07, 0.004, 0.015), flat('W_pupil', '#1a0c14'), r, rot=(0, d * 0.785, 0), outl=0)
    return r

def official(pre, c, loc, face=0.0, sweat=False, coat='#4a4e5a', coat_s='#22242e', tie='#c03a3a', tie_s='#6a1a2a'):
    o = client(pre, c, loc, face, coat=coat, coat_s=coat_s)
    cube(pre + '_tie', c, (0, -0.165, 0.95), (0.07, 0.01, 0.3), toon('T_tie' + tie, tie, tie_s), o['root'], outl=0)
    if sweat: cube(pre + '_sweat', c, (0.17, -0.2, 0.36), (0.04, 0.01, 0.07), flat('X_sweat', '#8fd0ff'), o['head'], outl=0)
    return o

def referee(pre, c, loc, face=0.0, puff=False):
    o = client(pre, c, loc, face, coat='#1e1e24', coat_s='#0a0a10', legs_hex='#efc6a0')
    for sx in (1, -1):
        cube(pre + f'_shorts{sx}', c, (sx * 0.12, 0, 0.55), (0.22, 0.28, 0.2), toon('X_shorts', '#16161c', '#08080c'), o['root'])
        cube(pre + f'_sock{sx}', c, (sx * 0.12, 0, 0.18), (0.21, 0.27, 0.22), toon('X_sock', '#16161c', '#08080c'), o['root'])
    whistle = toon('X_whistle', '#c8ccd4', '#6a707a')
    cube(pre + '_whistle', c, (0, -0.24, 0.08), (0.08, 0.1, 0.05), whistle, o['head'], outl=0.004)
    cube(pre + '_collar', c, (0, -0.16, 1.12), (0.3, 0.02, 0.06), flat('X_white', '#f4f4f0'), o['root'], outl=0)
    if puff:
        for sx in (1, -1): cube(pre + f'_cheek{sx}', c, (sx * 0.14, -0.2, 0.1), (0.12, 0.06, 0.12), toon('X_cheek', '#ff9a8a', '#c06050'), o['head'], outl=0.004)
    return o

def stadium(pre, c):
    """Closed generic football stadium: striped pitch, both goals, stands with crowd on ALL four sides,
    corner floodlights, so every camera angle sees stadium (bible: no empty world). No real club/league marks."""
    import random; random.seed(11)
    root = piv(pre, c)
    PX, PY0, PY1 = 34, -30, 18          # pitch half-width (x) and y extent; the action happens near y 0..12
    for k in range(int((PY1 - PY0) / 2)):
        cube(pre + f'_stripe{k}', c, (0, PY0 + 1 + k * 2.0, -0.05), (2 * PX + 4, 2.0, 0.1), toon('Z_pitch' + str(k % 2), ('#4a9a3a', '#5aae44')[k % 2], ('#2a5a1e', '#34682a')[k % 2]), root, outl=0)
    white = flat('Z_line', '#f4f4f0'); goalm = toon('Z_goal', '#f4f4f0', '#a8a8b0')
    cube(pre + '_box', c, (0, 9.0, 0.005), (8, 0.1, 0.02), white, root, outl=0)
    cube(pre + '_spot', c, (0, 6.0, 0.006), (0.3, 0.3, 0.02), white, root, outl=0)
    cube(pre + '_half', c, (0, -6.0, 0.005), (2 * PX, 0.12, 0.02), white, root, outl=0)
    for gy in (12.0, -24.0):            # a goal at each end
        for sx in (1, -1): cube(pre + f'_post{gy}{sx}', c, (sx * 3.6, gy, 1.2), (0.15, 0.15, 2.4), goalm, root, outl=0.01)
        cube(pre + f'_bar{gy}', c, (0, gy, 2.4), (7.4, 0.15, 0.15), goalm, root, outl=0.01)
    crowd = ['#d63a3a', '#f4c430', '#3a6ad6', '#f4f4f0', '#2a2a30', '#e87a2a']
    tier = toon('Z_tier', '#6a6e78', '#3a3e48'); roof = toon('Z_roof', '#8a8e98', '#4a4e58')
    fans = [toon('Z_fan' + str(i), crowd[i], '#2a2a34') for i in range(6)]
    cy = (PY0 + PY1) / 2
    # four stands; each one built in its own frame: runs along local x, rises toward local +y
    sides = [((0, PY1 - 1, 0), 0.0, 2 * PX + 12), ((0, PY0 - 1, 0), math.pi, 2 * PX + 12),
             ((PX + 2, cy, 0), -math.pi / 2, PY1 - PY0 + 4), ((-PX - 2, cy, 0), math.pi / 2, PY1 - PY0 + 4)]
    for si, (loc, rz, L) in enumerate(sides):
        st = piv(pre + f'_stand{si}', c, loc, root, (0, 0, rz))
        for row in range(6):
            cube(pre + f'_tier{si}_{row}', c, (0, row * 1.2, 0.6 + row * 0.9), (L, 1.2, 1.2), tier, st, outl=0)
            cube(pre + f'_riser{si}_{row}', c, (0, row * 1.2 + 0.3, (0.6 + row * 0.9) / 2), (L, 0.6, 0.6 + row * 0.9), tier, st, outl=0)
            n = int(L / 1.15)
            for i in range(n):
                if random.random() < 0.12: continue            # a few empty seats read as real
                cube(pre + f'_fan{si}_{row}_{i}', c, (-L / 2 + 0.6 + i * 1.15 + random.uniform(-0.2, 0.2), row * 1.2 - 0.2, 1.5 + row * 0.9),
                     (0.45, 0.4, 0.55), fans[(i + row + si) % 6], st, outl=0)
        cube(pre + f'_back{si}', c, (0, 7.6, 4.0), (L, 0.6, 8.0), roof, st, outl=0)          # back wall: closes the bowl
        cube(pre + f'_roof{si}', c, (0, 4.5, 8.2), (L, 7.0, 0.3), roof, st, outl=0)
    for sx in (1, -1):                  # corner floodlight towers
        for yy in (PY0 - 4, PY1 + 3):
            cube(pre + f'_mast{sx}{yy}', c, (sx * (PX + 6), yy, 8), (0.5, 0.5, 16), roof, root, outl=0.01)
            cube(pre + f'_lamp{sx}{yy}', c, (sx * (PX + 6), yy, 16.4), (2.4, 0.5, 1.4), flat('Z_lamp', '#fffbe8'), root, outl=0.01)
    return root


# ---------------- Night batch (shots 16-21): pivot to night blue, purple suits, flashback jail
def plight(name, c, loc, hexc, power, r=0.2):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = power; ld.color = srgb(hexc); ld.shadow_soft_size = r
    o = bpy.data.objects.new(name, ld); c.objects.link(o); o.location = loc; return o

def closed_room(pre, c, x0, x1, y0, y1, h, wall, floor, ceil, window=None):
    """Box room closed on ALL sides (bible: every angle sees a real space). window=(x, z, w, h) is cut into the back wall (y1)."""
    root = piv(pre, c); t = 0.2; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cube(pre + '_floor', c, (cx, cy, -0.03), (x1 - x0, y1 - y0, 0.06), floor, root, outl=0)
    cube(pre + '_ceil', c, (cx, cy, h), (x1 - x0, y1 - y0, 0.12), ceil, root, outl=0)
    for sx, x in ((1, x1), (-1, x0)): cube(pre + f'_side{sx}', c, (x, cy, h / 2), (t, y1 - y0, h), wall, root, outl=0)
    cube(pre + '_front', c, (cx, y0, h / 2), (x1 - x0, t, h), wall, root, outl=0)
    if window is None:
        cube(pre + '_back', c, (cx, y1, h / 2), (x1 - x0, t, h), wall, root, outl=0); return root
    wx, wz, ww, wh = window; a, b, lo, hi = wx - ww / 2, wx + ww / 2, wz - wh / 2, wz + wh / 2
    cube(pre + '_backL', c, ((x0 + a) / 2, y1, h / 2), (a - x0, t, h), wall, root, outl=0)
    cube(pre + '_backR', c, ((b + x1) / 2, y1, h / 2), (x1 - b, t, h), wall, root, outl=0)
    cube(pre + '_backB', c, (wx, y1, lo / 2), (ww, t, lo), wall, root, outl=0)
    cube(pre + '_backT', c, (wx, y1, (hi + h) / 2), (ww, t, h - hi), wall, root, outl=0)
    fr = toon('N_frame', '#d8d0c0', '#6a6470')
    for k, (lx, lz, sx_, sz) in enumerate(((wx, lo, ww + 0.14, 0.1), (wx, hi, ww + 0.14, 0.1), (a, wz, 0.1, wh), (b, wz, 0.1, wh), (wx, wz, 0.06, wh))):
        cube(pre + f'_frame{k}', c, (lx, y1 - 0.12, lz), (sx_, 0.08, sz), fr, root, outl=0.006)
    return root

def night_city(pre, c, y, x0=-16, x1=16, seed=5):
    """What a night window looks onto: block towers with lit windows, ground running to the horizon, a moon."""
    import random; random.seed(seed); root = piv(pre, c)
    bld = toon('N_bld', '#26305a', '#10142c'); lit = flat('N_win', '#ffd27a', 1.6)
    cube(pre + '_ground', c, (0, y + 30, -3.0), (120, 70, 1), toon('N_gnd', '#141a30', '#080a18'), root, outl=0)
    for row in range(3):
        x = x0
        while x < x1:
            w = random.uniform(1.4, 2.8); hgt = random.uniform(4, 9) + row * 4; yy = y + 3 + row * 5 + random.uniform(0, 1.5)
            cube(pre + f'_b{row}_{x:.1f}', c, (x + w / 2, yy, hgt / 2 - 2.5), (w, 1.6, hgt), bld, root, outl=0)
            for k in range(int(hgt / 0.9)):
                for j in range(int(w / 0.6)):
                    if random.random() < 0.28:
                        cube(pre + f'_w{row}_{x:.1f}_{k}_{j}', c, (x + 0.35 + j * 0.6, yy - 0.81, -2.0 + k * 0.9), (0.26, 0.02, 0.36), lit, root, outl=0)
            x += w + random.uniform(0.3, 0.9)
    cube(pre + '_moon', c, (3.5, y + 28, 12), (1.8, 0.2, 1.8), flat('N_moon', '#f4f0dc', 2.0), root, outl=0)
    return root

def phone(pre, c, loc, rot=(0, 0, 0), parent=None):
    """Phone with a glowing 'crystal ball' app: a purple orb icon, no readable text."""
    o = cube(pre, c, loc, (0.13, 0.015, 0.24), toon('P_case', '#22222a', '#0c0c10'), parent, rot=rot, outl=0.004)
    cube(pre + '_screen', c, (0, -0.009, 0), (0.115, 0.004, 0.215), flat('P_screen', '#4a2a8a', 1.6), o, outl=0)
    cube(pre + '_orb', c, (0, -0.012, 0.01), (0.07, 0.004, 0.07), flat('P_orb', '#d8a8ff', 3.0), o, rot=(0, 0.785, 0), outl=0)
    return o

def suit_on_hanger(pre, c, loc, hexc, shade):
    m = toon('V_suit' + hexc, hexc, shade); root = piv(pre, c, loc)
    cube(pre + '_hook', c, (0, 0, 0.1), (0.03, 0.03, 0.12), toon('V_metal', '#b8b8c0', '#5a5a64'), root, outl=0)
    cube(pre + '_bar', c, (0, 0, 0.02), (0.6, 0.04, 0.04), toon('V_wood', '#9a6232', '#5a3418'), root, outl=0.004)
    cube(pre + '_jacket', c, (0, 0, -0.38), (0.58, 0.18, 0.76), m, root)
    for sx in (1, -1): cube(pre + f'_sleeve{sx}', c, (sx * 0.34, 0, -0.42), (0.13, 0.15, 0.66), m, root)
    cube(pre + '_lapel', c, (0, -0.095, -0.2), (0.16, 0.01, 0.34), toon('V_shirt', '#eeeaf4', '#9a96a8'), root, outl=0)
    return root

def curse_bolt(pre, c, pts, w=0.05, mat=None):
    """Zig-zag lightning made of blocks between successive points."""
    from mathutils import Vector
    mat = mat or flat('E_bolt', '#d890ff', 2.2)
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1]); d = b - a; mid = (a + b) / 2
        o = cube(pre + f'_{i}', c, mid, (w, w, d.length), mat, outl=0)
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()

def silhouette_man(pre, c, loc, face=0.0, sit=False):
    """The dictator as a pure shadow: generic long coat + peaked cap. No face, no insignia, no likeness (bible)."""
    blk = flat('D_black', '#07060c'); root = piv(pre, c, loc, rot=(0, 0, face))
    if not sit:
        for sx in (1, -1): cube(pre + f'_leg{sx}', c, (sx * 0.13, 0, 0.4), (0.22, 0.26, 0.8), blk, root, outl=0)
    cube(pre + '_coat', c, (0, 0, 1.15), (0.68, 0.42, 1.0), blk, root, outl=0)
    cube(pre + '_hem', c, (0, 0, 0.7), (0.74, 0.46, 0.3 if not sit else 0.5), blk, root, outl=0)
    cube(pre + '_neck', c, (0, 0, 1.7), (0.2, 0.2, 0.12), blk, root, outl=0)
    cube(pre + '_head', c, (0, 0, 1.9), (0.4, 0.42, 0.42), blk, root, outl=0)
    cube(pre + '_capband', c, (0, 0.02, 2.14), (0.44, 0.46, 0.1), blk, root, outl=0)
    cube(pre + '_capcrown', c, (0, 0.06, 2.24), (0.6, 0.62, 0.1), blk, root, outl=0)    # crown flares out: a peaked cap at a glance
    cube(pre + '_visor', c, (0, -0.28, 2.1), (0.42, 0.22, 0.04), blk, root, rot=(0.25, 0, 0), outl=0)
    arms = {}
    for sx, sd in ((1, 'L'), (-1, 'R')):
        sh = piv(pre + f'_sh{sd}', c, (sx * 0.43, 0, 1.6), root)
        cube(pre + f'_arm{sd}', c, (0, 0, -0.36), (0.2, 0.22, 0.72), blk, sh, outl=0); arms[sd] = sh
    return dict(root=root, arms=arms)

def jail(pre, c):
    """Stone corridor (runs +y). Barred cell on the left (x < -1.2), lit guard room through a doorway at the far end."""
    import random; random.seed(4); root = piv(pre, c)
    st = [toon('J_st' + str(k), h, s) for k, (h, s) in enumerate((('#8a8478', '#3e3a44'), ('#7a7468', '#34303c'), ('#968e80', '#46404a')))]
    flo = toon('J_floor', '#5a5650', '#26242a')
    cube(pre + '_floor', c, (-1, 3, -0.03), (8, 16, 0.06), flo, root, outl=0)
    cube(pre + '_ceil', c, (-1, 3, 3.2), (8, 16, 0.12), toon('J_ceil', '#4a4640', '#201e22'), root, outl=0)
    for z in range(8):                                   # right wall + cell back wall: staggered stone blocks
        for k in range(16):
            y = -5 + k * 1.0 + (0.5 if z % 2 else 0)
            cube(pre + f'_r{z}_{k}', c, (1.5, y, 0.2 + z * 0.4), (0.3, 0.96, 0.38), st[random.randrange(3)], root, outl=0.006)
            cube(pre + f'_l{z}_{k}', c, (-4.0, y, 0.2 + z * 0.4), (0.3, 0.96, 0.38), st[random.randrange(3)], root, outl=0.006)
    for yy in (-0.6, 3.4): cube(pre + f'_cellwall{yy}', c, (-2.6, yy, 1.6), (2.8, 0.3, 3.2), st[0], root, outl=0.006)
    iron = toon('J_iron', '#3a3a44', '#14141a')
    cube(pre + '_barTop', c, (-1.2, 1.4, 3.1), (0.1, 3.7, 0.12), iron, root, outl=0.006)
    cube(pre + '_barMid', c, (-1.2, 1.4, 0.9), (0.08, 3.7, 0.08), iron, root, outl=0.006)
    for k in range(19): cube(pre + f'_bar{k}', c, (-1.2, -0.4 + k * 0.2, 1.6), (0.06, 0.06, 3.2), iron, root, outl=0.004)
    cube(pre + '_lock', c, (-1.12, 1.9, 1.2), (0.12, 0.22, 0.26), toon('J_lock', '#8a6a2a', '#4a3410'), root, outl=0.006)
    cube(pre + '_cot', c, (-3.3, 1.4, 0.3), (0.9, 2.0, 0.2), toon('J_cot', '#6a5a40', '#2e2618'), root, outl=0.008)
    cube(pre + '_window', c, (-3.84, 1.4, 2.5), (0.04, 0.6, 0.4), flat('J_moon', '#9ab4ff', 1.8), root, outl=0)
    cube(pre + '_nearend', c, (-1.25, -5.4, 1.6), (5.8, 0.3, 3.2), st[2], root, outl=0.006)   # corridor closed behind the camera too
    # far end: wall with a doorway, warm guard room behind it (a real space, never a void)
    for sx, w, x in ((-1, 3.0, -2.6), (1, 0.9, 1.2)): cube(pre + f'_end{sx}', c, (x, 9.0, 1.6), (w, 0.3, 3.2), st[1], root, outl=0.006)
    cube(pre + '_endTop', c, (0.15, 9.0, 2.85), (1.2, 0.3, 0.7), st[1], root, outl=0.006)
    glow = toon('J_room', '#ffcf8a', '#c08040')
    cube(pre + '_gfloor', c, (0, 11, -0.02), (4, 4, 0.05), glow, root, outl=0)
    cube(pre + '_gback', c, (0, 12.9, 1.6), (4, 0.2, 3.2), flat('J_glowwall', '#ffd9a0', 1.4), root, outl=0)
    for sx in (1, -1): cube(pre + f'_gside{sx}', c, (sx * 2, 11, 1.6), (0.2, 4, 3.2), glow, root, outl=0)
    cube(pre + '_gceil', c, (0, 11, 3.2), (4, 4, 0.1), glow, root, outl=0)
    cube(pre + '_gtable', c, (0.9, 11.5, 0.45), (1.0, 0.7, 0.9), toon('J_tbl', '#7a4a2a', '#3e2214'), root, outl=0.008)
    return root

def velvet_curtain(pre, c, loc, w, h, face=0.0, hexc='#9a1e2e', shade='#3a0814'):
    """Heavy curtain as vertical folds."""
    root = piv(pre, c, loc, rot=(0, 0, face)); n = max(3, int(w / 0.22))
    for k in range(n):
        cube(pre + f'_f{k}', c, (-w / 2 + (k + 0.5) * w / n, 0.06 * (k % 2), h / 2), (w / n + 0.02, 0.16, h), toon('V_velvet' + str(k % 2), (hexc, '#b02838')[k % 2], shade), root, outl=0.006)
    return root


# ---------------- Payoff batch (shots 22-30): senate, fines, receipts, campfire
def senate_chamber(pre, c):
    """Generic senate hall (no real flags/emblems): tiers of benches in an arc facing a podium, central steps down toward camera."""
    root = piv(pre, c)
    closed_room(pre + '_hall', c, -12, 12, -10, 12, 9, toon('S_wall', '#c8a878', '#7a5a3a'), toon('S_floorc', '#8a2a2a', '#4a1018'), toon('S_ceilc', '#d8c098', '#8a7050'))
    wood = toon('S_wood', '#7a4a2a', '#3e2214'); seat = toon('S_seat', '#a83a3a', '#5a1a1e')
    for row in range(5):                                   # tiers rise away from the camera, split by a central aisle
        r = 4.0 + row * 1.3; z = row * 0.45
        for side in (1, -1):
            for k in range(6):
                a = math.radians(side * (14 + k * 11)); x, y = r * math.sin(a), 2.0 + r * math.cos(a) - 4.0
                cube(pre + f'_tier{row}{side}{k}', c, (x, y + 0.3, z / 2), (1.5, 1.3, z + 0.02), toon('S_step', '#b89870', '#6a5034'), root, rot=(0, 0, -a), outl=0)
                cube(pre + f'_desk{row}{side}{k}', c, (x - 0.25 * math.sin(a), y - 0.25 * math.cos(a), z + 0.45), (1.4, 0.18, 0.9), wood, root, rot=(0, 0, -a), outl=0.008)
                cube(pre + f'_chair{row}{side}{k}', c, (x + 0.3 * math.sin(a), y + 0.3 * math.cos(a), z + 0.55), (0.5, 0.15, 1.1), seat, root, rot=(0, 0, -a), outl=0.006)
    cube(pre + '_podium', c, (0, -2.6, 0.6), (1.6, 0.9, 1.2), wood, root, outl=0.012)
    cube(pre + '_dais', c, (0, -2.4, 0.12), (4.0, 2.2, 0.24), toon('S_step', '#b89870', '#6a5034'), root, outl=0.008)
    for k in range(6): cube(pre + f'_col{k}', c, (-10 + k * 4, 11.5, 4.5), (0.9, 0.9, 9), toon('S_col', '#efe2c8', '#a8987a'), root, outl=0.01)
    return root

def scroll_unroll(pre, c, start, steps, w=0.9):
    """Cream paper strip running from the podium down the steps toward the camera, roll at the end. Lines only, no readable text."""
    paper = toon('S_paper', '#f6ead0', '#c8b48a'); ink = flat('S_lines', '#8a7a64'); root = piv(pre, c)
    x, y, z = start
    for i, (dy, dz) in enumerate(steps):
        y2, z2 = y + dy, z + dz; L = math.hypot(dy, dz)
        o = cube(pre + f'_seg{i}', c, (x, (y + y2) / 2, (z + z2) / 2 + 0.01), (w, L, 0.012), paper, root, rot=(math.atan2(dz, dy), 0, 0), outl=0.004)
        for j in range(int(L / 0.18)): cube(pre + f'_ln{i}_{j}', c, (0, -L / 2 + 0.1 + j * 0.18, 0.008), (w * 0.7 * (0.6 + 0.4 * ((i + j) % 3) / 2), 0.03, 0.002), ink, o, outl=0)
        y, z = y2, z2
    cube(pre + '_roll', c, (x, y - 0.12, z + 0.12), (w + 0.1, 0.26, 0.26), paper, root, outl=0.008)
    return root

def rainy_window_room(pre, c):
    """Witch's side room: wooden walls, a window onto pouring rain (real outdoors: ground, trees, rain streaks)."""
    root = piv(pre, c)
    closed_room(pre + '_room', c, -3, 3, -3, 1.8, 3.6, toon('I_wall', '#7a4a2a', '#3e2214'), toon('I_floor', '#5a3a22', '#2e1a0e'), toon('H_ceil', '#5e3a20', '#2e1a0e'), window=(0, 2.0, 2.2, 1.6))
    cube(pre + '_gnd', c, (0, 30, -0.4), (200, 56, 0.2), toon('R_gnd', '#4a6a44', '#24342a'), root, outl=0)
    cube(pre + '_puddle', c, (0.5, 4.5, -0.28), (3, 1.4, 0.02), toon('R_pud', '#6a7a90', '#3a4458'), root, outl=0)
    for i, (x, y, sc) in enumerate(((-3, 7, 1.2), (2.5, 9, 1.5), (-6, 14, 1.8), (6, 16, 1.7))): blk_tree(pre + f'_tree{i}', c, (x, y, -0.3), sc, i % 3)
    import random; random.seed(9); rain = flat('R_rain', '#c8d8f0', 1.2)
    for k in range(260):
        cube(pre + f'_rain{k}', c, (random.uniform(-4, 4), random.uniform(2.2, 9), random.uniform(-0.3, 4.5)), (0.012, 0.012, random.uniform(0.25, 0.5)), rain, root, rot=(0, 0.18, 0), outl=0)
    cube(pre + '_table', c, (0, 0.6, 0.45), (1.6, 1.0, 0.9), toon('I_cloth', '#6a2a7a', '#341040'), root, outl=0.012)
    return root

def sun_icon(pre, c, loc, parent=None, s=0.09):
    sun = flat('X_sun', '#ffd23a', 2.2); r = piv(pre, c, loc, parent)
    cube(pre + '_disc', c, (0, 0, 0), (s, 0.01, s), sun, r, rot=(0, 0.785, 0), outl=0)
    for k in range(8):
        a = k * math.pi / 4; cube(pre + f'_ray{k}', c, (math.cos(a) * s * 1.0, 0, math.sin(a) * s * 1.0), (s * 0.45, 0.01, s * 0.16), sun, r, rot=(0, -a, 0), outl=0)
    return r

def handcuffs(pre, c, center, ring_r, z, chain_to):
    """One cuff clamped round the crystal ball (horizontal ring of blocks), a short chain, the other cuff open on the table."""
    steel = toon('X_steel', '#c8ccd8', '#5a5e6c'); root = piv(pre, c)
    def ring(nm, cen, r, zz, rot_x=0.0):
        rr = piv(nm, c, (cen[0], cen[1], zz), root, rot=(rot_x, 0, 0))
        for k in range(14):
            a = k * 2 * math.pi / 14; cube(nm + f'_{k}', c, (r * math.cos(a), r * math.sin(a), 0), (0.06, r * 0.5, 0.05), steel, rr, rot=(0, 0, a), outl=0.003)
        return rr
    ring(pre + '_cuffA', center, ring_r, z)
    ring(pre + '_cuffB', chain_to, 0.12, 0.93, rot_x=0.0)
    from mathutils import Vector
    a = Vector((center[0] + ring_r * 0.7, center[1] - ring_r * 0.7, z)); b = Vector((chain_to[0] - 0.12, chain_to[1], 0.93))
    for k in range(5):
        p = a.lerp(b, (k + 0.5) / 5); p.z -= 0.08 * math.sin(math.pi * (k + 0.5) / 5)
        cube(pre + f'_link{k}', c, p, (0.07, 0.035, 0.035), steel, root, rot=(0, 0, k * 1.57), outl=0.003)
    return root

def receipt_printer(pre, c, loc, length=1.6):
    root = piv(pre, c, loc)
    cube(pre + '_body', c, (0, 0, 0.12), (0.42, 0.36, 0.24), toon('X_printer', '#3a3a44', '#16161e'), root, outl=0.008)
    cube(pre + '_slot', c, (0, -0.1, 0.245), (0.32, 0.06, 0.012), flat('X_slot', '#0a0a0e'), root, outl=0)
    cube(pre + '_led', c, (0.15, -0.181, 0.17), (0.04, 0.01, 0.04), flat('X_led', '#4aff6a', 3.0), root, outl=0)
    paper = toon('X_rpaper', '#fbf6ea', '#c8bea8'); ink = flat('X_rink', '#9a9488')
    # strip: curls out of the slot, lies flat on the table, then hangs over the front edge to the floor (explicit pieces, no guessing rotations)
    lie = cube(pre + '_lie', c, (0, -0.26, 0.004), (0.26, 0.34, 0.006), paper, root, outl=0.002)
    cube(pre + '_curl', c, (0, -0.12, 0.2), (0.26, 0.006, 0.12), paper, root, rot=(0.5, 0, 0), outl=0.002)
    hang = cube(pre + '_hang', c, (0, -0.43, -0.48), (0.26, 0.006, 0.96), paper, root, outl=0.002)
    for j in range(4): cube(pre + f'_rl{j}', c, (-0.02 + 0.02 * (j % 3), -0.1 + j * 0.07 - 0.15, 0.004), (0.15 - 0.04 * (j % 2), 0.012, 0.002), ink, lie, outl=0)
    for j in range(12): cube(pre + f'_rh{j}', c, (-0.02 + 0.02 * (j % 3), -0.004, 0.42 - j * 0.075), (0.15 - 0.04 * (j % 2), 0.002, 0.012), ink, hang, outl=0)
    return root

def teacup(pre, c, loc, parent=None):
    r = piv(pre, c, loc, parent); m = toon('X_cup', '#f4f0e8', '#b8b0a4')
    cube(pre + '_cup', c, (0, 0, 0), (0.16, 0.16, 0.14), m, r, outl=0.004)
    cube(pre + '_handle', c, (0.11, 0, 0.01), (0.05, 0.03, 0.09), m, r, outl=0.003)
    cube(pre + '_tea', c, (0, 0, 0.066), (0.13, 0.13, 0.01), flat('X_tea', '#b0602a'), r, outl=0)
    cube(pre + '_saucer', c, (0, 0, -0.08), (0.26, 0.26, 0.02), m, r, outl=0.003)
    for k in range(3): cube(pre + f'_steam{k}', c, (0.03 * (-1) ** k, 0, 0.12 + k * 0.06), (0.035, 0.01, 0.035), flat('X_steam', '#ffffff', 0.7), r, rot=(0, 0.785, 0), outl=0)   # small puffs, not sticks
    return r

def birthday_cake(pre, c, loc, parent=None, candles=14):
    r = piv(pre, c, loc, parent)
    cube(pre + '_plate', c, (0, 0, 0), (0.62, 0.62, 0.03), toon('X_plate', '#f4f0e8', '#b8b0a4'), r, outl=0.004)
    cube(pre + '_layer1', c, (0, 0, 0.12), (0.5, 0.5, 0.2), toon('X_sponge', '#f4c8d8', '#b07890'), r, outl=0.006)
    cube(pre + '_layer2', c, (0, 0, 0.3), (0.38, 0.38, 0.16), toon('X_sponge2', '#fff0f4', '#c8a8b4'), r, outl=0.006)
    for k in range(candles):
        a = k * 2 * math.pi / candles; rr = 0.14 if k % 2 else 0.1
        x, y = rr * math.cos(a), rr * math.sin(a)
        cube(pre + f'_cd{k}', c, (x, y, 0.44), (0.025, 0.025, 0.12), toon('X_candle' + str(k % 3), ('#6ab0ff', '#ffd23a', '#ff6a8a')[k % 3], '#3a3a5a'), r, outl=0)
        cube(pre + f'_fl{k}', c, (x, y, 0.52), (0.02, 0.02, 0.04), flat('I_flame', '#ffd04a', 1.0), r, outl=0)
    return r

def certificate(pre, c, loc, rot=(0, 0, 0), parent=None):
    """Framed certificate: gold frame, cream paper, red wax seal, ruled lines. No readable text (the word goes in the 2D caption)."""
    r = piv(pre, c, loc, parent, rot=rot)
    cube(pre + '_frame', c, (0, 0, 0), (0.62, 0.05, 0.46), toon('X_gold', '#e8b83a', '#8a6414'), r, outl=0.006)
    cube(pre + '_paper', c, (0, -0.028, 0), (0.52, 0.01, 0.36), toon('X_cert', '#fbf2dc', '#c8b48a'), r, outl=0)
    ink = flat('X_certink', '#7a6a54')
    cube(pre + '_title', c, (0, -0.035, 0.11), (0.32, 0.004, 0.05), ink, r, outl=0)
    for k in range(3): cube(pre + f'_ln{k}', c, (-0.04, -0.035, 0.02 - k * 0.055), (0.34, 0.004, 0.014), ink, r, outl=0)
    cube(pre + '_seal', c, (0.17, -0.04, -0.11), (0.09, 0.01, 0.09), toon('X_wax', '#c8282e', '#6a0a14'), r, rot=(0, 0.785, 0), outl=0.003)
    return r

def campfire(pre, c, loc):
    r = piv(pre, c, loc); log = toon('X_log', '#6a4024', '#2e1a0c')
    for k in range(4): cube(pre + f'_log{k}', c, (0, 0, 0.1), (0.9, 0.16, 0.16), log, r, rot=(0, 0, k * 0.785), outl=0.006)
    for k in range(8):
        a = k * math.pi / 4; cube(pre + f'_stone{k}', c, (0.6 * math.cos(a), 0.6 * math.sin(a), 0.07), (0.2, 0.2, 0.14), toon('E_rock', '#9a9aa4', '#5a5a68'), r, outl=0.006)
    for k, (h, s_, col, st) in enumerate(((0.35, 0.5, '#ff6a1a', 2.2), (0.65, 0.34, '#ff9632', 2.6), (0.9, 0.2, '#ffd23a', 3.0))):
        cube(pre + f'_flame{k}', c, (0, 0, h), (s_, s_, s_ * 1.3), flat(f'X_fire{k}', col, st), r, rot=(0, 0, k * 0.5), outl=0)
    for k in range(5): cube(pre + f'_ember{k}', c, (0.15 * math.cos(k * 2.4), 0.15 * math.sin(k * 2.4), 1.2 + k * 0.18), (0.04, 0.04, 0.04), flat('X_ember', '#ffb040', 3.0), r, outl=0)
    plight(pre + '_light', c, (loc[0], loc[1], loc[2] + 1.0), '#ff9a40', 1700, 0.4)
    return r


def big_palace(pre, c, loc, parent=None, s=1.0):
    """Colossal stepped 'wedding-cake' parliament: wide terraced tiers, endless window rows, columned porticos, central tower.
    Blocky house style, no flags/emblems. ~66 m wide x 38 m tall: it should dwarf everything."""
    root = piv(pre, c, loc, parent); root.scale = (s, s, s)
    st = toon('E_palace', '#ece2cf', '#a8987e'); st2 = toon('E_palace2', '#f6eedd', '#b8aa90'); win = toon('E_pwin', '#3a3448', '#1a1624')
    tiers = [(66, 34, 9), (52, 27, 7), (40, 21, 7), (28, 15, 6), (17, 10, 5)]
    z = 0
    for k, (w, d, h) in enumerate(tiers):
        cube(pre + f'_t{k}', c, (0, 0, z + h / 2), (w, d, h), st if k % 2 == 0 else st2, root, outl=0.03)
        cube(pre + f'_cor{k}', c, (0, 0, z + h + 0.25), (w + 0.8, d + 0.8, 0.5), st2, root, outl=0.02)        # cornice
        rows = max(1, int(h / 2.2)); cols = int(w / 1.6)
        for r in range(rows):
            for q in range(cols):
                x = -w / 2 + 0.8 + q * (w - 1.6) / max(1, cols - 1); zz = z + 1.2 + r * (h - 1.6) / max(1, rows)
                if abs(x) < 4.5 and k < 2: continue                                                         # portico gap
                cube(pre + f'_w{k}_{r}_{q}', c, (x, -d / 2 - 0.05, zz), (0.55, 0.12, 1.1), win, root, outl=0)
        z += h + 0.5
    for k, (w, h) in enumerate(((9, 9), (7, 7))):                                                           # front porticos
        y = -tiers[k][1] / 2 - 1.2; z0 = sum(t[2] + 0.5 for t in tiers[:k])
        for q in range(6): cube(pre + f'_col{k}_{q}', c, (-w / 2 + 0.6 + q * (w - 1.2) / 5, y, z0 + h / 2), (0.7, 0.7, h), st2, root, outl=0.01)
        cube(pre + f'_ped{k}', c, (0, y, z0 + h + 0.4), (w + 0.8, 2.6, 0.8), st, root, outl=0.02)
    cube(pre + '_tower', c, (0, 0, z + 2.5), (8, 6, 5), st2, root, outl=0.02)
    cube(pre + '_towtop', c, (0, 0, z + 5.6), (6, 4.5, 1.2), st, root, outl=0.02)
    cube(pre + '_steps', c, (0, -tiers[0][1] / 2 - 3.5, 0.6), (16, 4, 1.2), st2, root, outl=0.02)
    return root


def worker(pre, c, loc, face, kind):
    """Job-parade extras (shot 4): chef / firefighter / doctor, each readable by silhouette alone (no text)."""
    if kind == 'chef':
        o = client(pre, c, loc, face, coat='#f4f2ec', coat_s='#b8b4aa', legs_hex='#2a2a30')
        cube(pre + '_hat', c, (0, 0.02, 0.62), (0.4, 0.38, 0.34), toon('K_white', '#ffffff', '#c8c4bc'), o['head'], outl=0.005)
        cube(pre + '_puff', c, (0, 0.02, 0.84), (0.5, 0.48, 0.16), toon('K_white', '#ffffff', '#c8c4bc'), o['head'], outl=0.005)
        for k in range(2): cube(pre + f'_btn{k}', c, (0.08, -0.165, 0.85 + k * 0.14), (0.04, 0.01, 0.04), flat('W_pupil', '#1a0c14'), o['root'], outl=0)
    elif kind == 'fire':
        o = client(pre, c, loc, face, coat='#3a3428', coat_s='#1a160e', legs_hex='#3a3428')
        cube(pre + '_helm', c, (0, 0.02, 0.5), (0.48, 0.46, 0.18), toon('K_red', '#d8322a', '#7a1410'), o['head'], outl=0.005)
        cube(pre + '_brim', c, (0, 0.08, 0.42), (0.56, 0.62, 0.04), toon('K_red', '#d8322a', '#7a1410'), o['head'], outl=0.005)
        for z in (0.75, 1.0): cube(pre + f'_stripe{z}', c, (0, -0.165, z), (0.57, 0.01, 0.05), flat('K_yel', '#ffd23a', 1.2), o['root'], outl=0)
    else:  # doctor
        o = client(pre, c, loc, face, coat='#f6f6f2', coat_s='#babab4', legs_hex='#3a5a8a')
        cube(pre + '_steth', c, (0, -0.17, 1.0), (0.3, 0.01, 0.04), toon('K_grey', '#7a7e88', '#3a3e48'), o['root'], outl=0)
        for sx in (1, -1): cube(pre + f'_stethl{sx}', c, (sx * 0.14, -0.17, 0.9), (0.04, 0.01, 0.2), toon('K_grey', '#7a7e88', '#3a3e48'), o['root'], outl=0)
        cube(pre + '_mirror', c, (0, -0.18, 0.4), (0.12, 0.02, 0.12), toon('K_silver', '#e8eef4', '#8a9098'), o['head'], rot=(0, 0.785, 0), outl=0.004)
    # approval badge on the chest (pops in when stamped): green disc + white check
    b = piv(pre + '_badge', c, (0.12, -0.175, 1.0), o['root']); b.scale = (0.001, 0.001, 0.001)
    cube(pre + '_bdisc', c, (0, 0, 0), (0.16, 0.012, 0.16), flat('K_green', '#3ad06a', 1.3), b, rot=(0, 0.785, 0), outl=0.004)
    cube(pre + '_bck1', c, (-0.025, -0.008, -0.01), (0.03, 0.006, 0.07), flat('W_white', '#ffffff'), b, rot=(0, 0.7, 0), outl=0)
    cube(pre + '_bck2', c, (0.02, -0.008, 0.015), (0.03, 0.006, 0.12), flat('W_white', '#ffffff'), b, rot=(0, -0.6, 0), outl=0)
    o['badge'] = b
    return o
