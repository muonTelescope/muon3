# Cycles renders of the three holders (run on Chimera):  blender -b --factory-startup --python hw/case/holder/render.py -- HOLDER_DIR STATION_GLB OUTDIR SCREEN_PNG COVER_STL [scale] [samples] [views: cake_01:front,...]
import bpy, json, math, os, sys
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; HOLD, GLB, OUT, SCREEN, COVER = a[:5]; SCALE = float(a[5]) if len(a) > 5 else 1; SAMP = int(a[6]) if len(a) > 6 else 128; VIEWS = (a[7] if len(a) > 7 else "cake_01:front").split(",")
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tri", "render.py")).read().split("# board x -> -x")[0]; src = "\n".join(l for l in src.split("\n") if not l.startswith(("a = sys.argv", "VIEWS =", "CX, CZ"))); mm = .001; W, H = 79.0, 46.0; CASE = HOLD; P = {}; exec(src.replace("P = json.load", "P_ = lambda: json.load")); os.makedirs(OUT, exist_ok=True)
def noise(x, scale, dist, strength=1., det=4):
    N = x.node_tree; g = N.nodes.new("ShaderNodeTexCoord"); n = N.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = det; b = N.nodes.new("ShaderNodeBump"); b.inputs["Distance"].default_value = dist * mm; b.inputs["Strength"].default_value = strength
    N.links.new(g.outputs["Object"], n.inputs["Vector"]); N.links.new(n.outputs[0], b.inputs["Height"]); N.links.new(b.outputs["Normal"], N.nodes["Principled BSDF"].inputs["Normal"]); return x
def mats(): return dict(tile=noise(mat("film", (.010, .010, .012), .16, 0, 1, .5), 14, .5), tape=noise(mat("tape", (.022, .022, .024), .62), 900, .12), foam=noise(mat("xps", (.10, .36, .60), .8), 700, .25), petg=mat("petg", (.93, .36, .06), .42), web=noise(mat("web", (.03, .03, .034), .8), 1200, .2), alu=noise(mat("alu", (.80, .81, .83), .30, 1), 700, .01), ply=noise(mat("ply", (.62, .42, .22), .5), 60, .1),
    rubber=mat("rubber", (.015, .015, .016), .7), steel=mat("steel", (.62, .63, .65), .28, 1), coax=mat("coax", (.72, .72, .74), .4), gold=mat("gold", (.95, .70, .32), .25, 1), clear=mat("clear", (.90, .87, .79), .32), glass=mat("glass", (.012, .012, .014), .12, 0, 1, .6), label=mat("label", (.86, .86, .82), .6), white=mat("white", (.80, .80, .80), .5))
def bevel(o, w, n=2): b = o.modifiers.new("b", "BEVEL"); b.width = w * mm; b.segments = n; b.limit_method = "ANGLE"; return o
def box(x0, x1, y0, y1, z0, z1, m, bev=.4): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2 * mm, (y0 + y1) / 2 * mm, (z0 + z1) / 2 * mm)); o = bpy.context.object; o.scale = ((x1 - x0) * mm, (y1 - y0) * mm, (z1 - z0) * mm); bpy.ops.object.transform_apply(location=False, scale=True); o.data.materials.append(m); return bevel(o, bev, 3)
def cyl(p, r, l, m, ax="Y", n=40): bpy.ops.mesh.primitive_cylinder_add(radius=r * mm, depth=l * mm, vertices=n, location=Vector(p) * mm, rotation=dict(X=(0, math.pi / 2, 0), Y=(math.pi / 2, 0, 0), Z=(0, 0, 0))[ax]); o = bpy.context.object; o.data.materials.append(m); return bevel(o, min(.5, r * .25), 3)
def tube(pts, r, m):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * mm; cu.bevel_resolution = 6; s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1); [setattr(q, "co", (*(Vector(p) * mm), 1)) for p, q in zip(pts, s.points)]; s.use_endpoint_u = True; s.order_u = 3; cu.use_fill_caps = True; o = bpy.data.objects.new("c", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m)
def face(P, z, m): me = bpy.data.meshes.new("f"); me.from_pydata([(x * mm, y * mm, z * mm) for x, y in P], [], [tuple(range(len(P)))]); me.materials.append(m); o = bpy.data.objects.new("f", me); bpy.context.scene.collection.objects.link(o)
def inset(h, d): cx, cy = (sum(p[i] for p in h) / 4 for i in (0, 1)); xs = lambda q: (1 if q[0] > cx else -1); return [(x - math.copysign(d * 1.12, x - (h[0][0] + h[1][0]) / 2 if y < cy else x - (h[2][0] + h[3][0]) / 2), y - math.copysign(d, y - cy)) for x, y in h]
def text(s, x, y, z, size, m, rot): cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size * mm; cu.align_x = cu.align_y = "CENTER"; o = bpy.data.objects.new("t", cu); o.location = Vector((x, y, z)) * mm; o.rotation_euler = rot; cu.materials.append(m); bpy.context.scene.collection.objects.link(o)
def strap(P, y, m, w=25, g=.8):                               # flat loop from left to right around the foam, buckle on top
    O = P["outline"]; f, rr = O[0:2], O[2]; l0, r0 = O[0], O[1]; r1, l1 = O[2], O[-1]; at = lambda p, q, yy: p[0] + (q[0] - p[0]) * (yy - p[1]) / (q[1] - p[1]); V, F = [], []
    for yy in (y - w / 2, y + w / 2):
        L, R = at(l0, l1, yy), at(r0, r1, yy)
        for e in (0, g): c = 3; V += [(L - e, z) for z in ()]; ring = [(L - e, c), (L - e, P["top"] - c), (L - e + c, P["top"] + e), (R + e - c, P["top"] + e), (R + e, P["top"] - c), (R + e, c), (R + e - c, -e + .8), (L - e + c, -e + .8)]; V += [(x, yy, z) for x, z in ring]
    n = 8
    for i in range(n): j = (i + 1) % n; a0, b0, a1, b1 = 0, n, 2 * n, 3 * n; F += [(b0 + i, b0 + j, b1 + j, b1 + i), (a0 + j, a0 + i, a1 + i, a1 + j), (a0 + i, a0 + j, b0 + j, b0 + i), (a1 + j, a1 + i, b1 + i, b1 + j)]
    me = bpy.data.meshes.new("s"); me.from_pydata([tuple(q * mm for q in v) for v in V], [], F); me.materials.append(m["web"]); me.update(); o = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(o); bevel(o, 1.2, 4)
    x = (at(l0, l1, y) + at(r0, r1, y)) / 2; box(x - 17, x + 17, y - w / 2 - 3, y + w / 2 + 3, P["top"] + .4, P["top"] + 4.6, m["rubber"], 1.4)
