"""Still air through the electronics case, OpenFOAM buoyantBoussinesqSimpleFoam (laminar), 1 mm cells.
  python3 sim/tri_airflow.py CASEDIR POWER_W [novent]     then: sh CASEDIR/run.sh   then: python3 sim/tri_airflow.py CASEDIR report
The case geometry is the SolidCraft lid itself: hw/case/tri/model.py's boxes and cylinders applied to the cells.
Heat: 27 % of the power from the RP2040 (its share at full load), the rest evenly from the board's faces. The plastic passes heat to 20 C room air (2 mm ABS,
0.2 W/mK, 10 W/m2K outside). No radiation inside and no heat spreading through the board's copper, so temperatures are still upper estimates."""
import glob, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.abspath(sys.argv[1])
if sys.argv[2] == "report":
    t = sorted((d for d in os.listdir(C) if d.replace(".", "").isdigit() and d != "0"), key=float)[-1]
    def rd(f):
        s = open(f"{C}/{t}/{f}").read().split("internalField")[1]; n = int(s.split("(")[0].split()[-1]); b = s[s.index("(") + 1:]; return b.split("\n")[1:n + 1]
    T = np.array([float(v) for v in rd("T")]); U = np.array([[float(x) for x in v.strip("()").split()] for v in rd("U")]); m = np.load(C + "/air.npz"); X, box = m["xyz"], m["box"]
    i = np.all((X > box[:3]) & (X < box[3:]), axis=1); res = dict(iter=t, air_mean_rise=round(float(T[i].mean() - 293.15), 1), air_max_rise=round(float(T[i].max() - 293.15), 1), umax_m_s=round(float(np.abs(U[i]).max()), 3))
    import json; json.dump(res, open(C + "/result.json", "w")); print(res); sys.exit()
P, NOVENT = float(sys.argv[2]), "novent" in sys.argv; argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, HERE + "/../case/tri"); import model as M
x0, x1, y0, y1, z0, z1 = M.CX - 54, M.CX + 54, M.Y0, M.Y0 + 32, M.CZ - 48, M.CZ + 72
n = [round(b - a) for a, b in ((x0, x1), (y0, y1), (z0, z1))]
Z, Y, X = np.meshgrid(z0 + np.arange(n[2]) + .5, y0 + np.arange(n[1]) + .5, x0 + np.arange(n[0]) + .5, indexing="ij"); solid = np.zeros(X.shape, bool)
def box(c): p = c["params"]; a = p["corner"]; return (X > a[0]) & (X < a[0] + p["length"]) & (Y > a[1]) & (Y < a[1] + p["width"]) & (Z > a[2]) & (Z < a[2] + p["height"])
def cyl(c): p = c["params"]; a = p["base"]; return ((X - a[0]) ** 2 + (Z - a[2]) ** 2 < p["diameter"] ** 2 / 4) & (Y > a[1]) & (Y < a[1] + p["height"])
for c in M.lid().c:
    p = c["params"]
    if NOVENT and "vent" in p["name"]: continue
    k = box(c) if c["command"] == "solid.box" else cyl(c)
    solid = solid & ~k if p["operation"] == "cut" else solid | k
bd = (abs(X - M.CX) < M.B["w"] / 2) & (Y > M.YB - .4) & (Y < M.YT + .1) & (abs(Z - M.CZ) < M.B["h"] / 2); u = M.part["U1"]; E = [M.bx(u["x1"]), M.bx(u["x0"]), M.YT - 1, M.YT + 1.2, M.bz(u["y1"]), M.bz(u["y0"])]
esp = (X > E[0]) & (X < E[1]) & (Y > E[2]) & (Y < E[3]) & (Z > E[4]) & (Z < E[5]); solid |= bd | esp; air = np.flatnonzero(~solid.ravel())
np.savez(C + "/air.npz" if os.path.isdir(C) else (os.makedirs(C), C + "/air.npz")[1], xyz=np.c_[X.ravel()[air], Y.ravel()[air], Z.ravel()[air]], box=[M.CX - M.B["w"] / 2 - 2, M.Y0, M.CZ - M.B["h"] / 2 - .6, M.CX + M.B["w"] / 2 + 2, M.YC, M.CZ + M.B["h"] / 2 + 10.6])
def w(f, cls, body, obj=None):
    os.makedirs(os.path.dirname(f"{C}/{f}"), exist_ok=True); open(f"{C}/{f}", "w").write("FoamFile{version 2.0;format ascii;class %s;object %s;}\n%s\n" % (cls, obj or os.path.basename(f), body))
