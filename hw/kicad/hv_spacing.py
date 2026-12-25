"""Smallest gap between the high-voltage copper and everything else, per layer. Run with KiCad's Python: hv_spacing.py [board]
Separates bare metal (pads without solder mask) from covered copper, since the published limits differ."""
import sys, re, collections
import pcbnew as K
P = sys.argv[1] if len(sys.argv) > 1 else 'next/station.kicad_pcb'
b = K.LoadBoard(P); mm = 1e6
HV = re.compile(r'^/?(HV|HV_RAW|HV_SW|HVJ\d)$'); MID = re.compile(r'^/?HV_\w+_MID$')      # full bias; about half of it
kind = lambda n: 'HV' if HV.match(n) else 'MID' if MID.match(n) else None
L = [l for l in b.GetEnabledLayers().CuStack()]; items = collections.defaultdict(list)
def add(l, it, net, name, bare):
    s = it.GetEffectiveShape(l); q = it.GetBoundingBox(); items[l].append((s, q, net, name, bare))
for f in b.GetFootprints():
    for p in f.Pads():
        for l in L:
            if p.IsOnLayer(l): add(l, p, p.GetNetname(), f'{f.GetReference()}.{p.GetNumber()}', p.IsOnLayer({K.F_Cu: K.F_Mask, K.B_Cu: K.B_Mask}.get(l, K.F_Mask)) and l in (K.F_Cu, K.B_Cu))
for t in b.GetTracks():
    via = t.Type() == K.PCB_VIA_T
    for l in (L if via else [t.GetLayer()]): add(l, t, t.GetNetname(), 'via' if via else 'track', False)
Z = [(z, l) for z in b.Zones() if not z.GetIsRuleArea() for l in L if z.IsOnLayer(l) and z.HasFilledPolysForLayer(l)]
def gap(a, c, hi=3000000):
    if not a.Collide(c, hi): return None
    lo = 0
    if a.Collide(c, 0): return 0
    while hi - lo > 1000:
        m = (lo + hi) // 2
        if a.Collide(c, m): hi = m
        else: lo = m
    return hi / mm
best = {}
for l in L:
    H = [i for i in items[l] if kind(i[2])]
    for s, q, n, name, bare in H:
        w = K.BOX2I(q.GetOrigin(), q.GetSize()); w.Inflate(1500000)
        for s2, q2, n2, name2, bare2 in items[l]:
            if n2 == n or not w.Intersects(q2) or (kind(n2) == 'HV' and kind(n) == 'HV' and n.strip('/') != 'HV_SW' and n2.strip('/') != 'HV_SW'): continue
            if kind(n2) == 'HV' and kind(n) == 'MID': continue
            g = gap(s, s2, 1500000)
            if g is None: continue
            k = (kind(n), 'outer' if l in (K.F_Cu, K.B_Cu) else 'inner', 'bare-bare' if bare and bare2 else 'covered'); best.setdefault(k, []).append((g, b.GetLayerName(l), n, name, n2, name2))
        for z, zl in Z:
            if zl != l or z.GetNetname() == n: continue
            g = gap(z.GetFilledPolysList(l), s, 1500000)
            if g is not None: best.setdefault((kind(n), 'outer' if l in (K.F_Cu, K.B_Cu) else 'inner', 'pour'), []).append((g, b.GetLayerName(l), n, name, z.GetNetname(), 'pour'))
for k in sorted(best):
    print('\n', *k, len(best[k]))
    seen = set()
    for r in sorted(best[k]):
        t = (r[2], r[3], r[5])
        if t in seen: continue
        seen.add(t); print('   %.3f mm  %-6s %s %s  <->  %s %s' % r)
        if len(seen) > 13: break
e = K.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(e, False); O = e.Outline(0); m = []
for l in L:
    for s, q, n, name, bare in items[l]:
        if kind(n):
            c = q; ob = O.BBox(); m.append((min(c.GetLeft() - ob.GetLeft(), ob.GetRight() - c.GetRight(), c.GetTop() - ob.GetTop(), ob.GetBottom() - c.GetBottom()) / mm, b.GetLayerName(l), n, name))
print('\nto board edge', *['%.2f %s %s %s' % r for r in sorted(m)[:6]], sep='\n   ')
h = [(f.GetReference(), p) for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == K.PAD_ATTRIB_NPTH or p.GetDrillSize().x > 1.5e6]; d = []
for ref, p in h:
    c = p.GetPosition(); r = max(p.GetSize().x, p.GetDrillSize().x) / 2
    for l in L:
        for s, q, n, name, bare in items[l]:
            if kind(n):
                g = gap(s, K.SHAPE_CIRCLE(c, int(r)), 8000000)
                if g is not None: d.append((g, ref, p.GetDrillSize().x / mm, b.GetLayerName(l), n, name))
print('\nto drilled holes', *['%.2f %s d%.1f %s %s %s' % r for r in sorted(d)[:8]], sep='\n   ')
v = [t for t in b.GetTracks() if t.Type() == K.PCB_VIA_T and kind(t.GetNetname())]; print('\nHV vias', len(v), 'tented front/back', set((t.IsTented(K.F_Mask), t.IsTented(K.B_Mask)) for t in v))
print('bare HV pads', sorted((name, n, b.GetLayerName(l)) for l in (K.F_Cu, K.B_Cu) for s, q, n, name, bare in items[l] if bare and kind(n)))
print('layers', [b.GetLayerName(l) for l in L], 'thickness', b.GetDesignSettings().GetBoardThickness() / mm)
