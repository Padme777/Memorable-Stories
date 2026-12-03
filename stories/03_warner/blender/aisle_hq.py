"""HQ version for a real GPU (Eevee). Kurt Warner #03 - night-shift aisle -> stadium.
Windows:  blender.exe -b --factory-startup -P aisle_hq.py -- SHOT OUTDIR [RES_H] [SAMPLES] [F0] [F1]
SHOT: aisle (slow eased dolly, 150 f) | stadium (aisle turns into the field, 150 f). 30 fps, JPEG frames.
No brands: generic boxes, cans and bottles only.
"""
import sys, math, random, os
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
SHOT = argv[0] if len(argv) > 0 else "aisle"
OUT = argv[1] if len(argv) > 1 else os.path.join("plates", SHOT)
if not os.path.isabs(OUT): OUT = os.path.join(HERE, OUT)
RES_H = int(argv[2]) if len(argv) > 2 else 1920
SAMPLES = int(argv[3]) if len(argv) > 3 else 64
NF = 150
F0 = int(argv[4]) if len(argv) > 4 else 1
F1 = int(argv[5]) if len(argv) > 5 else NF
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, NF

def sock(node, name, typ, out=False):
    for so in (node.outputs if out else node.inputs):
        if so.name == name and so.type == typ and so.enabled: return so
    for so in (node.outputs if out else node.inputs):
        if so.name == name and so.type == typ: return so
    raise KeyError(name)

def mat_emit(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0]); return m, em

def mat_attr(name, rough=0.55, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "col"
    nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    try: b.inputs["Coat Weight"].default_value = coat
    except KeyError: pass
    return m

def floor_material():
    m = bpy.data.materials.new("floor"); m.use_nodes = True
    nt = m.node_tree; N, Lk = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs["Scale"].default_value = 1.6
    Lk.new(tc.outputs["Object"], vm.inputs[0])
    chk = N.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 1.0
    chk.inputs["Color1"].default_value = (0.82, 0.82, 0.76, 1); chk.inputs["Color2"].default_value = (0.58, 0.61, 0.59, 1)
    Lk.new(vm.outputs[0], chk.inputs["Vector"])
    # grout lines
    br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.012
    br.offset = 0.0; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.0
    Lk.new(vm.outputs[0], br.inputs["Vector"])
    tile = N.new("ShaderNodeMix"); tile.data_type = "RGBA"
    Lk.new(br.outputs["Fac"], sock(tile, "Factor", "VALUE")); Lk.new(chk.outputs["Color"], sock(tile, "A", "RGBA"))
    sock(tile, "B", "RGBA").default_value = (0.42, 0.44, 0.43, 1)
    sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sep.inputs[0])
    dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 4.5
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.025
    Lk.new(sep.outputs["Y"], dv.inputs[0]); Lk.new(dv.outputs[0], fr.inputs[0]); Lk.new(fr.outputs[0], lt.inputs[0])
    dv2 = N.new("ShaderNodeMath"); dv2.operation = "DIVIDE"; dv2.inputs[1].default_value = 2.25
    fl2 = N.new("ShaderNodeMath"); fl2.operation = "FLOOR"
    md2 = N.new("ShaderNodeMath"); md2.operation = "MODULO"; md2.inputs[1].default_value = 2.0
    Lk.new(sep.outputs["Y"], dv2.inputs[0]); Lk.new(dv2.outputs[0], fl2.inputs[0]); Lk.new(fl2.outputs[0], md2.inputs[0])
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 18.0
    Lk.new(tc.outputs["Object"], noise.inputs["Vector"])
    turf = N.new("ShaderNodeMix"); turf.data_type = "RGBA"
    sock(turf, "A", "RGBA").default_value = (0.04, 0.24, 0.07, 1); sock(turf, "B", "RGBA").default_value = (0.07, 0.34, 0.11, 1)
    Lk.new(md2.outputs[0], sock(turf, "Factor", "VALUE"))
    grain = N.new("ShaderNodeMix"); grain.data_type = "RGBA"; grain.blend_type = "MULTIPLY"
    sock(grain, "Factor", "VALUE").default_value = 0.35
    Lk.new(sock(turf, "Result", "RGBA", True), sock(grain, "A", "RGBA")); Lk.new(noise.outputs["Color"], sock(grain, "B", "RGBA"))
    lines = N.new("ShaderNodeMix"); lines.data_type = "RGBA"
    Lk.new(lt.outputs[0], sock(lines, "Factor", "VALUE")); Lk.new(sock(grain, "Result", "RGBA", True), sock(lines, "A", "RGBA"))
    sock(lines, "B", "RGBA").default_value = (0.92, 0.92, 0.90, 1)
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    Lk.new(sock(tile, "Result", "RGBA", True), sock(mix, "A", "RGBA")); Lk.new(sock(lines, "Result", "RGBA", True), sock(mix, "B", "RGBA"))
    Lk.new(sock(mix, "Result", "RGBA", True), bsdf.inputs["Base Color"])
    rr = N.new("ShaderNodeMix"); rr.data_type = "FLOAT"
    sock(rr, "A", "VALUE").default_value = 0.12; sock(rr, "B", "VALUE").default_value = 0.9
    Lk.new(sock(rr, "Result", "VALUE", True), bsdf.inputs["Roughness"])
    return m, sock(mix, "Factor", "VALUE"), sock(rr, "Factor", "VALUE")