def board_at(P, m, cover=True, dy=0):
    B = Matrix.Translation(Vector((P["JE"], P["by"] + dy, P["zc"] - P["JX"][1])) * mm) @ Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1))); board(B)
    if cover: bpy.ops.wm.stl_import(filepath=COVER, global_scale=mm); o = bpy.context.selected_objects[0]; o.data.materials.append(m["clear"]); o.matrix_world = B @ Matrix.Translation((0, 0, 1.6 * mm)) @ Matrix.Scale(mm, 4) if abs(o.scale.x - mm) < 1e-6 else B @ Matrix.Translation((0, 0, 1.6 * mm))
    z0, y = P["zc"] - P["JX"][1], P["by"] + dy
    for sx, sy in ((3.5, -3.5), (75.5, -3.5), (3.5, -42.5), (75.5, -42.5)):
        cyl((P["JE"] + sy, y + 1.6 + (4.2 if cover else 0) + .8, z0 + sx), 2.85, 1.7, m["steel"])
        if P.get("standoffs"): cyl((P["JE"] + sy, y - 2.5, z0 + sx), 3, 5, m["white"])
    return z0, y
def coax(P, m, z0, y):
    for z, jx in zip(P["z"], P["JX"]): zj = z0 + jx; s = 1 if zj > z else -1; tube([(-14, 4, z), (-13, 11, z), (-13, y - 2, z + s * min(12, abs(zj - z) / 2)), (-15, y + 3, zj - s * min(9, abs(zj - z) / 3)), (-19, y + 3.1, zj), (P["JE"] - 3, y + 3.1, zj)], .57, m["coax"]); cyl((P["JE"] - 3, y + 2.9, zj), 1.45, 1.5, m["gold"])
def slab(m):                                                  # a Pixel 4, upright, screen to the front
    box(-34.4, 34.4, -4.1, 4.1, 0, 147.1, m["glass"], 3); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -4.17 * mm, 70 * mm), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (62 * mm, 130.9 * mm, 1); q = bpy.data.materials.new("screen"); q.use_nodes = True; N = q.node_tree; t = N.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(SCREEN); b = N.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .12; b.inputs["Base Color"].default_value = (.01, .01, .01, 1); N.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .9; o.data.materials.append(q)
def phone(P, m, x, y, rot):                                   # Pixel 4 on a bent-wire style stand, joined only by its cable
    M = Matrix.Translation(Vector((x, y, 12)) * mm) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Rotation(math.radians(-20), 4, "X"); keep = set(bpy.data.objects)
    slab(m)
    box(-26, 26, 4.3, 7, -4, 74, m["white"], 1); box(-26, 26, -9, 7, -5, -.4, m["white"], 1); box(-26, 26, -11, -8.4, -5, 6, m["white"], 1)
    bpy.context.view_layer.update(); [setattr(o, "matrix_world", M @ o.matrix_world) for o in bpy.data.objects if o not in keep]; box_ = Matrix.Translation(Vector((x, y, 0)) * mm) @ Matrix.Rotation(math.radians(rot), 4, "Z"); k2 = set(bpy.data.objects); box(-26, 26, -8, 62, .1, 3, m["white"], 1); l = box(-26, 26, 50, 53, 2, 74, m["white"], 1); l.matrix_world = Matrix.Rotation(math.radians(9), 4, "X") @ l.matrix_world; bpy.context.view_layer.update(); [setattr(o, "matrix_world", box_ @ o.matrix_world) for o in bpy.data.objects if o not in k2]
def scene(key, view):
    global CASE
    sc = reset(); m = mats(); CASE = f"{HOLD}/{key}"; P = json.load(open(CASE + "/params.json")); c = P["name"]; X = view == "exploded"; h = P["hull"]; n = 0; lift = {}
    for p in P["parts"]:
        k = p.split("_")[0]; mt = dict(tile="tape", foam="foam", backplate="petg", base="ply", post="alu", jaw="alu", rubber="rubber", sheet="alu", latch="petg")[k]; d = (0, 0, 0)
        if X and c == "cake": i = int(p[-1]) if p[-1].isdigit() else 0; d = (0, 0, i * 62 if k == "tile" else {0: -40, 1: 31, 2: 88, 3: 98, 4: 160}[i]) if k in ("tile", "foam") else (0, 95, 62)
        o = stl(p, m[mt], d); lift[p] = d; bevel(o, 1.3 if k == 'foam' else .25 if k in ("sheet", "jaw", "backplate", "post", "latch") else .9, 2)
        if k == "tile":
            z = P["z"][int(p[-1])] + 3.75 + d[2]; face(inset(h, 9), z + .06, m["tile"]); bx = (h[0][0] + h[1][0] + h[2][0] + h[3][0]) / 4; box(bx - 17, bx + 17, -100, -90, z + .07, z + .13, m["label"], .02); text(f"IH-{P['tile']}", bx, -95, z + .2, 8, m["rubber"], (0, 0, 0))
    if c == "cake" and not X: [strap(P, y, m) for y in P["straps"]]
    if c == "cake": [(cyl((x, 13.8 + lift["backplate"][1], z + lift["backplate"][2]), 5.2, 1.7, m["steel"])) for x, z in P["anchors"]]
    if c == "mast": [(cyl((x, .2, z), 4.6, 1.8, m["steel"])) for z in P["z"] for x in (-108, -88)]
    if c == "rack": [cyl((x, y, 4), 7, 8, m["rubber"], "Z") for x, y in ((h[0][0], -172), (h[1][0] - 22, -172), (JE_(P), 4), (h[3][0] - 4, -16))]
    if not X: z0, y = board_at(P, m, True); coax(P, m, z0, y)
    else: P2 = dict(P, zc=P["zc"] + 62); board_at(P2, m, True, 135)
    cx = (min(p[0] for p in h) + max(p[0] for p in h)) / 2; w = max(p[0] for p in h) - min(p[0] for p in h); s = max(1, w / 200)
    if view in ("front", "hero"): phone(P, m, h[0][0] - 96, -150, -16)
    zj = P["zc"] - 30.94 + 64.5; xu = P["JE"] - 46 - 9
    if not X: box(xu - 9, xu + 8, P["by"] + 1, P["by"] + 7.4, zj - 6, zj + 6, m["coax"], 1.6); tube([(xu - 9, P["by"] + 4, zj), (xu - 22, P["by"] + 8, zj), (xu - 30, P["by"] + 16, zj - 40), (xu - 34, P["by"] + 22, 4), (h[3][0] - 60, 20, 2), (h[0][0] - 94, -60, 2), (h[0][0] - 94, -120, 2)], 1.7, m["coax"])
    t = (cx - (44 if view in ("front", "hero") else 0), -90, P["top"] / 2 - 4); studio(sc, tuple(v * mm for v in t), .42 * s, -.0002 if not X else -.042)
    if view == "front": shoot(sc, f"{key}_front", tuple(v * mm for v in t), 212, 20, .98 * s, 60, (1800, 1400))
    if view == "rear": shoot(sc, f"{key}_rear", tuple(v * mm for v in t), 34, 22, .82 * s, 60, (1800, 1400))
    if view == "close": shoot(sc, f"{key}_close", ((P["JE"] - 8) * mm, .012, P["zc"] * mm), 42, 14, .46, 60, (1800, 1400))
    if view == "exploded": shoot(sc, f"{key}_exploded", (cx * mm, -.050, .170), 48, 24, 1.02 * s, 60, (1700, 1700))
