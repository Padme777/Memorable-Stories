"""Low-poly night-shift grocery aisle -> football stadium (Kurt Warner, Memorable Stories #3).

Run (bpy module, headless):
    python3 aisle.py SHOT OUTDIR [RES_H] [SAMPLES] [F0] [F1]
SHOT: aisle   = slow dolly down the empty aisle, fluorescent flicker (hook / night / opinion)
      stadium = the aisle turns into a stadium: shelves sink, tiles turn to turf, lights flare
Frames are 30 fps. Output: OUTDIR/f_0001.png ... (no brands, generic boxes only)
"""
import sys, math, random, os
import bpy, bmesh
from mathutils import Vector

SHOT = sys.argv[1] if len(sys.argv) > 1 else "aisle"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/aisle"
RES_H = int(sys.argv[3]) if len(sys.argv) > 3 else 1280
SAMPLES = int(sys.argv[4]) if len(sys.argv) > 4 else 16
NF = {"aisle": 120, "stadium": 120}[SHOT]
F0 = int(sys.argv[5]) if len(sys.argv) > 5 else 1
F1 = int(sys.argv[6]) if len(sys.argv) > 6 else NF
STEP = int(sys.argv[7]) if len(sys.argv) > 7 else 1      # 2 = 15 fps (each frame held twice in the edit)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, NF

# ---------------- materials ----------------
def mat_emit(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0]); return m, em

def mat_attr(name, rough=0.55):
    """principled BSDF whose base colour comes from the 'col' colour attribute (one mesh, many colours)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"
    nt.links.new(at.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return m

def mat_plain(name, color, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

def sock(node, name, typ, out=False):
    for so in (node.outputs if out else node.inputs):
        if so.name == name and so.type == typ and so.enabled: return so
    for so in (node.outputs if out else node.inputs):
        if so.name == name and so.type == typ: return so
    raise KeyError(name)

def mixc(N):
    m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; return m

def floor_material():
    """cream/grey tiles  --(mix 'turf')-->  green turf with white yard lines every 4.5 m"""
    m = bpy.data.materials.new("floor"); m.use_nodes = True
    nt = m.node_tree; N, Lk = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    chk = N.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 1.0
    chk.inputs["Color1"].default_value = (0.80, 0.80, 0.74, 1); chk.inputs["Color2"].default_value = (0.55, 0.58, 0.56, 1)
    sep = N.new("ShaderNodeSeparateXYZ")
    Lk.new(tc.outputs["Object"], sep.inputs[0])
    vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs["Scale"].default_value = 1.6   # 0.6 m tiles
    Lk.new(tc.outputs["Object"], vm.inputs[0]); Lk.new(vm.outputs[0], chk.inputs["Vector"])
    # yard lines: fract(y / 4.5) < 0.025
    dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 4.5
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.03
    Lk.new(sep.outputs["Y"], dv.inputs[0]); Lk.new(dv.outputs[0], fr.inputs[0]); Lk.new(fr.outputs[0], lt.inputs[0])
    # mowing stripes
    dv2 = N.new("ShaderNodeMath"); dv2.operation = "DIVIDE"; dv2.inputs[1].default_value = 2.25
    fl2 = N.new("ShaderNodeMath"); fl2.operation = "FLOOR"
    md2 = N.new("ShaderNodeMath"); md2.operation = "MODULO"; md2.inputs[1].default_value = 2.0
    Lk.new(sep.outputs["Y"], dv2.inputs[0]); Lk.new(dv2.outputs[0], fl2.inputs[0]); Lk.new(fl2.outputs[0], md2.inputs[0])
    turf = mixc(N)
    sock(turf, "A", "RGBA").default_value = (0.05, 0.30, 0.09, 1); sock(turf, "B", "RGBA").default_value = (0.08, 0.40, 0.13, 1)
    Lk.new(md2.outputs[0], sock(turf, "Factor", "VALUE"))
    lines = mixc(N)
    Lk.new(lt.outputs[0], sock(lines, "Factor", "VALUE")); Lk.new(sock(turf, "Result", "RGBA", True), sock(lines, "A", "RGBA"))
    sock(lines, "B", "RGBA").default_value = (0.95, 0.95, 0.95, 1)
    mix = mixc(N)
    Lk.new(chk.outputs["Color"], sock(mix, "A", "RGBA")); Lk.new(sock(lines, "Result", "RGBA", True), sock(mix, "B", "RGBA"))
    Lk.new(sock(mix, "Result", "RGBA", True), bsdf.inputs["Base Color"])
    rr = N.new("ShaderNodeMix"); rr.data_type = "FLOAT"
    sock(rr, "A", "VALUE").default_value = 0.18; sock(rr, "B", "VALUE").default_value = 0.85   # glossy tile -> matte grass
    Lk.new(sock(rr, "Result", "VALUE", True), bsdf.inputs["Roughness"])
    return m, sock(mix, "Factor", "VALUE"), sock(rr, "Factor", "VALUE")

# ---------------- geometry helpers ----------------
def add_boxes(name, boxes, mat):
    """boxes: list of (center xyz, size xyz, rgb). Joined in ONE mesh with a colour attribute."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    cols = []
    for (c, s, rgb) in boxes:
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co = Vector((c[0] + v.co.x * s[0], c[1] + v.co.y * s[1], c[2] + v.co.z * s[2]))
        cols.append((len(r["verts"]), rgb))
    bm.to_mesh(me); bm.free()
    attr = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
    i = 0
    for n, rgb in cols:
        for _ in range(n): attr.data[i].color = (*rgb, 1); i += 1
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