def add_boxes(name, boxes, mat, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); cols = []
    for (c, s, rgb, *kind) in boxes:
        if kind and kind[0] == "cyl":
            r = bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.5, radius2=0.5, depth=1.0)
        else:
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
    if bevel:
        md = ob.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 2; md.limit_method = "ANGLE"
    for p in me.polygons: p.use_smooth = False
    return ob

PACK = [(0.80, 0.08, 0.06), (0.95, 0.62, 0.02), (0.05, 0.25, 0.75), (0.92, 0.92, 0.86), (0.08, 0.50, 0.18),
        (0.92, 0.30, 0.03), (0.40, 0.12, 0.55), (0.02, 0.55, 0.62), (0.96, 0.78, 0.40), (0.70, 0.04, 0.25)]
LEN = 44.0; AX = 1.75

def shelves(side):
    frame, prods, tags = [], [], []
    x0 = side * (AX + 0.3)
    frame.append(((x0 + side * 0.32, LEN / 2, 1.2), (0.06, LEN, 2.4), (0.62, 0.64, 0.66)))
    for k in range(5):
        z = 0.14 + k * 0.46
        frame.append(((x0, LEN / 2, z), (0.66, LEN, 0.04), (0.74, 0.76, 0.78)))
        frame.append(((x0 - side * 0.335, LEN / 2, z + 0.02), (0.012, LEN, 0.07), (0.96, 0.80, 0.18)))
        yy = 0.4
        while yy < LEN:                                   # little white price tags on the strip
            tags.append(((x0 - side * 0.343, yy, z + 0.02), (0.004, 0.09, 0.05), (0.97, 0.97, 0.95))); yy += random.uniform(0.6, 1.1)
        y = 0.1
        while y < LEN - 0.3:
            kind = random.choice(["box", "box", "box", "cyl", "bottle"])
            rgb = random.choice(PACK); rgb = tuple(min(1, c * random.uniform(0.85, 1.1)) for c in rgb)
            n = random.randint(3, 6)
            if kind == "box":
                w = random.choice([0.18, 0.22, 0.26, 0.32]); h = random.uniform(0.2, 0.36); d = random.uniform(0.28, 0.5)
            elif kind == "cyl":
                w = random.choice([0.09, 0.11]); h = random.uniform(0.12, 0.18); d = w
            else:
                w = 0.1; h = random.uniform(0.26, 0.36); d = w
            for _ in range(n):
                if y > LEN - 0.3: break
                if random.random() > 0.05:
                    cx = x0 - side * (0.3 - d / 2) * 0.9
                    if kind == "box":
                        prods.append(((cx, y + w / 2, z + 0.02 + h / 2), (d * 0.9, w * 0.92, h), rgb))
                        prods.append(((cx - side * d * 0.452, y + w / 2, z + 0.02 + h * 0.55), (0.004, w * 0.7, h * 0.35), (0.97, 0.96, 0.92)))  # label panel
                    elif kind == "cyl":
                        for row in range(2):
                            prods.append(((cx + side * row * w * 1.05, y + w / 2, z + 0.02 + h / 2), (w * .95, w * .95, h), rgb, "cyl"))
                    else:
                        prods.append(((cx, y + w / 2, z + 0.02 + h * 0.35), (w, w, h * 0.7), rgb, "cyl"))
                        prods.append(((cx, y + w / 2, z + 0.02 + h * 0.82), (w * 0.4, w * 0.4, h * 0.3), (0.95, 0.95, 0.95), "cyl"))
                y += w
            y += 0.02
    return frame, prods, tags

