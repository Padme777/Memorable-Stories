"""#04 hook v3 - "time tunnel": a vortex of gold coins swirls around the screaming 1869 banker, accelerates,
flings him away, and the camera dives through the coin tunnel into a bright modern store with a wall of TVs.
One continuous 3D shot (no cuts). GPU-independent toon shading (N.L from the geometry normal -> emission).
  blender.exe -b --factory-startup -P bf_vortex.py -- <out_dir> [res_h=1920] [samples=64] [f0] [f1]
Textures in ./tex (banker.png, screen.png, banner.png). 30 fps, NF frames, motion blur scaled with speed.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else os.path.join("plates", "vortex")
RES_H = int(argv[1]) if len(argv) > 1 else 1920
SAMPLES = int(argv[2]) if len(argv) > 2 else 64
NF = 120
F0 = int(argv[3]) if len(argv) > 3 else 1
F1 = int(argv[4]) if len(argv) > 4 else NF
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
FPS = 30

sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, NF

def srgb(c): return tuple(((v / 255) ** 2.2) for v in c)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def smoother(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)

_l = (0.35, -0.75, 0.62); _n = sum(v * v for v in _l) ** .5
LIGHT_DIR = tuple(v / _n for v in _l)

# ---------------------------------------------------------------- materials (no BSDF: identical on any GPU)
def toon(name, dark, mid, light, steps=(0.42, 0.8)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial")
    geo = N.new("ShaderNodeNewGeometry")
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = LIGHT_DIR
    L.new(geo.outputs["Normal"], dot.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1.0; mr.inputs["From Max"].default_value = 1.0
    L.new(dot.outputs["Value"], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*dark, 1); e[1].position = steps[0]; e[1].color = (*mid, 1)
    e3 = e.new(steps[1]); e3.color = (*light, 1)
    L.new(mr.outputs["Result"], ramp.inputs[0])
    em = N.new("ShaderNodeEmission"); L.new(ramp.outputs[0], em.inputs["Color"])
    L.new(em.outputs[0], out.inputs["Surface"])
    return m

def flat(name, c, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*c, 1); em.inputs["Strength"].default_value = strength
    L.new(em.outputs[0], out.inputs["Surface"]); return m

def image_mat(name, path, alpha=False, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial")
    tex = N.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path); tex.interpolation = "Cubic"
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    L.new(tex.outputs["Color"], em.inputs["Color"])
    if alpha:
        tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
        L.new(tex.outputs["Alpha"], mix.inputs["Fac"]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], out.inputs["Surface"])
        for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
            try: setattr(m, attr, val)
            except Exception: pass
    else:
        L.new(em.outputs[0], out.inputs["Surface"])
    return m


def coin_face_mat(name, dark, mid, light, steps=(0.42, 0.8)):
    """toon gold + engraved relief: emboss map overlaid on the ramp colour, sampled in coin-local coords"""
    m = toon(name, dark, mid, light, steps)
    N = m.node_tree.nodes; L = m.node_tree.links
    ramp = [n for n in N if n.bl_idname == "ShaderNodeValToRGB"][0]; em = [n for n in N if n.bl_idname == "ShaderNodeEmission"][0]
    tc = N.new("ShaderNodeTexCoord")
    ma = N.new("ShaderNodeVectorMath"); ma.operation = "MULTIPLY_ADD"
    ma.inputs[1].default_value = (1 / (2 * R), 1 / (2 * R), 1.0); ma.inputs[2].default_value = (0.5, 0.5, 0.0)
    # read correctly on both faces: u = x * sign(Nz_object)
    sepn = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sepn.inputs[0])
    sg = N.new("ShaderNodeMath"); sg.operation = "SIGN"; L.new(sepn.outputs["Z"], sg.inputs[0])
    ng = N.new("ShaderNodeMath"); ng.operation = "MULTIPLY"; ng.inputs[1].default_value = 1.0; L.new(sg.outputs[0], ng.inputs[0])
    cv_ = N.new("ShaderNodeCombineXYZ"); L.new(ng.outputs[0], cv_.inputs["X"]); cv_.inputs["Y"].default_value = 1.0; cv_.inputs["Z"].default_value = 1.0
    fl = N.new("ShaderNodeVectorMath"); fl.operation = "MULTIPLY"
    L.new(tc.outputs["Object"], fl.inputs[0]); L.new(cv_.outputs[0], fl.inputs[1])
    L.new(fl.outputs[0], ma.inputs[0])
    img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(os.path.join(TEX, "coin_face.png"))
    img.image.colorspace_settings.name = "Non-Color"; img.extension = "CLIP"; img.interpolation = "Cubic"
    L.new(ma.outputs[0], img.inputs["Vector"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "LINEAR_LIGHT"; mix.inputs["Factor"].default_value = 0.45
    L.new(ramp.outputs[0], mix.inputs["A"]); L.new(img.outputs["Color"], mix.inputs["B"])
    L.new(mix.outputs["Result"], em.inputs["Color"])
    return m

def coin_edge_mat(name, dark, mid, light, steps=(0.42, 0.78)):
    """reeded edge: fine vertical ridges from the angle around the coin axis"""
    m = toon(name, dark, mid, light, steps)
    N = m.node_tree.nodes; L = m.node_tree.links
    ramp = [n for n in N if n.bl_idname == "ShaderNodeValToRGB"][0]; em = [n for n in N if n.bl_idname == "ShaderNodeEmission"][0]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    at = N.new("ShaderNodeMath"); at.operation = "ARCTAN2"; L.new(sep.outputs["Y"], at.inputs[0]); L.new(sep.outputs["X"], at.inputs[1])
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 80.0; L.new(at.outputs[0], mu.inputs[0])
    sn = N.new("ShaderNodeMath"); sn.operation = "SINE"; L.new(mu.outputs[0], sn.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; mr.inputs["To Min"].default_value = 0.62
    L.new(sn.outputs[0], mr.inputs["Value"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    L.new(ramp.outputs[0], mix.inputs["A"]); L.new(mr.outputs["Result"], mix.inputs["B"])
    L.new(mix.outputs["Result"], em.inputs["Color"])
    return m

def add_glint(m, thr=0.982, width=0.01):
    N = m.node_tree.nodes; L = m.node_tree.links
    em = [n for n in N if n.bl_idname == "ShaderNodeEmission"][0]
    src = em.inputs["Color"].links[0].from_socket
    geo = N.new("ShaderNodeNewGeometry")
    hx, hy, hz = LIGHT_DIR[0], LIGHT_DIR[1] - 1.0, LIGHT_DIR[2]; hn = (hx * hx + hy * hy + hz * hz) ** .5
    d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = (hx / hn, hy / hn, hz / hn)
    L.new(geo.outputs["Normal"], d.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = thr; mr.inputs["From Max"].default_value = thr + width
    L.new(d.outputs["Value"], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["B"].default_value = (1.0, 0.95, 0.75, 1)
    gm = N.new("ShaderNodeMath"); gm.operation = "MULTIPLY"; gm.inputs[1].default_value = 0.55; L.new(mr.outputs["Result"], gm.inputs[0])
    L.new(gm.outputs[0], mx.inputs["Factor"]); L.new(src, mx.inputs["A"]); L.new(mx.outputs["Result"], em.inputs["Color"])

GOLD = toon("gold", srgb((168, 94, 6)), srgb((240, 166, 18)), srgb((255, 216, 80)))
GOLD_EDGE = toon("gold_edge", srgb((150, 84, 6)), srgb((226, 150, 14)), srgb((252, 196, 54)), steps=(0.42, 0.78))
BEZEL = toon("bezel", srgb((8, 8, 10)), srgb((26, 26, 32)), srgb((60, 60, 70)))
FLOOR = toon("floor", srgb((150, 158, 170)), srgb((200, 208, 218)), srgb((236, 240, 246)), steps=(0.3, 0.7))
WALL = toon("wall", srgb((170, 214, 228)), srgb((200, 236, 246)), srgb((232, 250, 255)), steps=(0.3, 0.7))
LAMP = flat("lamp", (1, 1, 1), 2.5)
SCREEN = image_mat("screen", os.path.join(TEX, "screen.png"), strength=1.15)
BANNER = image_mat("banner", os.path.join(TEX, "banner.png"))
BANKER = image_mat("banker", os.path.join(TEX, "banker.png"), alpha=True)

sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*srgb((92, 10, 20)), 1); bg.inputs[1].default_value = 1.0

# ---------------------------------------------------------------- timeline (seconds)
T_ACC0, T_ACC1 = 0.75, 1.9        # vortex accelerates
T_FLING0, T_FLING1 = 1.25, 2.05   # banker is flung out of the vortex
T_DIVE0, T_DIVE1 = 1.75, 2.85     # camera dives through the tunnel
CAM_Y0, CAM_Y1 = -3.9, 31.8       # camera travel along +y
def omega(t):                      # vortex angular speed (rad/s): slow and sharp at frame 0
    return 0.55 + 8.5 * smoother((t - T_ACC0) / (T_ACC1 - T_ACC0)) * (1 - 0.6 * smooth((t - 3.0) / 0.6))
def theta(t, n=400):              # integral of omega
    if t <= 0: return 0.0
    dt = t / n; return sum(omega((i + .5) * dt) for i in range(n)) * dt

def cam_y(t):
    push = 0.35 * smooth(t / T_DIVE0)                            # gentle push-in while the vortex builds
    u = max(0.0, t - T_DIVE0); creep = 0.3 * u * smooth(u / 0.6)  # never stops: keeps creeping toward the display
    return CAM_Y0 + push + (CAM_Y1 - CAM_Y0 - 0.35) * smoother((t - T_DIVE0) / (T_DIVE1 - T_DIVE0)) + creep

# ---------------------------------------------------------------- coins: rings forming a spiral tunnel along +y
R, T = 0.44, 0.07
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=R, depth=T, end_fill_type="TRIFAN")
proto = bpy.context.object; mesh = proto.data
COIN_FACE = coin_face_mat("coin_face", srgb((214, 140, 16)), srgb((244, 176, 30)), srgb((255, 214, 80)))
COIN_EDGE = coin_edge_mat("coin_edge", srgb((150, 84, 6)), srgb((226, 150, 14)), srgb((252, 196, 54)))
add_glint(COIN_FACE); add_glint(COIN_EDGE, 0.93, 0.02)
mesh.materials.append(COIN_FACE); mesh.materials.append(COIN_EDGE)
for p in mesh.polygons:
    p.material_index = 0 if abs(p.normal.z) > 0.5 else 1
    p.use_smooth = abs(p.normal.z) < 0.5
bpy.data.objects.remove(proto, do_unlink=True)

rnd = random.Random(23)
rings = []
NR = 26
for k in range(NR):
    y = 0.35 + k * 1.15
    rad = 1.85 + 0.10 * k
    ring = bpy.data.objects.new(f"ring{k}", None); sc.collection.objects.link(ring); ring.location = (0, y, 0.95)
    rings.append(ring)
    n = 9 + k // 3
    for j in range(n):
        a = 2 * math.pi * j / n + k * 0.42                       # helix twist -> visible spiral arms
        rr = rad * rnd.uniform(.92, 1.08)
        o = bpy.data.objects.new("coin", mesh); sc.collection.objects.link(o); o.parent = ring
        o.location = (rr * math.cos(a), rnd.uniform(-.35, .35), rr * math.sin(a))
        # face the camera (-y) with a tilt; tumble around a local axis over the shot (2 keys, linear)
        base = Euler((math.radians(90) + rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), rnd.uniform(0, 6.28)))
        o.rotation_euler = base; o.keyframe_insert("rotation_euler", frame=1)
        turns = rnd.uniform(1.5, 4.0) * (1 if rnd.random() < .5 else -1)
        o.rotation_euler = Euler((base.x + turns * 2 * math.pi, base.y, base.z)); o.keyframe_insert("rotation_euler", frame=NF)
        for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
# rings rotate about the tunnel axis (+y), keyed every frame from the integrated speed (smooth, no jerk)
for k, ring in enumerate(rings):
    mult = 1.0 + 0.06 * math.sin(k * 1.3)
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        ring.rotation_euler = Euler((0, theta(t) * mult + k * 0.1, 0)); ring.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- the banker card (inside the scene: real depth)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.5, 0.95)); card = bpy.context.object; card.name = "banker"
card.scale = (2.5, 3.5, 1); card.rotation_euler = Euler((math.radians(90), 0, 0))
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)   # upright pose baked in; keys only roll it
card.data.materials.append(BANKER)
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    u = smoother((t - T_FLING0) / (T_FLING1 - T_FLING0))
    wob = 0.04 * math.sin(t * 2.4) * (1 - u)                    # tiny living sway before the fling
    card.location = (2.6 * u * u, 0.5 + 6.0 * u, 0.95 - 1.6 * u * u)
    card.rotation_euler = Euler((0, wob + 3.6 * math.pi * u * u, 0))   # spun by the vortex
    s_ = 1.0 - 0.55 * u; card.scale = (s_, s_, s_)
    card.keyframe_insert("location", frame=f); card.keyframe_insert("rotation_euler", frame=f); card.keyframe_insert("scale", frame=f)

# ---------------------------------------------------------------- the store at the end of the tunnel (v2: Black Friday electronics)
def box(name, loc, scale, mat, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = scale
    if rot: o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(mat); return o
def card(name, loc, w, h, mat, rz=0.0):                    # vertical image plane facing -y (toward the camera), baked
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = (w, h, 1); o.rotation_euler = Euler((math.radians(90), 0, rz))
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(mat); return o
T_ = lambda n: os.path.join(TEX, n)
WALLD = toon("wall_dark", srgb((18, 16, 24)), srgb((30, 28, 40)), srgb((46, 44, 60)), steps=(0.3, 0.7))
FLOORD = toon("floor_dark", srgb((22, 22, 28)), srgb((38, 38, 48)), srgb((58, 58, 72)), steps=(0.3, 0.7))
WOOD = toon("wood", srgb((110, 62, 32)), srgb((168, 106, 56)), srgb((214, 152, 92)))
METAL = toon("metal", srgb((40, 42, 50)), srgb((80, 84, 96)), srgb((130, 136, 150)))
REDP = toon("red_panel", srgb((90, 8, 18)), srgb((150, 16, 32)), srgb((196, 36, 54)))
TILE = flat("tile_line", srgb((70, 70, 86)), 1.0)
LED_R = flat("led_red", srgb((255, 40, 60)), 2.2)
LED_W = flat("led_white", (1, 1, 1), 2.2)
HERO = image_mat("hero", T_("hero.png"), strength=1.2)
DEMO = [image_mat(f"demo{i}", T_(f"demo{i}.png"), strength=1.1) for i in (1, 2, 3)]
NEON = image_mat("neon", T_("neon.png"), alpha=True, strength=2.0)
TAG = image_mat("tag", T_("tag.png"), alpha=True, strength=0.95)
BOXP = image_mat("boxprint", T_("box.png"), strength=0.85)
STRIP = image_mat("strip", T_("strip.png"), strength=0.95)
POSTER = image_mat("poster", T_("poster.png"), strength=0.9)
YB = 41.0                                                    # back wall
box("floor", (0, 35.4, -3.1), (7, 11.6, 0.2), FLOORD)
for k in range(10): box(f"tile{k}", (0, 30.6 + k * 1.15, -2.995), (6.4, 0.025, 0.01), TILE)
box("ceiling", (0, 35.4, 4.0), (7, 11.6, 0.2), WALLD)
for x in (-1.1, 1.1): box(f"lightstrip{x}", (x, 35.4, 3.88), (0.22, 11.0, 0.04), LED_W)
box("ledstrip_c", (0, 35.4, 3.88), (0.08, 11.0, 0.03), LED_R)
box("back", (0, YB + 0.15, 0.5), (7, 0.3, 7.2), WALLD)
for x in (-2.75, -2.15, 2.15, 2.75): box(f"wled{x}", (x, YB - 0.02, 1.2), (0.06, 0.04, 4.6), LED_R)
for sx in (-1, 1): box(f"side{sx}", (sx * 3.4, 35.4, 0.5), (0.3, 11.6, 7.2), WALLD)
card("neon", (0, YB - 0.05, 2.95), 3.2, 0.8, NEON)
# end-cap display: red back panel, wooden shelves, metal uprights, yellow DOORBUSTER lips
box("endcap_back", (0, 40.45, -0.45), (4.7, 0.1, 5.1), REDP)
box("shelf_top", (0, 39.7, -0.06), (4.6, 1.4, 0.12), WOOD)
box("shelf_low", (0, 39.7, -1.55), (4.6, 1.4, 0.12), WOOD)
box("plinth", (0, 39.7, -2.8), (4.6, 1.4, 0.4), METAL)
for x in (-2.33, 2.33): box(f"upright{x}", (x, 39.7, -0.9), (0.08, 1.4, 4.2), METAL)
for z in (-0.15, -1.64): card(f"lip{z}", (0, 38.985, z), 4.6, 0.3, STRIP)
# hero TV on its stand
box("hero_bezel", (0, 39.75, 1.02), (3.12, 0.1, 1.8), BEZEL)
card("hero_screen", (0, 39.695, 1.02), 3.0, 1.69, HERO)
box("hero_neck", (0, 39.85, 0.07), (0.16, 0.08, 0.16), BEZEL); box("hero_foot", (0, 39.8, 0.015), (1.1, 0.42, 0.03), BEZEL)
# boxed TVs under the shelf
for i, x in enumerate((-1.48, 0.0, 1.48)):
    box(f"tvbox{i}", (x, 39.55, -1.04), (1.36, 0.6, 0.86), BEZEL); card(f"tvboxp{i}", (x, 39.245, -1.04), 1.34, 0.86, BOXP)
    box(f"tvbox_lo{i}", (x, 39.55, -2.17), (1.36, 0.6, 0.86), BEZEL); card(f"tvboxpl{i}", (x, 39.245, -2.17), 1.34, 0.86, BOXP)
# side shelving: small TVs angled toward the aisle
for sx in (-1, 1):
    box(f"sunit{sx}", (sx * 2.45, 37.4, -0.5), (1.3, 3.8, 5.0), WALLD)
    for z in (-2.05, -0.55, 0.95):
        box(f"sshelf{sx}{z}", (sx * 1.86, 37.4, z), (0.5, 3.8, 0.06), WOOD)
        for j, y in enumerate((36.3, 37.5, 38.7)):
            rz = math.radians(-sx * 42)
            c_ = (sx * 1.86, y, z + 0.36)
            box(f"stv{sx}{z}{j}", c_, (0.95, 0.06, 0.6), BEZEL, rot=Euler((0, 0, rz)))
            off = Vector((math.sin(-rz) * 0.0, -0.035, 0)); off.rotate(Euler((0, 0, rz)))
            card(f"sscr{sx}{z}{j}", tuple(Vector(c_) + off), 0.87, 0.52, DEMO[(j + int(z * 3) + sx) % 3], rz=rz)
# hanging posters
for sx in (-1, 1):
    card(f"poster{sx}", (sx * 1.95, 36.6, 2.6), 0.85, 1.28, POSTER)
    box(f"pwire{sx}", (sx * 1.95, 36.6, 3.6), (0.01, 0.01, 0.7), METAL)

# price tag hanging from the hero TV's right corner, set swinging when a coin hits it
PIV = Vector((1.5, 39.56, 1.86)); TAG_HIT = 2.95
tag_root = bpy.data.objects.new("tag_root", None); sc.collection.objects.link(tag_root); tag_root.location = PIV
tg = card("tag", (0, 0, -0.78), 0.66, 0.9, TAG); tg.parent = tag_root
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.006, depth=0.3, location=(0, 0, -0.15)); st = bpy.context.object
st.data.materials.append(METAL); st.parent = tag_root
def tag_angle(t):
    idle = 0.03 * math.sin(t * 1.7)
    if t < TAG_HIT: return idle
    u = t - TAG_HIT
    return idle + 0.42 * math.exp(-u / 0.85) * math.sin(2 * math.pi * 1.25 * u)
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    tag_root.rotation_euler = Euler((0, tag_angle(t), 0)); tag_root.keyframe_insert("rotation_euler", frame=f)

# coins flung out of the tunnel after the camera: they fly in over the lens and land on the shelf
SHELF_Z, FLOOR_Z, CS = 0.0, -3.0, 0.58                       # coin scale in the store
CH = T * CS / 2
def on_shelf(x, y): return abs(x) < 2.28 and 39.0 < y < 40.4
def simulate(p0, v0, t0, hit=None):
    """ballistic + bounces, 600 Hz; returns {frame: (pos, first_impact_time)}"""
    p, v = Vector(p0), Vector(v0); t = t0; dt = 1 / 600; t_imp = None; out = {}; rest = False; hit_done = False
    while t <= (NF - 1) / FPS + 1e-6:
        f = round(t * FPS) + 1
        if abs((f - 1) / FPS - t) < dt / 2: out[f] = (p.copy(), t_imp)
        if not rest:
            v.z -= 9.81 * dt; p += v * dt
            if hit and not hit_done and t >= hit[0]:
                v = Vector(hit[1]); hit_done = True
            ground = SHELF_Z if on_shelf(p.x, p.y) else FLOOR_Z
            if p.z - CH <= ground and v.z < 0:
                p.z = ground + CH
                if t_imp is None: t_imp = t
                v.z = -0.36 * v.z; v.x *= 0.5; v.y *= 0.5
                if v.z < 0.35: rest = True
            if on_shelf(p.x, p.y): p.y = min(max(p.y, 39.08), 39.4)
        t += dt
    return out
def cam_pos(t):
    dive = smoother((t - T_DIVE0) / (T_DIVE1 - T_DIVE0))
    return Vector((0, cam_y(t), 0.2 + 0.2 * dive + 0.75 * smooth((t - 2.5) / 1.3)))
COINS = [  # (spawn time, x offset, landing target, flight time, hit)
    (2.40, 0.6, (1.55, 39.45, 1.15), 0.55, (TAG_HIT, (0.45, -0.2, 0.9))),   # strikes the tag, pops onto the shelf end
    (2.44, -0.5, (-1.85, 39.18, CH), 0.56, None),
    (2.50, 0.2, (-0.95, 39.25, CH), 0.58, None),
    (2.56, -0.2, (0.6, 39.15, CH), 0.60, None),
    (2.62, 0.4, (-0.2, 39.3, CH), 0.62, None),
    (2.68, -0.6, (1.1, 39.2, CH), 0.64, None),
    (2.74, 0.7, (-1.4, 39.32, CH), 0.66, None),
]
landings = []
for ci, (ts, xo, tgt, tf, hit) in enumerate(COINS):
    cp = cam_pos(ts); p0 = Vector((xo, cp.y - 0.6, cp.z + 1.1))
    v0 = (Vector(tgt) - p0 - Vector((0, 0, -4.905 * tf * tf))) / tf
    traj = simulate(p0, v0, ts, hit)
    o = bpy.data.objects.new(f"scoin{ci}", mesh); sc.collection.objects.link(o)
    r_ = random.Random(100 + ci); a0 = (r_.uniform(-3, 3), r_.uniform(-3, 3), r_.uniform(0, 6.28))
    w_ = (r_.uniform(8, 14) * r_.choice([-1, 1]), r_.uniform(4, 9) * r_.choice([-1, 1]), r_.uniform(1, 3))
    wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    t_imp_final = None
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        if f not in traj:                                     # not spawned yet: parked at spawn, invisible
            o.location = p0; o.scale = (0, 0, 0); o.rotation_euler = a0
        else:
            pos, t_imp = traj[f]; o.location = pos; o.scale = (CS, CS, CS)
            fl = [a0[i] + w_[i] * (t - ts) for i in range(3)]
            if t_imp is None: o.rotation_euler = Euler(fl)
            else:
                t_imp_final = t_imp; u = t - t_imp
                at = [wrap(a0[i] + w_[i] * (t_imp - ts)) for i in range(2)]
                k = smooth(u / 0.3); wob = 0.32 * math.exp(-u / 0.45); ph = 2 * math.pi * 2.5 * u * (1 + 1.5 * u)
                o.rotation_euler = Euler((at[0] * (1 - k) + wob * math.cos(ph) * k, at[1] * (1 - k) + wob * math.sin(ph) * k,
                                          a0[2] + w_[2] * (t - ts)))
        for prop in ("location", "rotation_euler", "scale"): o.keyframe_insert(prop, frame=f)
    landings.append(round(t_imp_final, 3) if t_imp_final else None)
print("COIN LANDINGS", landings, "TAG HIT", TAG_HIT, flush=True)

# ---------------------------------------------------------------- camera: one continuous eased path
cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 36; cam_d.lens = 30; cam_d.clip_start = 0.05; cam_d.clip_end = 200
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    dive = smoother((t - T_DIVE0) / (T_DIVE1 - T_DIVE0))
    roll = 0.8 * math.sin(math.pi * dive) * dive                 # the camera rolls with the spin during the dive, settles level
    lift = smooth((t - 2.5) / 1.3)                               # rises a little after landing: the shelf (and the coins) come into view
    cam.location = (0, cam_y(t), 0.2 + 0.2 * dive + 0.75 * lift)
    cam.rotation_euler = Euler((math.radians(90 - 5.5 * lift), roll, 0))
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- render
r = sc.render
r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
ee = sc.eevee
for k_, v_ in (("taa_render_samples", SAMPLES), ("use_shadows", False), ("use_raytracing", False), ("use_gtao", False), ("use_bloom", False)):
    try: setattr(ee, k_, v_)
    except Exception: pass
try: r.use_motion_blur = True; r.motion_blur_shutter = 0.5
except Exception: pass
r.film_transparent = False
r.resolution_x = round(RES_H * 9 / 16); r.resolution_y = RES_H; r.resolution_percentage = 100
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.compression = 40
sc.view_settings.view_transform = "Standard"
os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    r.filepath = os.path.join(os.path.abspath(OUT), f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f}/{NF}", flush=True)
print("SHOT DONE vortex")