def print_mat(n, c, r=.5):                                    # printed wall: 0.4 mm layers
    x = mat(n, c, r); N = x.node_tree; g = N.nodes.new("ShaderNodeTexCoord"); w = N.nodes.new("ShaderNodeTexWave"); w.bands_direction = "Z"; w.inputs["Scale"].default_value = 1000 / .4 / 20; b = N.nodes.new("ShaderNodeBump"); b.inputs["Distance"].default_value = .06 * mm; b.inputs["Strength"].default_value = .6
    N.links.new(g.outputs["Object"], w.inputs["Vector"]); N.links.new(w.outputs[0], b.inputs["Height"]); N.links.new(b.outputs["Normal"], N.nodes["Principled BSDF"].inputs["Normal"]); return x
LIFT = dict(base=0, tile_0=38, tube_short=70, tile_1=112, tube_tall=145, tile_2=200, cap=262)
def tower_parts(key, m, X=False, off=(0, 0), cut=False, fine=True):
    global CASE
    CASE = f"{HOLD}/{key}"; P = json.load(open(CASE + "/params.json")); h, C = P["hull"], P["card"]; ox, oy = off; wall, top = print_mat("wall", (.085, .125, .17)), print_mat("cap", (.93, .36, .06)); up = lambda n: LIFT.get(n, 0) if X else 0
    if cut: bpy.ops.mesh.primitive_cube_add(size=1, location=(-10 * mm, 60 * mm, 200 * mm)); K = bpy.context.object; K.scale = (95 * mm, 330 * mm, 600 * mm); K.hide_render = True
    for n in P["parts"]:
        if n == "plate" and not fine: continue
        o = stl(n, wall if n in ("base", "tube_short", "tube_tall") else top if n in ("cap", "plate") else m["tape"], (ox, oy + (75 if X and n == "plate" else 0), up(n) + (205 if X and n == "plate" else 0)))
        if cut and n in ("base", "tube_short", "tube_tall", "cap"): bpy.context.view_layer.update(); b = o.modifiers.new("cut", "BOOLEAN"); b.operation = "DIFFERENCE"; b.object = K; b.solver = "EXACT"
        if n.startswith("tile") and fine: bevel(o, .9); face([(x + ox, y + oy) for x, y in inset(h, 9)], P["z"][int(n[-1])] + 3.81 + up(n), m["tile"])
    for x, y in ((h[0][0] + 14, h[0][1] + 6), (h[1][0] - 14, h[1][1] + 6), (P["duct"][1] - 8, P["duct"][2] - 9), (P["duct"][0] + 8, P["duct"][2] - 9))[:2 if cut else 4]: cyl((x + ox, y + oy, -2.5), 6, 5, m["rubber"], "Z")
    if not fine: return P
    d = Vector((0, 75, 205)) if X else Vector((0, 0, 0)); B = Matrix.Translation((Vector((C["x0"], C["y"], C["z0"])) + d) * mm) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); board(B)
    bpy.ops.wm.stl_import(filepath=COVER, global_scale=mm); o = bpy.context.selected_objects[0]; o.data.materials.append(m["clear"]); o.matrix_world = B @ Matrix.Translation((0, 0, 1.6 * mm)) @ (Matrix.Identity(4) if abs(o.scale.x - 1) < 1e-6 else Matrix.Scale(o.scale.x, 4))
    for bx, by in ((3.5, -3.5), (75.5, -3.5), (3.5, -42.5), (75.5, -42.5)): cyl((C["x0"] + bx + d.x, C["y"] + 6.4 + d.y, C["z0"] - by + d.z), 2.85, 1.7, m["steel"])
    if X: return P
    for i, (z, jx) in enumerate(zip(P["z"], P["JX"])):
        x, yy, zj = C["x0"] + jx, C["y"] + 4.6, C["z0"] + 3; x1 = -30 - 6 * i; tube([(x1, 4, z), (x1, 11, z), (x1 - 2, 17 + i, z + (14 if i < 2 else -14)), (x, yy, zj - 34 if i < 2 else zj - 16), (x, yy, zj - 12), (x, yy, zj)], .57, m["coax"]); cyl((x, yy - .2, zj), 1.45, 1.5, m["gold"])
    yp = C["y"] + 3.23; xp = C["x0"] + 64.5; box(xp - 6, xp + 6, yp - 3.2, yp + 3.2, P["top"] - 2, P["top"] + 16, m["coax"], 1.6); tube([(xp, yp, P["top"] + 15), (xp, yp + 1, P["top"] + 34), (xp - 20, yp + 22, P["top"] + 40), (xp - 60, yp + 34, 90), (h[3][0] - 34, 36, 0), (h[3][0] - 60, 10, -3), (h[0][0] - 98, -60, -3), (h[0][0] - 98, -120, -3)], 1.7, m["coax"]); return P
def tower_scene(key, view):
    sc = reset(); m = mats(); X = view == "exploded"; P = tower_parts(key, m, X, cut=view == "cut"); h = P["hull"]; xs = [p[0] for p in h]; cx, w = (min(xs) + max(xs)) / 2, max(xs) - min(xs); s = max(1, w / 200)
    if view == "front": phone(P, m, h[0][0] - 96, -150, -16)
    t = (cx - (44 if view == "front" else 0), -80, 92); studio(sc, tuple(v * mm for v in t), .42 * s, -.0052); q = tuple(v * mm for v in t)
    if view == "front": shoot(sc, f"{key}_front", q, 212, 20, .90 * s, 60, (1800, 1400))
    if view == "rear": shoot(sc, f"{key}_rear", (q[0], q[1], .105), 28, 24, .84 * s, 60, (1800, 1400))
    if view == "cut": shoot(sc, f"{key}_cut", (-.055, -.055, .102), 62, 16, .72 * s, 60, (1800, 1400))
    if view == "exploded": shoot(sc, f"{key}_exploded", (cx * mm, -.050, .225), 40, 18, 1.30 * s, 60, (1500, 2000))