fm, turf_fac, rough_fac = floor_material()
fl = add_boxes("floor", [((0, LEN / 2 - 4, -0.05), (70, LEN + 70, 0.1), (1, 1, 1))], fm)
shelf_mat = mat_attr("shelf", 0.4); prod_mat = mat_attr("prod", 0.38, coat=0.3); tag_mat = mat_attr("tag", 0.6)
shelf_objs = []
for side in (-1, 1):
    fr, pr, tg = shelves(side)
    shelf_objs += [add_boxes(f"frame{side}", fr, shelf_mat, bevel=0.006), add_boxes(f"prod{side}", pr, prod_mat, bevel=0.004),
                   add_boxes(f"tags{side}", tg, tag_mat)]
wall = add_boxes("wall", [((0, LEN + 1.0, 2.0), (14, 0.2, 4.0), (0.66, 0.74, 0.72))], mat_attr("wall", 0.8))
ceil = add_boxes("ceil", [((0, LEN / 2, 3.4), (14, LEN + 24, 0.1), (0.34, 0.37, 0.38))], mat_attr("ceil", 0.9))
# hanging aisle signs (generic)
signs = []
for y in (8, 26):
    s = add_boxes(f"sign{y}", [((0, y, 2.75), (1.6, 0.04, 0.42), (0.10, 0.32, 0.55)), ((0, y - 0.025, 2.75), (1.45, 0.01, 0.30), (0.95, 0.95, 0.92))],
                  mat_attr(f"sign{y}", 0.5))
    bpy.ops.object.text_add(location=(0, y - 0.04, 2.68), rotation=(math.radians(90), 0, 0))
    tx = bpy.context.object; tx.data.body = "AISLE 7" if y == 8 else "AISLE 8"; tx.data.align_x = "CENTER"; tx.data.size = 0.2
    tx.data.extrude = 0.004
    tm = bpy.data.materials.new("signtxt"); tm.use_nodes = True; tm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.18, 0.35, 1)
    tx.data.materials.append(tm); tx.parent = s
    for c in (-0.6, 0.6): add_boxes(f"wire{y}{c}", [((c, y, 3.1), (0.01, 0.01, 0.6), (0.2, 0.2, 0.2))], mat_attr("wire", 0.5)).parent = s
    signs.append(s)
tubes = []
for i, y in enumerate([2 + 4.2 * k for k in range(11)]):
    m, em = mat_emit(f"tube{i}", (0.88, 0.97, 1.0), 14.0)
    t = add_boxes(f"tube{i}", [((0, y, 3.3), (0.14, 2.4, 0.05), (1, 1, 1))], m)
    tubes.append((t, em))
    bpy.ops.object.light_add(type="AREA", location=(0, y, 3.25)); al = bpy.context.object
    al.data.shape = "RECTANGLE"; al.data.size, al.data.size_y = 0.2, 2.4; al.data.energy = 220; al.data.color = (0.9, 0.97, 1.0)
    try: al.data.use_shadow_jitter = True
    except Exception: pass
    al.parent = t; al.location = (0, 0, 0); al.matrix_parent_inverse = t.matrix_world.inverted(); al.location = (0, y, 3.25)
    tubes[-1] = (t, em, al)

world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.02, 0.025, 0.04, 1); bg.inputs[1].default_value = 1.0
# fluorescent haze
wo = world.node_tree.nodes["World Output"]
vol = world.node_tree.nodes.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = 0.006
world.node_tree.links.new(vol.outputs[0], wo.inputs["Volume"])

cd = bpy.data.cameras.new("cam"); cd.lens = 26; cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0; cd.dof.focus_distance = 5.0

