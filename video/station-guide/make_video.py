#!/usr/bin/env python3
"""Cut the builder's video from the rendered shots and the narration.
  python3 make_video.py SHOTS_DIR NARRATION.mp3 WORDS.json OUT.mp4     SHOTS_DIR/<shot>/0001.png ... from shots.py
WORDS.json: [{"start": s, "end": s, "text": "word"}, ...]. The cuts follow the narration's paragraphs in script.txt; captions are burned in and written as .srt."""
import difflib, json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); shots, voice, words, out = sys.argv[1:5]; FPS, W, Ht = 24, 1920, 1080
DOC = H + "/../../hw/docs/tri/"; F = lambda n, s: ImageFont.truetype(f"{H}/../assembly-guide/media/{n}.ttf", s)
# one entry per paragraph: picture sources and the title shown at its start. A source is a shot name, or a still image with the part to show (left, top, right, bottom as fractions). Then: title, subtitle, and the share of the time for each source
PLAN = [(["hero"], "Muon3", "a muon station you can build"), (["assemble"], "The frame", "2020 extrusion, 19 printed parts, 33 screws"), (["photons", "muons"], "How it sees a muon", "Geant4 simulation", (.69, .31)),
        (["board", ("board_map.png", (0, .055, 1, .575))], "The board", "79 × 46 mm, 4 layers, one side"), (["bias"], "The bias supply", "up to 84 V: keep the case closed"), (["open", ("firmware.png", (0, 0, 1, 1))], "The firmware", "tested in an emulator, not yet on a board"),
        (["phone"], "The phone", "planned: Android over one USB cable"), ([("sim_signals.png", (0, 0, 1, 1))], "Calibration", "test pulses, then a threshold scan"), (["hero_end"], "Cost and next steps", "quoted: $12.33 each at 100, $42.45 each at 5, before shipping and tax")]
paras = [p.strip() for p in open(H + "/script.txt").read().split("\n\n") if p.strip()]; assert len(paras) == len(PLAN)
norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower()); ww = [w for w in json.load(open(words)) if norm(w["text"])]
script = [(i, w) for i, p in enumerate(paras) for w in p.split() if norm(w)]
def align(A, B):                  # give every script word a time; the recogniser writes some words differently ("79" for "seventy-nine"), so those share the gap between their neighbours
    T = [None] * len(A)
    for a, b, n in difflib.SequenceMatcher(None, [norm(w) for _, w in A], [norm(w["text"]) for w in B], False).get_matching_blocks():
        for j in range(n): T[a + j] = dict(start=B[b + j]["start"], end=B[b + j]["end"])
    i = 0
    while i < len(T):
        if T[i]: i += 1; continue
        j = i
        while j < len(T) and not T[j]: j += 1
        t0 = T[i - 1]["end"] if i else 0.; t1 = T[j]["start"] if j < len(T) else B[-1]["end"]; L = [len(norm(A[k][1])) for k in range(i, j)]; c = 0
        for k in range(i, j): T[k] = dict(start=t0 + (t1 - t0) * c / sum(L), end=t0 + (t1 - t0) * (c + L[k - i]) / sum(L)); c += L[k - i]
        i = j
    return T
matched = sum(b.size for b in difflib.SequenceMatcher(None, [norm(w) for _, w in script], [norm(w["text"]) for w in ww], False).get_matching_blocks()); print(f"{matched} of {len(script)} words matched"); assert matched > .85 * len(script)
ww = align(script, ww)
start = [min(w["start"] for (i, _), w in zip(script, ww) if i == k) for k in range(len(paras))]; TAIL = 2.0; end = ww[-1]["end"] + TAIL
cuts = [0.] + [s - .35 for s in start[1:]] + [end]
def captions():
    cap, cur = [], []
    for (i, w), t in zip(script, ww):
        if cur and (cur[0][0] != i or len(" ".join(x[1] for x in cur)) + len(w) > 62 or cur[-1][1][-1] in ".?!" or (cur[-1][1][-1] in ",:" and len(" ".join(x[1] for x in cur)) > 34)): cap.append(cur); cur = []
        cur.append((i, w, t))
    cap.append(cur); r = [(c[0][2]["start"], c[-1][2]["end"], " ".join(x[1] for x in c)) for c in cap]
    return [(a, max(b, min(r[k + 1][0], b + .6)) if k + 1 < len(r) else b + .8, t) for k, (a, b, t) in enumerate(r)]
