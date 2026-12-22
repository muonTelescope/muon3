"""Proves that the three channels carry the same copper: parts, pads, tracks and vias inside each channel's strip, compared after shifting. Run with KiCad's Python."""
import re, sys
import pcbnew as K
import circuit as C, cell
from make_pcb import PCB, O
def strip(b, i):
    x0 = C.CX[i]; R = lambda p: (round(p.x / 1e6 - O - x0, 4), round(p.y / 1e6 - O, 4)); inn = lambda p: cell.X0 - 1e-6 <= p[0] <= cell.X1 + 1e-6 and p[1] <= cell.Y1 + 1e-6; nn = lambda n: re.sub(f"^(SIG|TIA|CIN|VREF|VTH|VPWMF?|CMP|HIT|HVJ|TRIM[EF]?){i}$", r"\1#", n.lstrip("/")); s = set()
    for t in b.GetTracks():
        if t.Type() == K.PCB_VIA_T: a = R(t.GetPosition()); inn(a) and s.add(("via", nn(t.GetNetname()), a, t.GetWidth(K.F_Cu)))
        else: a, c = sorted((R(t.GetStart()), R(t.GetEnd()))); inn(a) and inn(c) and s.add(("track", nn(t.GetNetname()), t.GetLayer(), a, c, t.GetWidth()))
    for f in b.GetFootprints():
        for q in f.Pads(): a = R(q.GetPosition()); inn(a) and s.add(("pad", nn(q.GetNetname()), a, q.GetSize().x, q.GetSize().y, round(q.GetOrientationDegrees() % 180)))
    return s
b = K.LoadBoard(PCB); S = [strip(b, i) for i in range(3)]; bad = 0
for i in (0, 2):
    for d in sorted(S[1] ^ S[i], key=str): 
        end = i == 0 and d[0] == "track" and (d[1] == "HV" or d[1] == "INJ_D" and d[2] == K.B_Cu)      # the bias and test pulse lines end in channel 0
        bad += not end; print("shared line ends here:" if end else "DIFFERENT:", f"channel {i}", d)
print(f"{len(S[1])} copper items per channel; {'all three channels identical' if not bad else str(bad) + ' differences'}"); sys.exit(bool(bad))