def family():
    sc = reset(); m = mats(); x = [0, 0, 0]
    for t in range(1, 13): P = json.load(open(f"{HOLD}/tower_{t:02d}/params.json")); h = P["hull"]; r = (t - 1) // 4; a, b = min(p[0] for p in h + [[P["duct"][0], 0]]), max(p[0] for p in h); tower_parts(f"tower_{t:02d}", m, off=(x[r] - a, -r * 330), fine=False); x[r] += b - a + 60
    c = (max(x) / 2 - 30, -430, 60); studio(sc, tuple(v * mm for v in c), 1.3, -.0052); shoot(sc, "family", tuple(v * mm for v in c), 180, 38, 3.5, 60, (2200, 1500))
def JE_(P): return P["JE"] - 20
# ---- the lab: a busy wooden desk under a window, the phone on the glass beside the tower
ZD, PX, PZ, YG = -3.2, 205, 172, 300                          # desk top; phone centre and lower edge; glass
LAB_CABLE = {0: [(-46, 62, 0), (-20, 130, -1.4), (-90, 215, -1.4), (-330, 232, -1.4), (-900, 238, -1.4)],
             1: [(-66, 60, 0), (-60, 96, -1.4), (30, 100, -1.4), (110, 60, -1.4), (165, 120, -1.4), (178, 190, 0), (184, 236, 60), (188, 252, 99), (196, 268, 101), (PX, 273, 112), (PX, 275, PZ - 20)]}
def wood(n, a, b, r=.42):
    x = mat(n, a, r, 0, 1, .12); N = x.node_tree; L = N.links.new; q = N.nodes["Principled BSDF"]; g = N.nodes.new("ShaderNodeTexCoord"); mp = N.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.1, 14, 14); t = N.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 5; t.inputs["Detail"].default_value = 9; t.inputs["Distortion"].default_value = .8; c = N.nodes.new("ShaderNodeValToRGB"); c.color_ramp.elements[0].position, c.color_ramp.elements[1].position = .34, .68; c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = (*a, 1), (*b, 1)
    o = N.nodes.new("ShaderNodeObjectInfo"); ad = N.nodes.new("ShaderNodeVectorMath"); sc_ = N.nodes.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs[0].default_value = (7, 3, 5); L(o.outputs["Random"], sc_.inputs["Scale"]); L(g.outputs["Object"], ad.inputs[0]); L(sc_.outputs[0], ad.inputs[1]); L(ad.outputs[0], mp.inputs["Vector"]); L(mp.outputs[0], t.inputs["Vector"]); L(t.outputs[0], c.inputs[0]); L(c.outputs[0], q.inputs["Base Color"])
    b_ = N.nodes.new("ShaderNodeBump"); b_.inputs["Distance"].default_value = .15 * mm; b_.inputs["Strength"].default_value = .5; L(t.outputs[0], b_.inputs["Height"]); L(b_.outputs[0], q.inputs["Normal"]); return x
def glow(n, c, e): x = mat(n, (.01, .01, .01), .3); q = x.node_tree.nodes["Principled BSDF"]; q.inputs["Emission Color"].default_value = (*c, 1); q.inputs["Emission Strength"].default_value = e; return x
def group(f, loc, rot=0):                                     # build something at the origin, then place it on the desk
    keep = set(bpy.data.objects); f(); bpy.context.view_layer.update(); M = Matrix.Translation(Vector(loc) * mm) @ Matrix.Rotation(math.radians(rot), 4, "Z"); [setattr(o, "matrix_world", M @ o.matrix_world) for o in bpy.data.objects if o not in keep and o.parent is None]
def ring(p, R, r, mt, ax="Z"): bpy.ops.mesh.primitive_torus_add(major_radius=R * mm, minor_radius=r * mm, major_segments=64, minor_segments=14, location=Vector(p) * mm, rotation=dict(X=(0, math.pi / 2, 0), Y=(math.pi / 2, 0, 0), Z=(0, 0, 0))[ax]); o = bpy.context.object; o.data.materials.append(mt); [setattr(f, "use_smooth", True) for f in o.data.polygons]; return o
def lathe(prof, mt, n=64):
    V = [(a * math.cos(2 * math.pi * k / n) * mm, a * math.sin(2 * math.pi * k / n) * mm, z * mm) for a, z in prof for k in range(n)]; F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]; me = bpy.data.meshes.new("l"); me.from_pydata(V, [], F); me.materials.append(mt); me.update(); [setattr(f, "use_smooth", True) for f in me.polygons]; o = bpy.data.objects.new("l", me); bpy.context.scene.collection.objects.link(o); return o
