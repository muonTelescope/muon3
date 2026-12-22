# Cycles renders of the 3-tile station (run on Chimera):
#   blender -b --factory-startup --python hw/case/tri/render.py -- CASE_DIR BOARD_GLB OUTDIR [scale] [samples] [views]
# CASE_DIR: STL parts + params.json from model.py. BOARD_GLB: kicad-cli pcb export glb --user-origin 50x50mm. Views: hero, rear, open, exploded, family, board, boardtop.
# family needs CASE_DIR01 … CASE_DIR12 next to CASE_DIR (model.py TILE=n OUT=dir).
import bpy, json, math, os, sys
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; CASE, GLB, OUT = a[:3]; SCALE = float(a[3]) if len(a) > 3 else 1; SAMP = int(a[4]) if len(a) > 4 else 128
VIEWS = (a[5] if len(a) > 5 else "hero,rear,open,exploded,family,board,boardtop").split(","); P = json.load(open(CASE + "/params.json")); mm = 0.001; os.makedirs(OUT, exist_ok=True)
CX, CZ, L, W, H = P["CX"], P["CZ"], P["L"], P["W"], P["H"]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "METAL"):
        try: pr.compute_device_type = t; pr.get_devices(); [setattr(d, "use", True) for d in pr.devices]; sc.cycles.device = "GPU"; break
        except Exception as e: print(t, e)
    sc.cycles.samples = SAMP; sc.cycles.use_denoising = True
    try: sc.cycles.denoising_use_gpu = True
    except Exception: pass
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; return sc
def mat(n, c, r=.5, m=0., al=1., coat=0.):
    x = bpy.data.materials.new(n); x.use_nodes = True; b = x.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m; b.inputs["Alpha"].default_value = al; b.inputs["Coat Weight"].default_value = coat; return x
def stl(n, m, d=(0, 0, 0)):
    bpy.ops.wm.stl_import(filepath=f"{CASE}/{n}.stl", global_scale=mm); o = bpy.context.selected_objects[0]; o.name = n; o.data.materials.append(m); o.location = Vector(d) * mm; return o
def studio(sc, c, s, floor):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.80, .84, .90, 1); b.inputs[1].default_value = .35
    bpy.ops.mesh.primitive_plane_add(size=30 * s, location=(c[0], c[1], floor)); bpy.context.object.data.materials.append(mat("floor", (.55, .56, .58), .5))
    for loc, e, z, col in (((-1.1, 1.3, 1.9), 42, 1.2, (1, .97, .92)), ((1.7, .6, 1.1), 16, 1.6, (.9, .95, 1)), ((.2, -1.7, 1.2), 24, 1, (1, 1, 1))):
        l = bpy.data.lights.new("a", "AREA"); l.energy = e * s * s; l.size = z * s; l.color = col; o = bpy.data.objects.new("a", l); o.location = Vector(c) + Vector(loc) * s; sc.collection.objects.link(o); o.rotation_euler = (Vector(c) - o.location).to_track_quat("-Z", "Y").to_euler()
def shoot(sc, name, tgt, az, el, dist, lens=60, res=(2000, 1300), ortho=None):   # az: 0 = from +y (behind), 180 = front
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; t = Vector(tgt); e, z = math.radians(el), math.radians(az)
    cam.location = t + Vector((math.cos(e) * math.sin(z), math.cos(e) * math.cos(z), math.sin(e))) * dist; cam.rotation_euler = (0, 0, 0) if el > 89 else (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens; cam.data.clip_start = .002
    if ortho: cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho
    sc.render.resolution_x, sc.render.resolution_y = (int(v * SCALE) for v in res); sc.render.filepath = f"{OUT}/tri_{name}.png"; bpy.ops.render.render(write_still=True); print("wrote", sc.render.filepath)
def ink(side):          # glossy black solder mask; the copper under it shows as a 35 um step and a slightly lighter tone, tented vias as dimples (relief.png from the board's own artwork)
    x = mat("mask" + side, (.006, .006, .007), .27, 0, 1, .25); N = x.node_tree; L_ = N.links.new; q = N.nodes["Principled BSDF"]; f = os.path.join(os.path.dirname(GLB), f"relief_{side}.png")
    if not os.path.exists(f): return x
    g = N.nodes.new("ShaderNodeTexCoord"); mp = N.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / (W * mm), 1 / (H * mm), 1); mp.inputs["Location"].default_value = (0, 1, 0); t = N.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f); t.image.colorspace_settings.name = "Non-Color"; t.interpolation = "Cubic"; t.extension = "EXTEND"
    L_(g.outputs["Object"], mp.inputs["Vector"]); L_(mp.outputs["Vector"], t.inputs["Vector"]); r = N.nodes.new("ShaderNodeMix"); r.data_type = "RGBA"; r.inputs[6].default_value = (.0045, .0045, .005, 1); r.inputs[7].default_value = (.019, .016, .013, 1); L_(t.outputs["Color"], r.inputs[0]); L_(r.outputs[2], q.inputs["Base Color"])
    b = N.nodes.new("ShaderNodeBump"); b.inputs["Distance"].default_value = .035 * mm; b.inputs["Strength"].default_value = 1; L_(t.outputs["Color"], b.inputs["Height"]); L_(b.outputs["Normal"], q.inputs["Normal"]); return x
