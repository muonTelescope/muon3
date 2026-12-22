# Cycles renders of the simulations inside the real CAD (run on Chimera):
#   blender -b --factory-startup --python hw/case/tri/render_sims.py -- CASE_DIR BOARD_GLB OUTDIR scale samples VIEWS DATA_DIR
# VIEWS: muons, photons (tracks.json from sim_tracks.py), heat, air, radio (sim_fields.py). Colour bars and labels are added by sim/tri_figures.py.
import bpy, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
D = a[6]; load = lambda f: json.load(open(f"{D}/{f}.json"))
def glow(n, c, s=3.0): x = bpy.data.materials.new(n); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = s; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], o.inputs[0]); return x
def tubes(name, L, r, m, off=(0, 0, 0)):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * mm; cu.bevel_resolution = 2; cu.materials.append(m)
    for P_ in L:
        if len(P_) < 2: continue
        s = cu.splines.new("POLY"); s.points.add(len(P_) - 1)
        for p, q in zip(s.points, P_): p.co = ((q[0] + off[0]) * mm, (q[1] + off[1]) * mm, (q[2] + off[2]) * mm, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); return o
def dark(sc, c, s, floor, k=.05, e=1.0):
    studio(sc, c, s, floor); w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (.10, .16, .30, 1); w.inputs[1].default_value = k
    for o in sc.objects:
        if o.type == "LIGHT": o.data.energy *= .10 * e
    f = bpy.data.materials["floor"].node_tree.nodes["Principled BSDF"]; f.inputs["Base Color"].default_value = (.012, .014, .02, 1); f.inputs["Roughness"].default_value = .35
def tex(m, png, W, H, x0=0, y0=0, emit=.0):     # picture mapped on world x / -y (board GLB axes)
    t = m.node_tree; b = t.nodes["Principled BSDF"]; g = t.nodes.new("ShaderNodeNewGeometry"); p = t.nodes.new("ShaderNodeMapping"); p.vector_type = "POINT"; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(png); i.extension = "EXTEND"
    p.inputs["Scale"].default_value = (1 / (W * mm), 1 / (H * mm), 1); p.inputs["Location"].default_value = (-x0 / W, 1 + y0 / H, 0); t.links.new(g.outputs["Position"], p.inputs[0]); t.links.new(p.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
def frame(op=1.0, lid=True, tiles=.16):
    pla = mat("abs", (.05, .06, .075), .55, 0, op); acc = mat("abs2", (.93, .36, .06), .5, 0, max(op, .55)); sci = mat("scint", (.35, .55, 1), .15, 0, tiles)
    alu = mat("alu", (.45, .47, .50), .35, .6, op)
    for n in P["frame"]: stl(n, alu)
    for n in P["prints"]:
        if n[:4] == "clip" or (n == "lid" and lid): stl(n, acc)
    stl("case_base", pla)
    for i in range(3): stl(f"tile_{i}", sci); stl(f"coupler_{i}", acc); stl(f"cap_{i}", acc)
def muons():
    sc = reset(); d = load("tracks"); frame(.55, tiles=.30); M_ = d["muons"]; hot = glow("hit", (1, .75, .25), 9)
    for k, c, s, r in (("triple", (1, .62, .10), 5, .55), ("pair", (.10, .75, 1), 3, .42), ("single", (.35, .38, .55), 1.0, .3)): tubes(k, M_[k], r, glow(k, c, s))
    tubes("e", d["electrons"], .22, glow("e", (1, .05, .12), 4))
    for L in M_["triple"]:
        for z in P["zt"]:
            for u, v in zip(L, L[1:]):
                if u[2] >= z > v[2]: f = (u[2] - z) / (u[2] - v[2]); bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5 * mm, location=[(u[i] + f * (v[i] - u[i])) * mm for i in range(3)], segments=16, ring_count=8); bpy.context.object.data.materials.append(hot); break
    c = (CX * mm, .1, .078); dark(sc, c, .42, (P["Z0"] - .2) * mm, .45, 6); shoot(sc, "sim_muons", c, 142, 17, .95, 58)
