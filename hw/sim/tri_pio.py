"""Clock-by-clock simulation of firmware/coinc.pio (assembled here, two-clock input synchroniser included).   python3 sim/tri_pio.py
Checks: which time differences count as a coincidence, that nothing is lost or counted twice, and false coincidences against the
theory and against the previous AND gates, whose window was the whole comparator pulse (~0.45 us).  -> out/tri/sim/pio.json"""
import json, os, random, re
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)) + "/.."; NS = 8.0
def assemble(path):
    P, name = {}, None
    for l in open(path):
        l = l.split(";")[0].strip()
        if l.startswith(".program"): name = l.split()[1]; P[name] = dict(ops=[], lab={}); continue
        if not l or l.startswith("."): continue
        if l.endswith(":"): P[name]["lab"][l[:-1]] = len(P[name]["ops"]); continue
        m = re.match(r"(.*?)\s*(?:\[(\d+)\])?$", l); P[name]["ops"].append((m[1].replace(",", " ").split(), int(m[2] or 0)))
    assert sum(len(p["ops"]) for p in P.values()) <= 32; return P
PIO = assemble(H + "/firmware/coinc.pio")
class SM:
    def __init__(s, prog, n): s.p, s.n, s.pc, s.wait, s.x, s.isr = PIO[prog], n, 0, 0, 0, 0
    def step(s, hit, gates, out):          # one clock; returns the new gate level or None
        if s.wait: s.wait -= 1; return
        op, d = s.p["ops"][s.pc]; nxt = (s.pc + 1) % len(s.p["ops"]); r = None
        if op[0] == "wait":
            if (hit >> s.n & 1) != int(op[1]): return
        elif op[0] == "set": r = int(op[2])
        elif op[0] == "mov": 
            if op[1] == "isr": s.isr = 0
            else: s.x = s.isr
        elif op[0] == "in": s.isr = gates
        elif op[0] == "jmp":
            if not s.x: nxt = s.p["lab"][op[2]]
        elif op[0] == "push": out.append(s.isr)
        else: assert op[0] == "nop", op
        s.pc, s.wait = nxt, d; return r
def run(edges, T):
    """edges: list of (time ns, channel, width ns); returns the pushed patterns. Idle stretches are skipped."""
    ev = sorted([(t, c, 1) for t, c, w in edges] + [(t + w, c, -1) for t, c, w in edges]); lvl = [0, 0, 0]; k = 0; pipe = [0, 0, 0]
    S = [SM("gate", i) for i in range(3)] + [SM("judge", 0)]; g = [0, 0, 0]; sync = [0, 0]; out = []; n = 0; quiet = 0; end = int(T / NS)
    while n < end:
        if quiet > 60:                      # everything idle: jump to just before the next edge (the 4-clock loop phase is kept)
            if k >= len(ev): break
            m = int(ev[k][0] / NS) - 4; n += max(0, (m - n) // 4 * 4); quiet = 0
        t = n * NS
        while k < len(ev) and ev[k][0] <= t: lvl[ev[k][1]] += ev[k][2]; k += 1
        raw = sum((lvl[i] > 0) << i for i in range(3)); hit = sync[1]; sync = [raw, sync[0]]
        gp = pipe.pop(0); pipe.append(sum(g[i] << i for i in range(3)))   # gate pins pass the same two-clock synchroniser (output + 2)
        for i in range(3):
            r = S[i].step(hit, 0, out)
            if r is not None: g[i] = r
        S[3].step(0, gp, out); n += 1; quiet = 0 if (raw or hit or any(g) or gp or any(pipe) or S[3].wait or S[3].pc > 3 or any(s.wait or s.pc not in (0, 4) for s in S[:3])) else quiet + 1
    return out
def curve(dt):                              # two tiles dt apart, 200 random phases: chance to be seen as one event
    r = random.Random(int(dt * 10)); ok = 0; bad = 0
    for _ in range(200):
        t = 1000 + r.random() * 32; o = run([(t, 0, 450), (t + dt, 1, 450)], 4000); ok += o == [3]; bad += o not in ([3], [1, 2])
    return dt, ok / 200, bad
def noise(a):
    rate, seed = a; r = random.Random(seed); T = 8e8 * min(1, 1e4 / rate) * (4 if rate < 5e3 else 1); E = []
    for c in range(3):
        t = 0
        while True:
            t += r.expovariate(rate) * 1e9 + 450
            if t > T: break
            E.append((t, c, 450))
    E.sort(); o = run(E, T); W = 450; and_ = 0; last = [-1e9] * 3
    for t, c, w in E: and_ += sum(t - last[d] < W for d in range(3) if d != c); last[c] = t
    return rate, T / 1e9, len(E), sum(bin(v).count("1") for v in o), sum(bin(v).count("1") * (bin(v).count("1") - 1) // 2 for v in o), and_
if __name__ == "__main__":
    with ProcessPoolExecutor(8) as X:
        C = list(X.map(curve, [0, 8, 16, 24, 32, 40, 48, 56, 60, 64, 68, 72, 76, 80, 84, 88, 92, 96, 100, 104, 108, 112, 120, 130, 140, 150, 160, 180, 200, 250, 300, 400]))
        N = list(X.map(noise, [(q, s) for q in (3e3, 1e4, 1e5) for s in range(8)]))
    full = max(d for d, p, _ in C if p == 1 and all(q == 1 for e, q, _ in C if e <= d)); win = sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(C, C[1:]))
    print("always one event up to", full, "ns; effective window", round(win, 1), "ns; other outcomes", sum(b for *_, b in C)); res = dict(curve=C, full_ns=full, window_ns=win, noise=[])
    for q in (3e3, 1e4, 1e5):
        R = [n for n in N if n[0] == q]; T, e, s, p, a = (sum(n[i] for n in R) for i in range(1, 6)); th = 3 * 2 * q * q * win * 1e-9 * T
        res["noise"].append(dict(rate=q, live_s=T, edges=e, counted=s, pairs=p, theory=th, and_pairs=a)); print(f"{q:g} Hz per tile, {T:.0f} s: edges {e}, counted {s} ({100*s/e:.3f} %), false pairs PIO {p} (theory {th:.1f}), AND gates {a}")
    from itertools import product
    bad = 0; r = random.Random(1)
    for m in range(1, 8):
        for _ in range(300):
            t = 1000 + r.random() * 32; o = run([(t + r.random() * 60, c, r.uniform(20, 650)) for c in range(3) if m >> c & 1], 4000); bad += o != [m]
    res["pattern_errors"] = bad; print("2100 real events within 60 ns, pulses 20-650 ns wide, wrong pattern:", bad)
    json.dump(res, open(H + "/out/tri/sim/pio.json", "w"), indent=1)