def solder():           # lead-free solder finish: bright tin, slightly uneven
    x = mat("tin", (.80, .81, .82), .30, 1); N = x.node_tree; n = N.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1500; g = N.nodes.new("ShaderNodeTexCoord"); b = N.nodes.new("ShaderNodeBump"); b.inputs["Distance"].default_value = .02 * mm; b.inputs["Strength"].default_value = .35
    N.links.new(g.outputs["Object"], n.inputs["Vector"]); N.links.new(n.outputs[0], b.inputs["Height"]); N.links.new(b.outputs["Normal"], N.nodes["Principled BSDF"].inputs["Normal"]); return x
def board(place=None):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GLB); new = [o for o in bpy.data.objects if o not in old]
    MK = dict(mask=None, silk=mat("silk", (.88, .88, .85), .6), copper=mat("cu", (.95, .55, .35), .28, 1), pad=solder(), via=mat("viacu", (.95, .55, .35), .3, 1), body=mat("fr4", (.47, .43, .24), .7))
    for o in new:
        if o.type != "MESH": continue
        n = (o.data.name + " " + o.name).lower()
        if n.startswith(("muon3", "station")):
            if "soldermask" in n: o.data.materials.clear(); o.data.materials.append(ink("F" if max(v.co.z for v in o.data.vertices) > .001 else "B")); continue
            k = "mask" if "soldermask" in n else "silk" if "silk" in n else "copper" if "copper" in n else "pad" if "_pad" in n else "via" if "_via" in n else "body"; o.data.materials.clear(); o.data.materials.append(MK[k])
        else:
            for s in o.material_slots:
                b = s.material and s.material.use_nodes and s.material.node_tree.nodes.get("Principled BSDF")
                if b: r, g, bl, _ = b.inputs["Base Color"].default_value; metal = abs(r - g) < .06 and abs(g - bl) < .06 and r > .45 or (r > .6 and g > .45 and bl < .35); b.inputs["Metallic"].default_value = .9 if metal else 0; b.inputs["Roughness"].default_value = .28 if metal else .45
    if place: 
        for o in new:
            if o.parent is None: o.matrix_world = place @ o.matrix_world
    return new
# board x -> -x, board up (y down negative in the GLB) -> +z, board normal -> +y; GLB: x 0..W, y -H..0, z 0 = underside
def place(dy=0): return Matrix.Translation(((CX + W / 2) * mm, (P["YB"] + dy) * mm, (CZ + H / 2) * mm)) @ Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
def cable(i, dy, m):   # coax: SiPM cap -> behind the tiles -> slot in the case base -> jack
    z, jx = P["zt"][i], P["jacks"][i]; cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .57 * mm; s = cu.splines.new("NURBS"); zs, sx, yb = CZ + H / 2 + 6, min(jx, CX + 16 - 3 * i), P["Y0"] - 13
    pts = [(P["COUP"], L + 9, z), (P["COUP"], L + 15, z), (sx, yb, z + (zs - z) * .35), (sx, yb, zs - (6 if zs > z else -6)), (sx, P["Y0"] - 4, zs), (sx, P["YB"] + 3 + dy, zs), (jx, P["YT"] + 2.0 + dy, CZ + H / 2 + 1), (jx, P["YT"] + 1.6 + dy, CZ + H / 2 - 3)]
    s.points.add(len(pts) - 1); [setattr(p, "co", (*(Vector(q) * mm), 1)) for p, q in zip(s.points, pts)]; s.use_endpoint_u = True; s.order_u = 3; o = bpy.data.objects.new("coax", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m)
