# Cycles renders of the close-fitting cover (run on Chimera):  blender -b --factory-startup --python cover/render.py -- STL_DIR BOARD_GLB OUTDIR [scale] [samples] [views]
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; DIR, GLB, OUT = a[:3]; SCALE = float(a[3]) if len(a) > 3 else 1; SAMP = int(a[4]) if len(a) > 4 else 128; VIEWS = (a[5] if len(a) > 5 else "closed,exploded,open,cut,button").split(",")
P = json.load(open(DIR + "/params.json")); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tri", "render.py")).read().split("# board x -> -x")[0]
src = "\n".join(l for l in src.split("\n") if not l.startswith(("a = sys.argv", "VIEWS =", "CX, CZ"))); CASE = DIR; mm = .001; W, H = P["W"], P["H"]; exec(src); os.makedirs(OUT, exist_ok=True)
ZT = P["T"]                                                   # covers have z = 0 at the board's top face, the board file at its underside
def layers(x, h=.2, k=.5):                                    # printed layer lines
    N = x.node_tree; g = N.nodes.new("ShaderNodeNewGeometry"); s = N.nodes.new("ShaderNodeSeparateXYZ"); w = N.nodes.new("ShaderNodeMath"); w.operation = "MULTIPLY"; w.inputs[1].default_value = 2 * math.pi / (h * mm); f = N.nodes.new("ShaderNodeMath"); f.operation = "SINE"; b = N.nodes.new("ShaderNodeBump"); b.inputs["Distance"].default_value = .02 * mm; b.inputs["Strength"].default_value = k
    tc = N.nodes.new("ShaderNodeTexCoord"); N.links.new(tc.outputs["Object"], s.inputs[0]); N.links.new(s.outputs[2], w.inputs[0]); N.links.new(w.outputs[0], f.inputs[0]); N.links.new(f.outputs[0], b.inputs["Height"]); N.links.new(b.outputs["Normal"], N.nodes["Principled BSDF"].inputs["Normal"]); return x
def mats():
    l = layers(mat("petg", (.90, .87, .79), .32)); q = l.node_tree.nodes["Principled BSDF"]; q.inputs["Transmission Weight"].default_value = .35; q.inputs["IOR"].default_value = 1.57; q.inputs["Subsurface Weight"].default_value = .25; q.inputs["Subsurface Radius"].default_value = (.004, .003, .0015)
    return dict(skin=layers(mat("skin", (.028, .029, .032), .55)), liner=l, steel=mat("steel", (.62, .63, .65), .28, 1), gold=mat("gold", (.95, .70, .32), .25, 1), coax=mat("coax", (.82, .82, .80), .38), foam=mat("foam", (.25, .25, .27), .8), core=mat("core", (.9, .5, .3), .3, 1), usb=mat("usb", (.05, .05, .055), .5))
def part(n, m, dz=0): o = stl(n, m, (0, 0, ZT + dz)); bpy.context.view_layer.objects.active = o; return o
def cyl(x, y, z0, z1, r, m, n=48): bpy.ops.mesh.primitive_cylinder_add(radius=r * mm, depth=(z1 - z0) * mm, vertices=n, location=(x * mm, y * mm, (z0 + z1) / 2 * mm)); o = bpy.context.object; o.data.materials.append(m); return o
def screw(x, y, z, m): o = cyl(x, y, z, z + 1.65, 2.85, m); b = o.modifiers.new("b", "BEVEL"); b.width = .9 * mm; b.segments = 5; b.limit_method = "ANGLE"; c = cyl(x, y, z + .7, z + 3, 1.0, m, 6); d = o.modifiers.new("d", "BOOLEAN"); d.object = c; d.operation = "DIFFERENCE"; c.hide_render = True; return [o, cyl(x, y, z - 10, z, 1.5, m)]
def plug(x, m, dz=0, out=34, bend=0):                         # U.FL plug, 2.4 mm mated height, and its 1.13 mm coax leaving over the board edge
    z = ZT + dz; r = [cyl(x, -3, z + .75, z + 2.4, 1.45, m["gold"])]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x * mm, -.6 * mm, (z + 1.55) * mm)); o = bpy.context.object; o.scale = (1.7 * mm, 2.6 * mm, 1.5 * mm); o.data.materials.append(m["gold"]); b = o.modifiers.new("b", "BEVEL"); b.width = .35 * mm; b.segments = 3; r.append(o)
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = P["CABLE"] / 2 * mm; cu.bevel_resolution = 8; s = cu.splines.new("NURBS"); zz = z + P["ZC"]; pts = [(x, .3, zz), (x, 5, zz), (x, 9, zz), (x + bend * .2, 15, zz - 1), (x + bend * .7, 24, zz - 3), (x + bend, out, zz - 4)]
    s.points.add(len(pts) - 1); [setattr(p, "co", (*(Vector(q) * mm), 1)) for p, q in zip(s.points, pts)]; s.use_endpoint_u = True; s.order_u = 3; cu.use_fill_caps = True; o = bpy.data.objects.new("coax", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m["coax"]); return r + [o]
