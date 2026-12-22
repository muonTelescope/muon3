# Animated shots of the builder's video, from the same scenes as the README renders (hw/case/tri/render.py, render_sims.py). Run on a GPU machine:
#   blender -b --factory-startup --python shots.py -- CASE_DIR BOARD_GLB OUTDIR 1 SAMPLES none DATA_DIR SHOT[:FIRST-LAST],...
# Writes OUTDIR/SHOT/0001.png ... at 1920 x 1080, 24 frames a second. render.py and render_sims.py must be in the same folder or in ../../hw/case/tri.
import bpy, math, os, sys
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/../../hw/case/tri"]
import render as R
FPS = 24; A = R.a; mm = .001; ease = lambda t: (lambda x: x * x * (3 - 2 * x))(min(1., max(0., t)))
# seconds, azimuth, elevation, distance factor, target shift in mm (start and end of each)
SHOTS = dict(hero=(16, (238, 188), (24, 15), (1.12, .92), None), assemble=(17, (66, 28), (24, 18), (1.2, .86), None), photons=(11, (40, 78), (44, 30), (1.12, .86), None), muons=(6, (118, 162), (14, 20), (1.1, .92), None),
             board=(7.5, (170, 235), (30, 46), (1.05, .92), None), bias=(13, (180, 214), (38, 30), (1., .8), ((28, 16, 3), (22, 9, 3))), open=(9, (44, 12), (20, 12), (1.12, .86), None), phone=(7.5, (222, 186), (14, 7), (1.1, .84), None))
job, rng = None, None
def animate(o, path, keys): [(setattr(o, path, v), o.keyframe_insert(path, frame=f)) for f, v in keys]
def grow(o, f0, f1): c = o.data; c.bevel_factor_mapping_end = "SPLINE"; [(setattr(c, "bevel_factor_end", v), c.keyframe_insert("bevel_factor_end", frame=f)) for f, v in ((f0, 0.), (f1, 1.))]
def shoot(sc, name, tgt, az, el, dist, lens=60, res=None, ortho=None):
    s, Z, E, K, T = SHOTS[job]; n = round(s * FPS); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = lens; cam.data.clip_start = .002
    T0, T1 = ((Vector(tgt) + Vector(v) * mm) for v in (T or ((0, 0, 0),) * 2)); cam.rotation_mode = "QUATERNION"; q0 = None
    for f in range(1, n + 1):
        u = (f - 1) / (n - 1); u = .35 * u + .65 * ease(u); z, e, d = (math.radians(Z[0] + u * (Z[1] - Z[0])), math.radians(E[0] + u * (E[1] - E[0])), dist * (K[0] + u * (K[1] - K[0]))); t = T0.lerp(T1, u)
        cam.location = t + Vector((math.cos(e) * math.sin(z), math.cos(e) * math.cos(z), math.sin(e))) * d; q = (t - cam.location).to_track_quat("-Z", "Y")
        if q0 and q.dot(q0) < 0: q.negate()
        cam.rotation_quaternion = q0 = q; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    ob = bpy.data.objects
    if job == "photons":
        for k, a, b in (("mu", 0, .07), ("scint", .06, .38), ("wls", .32, .74), ("sipm", .70, .9)): grow(ob[k], 1 + a * n, 1 + b * n)
    if job == "muons":
        for k, a, b in (("single", .02, .2), ("pair", .2, .42), ("triple", .42, .7), ("e", .45, .72)): k in ob and grow(ob[k], 1 + a * n, 1 + b * n)
        for o in ob:
            if o.name.startswith("Sphere"): animate(o, "scale", ((1, (0, 0, 0)), (.6 * n, (0, 0, 0)), (.72 * n, (1, 1, 1))))
    if job == "assemble": fly(n)
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; r.fps = FPS; r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.use_overwrite = False
    sc.frame_start, sc.frame_end = rng or (1, n); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; os.makedirs(f"{R.OUT}/{job}", exist_ok=True); r.filepath = f"{R.OUT}/{job}/####"; bpy.ops.render.render(animation=True); print("wrote", job)