def lab(sc, m, P, key):
    import random; random.seed(4); ob = lambda: bpy.context.object
    wall = mat("wall_", (.80, .81, .80), .9); frame = mat("frame", (.86, .87, .87), .35); oak = wood("oak", (.27, .145, .065), (.43, .25, .12)); dark = mat("dark", (.045, .048, .055), .45); grey = mat("grey", (.55, .57, .58), .45); paper = mat("paper", (.86, .85, .80), .8); inkm = mat("inkb", (.02, .04, .16), .6); yellow = mat("yel", (.90, .55, .03), .45); red = mat("redp", (.60, .03, .02), .4); green = mat("greenp", (.03, .19, .13), .7); kapton = mat("kapt", (.75, .30, .03), .25); card = mat("card", (.42, .27, .14), .85); mug = mat("mug", (.10, .22, .32), .2, 0, 1, .5); leaf = mat("leaf", (.06, .24, .05), .45); pot = mat("pot", (.50, .20, .11), .8)
    # room: closed, so that daylight only comes through the window
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; N = w.node_tree; e = N.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world", "forest.exr")); g = N.nodes.new("ShaderNodeTexCoord"); mp = N.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(70)); N.links.new(g.outputs["Generated"], mp.inputs[0]); N.links.new(mp.outputs[0], e.inputs[0]); N.links.new(e.outputs[0], N.nodes["Background"].inputs[0]); N.nodes["Background"].inputs[1].default_value = 1.5
    x0, x1, z0, z1 = -560, 470, 100, 1150                     # window opening
    for q in ((-2200, x0, z1 * 0 - 900, 1900), (x1, 2200, -900, 1900), (x0, x1, -900, z0), (x0, x1, z1, 1900)): box(q[0], q[1], YG - 12, YG + 110, q[2], q[3], wall, .01)
    box(-2210, -2200, -3000, YG, -900, 1900, wall, .01); box(2200, 2210, -3000, YG, -900, 1900, wall, .01); box(-2200, 2200, -3010, -3000, -900, 1900, wall, .01); box(-2200, 2200, -3000, YG + 100, 1900, 1910, wall, .01); box(-2200, 2200, -3000, YG, -910, -900, grey, .01)
    for a, b, c, d in ((x0, x0 + 34, z0, z1), (x1 - 34, x1, z0, z1), (x0, x1, z0, z0 + 30), (x0, x1, z1 - 34, z1), (-34 + 90, 90, z0, z1)): box(a, b, YG - 16, YG + 26, c, d, frame, 2)
    box(x0 - 30, x1 + 30, YG - 62, YG + 6, z0 - 20, z0, frame, 3); pane = mat("pane", (.9, .95, .95), .01, 0, .07); box(x0, x1, YG, YG + 4, z0, z1, pane, .01)
    for a in (-1250, 0, 1250):
        for b in (-600, -1900): bpy.ops.mesh.primitive_plane_add(size=1, location=(a * mm, b * mm, 1.895), rotation=(math.pi, 0, 0)); ob().scale = (.62, 1.1, 1); ob().data.materials.append(glow("panel_", (1, .97, .92), 7.5))
    # desk
    for k in range(6): box(-900, 900, -560 + k * 134, -560 + k * 134 + 133.2, ZD - 34, ZD, oak, 1.2)
    # phone on the glass: a plain suction-cup holder
    cyl((PX, YG - 7, PZ + 76), 24, 14, m["clear"]); box(PX - 20, PX + 20, YG - 20, YG - 13, PZ + 42, PZ + 110, dark, 2); [box(PX + k * 36.6 - 1.8, PX + k * 36.6 + 1.8, YG - 31, YG - 14, PZ + 60, PZ + 92, dark, 1.2) for k in (-1, 1)]; box(PX - 36, PX + 36, YG - 18, YG - 15, PZ + 68, PZ + 84, dark, 1); [box(PX + k * 20 - 5, PX + k * 20 + 5, YG - 31, YG - 14, PZ - 3.4, PZ - .4, dark, 1) for k in (-1, 1)]
    group(lambda: slab(m), (PX, YG - 24.5, PZ)); box(PX - 6, PX + 6, YG - 28, YG - 21, PZ - 24, PZ - .5, m["coax"], 1.6)
    # oscilloscope with three pulses at once
    def scope():
        box(-165, 165, 0, 120, 8, 168, grey, 6); box(-160, 160, -3, 2, 13, 163, dark, 4); box(-148, 40, -5, 0, 32, 152, m["glass"], 2); [box(a - 8, a + 8, 10, 110, 0, 9, m["rubber"], 2) for a in (-140, 140)]
        gr = glow("grid", (.10, .16, .18), .5); [box(-146, 38, -5.3, -5.15, z - .15, z + .15, gr, .01) for z in range(38, 152, 14)]; [box(a - .15, a + .15, -5.3, -5.15, 33, 151, gr, .01) for a in range(-142, 40, 18)]
        for k, c in enumerate(((1, .75, .05), (.05, .8, 1), (1, .15, .7))): b = 116 - 34 * k; pk = 24 - 3 * k; tube([(-146 + 1.84 * i, -5.7, b + random.uniform(-.35, .35) + (pk * (math.exp(-(i - 36) / 13) - math.exp(-(i - 36) / 2.2)) if i > 36 else 0)) for i in range(101)], .55, glow(f"tr{k}", c, 5))
        for i in range(4): [cyl((66 + 25 * i, -9, 128 - 34 * j), 7.5 if j else 9, 13, m["rubber"] if j else grey) for j in range(3)]; cyl((62 + 26 * i, -10, 28), 6.5, 16, m["steel"]); cyl((62 + 26 * i, -18.2, 28), 2, 1, dark)
    group(scope, (-385, 95, ZD), 9)
    # bench supply on the far left
    def supply():
        box(-65, 65, 0, 210, 6, 146, dark, 4); box(-54, 54, -2, 1, 84, 132, m["glass"], 1.5); L7 = glow("led7", (1, .06, .03), 7); text("5.00", 8, -2.6, 119, 21, L7, (math.pi / 2, 0, 0)); text("0.12", 8, -2.6, 97, 21, L7, (math.pi / 2, 0, 0)); [cyl((a, -8, 58), 10, 14, grey) for a in (-32, 32)]; [cyl((a, -8, 26), 5.5, 15, c) for a, c in ((-34, dark), (0, green), (34, red))]
    group(supply, (-655, 60, ZD), 14)
    tube([(-655 + 40, 40, 24), (-600, -20, 16), (-560, -90, 1), (-470, -120, 0), (-430, -200, 0)], 1.6, red); tube([(-690, 48, 24), (-650, -30, 14), (-600, -120, 1), (-500, -160, 0), (-440, -215, 0)], 1.6, dark)
    # mat with a spare board, tools and a meter
    box(-520, -190, -345, -70, ZD, ZD + 2, green, 1); keep = set(bpy.data.objects); board(Matrix.Translation(Vector((-395, -150, ZD + 5)) * mm) @ Matrix.Rotation(math.radians(-12), 4, "Z"))
    def driver(c): cyl((0, 0, 8.5), 8.5, 86, c, "X", 10); cyl((76, 0, 8.5), 2.1, 72, m["steel"], "X"); cyl((-44, 0, 8.5), 6.5, 6, m["rubber"], "X")
    group(lambda: driver(red), (-300, -300, ZD + 2), 24); group(lambda: driver(yellow), (-395, -318, ZD + 2), 8)
    def meter(): box(-39, 39, -80, 80, 0, 32, yellow, 7); box(-33, 33, -74, 74, 30, 34, dark, 4); box(-27, 27, 30, 66, 33, 35, mat("lcd", (.36, .42, .32), .25), 1.5); text("74.6", 0, 48, 35.3, 22, dark, (0, 0, 0)); cyl((0, -8, 37), 17, 8, grey, "Z"); box(-1.4, 1.4, -8, 7, 41, 42.4, red, .3); [cyl((a, -56, 35), 5, 3, c, "Z") for a, c in ((-18, red), (0, dark), (18, dark))]
    group(meter, (-245, -190, ZD + 2), -16); tube([(-255, -248, 36), (-268, -300, 40), (-330, -370, 2), (-480, -400, 0), (-640, -300, 0)], 1.9, red); tube([(-236, -246, 36), (-240, -310, 40), (-280, -400, 2), (-470, -430, 0), (-660, -350, 0)], 1.9, dark)
    # spare wrapped tiles, tape, notebook
    def tiles():
        for k, (a, dx) in enumerate(((0, 0), (4, 5), (-5, -3))): o = stl("tile_0", m["tape"]); bevel(o, .9); bpy.context.view_layer.update(); o.matrix_world = Matrix.Translation(Vector((dx + 60, 95, k * 7.9 - P["z"][0] + 3.9)) * mm) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Diagonal((*o.scale, 1))
        box(-24, 24, -25, 5, 23.6, 23.8, paper, .02); text("IH-1", 0, -10, 24, 13, inkm, (0, 0, 0))
    group(tiles, (330, 15, ZD), -68)
    def roll(R, r_, h_, mt, co): lathe([(r_ + 2.5, 0), (R - .8, 0), (R, .8), (R, h_ - .8), (R - .8, h_), (r_ + 2.5, h_), (r_ + 2.5, 0)], mt); lathe([(r_, 0), (r_ + 2.5, 0), (r_ + 2.5, h_ + .4), (r_, h_ + .4), (r_, 0)], co)
    group(lambda: roll(47, 31, 19, m["tape"], card), (120, -165, ZD)); group(lambda: roll(33, 24, 12, kapton, paper), (222, -150, ZD))
    # soldering iron in its stand, a solder reel, a breadboard with jumper wires, callipers and loose screws
    def iron():
        box(-45, 45, -30, 30, 0, 12, dark, 4); tube([(12 * math.cos(a * .55), -4 + 12 * math.sin(a * .55), 14 + a * .9) for a in range(80)], 1, m["steel"]); cyl((0, -4, 120), 10, 70, mat("grip", (.05, .20, .42), .5), "Z"); cyl((0, -4, 76), 4.5, 24, m["steel"], "Z"); tube([(0, -4, 154), (4, 10, 185), (30, 50, 160), (60, 90, 40), (90, 120, 1), (200, 130, 0)], 2.6, m["rubber"]); box(-38, -14, -24, 24, 12, 19, yellow, 2)
    group(iron, (-560, 175, ZD), 12)
    def reel(): lathe([(9, 0), (30, 0), (30, 2.5), (20, 2.5), (20, 30), (30, 30), (30, 32.5), (9, 32.5), (9, 0)], mat("reel", (.05, .16, .45), .4)); [ring((0, 0, 4 + 2 * k), 25.6, 1.2, m["steel"]) for k in range(13)]
    group(reel, (-128, -262, ZD))
    def bread():
        box(-82, 82, -27, 27, 0, 9, paper, 1.5); box(-82, 82, -2, 2, 8.6, 9.2, grey, .2); [box(-80, 80, y - .4, y + .4, 9, 9.1, c, .01) for y, c in ((-25, red), (25, inkm))]; [box(a - .5, a + .5, y - .5, y + .5, 9, 9.08, dark, .01) for a in range(-76, 78, 5) for y in (-18, -13, -8, 8, 13, 18)]; box(-14, 20, -5, 5, 9, 13, dark, .6)
        for k, c in enumerate((red, dark, yellow, green, inkm, red, yellow)): a = -70 + k * 21; b = a + random.uniform(12, 40); tube([(a, -13, 9), (a + 2, -12, 24), ((a + b) / 2, random.uniform(-6, 6), 30 + 5 * random.random()), (b - 2, 12, 24), (b, 13, 9)], .9, c)
    group(bread, (118, -46, ZD), 7)
    def calip(): box(-105, 95, -7, 7, 0, 3.4, m["steel"], .3); box(-105, -92, -42, 8, 0, 3.4, m["steel"], .3); box(-52, 12, -15, 17, -.4, 9, dark, 2); box(-48, -4, -9, 11, 9, 9.6, mat("lcd2", (.36, .42, .32), .25), .5); text("7.62", -26, 1, 9.8, 13, dark, (0, 0, 0)); box(-52, -40, -42, -12, 0, 3.4, m["steel"], .3)
    group(calip, (95, -300, ZD), 28)
    for _ in range(9): a, b = random.uniform(20, 95), random.uniform(-240, -205); group(lambda: (cyl((0, 0, 1.5), 1.5, 10, m["steel"], "X"), cyl((-6, 0, 1.6), 2.8, 2.4, m["steel"], "X")), (a, b, ZD + 1.2), random.uniform(0, 360))
    def filament(): [lathe([(28, z), (98, z), (98, z + 3), (28, z + 3), (28, z)], m["clear"]) for z in (0, 60)]; [ring((0, 0, 5.5 + 3.4 * k), 82, 2.1, mat(f"fil{k}", (.02, .10, .55), .25)) for k in range(16)]; lathe([(28, 3), (81, 3), (81, 60), (28, 60)], mat("filc", (.02, .08, .45), .35))
    keep = set(bpy.data.objects); filament(); bpy.context.view_layer.update(); M_ = Matrix.Translation(Vector((-140, YG - 122, ZD + 98)) * mm) @ Matrix.Rotation(math.radians(8), 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"); [setattr(o, "matrix_world", M_ @ o.matrix_world) for o in bpy.data.objects if o not in keep]
    def notebook():
        for s_ in (-1, 1): box(s_ * 76 - 75, s_ * 76 + 75, -108, 108, 0, 9, paper, 2.5); [box(s_ * 76 - 62, s_ * 76 + 62, z, z + .35, 9, 9.06, mat("ln", (.45, .58, .72), .8), .01) for z in range(-92, 98, 9)]
        box(-156, 156, -112, 112, -1, 1.5, dark, 1); [ring((0, y, 8), 5, .8, m["steel"], "Y") for y in range(-96, 100, 12)]
        for k, y in enumerate((44, 14, -46)): tube([(40, y, 9.4), (112, y, 9.4), (112, y - 7, 9.4), (40, y - 7, 9.4), (40, y, 9.4)], .45, inkm)      # a pencil sketch of the stack and two muons
        tube([(98, 84, 9.4), (52, -84, 9.4)], .4, red); tube([(66, 84, 9.4), (84, -84, 9.4)], .4, red); text("50", 122, 25, 9.4, 10, inkm, (0, 0, .1)); text("100", 124, -20, 9.4, 10, inkm, (0, 0, .1))
        for k in range(8): n_ = random.randint(3, 6); a = -138; [(tube([(a + 17 * j + 2.2 * i, 78 - 18 * k + random.uniform(-2.4, 2.8), 9.4) for i in range(random.randint(4, 7))], .32, inkm)) for j in range(n_)]
    group(notebook, (330, -330, ZD), -14); group(lambda: (cyl((0, 0, 4.5), 4.2, 120, dark, "X", 16), cyl((-66, 0, 4.5), 2.2, 12, m["steel"], "X")), (300, -300, ZD + 9), 38)
    # mug, pens, plant, books, box, coax, notes
    group(lambda: (lathe([(0, 3), (37, 3), (39, 6), (40, 92), (38, 93), (36, 91), (35, 10), (0, 9)], mug), lathe([(0, 76), (35.6, 76)], mat("coffee", (.035, .014, .006), .1)), ring((44, 0, 50), 23, 5, mug, "Y")), (92, 178, ZD), -40)
    def pens(): lathe([(0, 2), (33, 2), (34, 96), (32, 97), (31, 6), (0, 5)], dark); [tube([(6 * math.cos(a), 6 * math.sin(a), 8), (30 * math.cos(a), 30 * math.sin(a), 150 + 9 * (k % 3))], 3.6, c) for k, (a, c) in enumerate(zip((.3, 1.5, 2.6, 3.9, 5.2), (red, yellow, inkm, m["white"], green)))]
    group(pens, (330, 196, ZD))
    def plant():
        lathe([(0, 0), (30, 0), (38, 58), (41, 58), (41, 66), (36, 66), (34, 56), (0, 56)], pot); lathe([(0, 57), (35, 57)], mat("soil", (.05, .03, .02), .95))
        for k in range(20):
            a, l, u = k * 2.4, random.uniform(60, 105), random.uniform(.45, 1.2); V = []; n_ = 9
            for i in range(n_): t = i / (n_ - 1); rr = l * t * math.cos(u) * (1 + .5 * t); z = 58 + l * (t * math.sin(u) * 1.6 - .75 * t * t); hw = 9 * math.sin(math.pi * min(1, t * .93 + .07)) ** .8 + .4; V += [((rr * math.cos(a) - s_ * hw * math.sin(a)) * mm, (rr * math.sin(a) + s_ * hw * math.cos(a)) * mm, (z + 1.6 * abs(s_)) * mm) for s_ in (-1, 0, 1)]
            F = [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(n_ - 1) for j in (0, 1)]; me = bpy.data.meshes.new("leaf"); me.from_pydata(V, [], F); me.materials.append(leaf); me.update(); [setattr(f, "use_smooth", True) for f in me.polygons]; bpy.context.scene.collection.objects.link(bpy.data.objects.new("leaf", me))
    group(plant, (372, YG - 30, z0))
    def books():
        z = 0
        for w_, h_, c, a in ((150, 28, (.10, .16, .30), 0), (142, 20, (.42, .08, .06), 4), (150, 34, (.07, .22, .18), -3), (128, 16, (.65, .55, .35), 6)): keep = set(bpy.data.objects); b = mat("bk", c, .55); box(-w_ / 2, w_ / 2, -105, 105, z, z + 2.4, b, .8); box(-w_ / 2, w_ / 2, -105, 105, z + h_ - 2.4, z + h_, b, .8); box(-w_ / 2, w_ / 2, -106, -102, z, z + h_, b, 1.2); box(-w_ / 2 + 4, w_ / 2 - 4, -102, 101, z + 2.4, z + h_ - 2.4, paper, .3); z += h_; bpy.context.view_layer.update(); [setattr(o, "matrix_world", Matrix.Rotation(math.radians(a), 4, "Z") @ o.matrix_world) for o in bpy.data.objects if o not in keep]
    group(books, (575, 95, ZD), 12); group(lambda: (box(-100, 100, -75, 75, 0, 105, card, 1.5), box(-100, 100, -24, 24, 105, 105.4, mat("ptape", (.55, .40, .22), .3), .05)), (-790, 190, ZD), -8)
    tube([(520 + (62 + 2 * math.sin(i * .9)) * math.cos(i * .42), -110 + (62 + 2 * math.cos(i * 1.3)) * math.sin(i * .42), ZD + 2 + i * .13) for i in range(78)] + [(470, -200, 0), (420, -215, 0)], 1.4, m["coax"]); cyl((416, -216, ZD + 4), 4.5, 14, m["steel"], "X")
    for x, z, a, c in ((330, 330, 4, (.93, .78, .16)), (318, 420, -5, (.95, .45, .50))): group(lambda: (box(-36, 36, YG - 1.2, YG - .8, z, z + 72, mat("note", c, .85), .02), [tube([(-26 + 5 * i, YG - 1.5, z + 54 - 15 * j + random.uniform(-3, 3)) for i in range(random.randint(7, 11))], .5, inkm) for j in range(3)]), (x, 0, 0))
    def cam(name, loc, tgt, lens, foc, stop, res):
        c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(c); sc.camera = c; c.location = Vector(loc) * mm; c.rotation_euler = (Vector(tgt) * mm - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens; c.data.clip_start = .01; c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector(foc) * mm - c.location).length; c.data.dof.aperture_fstop = stop
        sc.render.resolution_x, sc.render.resolution_y = (int(v * SCALE) for v in res); sc.render.filepath = f"{OUT}/tri_{name}.png"; bpy.ops.render.render(write_still=True); print("wrote", sc.render.filepath)
    cam(f"{key}_lab", (290, -1060, 540), (-20, 20, 118), 35, (-20, -120, 130), 11, (2000, 1300)); cam(f"{key}_lab_close", (330, -900, 370), (52, 60, 158), 50, (-10, -120, 130), 10, (1800, 1400))
# ---- the translucent lamp
TINT = dict(base=(.05, .16, .62), short=(.10, .36, .86), tall=(.36, .82, .88), cap=(.93, .97, .98), panel=(.92, .95, .96)); LUP = dict(base=0, tile_0=45, short=80, tile_1=130, tall=165, tile_2=235, cap=300, panel=165)
def petg(n, c, r=.16, layer=.24):                             # clear tinted plastic with layer lines; light and shadows pass through it in its own color
    x = mat(n, c, r); N = x.node_tree; b = N.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.57
    if layer: g = N.nodes.new("ShaderNodeTexCoord"); w = N.nodes.new("ShaderNodeTexWave"); w.bands_direction = "Z"; w.inputs["Scale"].default_value = 1000 / layer / 20; u = N.nodes.new("ShaderNodeBump"); u.inputs["Distance"].default_value = .03 * mm; u.inputs["Strength"].default_value = .45; N.links.new(g.outputs["Object"], w.inputs["Vector"]); N.links.new(w.outputs[0], u.inputs["Height"]); N.links.new(u.outputs["Normal"], b.inputs["Normal"])
    lp, t, mx = N.nodes.new("ShaderNodeLightPath"), N.nodes.new("ShaderNodeBsdfTransparent"), N.nodes.new("ShaderNodeMixShader"); t.inputs[0].default_value = (*[v ** .5 for v in c], 1); o = next(q for q in N.nodes if q.type == "OUTPUT_MATERIAL")
    N.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); N.links.new(b.outputs[0], mx.inputs[1]); N.links.new(t.outputs[0], mx.inputs[2]); N.links.new(mx.outputs[0], o.inputs["Surface"]); return x