b = lambda a: "(%g %g %g) (%g %g %g)" % tuple(v / 1000 for v in (a[0], a[2], a[4], a[1], a[3], a[5]))
w("system/blockMeshDict", "dictionary", "scale 0.001; vertices (" + " ".join("(%g %g %g)" % v for v in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))) + ");\nblocks (hex (0 1 2 3 4 5 6 7) (%d %d %d) simpleGrading (1 1 1));\nboundary (panel {type wall; faces ((0 1 5 4));} open {type patch; faces ((0 3 2 1)(4 5 6 7)(1 2 6 5)(0 4 7 3)(3 7 6 2));} solids {type wall; faces ();});" % tuple(n))
w("constant/polyMesh/sets/air", "cellSet", f"{len(air)}\n(\n" + "\n".join(map(str, air)) + "\n)"); os.rename(C + "/constant/polyMesh/sets/air", C + "/air.set")
B = [M.CX - M.B["w"] / 2 - .6, M.CX + M.B["w"] / 2 + .6, M.YB - .6, M.YT + .5, M.CZ - M.B["h"] / 2 - .5, M.CZ + M.B["h"] / 2 + .5]; E[2] = M.YT + .7; E = [E[0] - .6, E[1] + .6, E[2], E[3] + .6, E[4] - .6, E[5] + .6]
act = lambda nm, bx: f"{{name {nm}; type faceSet; action new; source patchToFace; patch solids;}} {{name {nm}; type faceSet; action subset; source boxToFace; box {b(bx)};}}"
w("system/topoSetDict", "dictionary", f"actions ( {act('esp', E)} {act('board', B)} );")
w("system/createPatchDict", "dictionary", "pointSync false; patches (" + " ".join(f"{{name {k}; patchInfo {{type wall;}} constructFrom set; set {k};}}" for k in ("esp", "board")) + ");")
S = (M.part["U1"]["x1"] - M.part["U1"]["x0"]) * (M.part["U1"]["y1"] - M.part["U1"]["y0"]) * 1e-6; qe, qb = .27 * P / S, .73 * P / (2e-6 * M.B["w"] * M.B["h"] - S); k = 0.0262
sch = "gradSchemes{default cellLimited Gauss linear 1;} divSchemes{default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,T) bounded Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear;} laplacianSchemes{default Gauss linear corrected;} interpolationSchemes{default linear;} snGradSchemes{default corrected;} ddtSchemes{default steadyState;}"
w("system/fvSchemes", "dictionary", sch)
w("system/fvSolution", "dictionary", 'solvers{p_rgh{solver GAMG;smoother GaussSeidel;tolerance 1e-8;relTol 0.02;} "(U|T)"{solver PBiCGStab;preconditioner DILU;tolerance 1e-9;relTol 0.05;}} SIMPLE{nNonOrthogonalCorrectors 0;} relaxationFactors{fields{p_rgh 0.4;} equations{U 0.5;T 0.8;}}')
w("system/controlDict", "dictionary", "application buoyantBoussinesqSimpleFoam;startFrom latestTime;startTime 0;stopAt endTime;endTime 600;deltaT 1;writeControl timeStep;writeInterval 200;purgeWrite 2;writeFormat ascii;writePrecision 7;runTimeModifiable true;")
w("system/decomposeParDict", "dictionary", "numberOfSubdomains 6; method scotch;")
w("constant/transportProperties", "dictionary", "transportModel Newtonian; nu 1.6e-5; beta 3.3e-3; TRef 293.15; Pr 0.71; Prt 0.85;"); w("constant/turbulenceProperties", "dictionary", "simulationType laminar;"); w("constant/g", "uniformDimensionedVectorField", "dimensions [0 1 -2 0 0 0 0]; value (0 0 -9.81);")
F = lambda f, cls, dim, ini, op, wall, h1, h2, wl=None: w("0/" + f, cls, f"dimensions {dim}; internalField uniform {ini}; boundaryField{{ open{{{op}}} panel{{{wl or wall}}} solids{{{wl or wall}}} esp{{{h1}}} board{{{h2}}} }}")
z = "type zeroGradient;"; UW = 1 / (.002 / .2 + 1 / 10); fr = UW / (UW + k / .0005); loss = f"type mixed; refValue uniform 293.15; refGradient uniform 0; valueFraction uniform {fr:.4f}; value uniform 293.15;"; ns = "type noSlip;"; g = lambda q: f"type fixedGradient; gradient uniform {q / k:.1f};"; pw = "type fixedFluxPressure; rho rhok; value uniform 0;"
F("U", "volVectorField", "[0 1 -1 0 0 0 0]", "(0 0 0)", "type pressureInletOutletVelocity; value uniform (0 0 0);", ns, ns, ns)
F("T", "volScalarField", "[0 0 0 1 0 0 0]", "293.15", "type inletOutlet; inletValue uniform 293.15; value uniform 293.15;", z, g(qe), g(qb), loss)
F("p_rgh", "volScalarField", "[0 2 -2 0 0 0 0]", "0", "type totalPressure; p0 uniform 0; value uniform 0;", pw, pw, pw); F("alphat", "volScalarField", "[0 2 -1 0 0 0 0]", "0", "type calculated; value uniform 0;", *["type calculated; value uniform 0;"] * 3); F("nut", "volScalarField", "[0 2 -1 0 0 0 0]", "0", "type calculated; value uniform 0;", *["type calculated; value uniform 0;"] * 3)
open(C + "/run.sh", "w").write(f"set -e\ncd {C}\nblockMesh > log.mesh\nmkdir -p constant/polyMesh/sets; cp air.set constant/polyMesh/sets/air\nmv 0 0.keep; subsetMesh -overwrite -patch solids air >> log.mesh; topoSet >> log.mesh; createPatch -overwrite >> log.mesh; rm -rf 0; mv 0.keep 0\ncheckMesh | grep -E 'cells:|Mesh OK|Failed|esp|board' || true\ndecomposePar -force > log.dec\nexport FOAM_MPI=mpich-3.3 LD_LIBRARY_PATH=$CONDA_PREFIX/lib/mpich-3.3:$LD_LIBRARY_PATH; mpirun -np 6 buoyantBoussinesqSimpleFoam -parallel > log.run 2>&1\nreconstructPar -latestTime > log.rec\n")
print("cells", len(air), "flux W/m2 esp %.0f board %.0f" % (qe, qb))
