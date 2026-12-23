"""Lays out ../storyboard.pdf: burns the corner stamp and the counter into every frame, then prints one panel for each shot. python3 layout.py"""
import re,html,os,subprocess,sys
sys.path.insert(0,'..')
import script,stub
from script import mmss,FACTS
from jet import *
S=stub.load(); PAN=S.PAN; G,CH,total=script.groups(); OUT=os.path.abspath('../storyboard.pdf'); SRC=os.path.abspath('sb.html')
md=lambda t:re.sub(r'\*(.+?)\*',r'<em>\1</em>',re.sub(r'`(.+?)`',r'<b>\1</b>',re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',html.escape(t,quote=False))))
SC={'FAKE':'#E8262F','REAL':'#1f9f2c','REAL?':'#1f9f2c','UNPROVEN':'#f08a00','EXAMPLE':'#1f7fd0','FIXED':'#1f9f2c','SIMULATED':'#7a4fe0','RENDER':'#7a4fe0','QUOTED':'#0f8f9f','REENACTED':'#a8642a','NOT TO SCALE':'#55607c','PROBABLY MY FAULT':'#d8237f','NOT YET':'#f08a00'}
def over(stamp,cnt):   # 1280 x 720, transparent
    o=''
    if stamp: w=len(stamp)*27+56; o+=G_(R(-w/2,-31,w,62,SC[stamp],5,WHT,r=9)+T(0,17,stamp,48,WHT,w=0,sk=0),1262-w/2-6,50,3)
    if cnt: o+=R(22,634,520,66,'#0e0920',4,WHT,r=9,x_='opacity=".93"')+T(42,679,'THROUGH YOUR HAND',36,WHT,'start',w=0,sk=0)+T(526,683,cnt,48,LIME,'end',w=0,sk=0)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{o}</svg>'
def G_(s,x,y,rot): return f'<g transform="translate({x} {y}) rotate({rot})">{s}</g>'
def what(g,i,k):
    n=g['n']; st=g['stamp']; c=f"{int(100*(g['t']+g['d']*i/k)/60):,}" if 7<=n<=42 else ''
    if n==7: c='100'
    if n==41 and i<k-1: st=None                                  # the only green REAL lands with the last letter
    if n==42 and i==2: c=''
    if n==44: c='1,000'
    return st,c
os.makedirs('pp',exist_ok=True); J=[]; N=0
for n,p in PAN.items():
    k=len(p['frames']); g=G[n-1] if n else None
    for i in range(k):
        src='p043_0' if n==44 else f'p{n:03}_{i}'; st,c=what(g,i,k) if n else ('FAKE' if i==0 else None,''); w=1280 if n==0 else 1000 if k==1 or (k==3 and i==2) else 720; N+=n>0
        open(f'pp/o{n:03}_{i}.svg','w').write(over(st,c)); J.append(f"rsvg-convert pp/o{n:03}_{i}.svg -o pp/o{n:03}_{i}.png && magick r3/{src}.jpg -resize 1280x720! -colorspace sRGB -type TrueColor pp/o{n:03}_{i}.png -composite -resize {w}x -quality 86 pp/p{n:03}_{i}.jpg && rm pp/o{n:03}_{i}.svg pp/o{n:03}_{i}.png")
subprocess.run(['xargs','-P4','-I{}','sh','-c','{}'],input='\n'.join(J),text=True,check=True)
def panel(g):
    n=g['n']; p=PAN[n]; k=len(p['frames']); im=''.join(f'<figure><img src="pp/p{n:03}_{i}.jpg">{f"<span>{i+1}</span>" if k>1 else ""}</figure>' for i in range(k)); st=g['stamp']; q=''.join(f'<p class="s"><i class="id">{i}</i> {md(l)}</p>' for i,l in g['lines'])
    return f'''<section class="p" id="p{n}"><div class="pic n{k}">{im}</div><div class="txt"><header><b class="n">{n}</b><span class="tc">{mmss(g['t'])}</span><span class="du">{g['d']:.0f} s{f", {g['x']:.0f} s without speech" if g['x']>=.5 and g['lines'] else "" if g['lines'] else ", no speech"}</span>{f'<span class="tag" style="background:{SC[st]}">{st}</span>' if st else ''}</header><p class="cue">{md(g['cue'])}</p>{q}<dl><dt>Move</dt><dd>{html.escape(p['move'].rstrip('.'))}</dd><dt>Sound</dt><dd>{html.escape(p['sound'])}</dd>{f"<dt>Note</dt><dd>{html.escape(p['src'])}</dd>" if p['src'] else ''}</dl></div></section>'''
body=''
for i,(c,a,n0) in enumerate(CH):
    q=[g for g in G if g['ch']==c]; e=CH[i+1][1] if i+1<len(CH) else total; r=f'Shots {q[0]["n"]} to {q[-1]["n"]}' if len(q)>1 else f'Shot {q[0]["n"]}'; body+=f'<div class="chap" id="c{i}"><h2>{html.escape(c)}</h2><span>{mmss(a)} to {mmss(e)}. {r}</span></div>'+''.join(panel(g) for g in q)
pick={0:'p001_1',1:'p009_0',2:'p014_2',3:'p024_0',4:'p027_0',5:'p030_1',6:'p036_0',7:'p041_1',8:'p045_2'}; toc=''.join(f'<a href="#c{i}"><img src="pp/{pick[i]}.jpg"><b>{html.escape(c)}</b><span>{mmss(a)}, shot {n0}</span></a>' for i,(c,a,n0) in enumerate(CH))
MEAN=[('FAKE','Drawn, and pretending not to be'),('REENACTED','It happened, but these are cardboard and paint'),('SIMULATED','The number comes from this project\'s own computer model'),('EXAMPLE','Invented to show how something works'),('QUOTED','A price from a real factory quote'),('RENDER','A drawing of a real design'),('NOT TO SCALE','True, but the sizes are not'),('PROBABLY MY FAULT','A visual joke about broken 3D'),('REAL?','He got carried away'),('UNPROVEN','Suspected, never shown'),('NOT YET','Nothing has been measured'),('FIXED','Was wrong, now is not'),('REAL','Appears once, in shot 41')]
stamps=''.join(f'<tr><td><span class="tag" style="background:{SC[a]};margin:0">{a}</span></td><td>{b}</td><td>{", ".join(str(g["n"]) for g in G if g["stamp"]==a)}</td></tr>' for a,b in MEAN); assert {a for a,_ in MEAN}=={g['stamp'] for g in G if g['stamp']}
BUILD=[('Characters','Sawaiz with faces and poses, the yellow muon skater, Static','The cat with three looks, Static\'s muon onesie, the sensor, a paper-cutout man in a hat'),('Places','City, rooftops, brick walls','Kitchen, 1912 theater, treadmill sky, collider ring, warehouse, empty wireframe space'),('Props','Circuit board from the real layout, tile stack, phone, Sun','Balloon and basket, instrument with a moving needle, lead box, rubber stamps, hourglass, net, ballot box, sliced pyramid, globe, shopping cart, turntable'),('Effects','Two-tone shading, ink outlines','Wireframe reveal, outline that comes off, gray dummy, missing-texture checkerboard, corner stamp and counter')]
css='''@page{size:297mm 210mm;margin:9mm 11mm 11mm;@bottom-right{content:counter(page);font:8pt "Avenir Next";color:#777}@bottom-left{content:"One Real Thing storyboard, draft 1";font:8pt "Avenir Next";color:#777}}
@page :first{margin:0;@bottom-right{content:""}@bottom-left{content:""}}
*{box-sizing:border-box}body{margin:0;font:8.8pt/1.38 "Avenir Next",sans-serif;color:#17131f;-webkit-print-color-adjust:exact}
.cover{width:297mm;height:209.5mm;background:#130b20;color:#fff;position:relative;overflow:hidden;break-after:page}.cover img{width:297mm;display:block}.cover div{position:absolute;left:14mm;right:14mm;bottom:7mm;display:flex;justify-content:space-between;align-items:end}.cover p{margin:0;font-size:13pt;line-height:1.35;max-width:178mm}.cover p b{display:block;font:italic 900 34pt/1 "Avenir Next Condensed";text-transform:uppercase;color:#B4EE1F;margin-bottom:1.5mm}.cover small{font-size:9.5pt;color:#c9c3d6;text-align:right}
h1,h2{font-family:"Avenir Next Condensed";font-weight:900;font-style:italic;text-transform:uppercase}h1{font-size:25pt;margin:0 0 3mm;line-height:1}h3{font-size:12pt;margin:4mm 0 1mm}.front{break-after:page}.front p,.front li{font-size:10pt;line-height:1.42}.cols{display:grid;grid-template-columns:1fr 1fr;gap:9mm}ul{padding-left:5mm;margin:1mm 0}
.cast{display:grid;grid-template-columns:1fr 1fr;gap:3mm}.cast img{width:100%;border-radius:1mm;display:block}.who{display:grid;grid-template-columns:repeat(4,1fr);gap:6mm;margin-top:3mm}.who p{margin:0;font-size:9.4pt}
.toc{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm 6mm}.toc a{color:inherit;text-decoration:none}.toc img{width:100%;height:46mm;object-fit:cover;border-radius:1mm;display:block;margin-bottom:.8mm}.toc b{font-size:10.5pt;margin-right:2mm}.toc span{color:#666;font-size:8.6pt}
.chap{break-before:page;break-after:avoid;display:flex;justify-content:space-between;align-items:baseline;background:#130b20;color:#fff;padding:1.2mm 4mm;margin-bottom:3mm;border-radius:1mm}.chap h2{font-size:17pt;margin:0;color:#FFD60A;line-height:1.15}.chap span{font-size:9pt}
.p{display:grid;grid-template-columns:146mm 1fr;gap:5.5mm;break-inside:avoid;padding:0 0 3.4mm;margin-bottom:3.4mm;border-bottom:.2mm solid #d3cddd}.p:last-child{border:0}
.pic figure{margin:0;position:relative}.pic img{width:100%;display:block;border-radius:1mm}.pic{display:grid;gap:1.4mm;align-content:start}.p:has(.n1){grid-template-columns:114mm 1fr}.n2,.n3{grid-template-columns:1fr 1fr}.n3{grid-template-columns:1fr 2.04fr}.n3 figure:last-child{grid-column:2;grid-row:1/3}.pic span{position:absolute;left:1mm;top:1mm;background:#FFD60A;color:#130b20;font:700 7pt/4mm "Avenir Next";width:4mm;height:4mm;border-radius:50%;text-align:center}
.txt header{display:flex;gap:2.4mm;align-items:baseline;margin-bottom:1.2mm;flex-wrap:wrap}.n{font:italic 900 19pt/1 "Avenir Next Condensed"}.tc{font:600 10pt Menlo}.du{color:#666;font-size:7.8pt}.tag{margin-left:auto;font-size:7.6pt;font-weight:700;padding:.3mm 1.8mm;border-radius:1mm;color:#fff;white-space:nowrap}
.cue{margin:0 0 1.6mm;color:#333;border-left:.8mm solid #c9c3d6;padding-left:2mm}.s{margin:0 0 .9mm;padding-left:2mm;border-left:.8mm solid #FF2F87}.id{font:7pt Menlo;color:#888;margin-right:1mm}
dl{display:grid;grid-template-columns:11mm 1fr;gap:.3mm 1mm;margin:1.6mm 0 0;font-size:7.9pt;color:#444}dt{font-weight:700}dd{margin:0}
table{border-collapse:collapse;width:100%;font-size:7.9pt;line-height:1.25}td,th{text-align:left;vertical-align:top;padding:.55mm 3mm .55mm 0;border-bottom:.15mm solid #ddd}tr{break-inside:avoid}.back{break-before:page}.big td,.big th{font-size:9pt;line-height:1.32;padding:.75mm 3mm .75mm 0}'''
H=f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>One Real Thing: storyboard</title><style>{css}</style><body>
<div class="cover"><img src="pp/p000_0.jpg"><div><p><b>One Real Thing</b>Sawaiz sets out to debunk a ridiculous cat video. Everything in it is fake except the caption, and he hates that.</p><small>Storyboard, draft 1, 23 December 2026<br>{len(G)} shots, {N} frames, {mmss(total)}</small></div></div>
<div class="front"><h1>How to read this</h1><div class="cols"><div><p>Every shot in the script has one numbered panel, in film order. Where the picture changes, its panel shows two or three frames, read left to right and top to bottom.</p>
<h3>On each panel</h3><ul><li><b>Time:</b> when the shot starts, at {script.RATE} words a minute, then how long it lasts. Your reading sets the real timing.</li><li><b>Lines:</b> everything said, numbered as on the recording sheet.</li><li><b>Move, Sound, Note:</b> what the camera does, what we hear, and what is true about the picture.</li></ul>
<h3>The look</h3><p>3D throughout. Characters and props have thick ink outlines and two flat tones. The city has soft color, haze and real sun shadows, and no ink. These are draft renders from Blender, with stiff poses that animation will loosen.</p>
<h3>The counter</h3><p>THROUGH YOUR HAND switches on in shot 7, climbs by about 100 a minute and is gone in shot 43. It comes back alone in shot 44. Nobody explains it before then.</p></div><div>
<h3 style="margin-top:0">The stamp in the corner</h3><p>It always says what you are looking at. It is a joke, and it is also the film's fact-check.</p><table class="big"><tr><th>Stamp</th><th>Means</th><th>Shots</th></tr>{stamps}</table></div></div></div>
<div class="front"><h1>Cast</h1><div class="cast"><img src="pp/p000_1.jpg"><img src="pp/p000_2.jpg"></div><div class="who"><p><b>Sawaiz.</b> Host and debunker, on huge pink skates. Completely sure of himself, and wrong all film. A little hurt every time something turns out to be true.</p><p><b>The cat.</b> Unimpressed. Does not blink until shot 45, and then we find out why.</p><p><b>Static.</b> Television snow with teeth: everything that looks like a signal and isn't. Always in disguise, always with the zipper showing. It shrinks as more stations join.</p><p><b>The muon, and Victor.</b> She is a skater made of yellow light, always in a hurry. Victor Hess is a paper cutout with a very good hat. It is an invented figure, not a portrait.</p></div></div>
<div class="front"><h1>Chapters</h1><div class="toc">{toc}</div></div>
{body}
<div class="back"><h1>What is built</h1><p style="font-size:10pt;margin:0 0 3mm">Every model below now exists as a draft in Blender, so animation can start from these files.</p><table class="big"><tr><th></th><th>From the earlier film</th><th>New for this one</th></tr>{''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{html.escape(c)}</td></tr>' for a,b,c in BUILD)}</table>
<h3>Still to do before animation</h3><ul style="font-size:9.6pt"><li>Record your voice, then retime the shots to it.</li><li>Rig the characters: these poses are placed by hand, one frame at a time.</li><li>Check the line in shot 40 about the first five boards on the day you record.</li></ul></div>
<div class="back"><h1>Where the facts come from</h1><p style="margin:0 0 2mm">Muon3 has not been built, so nothing here is a measurement of it.</p><table><tr><th style="width:62mm">In the film</th><th>Source</th><th>Kind</th></tr>{''.join('<tr><td>'+md(a)+'</td><td>'+re.sub(r'\[(.+?)\]\((.+?)\)',lambda m:f'<a href="{m[2]}">{m[1]}</a>' if m[2].startswith('http') else m[1],md(b))+'</td><td>'+md(c)+'</td></tr>' for a,b,c in FACTS)}</table></div></body></html>'''
open('sb.html','w').write(H)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless=new','--disable-gpu','--no-first-run','--user-data-dir='+os.path.abspath('chr'),'--generate-pdf-document-outline','--no-pdf-header-footer','--virtual-time-budget=20000','--print-to-pdf='+OUT,'file://'+SRC],capture_output=True,timeout=100); print(N,'frames',os.path.getsize(OUT)//1024,'KB')