def mats(): return dict(glass=mat("glass", (.012, .012, .014), .12, 0, 1, .6), pla=mat("abs", (.035, .04, .05), .55), acc=mat("abs2", (.93, .36, .06), .5), alu=mat("alu", (.78, .79, .81), .32, 1), zinc=mat("zinc", (.45, .46, .48), .4, 1), vin=mat("vinyl", (.012, .012, .014), .28, 0, 1, .4), brass=mat("m3", (.6, .61, .64), .3, 1), coax=mat("coax", (.75, .75, .78), .4), scr=mat("screw", (.10, .10, .11), .35, 1))
def screw(x, y, z, r, h, m, ax="y"): bpy.ops.mesh.primitive_cylinder_add(radius=r * mm, depth=h * mm, location=(x * mm, y * mm, z * mm), rotation=(math.pi / 2, 0, 0) if ax == "y" else (0, 0, 0)); bpy.context.object.data.materials.append(m)
def phone(m, D):       # body, screen image (CASE/screen.png), charging cable to the phone port under the case
    p = P.get("phone")
    if not p: return
    b = stl("phone", m["glass"], D(0, -120, 0)); md = b.modifiers.new("b", "BEVEL"); md.width = 1.1 * mm; md.segments = 4; md.limit_method = "ANGLE"; dy = D(0, -120, 0)
    for n in ("phone_foot", "phone_hook"): stl(n, m["acc"], D(0, -70, 0))
    f = f"{CASE}/screen.png"
    if os.path.exists(f):
        bpy.ops.mesh.primitive_plane_add(size=1, location=((p["x"] + dy[0]) * mm, (p["y"] - p["d"] - .06 + dy[1]) * mm, (p["z"] + p["h"] / 2 + p["sdz"] + dy[2]) * mm), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (p["sw"] * mm, p["sh"] * mm, 1)
        x = bpy.data.materials.new("screen"); x.use_nodes = True; N = x.node_tree; t = N.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f); q = N.nodes["Principled BSDF"]; q.inputs["Roughness"].default_value = .12; q.inputs["Base Color"].default_value = (.01, .01, .01, 1)
        N.links.new(t.outputs["Color"], q.inputs["Emission Color"]); q.inputs["Emission Strength"].default_value = .9; o.data.materials.append(x)
    if D(0, 1, 0)[1]: return
    y, x0, zr, pz = p["y"] - p["d"] / 2, p["x"] + 21, P["ZB"] + 4, CZ - H / 2 - 12; cu = bpy.data.curves.new("usb", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.7 * mm; s = cu.splines.new("NURBS"); yt = P["YT"] + 1.7
    pts = [(p["x"], y, p["z"] - 6), (p["x"], y, p["z"] - 26), (p["x"] + 6, y, zr - 8), (x0, y + 4, zr), (x0, P["YF"] - 8, zr), (x0 + 6, 40, zr), (P["port"], 140, zr), (P["port"], P["YR"] + 10, zr), (P["port"], yt, zr + 2), (P["port"], yt, zr + 26), (P["port"], yt, pz - 8)]
    s.points.add(len(pts) - 1); [setattr(a, "co", (*(Vector(q) * mm), 1)) for a, q in zip(s.points, pts)]; s.use_endpoint_u = True; s.order_u = 3; o = bpy.data.objects.new("usb", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m["coax"])
    for q in ((p["x"], y, p["z"] - 6), (P["port"], yt, pz - 6)): bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(q) * mm); o = bpy.context.object; o.scale = (11.5 * mm, 6.2 * mm, 17 * mm); o.data.materials.append(m["coax"]); bv = o.modifiers.new("b", "BEVEL"); bv.width = 1.6 * mm; bv.segments = 3