def key(obj, path, f, v):
    setattr(obj, path, v); obj.keyframe_insert(path, frame=f)

def ease_all(obj):
    ad = obj.animation_data if hasattr(obj, "animation_data") else None
    if not ad or not ad.action: return
    try:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.easing = "AUTO"
    except AttributeError: pass

if SHOT == "aisle":
    turf_fac.default_value = 0.0; rough_fac.default_value = 0.0
    cam.rotation_euler = (math.radians(87), 0, 0)
    key(cam, "location", 1, (0.25, -2.0, 1.5)); key(cam, "location", NF, (-0.05, 4.0, 1.45))
    key(cam, "rotation_euler", 1, (math.radians(87), 0, math.radians(1.5))); key(cam, "rotation_euler", NF, (math.radians(86), 0, math.radians(-0.5)))
    t3, em3, al3 = tubes[2]
    for f in range(1, NF + 1):
        on = not (f % 37 in (3, 4, 9) or f % 53 in (20, 21))
        em3.inputs["Strength"].default_value = 14.0 if on else 0.8; em3.inputs["Strength"].keyframe_insert("default_value", frame=f)
        al3.data.energy = 220 if on else 10; al3.data.keyframe_insert("energy", frame=f)
    tubes[6][1].inputs["Strength"].default_value = 0.3; tubes[6][2].data.energy = 0
