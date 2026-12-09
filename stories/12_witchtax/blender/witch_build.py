# #12 witch tax: characters + sets (blocky house style). Run inside Blender after brand/blk_helpers.py.
import bpy, math, os
from mathutils import Vector

def queen_witch(pre, c, loc=(0, 0, 0), face=0.0, lean=0.0, mood='smug'):
    """Bratara, queen of the witches. Faces -Y. Fantasy-witch look (pointed hat, cloak), no ethnic coding."""
    skin = toon('W_skin', '#efc4a0', '#b07272'); cloak = toon('W_cloak', '#4a2a6a', '#24123a'); hatm = toon('W_hat', '#3a2050', '#1a0c28')
    band = toon('W_band', '#ff9632', '#b0501a'); hair = toon('W_hair', '#e8e2f0', '#9a8ab4'); white = flat('W_white', '#ffffff'); pupil = flat('W_pupil', '#1a0c14')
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
    eh = 0.05 if mood in ('smug', 'furious') else 0.12
    for sx in (1, -1):
        cube(pre + f'_eyeW{sx}', c, (sx * 0.16, fy, hs * 0.58), (0.17, 0.012, eh), white, head, outl=0.004)
        cube(pre + f'_eyeP{sx}', c, (sx * 0.15, fy - 0.008, hs * 0.58), (0.07, 0.012, min(eh, 0.07)), pupil, head, outl=0)
        tilt = sx * (0.32 if mood == 'furious' else 0.18)
        cube(pre + f'_brow{sx}', c, (sx * 0.16, fy - 0.012, hs * 0.69), (0.22, 0.02, 0.05), toon('W_brow', '#d8d0e4', '#8a7aa4'), head, rot=(0, tilt, 0), outl=0.004)
    # long hooked nose
    cube(pre + '_nose', c, (0, fy - 0.07, hs * 0.44), (0.1, 0.16, 0.2), skin, head, rot=(-0.25, 0, 0), outl=0.006)
    cube(pre + '_nosetip', c, (0, fy - 0.15, hs * 0.34), (0.09, 0.07, 0.07), skin, head, outl=0.005)
    # smug smirk + one gold tooth + chin mole
    cube(pre + '_mouth', c, (0.03, fy - 0.004, hs * 0.2), (0.24, 0.012, 0.035), lip, head, rot=(0, -0.18, 0), outl=0)
    cube(pre + '_tooth', c, (0.07, fy - 0.01, hs * 0.18), (0.04, 0.012, 0.035), gold, head, outl=0)
    cube(pre + '_mole', c, (-0.13, fy - 0.006, hs * 0.1), (0.035, 0.012, 0.035), toon('W_mole', '#5a2a2a', '#2a1010'), head, outl=0)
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

def tax_man(pre, c, loc=(0, 0, 0), face=0.0):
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
    cube(pre + '_briefcase', c, (0, 0, -0.12), (0.34, 0.1, 0.26), toon('T_case', '#5a3a22', '#2a1a10'), arms['L'], rot=(0, 0, 0))
    return dict(root=root, head=head, arms=arms, stamp=st)

def witch_hut_door(pre, c, loc=(0, 0, 0)):
    """Hut front: log wall, open wooden door with a fresh red TAX stamp, warm doorway glow."""
    log = toon('H_log', '#8a5a34', '#4a2a1a'); log2 = toon('H_log2', '#7a4c2a', '#3e2214'); door = toon('H_door', '#a86c3a', '#5e3418')
    frame = toon('H_frame', '#5e3a20', '#2e1a0e'); glow = flat('H_glow', '#ffb54a', 1.0); red = flat('H_stamp', '#e8332c')
    root = piv(pre, c, loc)
    for i in range(9):   # horizontal logs left and right of the doorway
        for sx in (1, -1):
            cube(pre + f'_log{sx}{i}', c, (sx * 2.1, 0.15, 0.17 + i * 0.34), (2.6, 0.34, 0.32), log if i % 2 else log2, root, outl=0.014)
    cube(pre + '_lintel', c, (0, 0.12, 3.15), (2.0, 0.44, 0.34), frame, root)
    for sx in (1, -1): cube(pre + f'_post{sx}', c, (sx * 0.86, 0.1, 1.5), (0.22, 0.46, 3.0), frame, root)
    cube(pre + '_inside', c, (0, 1.4, 1.5), (1.5, 0.1, 3.0), glow, root, outl=0)         # warm interior glow behind her
    cube(pre + '_floorin', c, (0, 0.8, 0.02), (1.5, 1.4, 0.04), toon('H_floor', '#6a4228', '#3a2214'), root, outl=0)
    # door swung open toward the camera on the left hinge
    dh = piv(pre + '_hinge', c, (-0.74, -0.1, 0), root, rot=(0, 0, 1.55))   # opened inward: the stamp goes on the wall where the camera sees it
    for k in range(5): cube(pre + f'_plank{k}', c, (0.15 + k * 0.3, 0, 1.45), (0.28, 0.1, 2.9), door, dh, outl=0.01)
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
            cube(pre + f'_roof{sx}{k}', c, (sx * (0.9 + k * 0.05), -0.2 - k * 0.0, 4.1 - k * 0.12), (2.4, 2.2 - k * 0.1, 0.32), straw if k % 2 else straw2, root, rot=(0, sx * 0.55, 0), outl=0.016)
    for k in range(9):
        cube(pre + f'_fringe{k}', c, (-2.2 + k * 0.55, -1.25, 3.45 + 0.25 * (1 - abs(k - 4) / 4)), (0.42, 0.24, 0.38), straw2 if k % 2 else straw, root, rot=(0.25, 0, 0), outl=0.012)
    # ground, path, broom, a lantern
    cube(pre + '_ground', c, (0, -3, -0.05), (30, 14, 0.1), toon('H_ground', '#7a8a3a', '#3e4a1e'), root, outl=0)
    cube(pre + '_path', c, (0, -2.0, 0.005), (1.5, 4.0, 0.02), toon('H_path', '#c8a070', '#8a6040'), root, outl=0)
    br = piv(pre + '_broom', c, (1.25, -0.25, 0), root, rot=(0.1, -0.15, 0))
    cube(pre + '_broomstick', c, (0, 0, 1.0), (0.06, 0.06, 1.9), toon('H_stick', '#9a6a3a', '#5a3a1a'), br, outl=0.006)
    cube(pre + '_broomhead', c, (0, 0, 0.18), (0.36, 0.2, 0.36), toon('H_straw', '#e9c46a', '#a9863a'), br, outl=0.008)
    cube(pre + '_lantern', c, (1.3, -0.12, 2.4), (0.2, 0.2, 0.28), flat('H_lamp', '#ffd27a', 1.0), root, outl=0.008)
    return root