def parts(m, X=False, lid=True, off=(0, 0, 0), fine=True):   # everything of one station; X: exploded
    o = Vector(off); D = lambda *v: tuple(o + Vector(v if X and v else (0, 0, 0)))
    for n in P["frame"]:
        r = "rear" in n or n in ("post_rl", "post_rr", "bracket_rl", "bracket_rr", "bracket_t2", "bracket_t3"); f = "front" in n or n in ("post_fl", "post_fr", "bracket_fl", "bracket_fr", "bracket_t0", "bracket_t1")
        stl(n, m["zinc"] if "bracket" in n else m["alu"], D(0, 70 if r else -70 if f else 0, -45 if ("rail" in n or "tie" in n or "_t" in n) else 0))
    for n in P["prints"]:
        if n.startswith("clip"): stl(n, m["acc"], D(0, 38 if "_r" in n else -38, 0))
        if n.startswith("cap"): stl(n, m["acc"], D(0, 22, 0))
    stl("case_base", m["pla"], D(0, 105, 0)); lid and stl("lid", m["acc"], D(0, 200, 0))
    for i in range(3): stl(f"tile_{i}", m["vin"], D()); stl(f"coupler_{i}", m["brass"], D())
    if not fine: return
    phone(m, D)
    for c, x in P["PX"].items():
        for z in P["zt"]: screw(x + o.x, (-.9 if c[0] == "f" else L + .9) + o.y + (0 if not X else -34 if c[0] == "f" else 34), z + 15, 4.6, 2.4, m["scr"])
    for x, z in P["holes"]: screw(x + o.x, (P["YL"] if lid else P["YT"]) + 1.5 + (225 if X else 0) + o.y, z, 2.75, 3, m["brass"])
def station(view):
    sc = reset(); m = mats(); X = view == "exploded"; op = view in ("open", "exploded"); parts(m, X, view != "open")
    if op: board(place(145 if X else 0))
    if view == "open": [cable(i, 0, m["coax"]) for i in range(3)]
    c = (P["RX"] * mm, 98 * mm, 66 * mm); studio(sc, c, .42, (P["Z0"] - .2 - (45 if X else 0)) * mm)
    if view == "hero": shoot(sc, "hero", (c[0], c[1] - .015, .064), 205, 18, 1.0, 60)
    if view == "phone": shoot(sc, "phone", (P["phone"]["x"] * mm, -.04, .070), 200, 10, .62, 60, (1500, 1700))
    if view == "rear": shoot(sc, "rear", c, 32, 20, .95, 60)
    if view == "open": shoot(sc, "open", (CX * mm, .21, .070), 22, 16, .50, 60)
    if view == "exploded": shoot(sc, "exploded", (P["RX"] * mm, .165, .030), 56, 24, 1.38, 60, (2400, 1350))