def lamp_scene(key, view):
    global CASE
    sc = reset(); m = mats(); CASE = f"{HOLD}/{key}"; P = json.load(open(CASE + "/params.json")); h, C = P["hull"], P["board"]; X, bench = view == "exploded", view == "panel"; up = lambda n: LUP.get(n, 0) if X else 0; back = 120 if X else 0; y0, pt, ptop = P["panel"]; sc.cycles.transmission_bounces = 24; sc.cycles.transparent_max_bounces = 32; sc.cycles.max_bounces = 32
    for n in P["parts"]:
        if bench and n != "panel": continue
        o = stl(n, m["tape"] if n.startswith("tile") else petg(n, TINT[n], .30 if n in ("panel", "base") else .21, 0), (0, back if n == "panel" else 0, up(n)))
        if n in ("short", "tall", "cap"): [setattr(q, "use_smooth", True) for q in o.data.polygons]; q = o.modifiers.new("e", "EDGE_SPLIT"); q.split_angle = math.radians(35)
        if n.startswith("tile"): bevel(o, .9); z = P["z"][int(n[-1])] + 3.81 + up(n); face(inset(h, 9), z, m["tile"])
    if not bench: [cyl((x, y, -1.2), 5, 4, m["rubber"], "Z") for x, y in P["feet"]]
    d = Vector((0, back, up("panel"))); B = Matrix.Translation((Vector((C["x0"] + 79, C["y"], C["usb"] + 46)) + d) * mm) @ Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); board(B)
    bpy.ops.wm.stl_import(filepath=COVER, global_scale=mm); o = bpy.context.selected_objects[0]; o.data.materials.append(m["clear"]); o.matrix_world = B @ Matrix.Translation((0, 0, 1.6 * mm)) @ (Matrix.Identity(4) if abs(o.scale.x - 1) < 1e-6 else Matrix.Scale(o.scale.x, 4))
    for bx, by in ((3.5, 3.5), (75.5, 3.5), (3.5, 42.5), (75.5, 42.5)): cyl((C["x0"] + bx, C["y"] + 6.4 + d.y, C["usb"] + by + d.z), 2.85, 1.7, m["steel"])
    if not X and not bench: [cyl((x, P["duct"][2] + .7, z), 2.8, 1.6, m["steel"]) for x, z in P["bosses"]]
    if not X:
        for i, (z, x) in enumerate(zip(P["z"], P["jx"])):     # one cable a tile, up its own groove, over the top edge and down onto its jack
            s = -33 - 3 * i; g = y0 + 1.1; zj = C["usb"] + 43; low = [(s, 5, z), (s, 8.4, z + 2), (x, 8.8, z + 9), (x, g, z + 16)] if not bench else [(x, g - 12, z + 4), (x, g - 5, z + 8), (x, g, z + 16)]
            tube(low + [(x, g, z + 18), (x, g, ptop - 4), (x, g + .2, ptop + .2), (x, y0 + pt, ptop - .4), (x, C["y"] + 4.6, ptop - 1.5), (x, C["y"] + 4.6, zj + 3), (x, C["y"] + 4.6, zj)], .57, m["coax"]); cyl((x, C["y"] + 4.4, zj), 1.45, 1.5, m["gold"])
        yp = C["y"] + 3.23; xc = C["x0"] + 38.25
        for k, v in enumerate((17.0, 64.5)):                  # power and phone cables: down behind the panel and out at the foot
            x = C["x0"] + 79 - v; e = 1 if x > xc else -1; q = m["rubber"] if k == 0 else m["coax"]; box(x - 6, x + 6, yp - 3.2, yp + 3.2, C["usb"] - 24, C["usb"] - 1, q, 1.6)
            tail = [(xc + e * 5, 60, 1.5), (xc + e * 30, 150, -1), (xc + e * 60, 260, -1)] if view != "lab" else LAB_CABLE[k]
            tube([(x, yp, C["usb"] - 22), (x, 17.6, 128), (x, 17, 112), (x, 17, 40), (x - e * 4, 17.5, 22), (xc + e * 7, 20, 11), (xc + e * 6, 34, 8)] + tail, 1.6, q)
    if view == "lab": return lab(sc, m, P, key)
    L = P["led"]
    if view == "glow":                                        # a strip fitted later: eleven LEDs, soft light
        q = bpy.data.materials.new("led"); q.use_nodes = True; e = q.node_tree.nodes["Principled BSDF"]; e.inputs["Emission Color"].default_value = (1, .80, .55, 1); e.inputs["Emission Strength"].default_value = 260
        box(L["x"] + .2, L["x"] + L["w"] - .2, y0 + L["d"] - .4, y0 + L["d"], L["z0"], 205, m["white"], .02)
        for i in range(11): z = L["z0"] + 9 + i * 16.67; box(L["x"] + 2.7, L["x"] + 7.7, y0 + L["d"] - 2, y0 + L["d"] - .4, z - 2.5, z + 2.5, m["white"], .1); bpy.ops.mesh.primitive_plane_add(size=4 * mm, location=((L["x"] + 5.2) * mm, (y0 + L["d"] - 2.05) * mm, z * mm), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(q)
    xs = [p[0] for p in h]; cx = (min(xs) + max(xs)) / 2; t = (cx, -80, 112); studio(sc, tuple(v * mm for v in t), .46, -.0034 if not bench else -.002); q = tuple(v * mm for v in t)
    if view == "glow":
        for o in bpy.data.objects:
            if o.type == "LIGHT": o.data.energy *= .05
        for n in sc.world.node_tree.nodes:
            if n.type == "BACKGROUND": n.inputs[1].default_value *= .06
    if view == "front": shoot(sc, f"{key}_front", q, 208, 20, .80, 60, (1800, 1400))
    if view == "glow": shoot(sc, f"{key}_glow", q, 208, 24, .78, 60, (1500, 1400))
    if view == "rear": shoot(sc, f"{key}_rear", (q[0], q[1], .112), 24, 20, .76, 60, (1800, 1400))
    if view == "panel": shoot(sc, f"{key}_panel_back", (cx * mm, .015, .108), 28, 14, .46, 60, (1200, 1500)); shoot(sc, f"{key}_panel_front", (cx * mm, .012, .108), 208, 14, .46, 60, (1200, 1500))
    if view == "exploded": shoot(sc, f"{key}_exploded", (cx * mm, .010, .280), 48, 16, 1.22, 60, (1500, 2000))
for v in VIEWS: k, w = v.split(":"); family() if k == "family" else (lamp_scene if k.startswith("lamp") else tower_scene if k.startswith("tower") else scene)(k, w)