FAR = {}
def when(n):             # part of the shot in which each piece flies in
    if n.startswith(("rail", "tie")): return .0, .14
    if n.startswith("bracket"): return .08, .22
    if n.startswith("post"): return .14, .30
    if n.startswith(("tile", "coupler")): return .28 + .05 * int(n[-1]), .42 + .05 * int(n[-1])
    if n.startswith("clip"): return .40, .55
    if n.startswith("cap"): return .50, .60
    if n == "case_base": return .56, .66
    if n == "lid": return .74, .84
    if n.startswith("phone"): return .80, .92
    return .58, .68
def fly(n):
    for o in list(bpy.data.objects):
        if o.name in FAR and (d := FAR[o.name] - o.location).length > 1e-6 or o.name.startswith(("post", "rail", "tie", "bracket", "tile", "coupler")):
            d = FAR.get(o.name, o.location) - o.location; up = 160 if o.name.startswith(("tile", "coupler")) else 90 if o.name.startswith("post") else 0; a, b = when(o.name.split(".")[0]); end = o.location.copy(); far = end + d * 1.6 + Vector((0, 0, up * mm))
            for k in range(13): u = ease(k / 12); o.location = far.lerp(end, u); o.keyframe_insert("location", frame=1 + (a + (b - a) * k / 12) * n)
            hide(o, a * n)
        elif o.name.startswith(("usb", "Cube")): hide(o, .93 * n)
        elif o.name.startswith("Plane") and any(s.material and s.material.name.startswith("screen") for s in o.material_slots): hide(o, .925 * n)
def hide(o, f): [(setattr(o, "hide_render", h), o.keyframe_insert("hide_render", frame=max(1, round(g)))) for g, h in ((0, f > 1), (f + 1, False))]
def assemble():
    sc = R.reset(); m = R.mats(); R.parts(m, True); bpy.context.view_layer.update(); FAR.update({o.name: o.location.copy() for o in bpy.data.objects if o.type == "MESH"})
    sc = R.reset(); m = R.mats(); R.parts(m, False); keep = {o.name for o in bpy.data.objects}; new = R.board(R.place()); n = round(SHOTS["assemble"][0] * FPS)
    root = bpy.data.objects.new("board root", None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: w = o.matrix_world.copy(); o.parent = root; o.matrix_world = w
        hide(o, .64 * n)
    for k in range(13): root.location = (0, (1 - ease(k / 12)) * .15, 0); root.keyframe_insert("location", frame=1 + (.64 + .10 * k / 12) * n)
    for i in list(FAR):
        if i not in keep or i.startswith("Plane"): FAR.pop(i)
    c = (R.P["RX"] * mm, 98 * mm, 66 * mm); R.studio(sc, c, .42, (R.P["Z0"] - .2) * mm); shoot(sc, "assemble", c, 0, 0, 1.0, 60)
def bias(): sc = R.reset(); R.board(); c = (R.W / 2 * mm, -R.H / 2 * mm, .001); R.studio(sc, c, .17, -.004); shoot(sc, "bias", c, 0, 0, .115, 58)
def board(): sc = R.reset(); R.board(); c = (R.W / 2 * mm, -R.H / 2 * mm, .001); R.studio(sc, c, .17, -.004); shoot(sc, "board", c, 0, 0, .2, 58)
R.shoot = shoot; R.VIEWS[:] = []; import render_sims as S
for item in A[7].split(","):
    job, _, r = item.partition(":"); rng = tuple(map(int, r.split("-"))) if r else None
    if job in ("hero", "open", "phone"): R.station(job)
    else: dict(assemble=assemble, bias=bias, board=board, photons=S.photons, muons=S.muons)[job]()
