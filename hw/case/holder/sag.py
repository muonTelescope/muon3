"""How far a bare tile sags in each holder, and its lowest natural frequency. Kirchhoff plate, Morley elements, 7 mm polystyrene.   python sag.py -> ../../out/tri/sim/holder_sag.json"""
import json
import numpy as np
from cones import hull, H, area
from skfem import *
from skfem.helpers import dd, ddot, trace, eye
from skfem.utils import solve as lin
from scipy.sparse.linalg import eigsh
import gmsh
E, nu, rho, T = 3.0e9, .34, 1080., .007; D = E * T ** 3 / 12 / (1 - nu ** 2)                          # rho includes the wrap
def mesh(h, size):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add("t"); p = [gmsh.model.geo.addPoint(*(q / 1000), 0, size) for q in h]; l = [gmsh.model.geo.addLine(p[i], p[(i + 1) % 4]) for i in range(4)]
    gmsh.model.geo.addPlaneSurface([gmsh.model.geo.addCurveLoop(l)]); gmsh.model.geo.synchronize(); gmsh.model.mesh.generate(2); n, x, _ = gmsh.model.mesh.getNodes(); x = np.array(x).reshape(-1, 3)[:, :2]; idx = {k: i for i, k in enumerate(n)}
    e = np.array([idx[k] for k in gmsh.model.mesh.getElementsByType(2)[1]]).reshape(-1, 3); gmsh.finalize(); u = np.unique(e); m = -np.ones(len(x), int); m[u] = np.arange(len(u)); return MeshTri(x[u].T, m[e].T)
def solve(h, held, rot, size=.005):                         # held(x, y in mm): supported there; rot: a jaw also stops it tilting, otherwise it only rests
    m = mesh(h, size); B = Basis(m, ElementTriMorley()); C = lambda M: D * ((1 - nu) * M + nu * eye(trace(M), 2))
    K = BilinearForm(lambda u, v, w: ddot(C(dd(u)), dd(v))).assemble(B); Q = BilinearForm(lambda u, v, w: rho * T * u * v).assemble(B); f = LinearForm(lambda v, w: rho * T * 9.81 * v).assemble(B)
    nd = np.nonzero(held(*(m.p * 1000)))[0]; dofs = [B.nodal_dofs[0, nd]]
    if rot: mid = m.p[:, m.facets].mean(1) * 1000; dofs.append(B.facet_dofs[0, np.nonzero(held(*mid))[0]])
    d = np.unique(np.concatenate(dofs)); u = lin(*condense(K, f, D=d)); w = u[B.nodal_dofs[0]] * 1000; I = np.setdiff1d(np.arange(K.shape[0]), d); lam = eigsh(K[I][:, I].tocsc(), 1, Q[I][:, I].tocsc(), sigma=0)[0][0]
    return dict(sag_mm=round(float(abs(w).max()), 3), mean_mm=round(float(abs(w).mean()), 3), hz=round(float(np.sqrt(lam) / 2 / np.pi), 1))
if __name__ == "__main__":
    b = np.array([[0., 0], [30, 0], [30, 191], [0, 191]]); v = solve(b, lambda x, y: y < 1, True); a = .191; w = rho * T * 9.81
    print("check, 30 mm strip clamped at one end: sag", v["sag_mm"], "mm, beam theory", round(w * a ** 4 / (8 * E * T ** 3 / 12) * 1000, 3), "| Hz", v["hz"], "theory", round(3.516 / 2 / np.pi / a ** 2 * np.sqrt(E * T ** 2 / 12 / rho), 1))
    out = {}
    for t in (1, 6, 12):
        h = hull(t); R = h[2][0]                            # rear right corner, where the sensor is
        q = dict(kg=round(float(area(h)) * 1e-6 * T * rho, 3), mast=solve(h, lambda x, y: (y > -12) & (x > R - 119) & (x < R - 57), True),
                 rack=solve(h, lambda x, y: ((y > -8) & (x < R - 78)) | ((y < -183) & (x < h[1][0] - 12)), False)); out[t] = q; print(t, q)
    json.dump(out, open(H + "/../../out/tri/sim/holder_sag.json", "w"), indent=1)