def tagconnect(m):     # TC2030-NL plug on the front, TC2030-CLIP pushed onto its pins from the back. Sizes from Tag-Connect's drawings; board coordinates (z 0 = underside)
    X, Y = P["tag"][0], -P["tag"][1]; T = 1.6; dark, green, gold = mat("plug", (.02, .02, .022), .45), mat("clip", (.02, .16, .07), .35, 0, 1, .3), mat("gold", (.95, .68, .28), .25, 1)
    def box(x0, x1, w, z0, z1, mm_, x=0., bev=.3, top=1.): bpy.ops.mesh.primitive_cube_add(size=1, location=((X + x + (x0 + x1) / 2) * mm, Y * mm, (z0 + z1) / 2 * mm)); o = bpy.context.object; o.scale = ((x1 - x0) * mm, w * mm, (z1 - z0) * mm); bpy.ops.object.transform_apply(location=False, scale=True); [setattr(v, "co", (v.co.x * top, v.co.y * top, v.co.z)) for v in o.data.vertices if v.co.z > 0]; o.data.materials.append(mm_); b = o.modifiers.new("b", "BEVEL"); b.width = bev * mm; b.segments = 3; return o
    def rod(x, y, r, z0, z1, mm_): bpy.ops.mesh.primitive_cylinder_add(radius=r * mm, depth=(z1 - z0) * mm, vertices=48, location=((X + x) * mm, (Y + y) * mm, (z0 + z1) / 2 * mm)); bpy.context.object.data.materials.append(mm_); return bpy.context.object
    AL = ((-2.54, 0), (2.54, 1.016), (2.54, -1.016)); n0 = T + 2.0
    for x in (-1.27, 0, 1.27):
        for y in (-.635, .635): rod(x, y, .26, T + .04, n0 + 1, gold)
    for x, y in AL: rod(x, y, .42, -4.0, n0 + 1, m["zinc"])
    box(-3.62, 3.62, 3.81, n0, n0 + 5.2, dark, bev=.2); box(-4.953, 4.953, 6.096, n0 + 5.2, n0 + 20.2, dark, bev=.5); box(-4.953, 4.953, 6.096, n0 + 20.2, n0 + 27, dark, bev=.5, top=.86)
    for i in range(6): box(-3.175 + 1.27 * i - .6, -3.175 + 1.27 * i + .6, .9, n0 + 26.5, n0 + 80, mat("wire", (.35, .02, .02) if i == 0 else (.30, .31, .33), .5), bev=.4)
    p = box(-6.63, 4.04, 5.08, -.51 - .914, -.51, green, bev=.05)
    for x, y, r in [(*q, .762) for q in AL] + [(-5.08, 0, .8)]: c = rod(x, y, r, -3, 1, green); b = p.modifiers.new("h", "BOOLEAN"); b.object = c; b.operation = "DIFFERENCE"; c.hide_render = True
    for x, y in AL:
        o = rod(x, y, 1.016, -.51, 0, gold); q = rod(x, y, .762, -6.73, -.4, gold)
def family():   # all 12 tile shapes in the same frame
    global CASE, P, CX, CZ, L
    sc = reset(); m = mats(); base = CASE; x = [0, 0, 0]
    for t in range(1, 13):
        CASE = f"{base}{t:02d}"; P = json.load(open(CASE + "/params.json")); CX, CZ, L = P["CX"], P["CZ"], P["L"]; r = (t - 1) // 4; w = P["RAIL"]
        parts(m, off=(x[r] - P["RX"] + w / 2, -r * 430, 0), fine=False); x[r] += w + 90
    cx = max(x) / 2 - 45; c = (cx * mm, -.33, .06); studio(sc, c, 1.25, (P["Z0"] - .2) * mm); shoot(sc, "family", (cx * mm, -.36, .0), 180, 36, 3.55, 60, (2400, 1300))
if __name__ == "__main__":
    for v in VIEWS:
        if v in ("hero", "phone", "rear", "open", "exploded"): station(v)
        elif v == "family": family()
        else:
            sc = reset(); board(); c = (W / 2 * mm, -H / 2 * mm, .001); studio(sc, c, .17, -.004)
            if v == "board": shoot(sc, "board", c, 205, 38, .19, 58)
            elif v == "boardback": place_b = Matrix.Rotation(math.pi, 4, "Y"); [setattr(o, "matrix_world", place_b @ o.matrix_world) for o in bpy.data.objects if o.parent is None and o.type in ("MESH", "EMPTY") and o.name != "floor" and "Plane" not in o.name]; shoot(sc, "board_back", (-W / 2 * mm, -H / 2 * mm, .001), 205, 42, .19, 58)
            elif v in ("tagtop", "tagback"):
                sc = reset(); board(); tagconnect(mats()); t = Vector((P["tag"][0] * mm, -P["tag"][1] * mm, .004))
                if v == "tagback": R = Matrix.Rotation(math.pi, 4, "Y"); bpy.context.view_layer.update(); [setattr(o, "matrix_world", R @ o.matrix_world) for o in bpy.data.objects if o.parent is None]; t = Vector((-t.x, t.y, .001)); studio(sc, t, .17, -.095); shoot(sc, v, t, 205, 34, .105, 58, (1100, 1300))
                else: t.z = .011; studio(sc, t, .17, -.004); shoot(sc, v, t, 205, 24, .150, 58, (1100, 1300))
            elif v == "macro": shoot(sc, "macro", (30 * mm, -27 * mm, .001), 205, 32, .085, 58)
            else: shoot(sc, "board_top", c, 0, 90, .4, res=(2000, 1300), ortho=(W + 4.5) * mm)