def go(sc, name, tgt, az, el, dist, floor, res=(2000, 1300), s=.17): c = tuple(v * mm for v in tgt); studio(sc, c, s, floor * mm); shoot(sc, name, c, az, el, dist, 58, res)
def nuts(m, dz=0):
    for x, y in P["SCREW"]: o = cyl(x, y, -2.4 + dz, dz, 3.18, m["steel"], 6); c = cyl(x, y, -3 + dz, .5 + dz, 1.3, m["steel"]); d = o.modifiers.new("d", "BOOLEAN"); d.object = c; d.operation = "DIFFERENCE"; c.hide_render = True
C = (W / 2, -H / 2); SEAT = P["ZL"] - P["SEAT"]
def screw8(x, y, z, m): o, s = screw(x, y, z, m); s.scale.z = .8; s.location.z += 1 * mm
for v in VIEWS:
    sc = reset(); m = mats()
    if v in ("closed", "button", "back"):
        part("cover", m["liner"]); board(); nuts(m); [screw8(x, y, ZT + SEAT, m["steel"]) for x, y in P["SCREW"]]; [plug(x, m, bend=(i - 1) * 5) for i, x in enumerate(P["JX"])]
        if v == "closed": go(sc, "cover_closed", (*C, 2), 205, 36, .215, -2.42)
        if v == "button": go(sc, "cover_button", (P["SW"][0] - 5, P["SW"][1], ZT + P["ZL"]), 200, 42, .085, -2.42, (2000, 1300), .10)
    if v == "exploded":
        nuts(m, -14); board(); [plug(x, m, out=20) for x in P["JX"]]; part("cover", m["liner"], 17); [screw8(x, y, ZT + SEAT + 30, m["steel"]) for x, y in P["SCREW"]]
        go(sc, "cover_exploded", (*C, 6), 205, 24, .285, -30, (1800, 1500), .24)
    if v == "open":                                           # cover lying beside the board with its shaped side up
        board(); nuts(m); [plug(x, m, bend=(i - 1) * 4, out=26) for i, x in enumerate(P["JX"])]
        o = stl("cover", m["liner"]); o.matrix_world = Matrix.Translation((0, (-2 * H - 12) * mm, (P["ZL"] - 2.4) * mm)) @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Scale(mm, 4)
        go(sc, "cover_open", (W / 2, -H - 4, 0), 203, 47, .275, -2.42, (2000, 1600), .22)
    if v == "cut":                                            # cut through the middle tile connector, looking along the board
        x = P["JX"][1]; K = [part("cover", m["liner"])] + plug(x, m, out=16)[:2]; new = [o for o in board() if o.type == "MESH"]
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for o in K + new:
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo, hi = min(c.x for c in bb), max(c.x for c in bb)
            if hi < x * mm or lo > (x + 16) * mm: o.hide_render = True; continue
            if lo >= x * mm: continue
            bm = bmesh.new(); bm.from_object(o, dg); o.modifiers.clear(); bm.transform(o.matrix_world); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-8, plane_co=(x * mm + 1e-6, 0, 0), plane_no=(1, 0, 0), clear_inner=True); e = [g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
            if e: bmesh.ops.triangle_fill(bm, edges=e, use_beauty=True, use_dissolve=False, normal=(-1, 0, 0))
            bm.transform(o.matrix_world.inverted()); me = bpy.data.meshes.new(o.name + " cut"); [me.materials.append(q.material) for q in o.material_slots]; bm.to_mesh(me); o.data = me
        me = bpy.data.meshes.new("slab"); me.from_pydata([(x * mm + 2e-6, y * mm, z * mm) for y, z in ((-H, .04), (0, .04), (0, 1.56), (-H, 1.56))], [], [(0, 1, 2, 3)]); me.materials.append(mat("fr4cut", (.47, .43, .24), .7)); sc.collection.objects.link(bpy.data.objects.new("slab", me))     # cut face of the board
        go(sc, "cover_cut", (x, -5.5, 2.2), 258, 15, .054, -2.42, (2000, 1100), .10)