PACK = [(0.80, 0.08, 0.06), (0.95, 0.62, 0.02), (0.05, 0.25, 0.75), (0.92, 0.92, 0.86), (0.08, 0.50, 0.18),
        (0.92, 0.30, 0.03), (0.40, 0.12, 0.55), (0.02, 0.55, 0.62), (0.96, 0.78, 0.40), (0.70, 0.04, 0.25)]

LEN = 44.0           # aisle length (y)
AX = 1.75            # half aisle width -> shelf face

def shelves(side):
    frame, prods = [], []
    x0 = side * (AX + 0.3)
    frame.append(((x0 + side * 0.32, LEN / 2, 1.15), (0.06, LEN, 2.3), (0.62, 0.64, 0.66)))        # back panel
    for k in range(5):
        z = 0.12 + k * 0.46
        frame.append(((x0, LEN / 2, z), (0.66, LEN, 0.04), (0.72, 0.74, 0.76)))                      # shelf board
        frame.append(((x0 - side * 0.335, LEN / 2, z + 0.02), (0.012, LEN, 0.07), (0.96, 0.80, 0.18)))  # yellow price strip
        y = 0.1
        while y < LEN - 0.3:
            w = random.choice([0.18, 0.22, 0.26, 0.32]); h = random.uniform(0.18, 0.36); d = random.uniform(0.28, 0.5)
            rgb = random.choice(PACK); rgb = tuple(min(1, c * random.uniform(0.85, 1.1)) for c in rgb)
            n = random.randint(2, 5)          # same product repeated (facings)
            for _ in range(n):
                if y > LEN - 0.3: break
                if random.random() > 0.06:    # a few gaps: it's the night shift, restock in progress
                    prods.append(((x0 - side * (0.3 - d / 2) * 0.9, y + w / 2, z + 0.02 + h / 2), (d * 0.9, w * 0.92, h), rgb))
                y += w
            y += 0.02
    return frame, prods

# ---------------- build scene ----------------
fm, turf_fac, rough_fac = floor_material()
fl = add_boxes("floor", [((0, LEN / 2 - 4, -0.05), (60, LEN + 60, 0.1), (1, 1, 1))], fm)