else:
    S0, S1 = 25, 95
    cam.rotation_euler = (math.radians(86), 0, 0)
    key(cam, "location", 1, (0.0, -2.0, 1.5)); key(cam, "location", S0, (0.0, 1.5, 1.5))
    key(cam, "location", S1, (0.0, 8.0, 3.2)); key(cam, "location", NF, (0.0, 16.0, 6.0))
    key(cam, "rotation_euler", 1, (math.radians(86), 0, 0)); key(cam, "rotation_euler", S1, (math.radians(80), 0, 0))
    key(cam, "rotation_euler", NF, (math.radians(72), 0, 0))
    cd.dof.focus_distance = 8.0
    for ob in shelf_objs:
        key(ob, "location", S0, (0, 0, 0)); key(ob, "location", S1, (0, 0, -3.2))
    for ob in [ceil] + signs:
        key(ob, "location", S0, (0, 0, 0)); key(ob, "location", S1, (0, 0, 40.0))
    for t, em, al in tubes:                 # store lights stay put and cross-fade with the floodlights (never dark)
        em.inputs["Strength"].default_value = 14.0; em.inputs["Strength"].keyframe_insert("default_value", frame=S0 + 20)
        em.inputs["Strength"].default_value = 0.0; em.inputs["Strength"].keyframe_insert("default_value", frame=S1 + 5)
        al.data.energy = 220; al.data.keyframe_insert("energy", frame=S0 + 20); al.data.energy = 0; al.data.keyframe_insert("energy", frame=S1 + 5)
        key(t, "location", S1 - 2, (0, 0, 0)); key(t, "location", S1 + 6, (0, 0, 40.0))
    vol.inputs["Density"].default_value = 0.006; vol.inputs["Density"].keyframe_insert("default_value", frame=S0)
    vol.inputs["Density"].default_value = 0.0012; vol.inputs["Density"].keyframe_insert("default_value", frame=S1)
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 30)); sun = bpy.context.object
    sun.rotation_euler = (math.radians(38), 0, math.radians(18)); sun.data.color = (0.92, 0.95, 1.0); sun.data.angle = math.radians(3)
    sun.data.energy = 0.0; sun.data.keyframe_insert("energy", frame=S0 + 10); sun.data.energy = 1.6; sun.data.keyframe_insert("energy", frame=S1)
    turf_fac.default_value = 0.0; turf_fac.keyframe_insert("default_value", frame=S0 + 12)
    turf_fac.default_value = 1.0; turf_fac.keyframe_insert("default_value", frame=S1)
    rough_fac.default_value = 0.0; rough_fac.keyframe_insert("default_value", frame=S0 + 12)
    rough_fac.default_value = 1.0; rough_fac.keyframe_insert("default_value", frame=S1)
    key(wall, "location", S0, (0, 0, 0)); key(wall, "location", S1, (0, 0, -4.5))
    crowd = []
    for side in (-1, 1):
        for r in range(12):
            x = side * (9 + r * 1.0); z = 0.4 + r * 0.7
            crowd.append(((x, LEN / 2, z - 0.3), (1.0, LEN + 40, 0.6), (0.14, 0.15, 0.20)))
            yy = -14
            while yy < LEN + 16:
                rgb = random.choice([(0.95, 0.75, 0.15), (0.9, 0.9, 0.95), (0.15, 0.3, 0.7), (0.85, 0.2, 0.2), (0.3, 0.3, 0.35), (0.95, 0.75, 0.15)])
                hgt = random.uniform(0.38, 0.5)
                crowd.append(((x, yy, z + 0.02 + hgt / 2), (0.3, 0.3, hgt), rgb))
                crowd.append(((x, yy, z + 0.08 + hgt), (0.18, 0.18, 0.18), (0.85, 0.65, 0.5)))
                yy += random.uniform(0.36, 0.46)
    stands = add_boxes("stands", crowd, mat_attr("crowd", 0.7))
    key(stands, "location", S0, (0, 0, -10)); key(stands, "location", S1 + 15, (0, 0, 0))
    gp = [((0, LEN + 2, 1.6), (0.25, 0.25, 3.2), (1.0, 0.82, 0.05)), ((0, LEN + 2, 3.2), (5.6, 0.25, 0.25), (1.0, 0.82, 0.05)),
          ((-2.8, LEN + 2, 5.6), (0.22, 0.22, 4.8), (1.0, 0.82, 0.05)), ((2.8, LEN + 2, 5.6), (0.22, 0.22, 4.8), (1.0, 0.82, 0.05))]
    post = add_boxes("post", gp, mat_attr("post", 0.3), bevel=0.03)
    key(post, "location", S0 + 15, (0, 0, -9)); key(post, "location", S1 + 20, (0, 0, 0))
    for side in (-1, 1):
        for y in (0, 18, 36, 52):
            m, em = mat_emit(f"bank{side}{y}", (1.0, 0.97, 0.9), 0.0)
            b = add_boxes(f"bank{side}{y}", [((side * 22, y, 18), (0.4, 5.0, 2.6), (1, 1, 1))], m)
            em.inputs["Strength"].keyframe_insert("default_value", frame=S0 + 30)
            em.inputs["Strength"].default_value = 60.0; em.inputs["Strength"].keyframe_insert("default_value", frame=S1)
            bpy.ops.object.light_add(type="SPOT", location=(side * 21, y, 17.5)); sp = bpy.context.object
            sp.data.spot_size = math.radians(70); sp.data.spot_blend = 0.6; sp.data.color = (1, 0.97, 0.9)
            d = Vector((0, LEN / 2, 0)) - sp.location; sp.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            sp.data.energy = 0; sp.data.keyframe_insert("energy", frame=S0 + 30); sp.data.energy = 30000; sp.data.keyframe_insert("energy", frame=S1)
    bg.inputs[0].default_value = (0.02, 0.025, 0.04, 1); bg.inputs[0].keyframe_insert("default_value", frame=S0)
    bg.inputs[0].default_value = (0.03, 0.06, 0.16, 1); bg.inputs[0].keyframe_insert("default_value", frame=S1)
for ob in list(sc.objects): ease_all(ob)

r = sc.render
r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
ee = sc.eevee
for k_, v_ in (("taa_render_samples", SAMPLES), ("use_raytracing", True), ("use_shadows", True), ("volumetric_tile_size", "4"),
               ("use_volumetric_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 8), ("fast_gi_method", "GLOBAL_ILLUMINATION")):
    try: setattr(ee, k_, v_)
    except Exception: pass
try: ee.ray_tracing_options.resolution_scale = "1"
except Exception: pass
r.resolution_x = round(RES_H * 9 / 16); r.resolution_y = RES_H; r.resolution_percentage = 100
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 93
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
os.makedirs(OUT, exist_ok=True)
import time
for f in range(F0, F1 + 1):
    p = os.path.join(OUT, f"f_{f:04d}.jpg")
    if os.path.exists(p): continue
    t0 = time.time(); sc.frame_set(f); r.filepath = p
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
print("done", SHOT, F0, F1, flush=True)