CAP = captions(); ts = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, t * 1000 % 1000)
open(os.path.splitext(out)[0] + ".srt", "w").write("\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(CAP)))
cache = {}
def still(name): cache.setdefault(name, Image.open(DOC + name).convert("RGB")); return cache[name]
def picture(src, u, n):          # u: 0..1 through the source's time
    if isinstance(src, tuple):
        im = still(src[0]); c = src[1]; im = im.crop((int(c[0] * im.width), int(c[1] * im.height), int(c[2] * im.width), int(c[3] * im.height))); bg = Image.new("RGB", (W, Ht), im.getpixel((3, 3))); s = min((W - 80) / im.width, (Ht - 250) / im.height) * (1 + .035 * u); q = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); bg.paste(q, ((W - q.width) // 2, 120 + (Ht - 250 - q.height) // 2)); return bg
    d = f"{shots}/{'hero' if src == 'hero_end' else src}"; N = len(os.listdir(d)); k = 1 + min(N - 1, int(u * (N - 1) + .5)); k = N + 1 - k if src == "hero_end" else k
    if (d, k) not in cache: [cache.pop(x) for x in [x for x in cache if isinstance(x, tuple)][:-3]]; cache[(d, k)] = Image.open(f"{d}/{k:04d}.png").convert("RGB")
    return cache[(d, k)].copy()
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, x)))
def layer(draw): im = Image.new("RGBA", (W, Ht), (0, 0, 0, 0)); draw(ImageDraw.Draw(im)); return im
def title(a, b, dark):
    def d(g): g.rounded_rectangle((60, 56, 60 + max(g.textlength(a, F("Raleway-800", 54)), g.textlength(b, F("Raleway-600", 30))) + 64, 190), 14, fill=(12, 16, 24, 205)); g.rectangle((60, 74, 66, 172), fill=(255, 140, 30, 255)); g.text((92, 66), a, font=F("Raleway-800", 54), fill="white"); g.text((92, 136), b, font=F("Raleway-600", 30), fill=(205, 214, 226))
    return layer(d)
def caption(t):
    def d(g): f = F("Raleway-600", 40); w = g.textlength(t, f); g.rounded_rectangle(((W - w) / 2 - 28, Ht - 118, (W + w) / 2 + 28, Ht - 46), 12, fill=(12, 16, 24, 215)); g.text((W / 2, Ht - 83), t, font=f, fill="white", anchor="mm")
    return layer(d)
titles = [title(a, b, 0) for _, a, b, *_ in PLAN]; caps = {t: caption(t) for *_, t in CAP}; X = .4
def base(k, t):                   # picture of paragraph k at time t
    src = PLAN[k][0]; a, b = cuts[k], cuts[k + 1]; f = PLAN[k][3] if len(PLAN[k]) > 3 else (1 / len(src),) * len(src); at = [a + (b - a) * sum(f[:q]) for q in range(len(src))]; j = max(q for q in range(len(src)) if q == 0 or at[q] <= t); L = (b - a) * f[j]; im = picture(src[j], min(1, max(0, (t - at[j]) / L)), L)
    if j and t - at[j] < X: im = Image.blend(picture(src[j - 1], 1, L), im, ease((t - at[j]) / X))
    return im
only = [float(x) for x in os.environ.get("STILLS", "").split(",") if x]; n = int(end * FPS)
def frame(i):
    t = i / FPS; k = max(q for q in range(len(PLAN)) if cuts[q] <= t); im = base(k, t)
    if k and t - cuts[k] < X: im = Image.blend(base(k - 1, cuts[k] - 1e-3), im, ease((t - cuts[k]) / X))
    def over(l, al):
        nonlocal im
        if al > 0: m = l.getchannel("A").point(lambda v: int(v * al)); im.paste(l.convert("RGB"), (0, 0), m)
    s = t - cuts[k]; over(titles[k], ease((s - .3) / .4) * ease((5.2 - s) / .5)); [over(caps[x], 1) for a, b, x in CAP if a <= t < b]
    fade = min(ease(t / .6), ease((end - t) / 1.0)); return im if fade >= 1 else Image.blend(Image.new("RGB", im.size), im, fade)
if only: [frame(int(t * FPS)).save(f"{os.path.splitext(out)[0]}_{t:g}.png") for t in only]; sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{Ht}", "-r", str(FPS), "-i", "-", "-i", voice, "-filter_complex", f"[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[a]", "-map", "0:v", "-map", "[a]", "-t", f"{end:.3f}",
                      "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i).tobytes())
p.stdin.close(); sys.exit(p.wait())