def photons():
    sc = reset(); d = load("tracks"); stl("tile_0", mat("scint", (.45, .62, 1), .08, 0, .10)); stl("coupler_0", mat("cp", (.93, .36, .06), .5, 0, .35)); F = [(*p, 0) for p in d["fiber"]]
    tubes("fiber", [F], .5, mat("fib", (.15, .8, .3), .2, 0, .35)); tubes("scint", d["scint"], .13, glow("blue", (.06, .22, 1), 5)); tubes("wls", d["wls"], .09, glow("green", (.05, 1, .18), 1.6)); tubes("sipm", d["sipm"], .22, glow("yel", (.85, 1, .15), 7))
    S = [v[0] for v in d["scint"]]; m = [sum(q[i] for q in S) / len(S) for i in range(3)]; h = d["hit"]; g = [h["x_mm"], h["y_mm"], h["z_mm"]]; f = (-45 - g[2]) / (m[2] - g[2]); tubes("mu", [[g, [g[i] + f * (m[i] - g[i]) for i in range(3)]]], .6, glow("mu", (1, .62, .10), 6))
    x, y, z = d["sipm_at"]; bpy.ops.mesh.primitive_cube_add(size=1, location=(x * mm, y * mm, z * mm)); o = bpy.context.object; o.scale = (3 * mm, 1.5 * mm, 3 * mm); o.data.materials.append(glow("sp", (1, .9, .5), 2))
    c = (.060, .098, 0); dark(sc, c, .3, -.05, .08, 1.3); shoot(sc, "sim_photons", (.062, .100, -.004), 58, 38, .42, 60)
def heat(k="worst"):
    sc = reset(); new = board(); tex(bpy.data.materials["maskF"], f"{D}/heat_{k}.png", W, H, 0, 0, .55); bpy.data.materials["maskF"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1; c = (W / 2 * mm, -H / 2 * mm, .001); studio(sc, c, .17, -.004); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .18
    for o in sc.objects:
        if o.type == "LIGHT": o.data.energy *= .45
    shoot(sc, "sim_heat_" + k, c, 205, 42, .19, 58)
def air():
    sc = reset(); d = load("air"); stl("case_base", mat("abs", (.05, .06, .075), .55)); stl("lid", mat("lid", (.93, .36, .06), .3, 0, .05)); board(place()); N = 10
    B_ = [[] for _ in range(N)]; hi = d["hi"]
    for L in d["lines"][:190]:
        run, k0 = [], None
        for q in L:
            k = min(N - 1, max(0, int(q[3] / hi * N)))
            if k != k0 and run: run.append(q); B_[k0].append(run); run = []
            run.append(q); k0 = k
        if run: B_[k0].append(run)
    for k, L in enumerate(B_): tubes(f"air{k}", L, .17, glow(f"air{k}", [v ** 2.2 for v in d["colors"][k]], 1.8))
    c = (CX * mm, (P["YB"] + 4) * mm, (CZ + 8) * mm); dark(sc, c, .2, -.25, .8, 16); shoot(sc, "sim_air", c, 32, 16, .43, 58)
def radio():
    sc = reset(); d = load("radio"); board(); Z = d["z"]; ny, nx = len(Z), len(Z[0]); V = [((d["x0"] + (d["x1"] - d["x0"]) * i / (nx - 1)) * mm, -(d["y0"] + (d["y1"] - d["y0"]) * j / (ny - 1)) * mm, (9 + 22 * (Z[j][i] + 60) / 60) * mm) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new("E"); me.from_pydata(V, [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]); o = bpy.data.objects.new("E", me); sc.collection.objects.link(o); [setattr(p, "use_smooth", True) for p in me.polygons]
    m = mat("E", (1, 1, 1), .35, 0, .62); tex(m, D + "/radio.png", d["x1"] - d["x0"], d["y1"] - d["y0"], d["x0"], d["y0"], .9); me.materials.append(m); c = (W / 2 * mm, -H / 2 * mm, .010); dark(sc, c, .2, -.004, .3, 3.5); shoot(sc, "sim_radio", c, 215, 40, .33, 58)
for v in VIEWS: {"muons": muons, "photons": photons, "heat": heat, "air": air, "radio": radio}[v]()
