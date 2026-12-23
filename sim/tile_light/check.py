"""Checks tile_light against the Fermilab SiPM-on-tile test (arXiv 2102.08499) and a 15 x 15 cm tile (AIDAinnova MS33). Two numbers are fitted: overall scale and the mirror film's real reflectivity.   python check.py"""
import subprocess, os, math
H = os.path.dirname(os.path.abspath(__file__))
def run(rows): return {l.split()[0]: [float(x) for x in l.split()[1:]] for l in subprocess.run([H + "/tile_light"], input="\n".join(" ".join(map(str, r)) for r in rows) + "\n", capture_output=True, text=True, check=True).stdout.splitlines()}
E = lambda t: .1 * t * (1.62 + .055 * (t - 3) ** .5 if t > 3 else 1.62)            # most probable energy loss, MeV, for t mm
M = {f"ej{L}": 30.16 * (L * L / 900) ** -.58 for L in (23, 30, 40, 55)} | dict(scE30=24.03, scE40=14.95, scE50=7.76, scE30x2=24.03 * 2 ** .45, scE50x2=7.76 * 2 ** .76, scT30=7.73, scT40=5.82, scT50=4.49, big=230)
def rows(R, W, N=120000):
    ej = lambda n, L: (n, L, 3, 0, 3.1, 1.6, 1.3, 2.4, .65, .38, 0, R, .68, 3800, 0, 1, 0, 1.6, N); sc = lambda n, L, w=0, t=3.8: (n, L, t, 0, 6.35, 1.7, 1.3, 2.4, .65, .38, w, W if w else R, .68, 1400, 0, 1, 0, 1.6, N)
    return [ej(f"ej{L}", L) for L in (23, 30, 40, 55)] + [sc(f"scE{L}", L) for L in (30, 40, 50)] + [sc("scE30x2", 30, t=7.6), sc("scE50x2", 50, t=7.6)] + [sc(f"scT{L}", L, 1) for L in (30, 40, 50)] + [("big", 150, 10, 0, 3, 1, 6, 6, .1, .45, 0, R, .68, 3800, 0, 40, 1, 99, N // 2)]
Y = lambda n: 1e4 * E(3) if n[0] == "e" else 1e4 * E(10) if n == "big" else 8.7e3 * E(7.6 if "x2" in n else 3.8)
if __name__ == "__main__":
    for R in (.985, .97, .955, .94):
        A = run(rows(R, .79)); g = {n: M[n] / (v[0] * Y(n)) for n, v in A.items()}; f = [n for n in g if n[:3] != "scT" and n != "big"]; k = math.exp(sum(math.log(g[n]) for n in f) / len(f)); e = math.exp((sum(math.log(g[n] / k) ** 2 for n in f) / len(f)) ** .5) - 1
        print(f"film {R}: scale {k:.2f}, typical error {100*e:.0f} % | simulated / measured:", " ".join(f"{n} {k/g[n]:.2f}" for n in g))