shelf_mat = mat_attr("shelf", 0.45); prod_mat = mat_attr("prod", 0.5)
shelf_objs = []
for side in (-1, 1):
    fr, pr = shelves(side)
    a = add_boxes(f"frame{side}", fr, shelf_mat); b = add_boxes(f"prod{side}", pr, prod_mat)
    shelf_objs += [a, b]

# end-cap wall + ceiling
wall = add_boxes("wall", [((0, LEN + 1.0, 2.0), (12, 0.2, 4.0), (0.70, 0.76, 0.74))], mat_attr("wall", 0.8))
ceil = add_boxes("ceil", [((0, LEN / 2, 3.35), (12, LEN + 20, 0.1), (0.42, 0.45, 0.46))], mat_attr("ceil", 0.9))

# fluorescent tubes along the aisle (one emission material per tube for flicker)
tubes = []
for i, y in enumerate([2 + 4.2 * k for k in range(11)]):
    m, em = mat_emit(f"tube{i}", (0.88, 0.97, 1.0), 9.0)
    t = add_boxes(f"tube{i}", [((0, y, 3.22), (0.16, 2.4, 0.06), (1, 1, 1))], m)
    t.data.materials.clear(); t.data.materials.append(m)
    tubes.append((t, em))
# cool fill so shelves read
bpy.ops.object.light_add(type="AREA", location=(0, LEN / 2, 3.1)); ar = bpy.context.object
ar.data.shape = "RECTANGLE"; ar.data.size, ar.data.size_y = 1.2, LEN; ar.data.energy = 900; ar.data.color = (0.9, 0.97, 1.0)

world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.02, 0.025, 0.04, 1); bg.inputs[1].default_value = 1.0

# camera
cd = bpy.data.cameras.new("cam"); cd.lens = 24; cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam

def key(obj, path, f, v, idx=None):
    if idx is None: setattr(obj, path, v); obj.keyframe_insert(path, frame=f)
    else: getattr(obj, path)[idx] = v; obj.keyframe_insert(path, index=idx, frame=f)

if SHOT == "aisle":
    turf_fac.default_value = 0.0; rough_fac.default_value = 0.0
    # slow dolly forward, slight drift; tube 3 flickers, tube 6 dead
    cam.rotation_euler = (math.radians(86), 0, 0)
    key(cam, "location", 1, (0.15, -1.5, 1.55)); key(cam, "location", NF, (-0.1, 4.5, 1.45))
    for f in range(1, NF + 1, 2):
        _, em = tubes[2]; em.inputs["Strength"].default_value = 9.0 if (f * 7919) % 11 > 3 else 0.6
        em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    tubes[5][1].inputs["Strength"].default_value = 0.0
else:
    # the aisle becomes the field
    S0, S1 = 18, 70                                   # morph window (frames)
    cam.rotation_euler = (math.radians(84), 0, 0)
    key(cam, "location", 1, (0.0, -1.5, 1.5)); key(cam, "location", S0, (0.0, 1.5, 1.5))
    key(cam, "location", NF, (0.0, 15.0, 5.5)); key(cam, "rotation_euler", S1, (math.radians(84), 0, 0))
    key(cam, "rotation_euler", NF, (math.radians(72), 0, 0))
    for ob in shelf_objs + [ceil]:
        key(ob, "location", S0, (0, 0, 0)); key(ob, "location", S1, (0, 0, -3.0 if ob is not ceil else 40.0))
    for t, em in tubes:
        key(t, "location", S0, (0, 0, 0)); key(t, "location", S1, (0, 0, 40.0))
        em.inputs["Strength"].default_value = 9.0; em.inputs["Strength"].keyframe_insert("default_value", frame=S0)
        em.inputs["Strength"].default_value = 0.0; em.inputs["Strength"].keyframe_insert("default_value", frame=S1 - 10)
    ar.data.energy = 900; ar.data.keyframe_insert("energy", frame=S0); ar.data.energy = 0; ar.data.keyframe_insert("energy", frame=S1)
    turf_fac.default_value = 0.0; turf_fac.keyframe_insert("default_value", frame=S0 + 10)
    turf_fac.default_value = 1.0; turf_fac.keyframe_insert("default_value", frame=S1)
    rough_fac.default_value = 0.0; rough_fac.keyframe_insert("default_value", frame=S0 + 10)
    rough_fac.default_value = 1.0; rough_fac.keyframe_insert("default_value", frame=S1)
    key(wall, "location", S0, (0, 0, 0)); key(wall, "location", S1, (0, 0, -4.5))
    # stands rise on both sides: tiered rows of crowd "pixels"
    crowd = []
    for side in (-1, 1):
        for r in range(9):
            x = side * (9 + r * 1.1); z = 0.4 + r * 0.75
            crowd.append(((x, LEN / 2, z - 0.3), (1.1, LEN + 30, 0.6), (0.16, 0.17, 0.22)))
            yy = -10
            while yy < LEN + 12:
                rgb = random.choice([(0.95, 0.75, 0.15), (0.9, 0.9, 0.95), (0.15, 0.3, 0.7), (0.85, 0.2, 0.2), (0.3, 0.3, 0.35)])
                crowd.append(((x, yy, z + 0.15), (0.35, 0.3, 0.45), rgb)); yy += random.uniform(0.38, 0.5)
    stands = add_boxes("stands", crowd, mat_attr("crowd", 0.7))
    key(stands, "location", S0, (0, 0, -8)); key(stands, "location", S1 + 10, (0, 0, 0))
    # yellow goalpost at the far end
    gp = [((0, LEN + 2, 1.6), (0.25, 0.25, 3.2), (1.0, 0.82, 0.05)), ((0, LEN + 2, 3.2), (5.6, 0.25, 0.25), (1.0, 0.82, 0.05)),
          ((-2.8, LEN + 2, 5.6), (0.22, 0.22, 4.8), (1.0, 0.82, 0.05)), ((2.8, LEN + 2, 5.6), (0.22, 0.22, 4.8), (1.0, 0.82, 0.05))]
    post = add_boxes("post", gp, mat_attr("post", 0.35))
    key(post, "location", S0 + 10, (0, 0, -9)); key(post, "location", S1 + 14, (0, 0, 0))
    # stadium light banks
    banks = []
    for side in (-1, 1):
        for y in (2, 20, 38):
            m, em = mat_emit(f"bank{side}{y}", (1.0, 0.97, 0.9), 0.0)
            b = add_boxes(f"bank{side}{y}", [((side * 16, y, 14), (0.4, 4.0, 2.2), (1, 1, 1))], m)
            b.data.materials.clear(); b.data.materials.append(m)
            em.inputs["Strength"].keyframe_insert("default_value", frame=S1 - 4)
            em.inputs["Strength"].default_value = 60.0; em.inputs["Strength"].keyframe_insert("default_value", frame=S1 + 6)
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 20)); sun = bpy.context.object
    sun.rotation_euler = (math.radians(35), 0, math.radians(10)); sun.data.color = (1.0, 0.96, 0.88)
    sun.data.energy = 0; sun.data.keyframe_insert("energy", frame=S1 - 6); sun.data.energy = 4.0; sun.data.keyframe_insert("energy", frame=S1 + 8)
    bg.inputs[0].default_value = (0.02, 0.025, 0.04, 1); bg.inputs[0].keyframe_insert("default_value", frame=S0)
    bg.inputs[0].default_value = (0.03, 0.05, 0.12, 1); bg.inputs[0].keyframe_insert("default_value", frame=S1)

# ---------------- render settings ----------------
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 2
r.resolution_x = round(RES_H * 9 / 16); r.resolution_y = RES_H; r.resolution_percentage = 100
r.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
r.use_motion_blur = True; r.motion_blur_shutter = 0.35
os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1 + 1, STEP):
    p = f"{OUT}/f_{f:04d}.png"
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p
    bpy.ops.render.render(write_still=True)
print("done", SHOT, F0, F1)
