import json,re,sys,html,os,subprocess,textwrap
sys.path.insert(0,'data'); import panels1,panels2
from lib import secs,mmss
PAN={**panels1.PAN,**panels2.PAN}; L=json.load(open('data/lines.json')); OUT=os.path.abspath('../storyboard.pdf'); BIG=(62,68,102)
md=lambda t:re.sub(r'\*(.+?)\*',r'<em>\1</em>',html.escape(t,quote=False)); it=lambda l:('pic',l[4]) if l[1]=='pic' else (l[1],l[3],l[4])
os.makedirs('pp',exist_ok=True); J=[]
for n,p in PAN.items():
    k=len(p['frames'])
    for i in range(k): J.append(f"magick pj/p{n:03}_{i}.jpg -resize {1000 if k==1 or (n in BIG and i==k-1) else 620}x -quality 84 pp/p{n:03}_{i}.jpg")
subprocess.run(['xargs','-P4','-I{}','sh','-c','{}'],input='\n'.join(J),text=True,check=True)
# group lines by cue
G=[]; t=0; CH=[]; lead=[]; lt=None
for l in L:
    if not CH or CH[-1][0]!=l[0]: CH.append([l[0],t,len(G)+1]); lead=[]; fresh=True
    if l[1]=='pic':
        G.append(dict(ch=l[0],n=len(G)+1,t=t,cue=re.sub(r'^\*?\[\d+:\d\d\] ?|\*$','',l[4].strip('*')),lines=[],lead=lead if fresh else [],d=secs([it(l)]),anim=secs([it(l)]))); fresh=False; lead=[]
        if G[-1]['lead']: G[-1]['lt']=CH[-1][1]
    elif fresh: lead.append(l)
    else: G[-1]['lines'].append(l); G[-1]['d']+=secs([it(l)])
    t+=secs([it(l)])
total=t; json.dump([G,CH,total],open('groups.json','w'))
def says(q): return ''.join(f'<p class="s {l[1][0]}"><b>{l[1].title()}</b><i class="id">{l[2]}{" voiceover" if l[3] else ""}</i> {md(l[4])}</p>' for l in q)
def panel(g):
    p=PAN[g['n']]; k=len(p['frames']); im=''.join(f'<figure><img src="pp/p{g["n"]:03}_{i}.jpg">{f"<span>{i+1}</span>" if k>1 else ""}</figure>' for i in range(k))
    lead=f'<div class="lead"><h5>Before this picture, from {mmss(g["lt"])}</h5>{says(g["lead"])}</div>' if g['lead'] else ''
    sim=' '.join(c for w,c in (('real','real'),('measured','real'),('simulated','sim'),('3D','td')) if w in p['tags'])
    return f'''<section class="p" id="p{g['n']}"><div class="pic {'four' if k>1 else ''} {'big' if g['n'] in BIG else ''}">{im}</div><div class="txt"><header><b class="n">{g['n']}</b><span class="tc">{mmss(g['t'])}</span><span class="du">{mmss(g['anim'])} of picture, {mmss(g['d'])} with speech</span><span class="tag {sim}">{p['tags']}</span></header>{lead}<p class="cue">{md(g['cue'])}</p>{says(g['lines'])}<dl><dt>Move</dt><dd>{p['motion']}</dd><dt>Sound</dt><dd>{p['sound']}</dd><dt>From</dt><dd>{p['src']}</dd></dl></div></section>'''
def dur(i): return (CH[i+1][1] if i+1<len(CH) else total)-CH[i][1]
body=''
for i,(c,a,n0) in enumerate(CH):
    q=[g for g in G if g['ch']==c]; body+=f'<div class="chap" id="c{i}"><h2>{html.escape(c)}</h2><span>{mmss(a)} to {mmss(a+dur(i))}. Panels {q[0]["n"]} to {q[-1]["n"]}</span></div>'+''.join(panel(g) for g in q)
toc=''.join(f'<a href="#c{i}"><img src="pp/p{pick:03}_0.jpg"><b>{html.escape(c)}</b><span>{mmss(a)}, panel {n0}</span></a>' for i,(c,a,n0) in enumerate(CH) for pick in [{0:2,1:n0+1}.get(i,n0)])
rows=lambda f:''.join(f'<tr><td>{g["n"]}</td><td>{mmss(g["t"])}</td><td>{md(textwrap.shorten(g["cue"],170,placeholder=" ..."))}</td><td>{PAN[g["n"]]["src"]}</td></tr>' for g in G if f(PAN[g['n']]))
T3=rows(lambda p:'3D' in p['tags']); TD=rows(lambda p:re.search('real|measured|simulated|calculated',p['tags']) and '3D' not in p['tags']); TP=rows(lambda p:'Photo' in p['tags'] or 'photo' in p['tags'])
nf=sum(len(p['frames']) for p in PAN.values())
css='''@page{size:297mm 210mm;margin:9mm 11mm 11mm;@bottom-right{content:counter(page);font:8pt "Avenir Next";color:#777}@bottom-left{content:"Three Triangles storyboard, draft 1";font:8pt "Avenir Next";color:#777}}
@page :first{margin:0;@bottom-right{content:""}@bottom-left{content:""}}
*{box-sizing:border-box}body{margin:0;font:8.6pt/1.36 "Avenir Next",sans-serif;color:#1d1d24;-webkit-print-color-adjust:exact}
.cover{width:297mm;height:209.5mm;background:#0e1022;color:#FFF4DA;position:relative;overflow:hidden;break-after:page}.cover img{width:297mm;display:block}.cover div{position:absolute;left:14mm;right:14mm;bottom:9mm;display:flex;justify-content:space-between;align-items:end}.cover p{margin:0;font-size:13pt;line-height:1.35;max-width:165mm}.cover small{font-size:9.5pt;color:#c9c0a8;text-align:right}
h1{font-size:21pt;margin:0 0 3mm}h3{font-size:12pt;margin:4mm 0 1.5mm}.front{break-after:page}.front p,.front li{font-size:10pt;line-height:1.42;max-width:240mm}.cols{display:grid;grid-template-columns:1fr 1fr;gap:9mm}
.chars{width:232mm;margin:0 auto;border-radius:2mm;display:block}.who{display:grid;grid-template-columns:repeat(3,1fr);gap:7mm;margin-top:4mm}.who p{margin:.5mm 0}
.toc{display:grid;grid-template-columns:repeat(5,1fr);gap:3.4mm}.toc a{color:inherit;text-decoration:none}.toc img{width:100%;border-radius:1mm;display:block;margin-bottom:.8mm}.toc b{display:block;font-size:9pt;line-height:1.2}.toc span{color:#666;font-size:8pt}
.chap{break-before:page;break-after:avoid;display:flex;justify-content:space-between;align-items:baseline;border-bottom:.7mm solid #E31C5F;margin-bottom:3mm;padding-bottom:1mm}.chap h2{font-size:16pt;margin:0}.chap span{color:#555;font-size:9pt}
.p{display:grid;grid-template-columns:142mm 1fr;gap:5.5mm;break-inside:avoid;padding:0 0 3.4mm;margin-bottom:3.4mm;border-bottom:.2mm solid #d5d0c4}.p:last-child{border:0}
.pic figure{margin:0;position:relative}.pic img{width:100%;display:block;border-radius:1mm}.pic.four{display:grid;grid-template-columns:1fr 1fr;gap:1.4mm;align-content:start}.pic.big{grid-template-columns:1fr 1fr 1fr}.pic.big figure:last-child{grid-column:1/4;order:-1}.pic span{position:absolute;left:1mm;top:1mm;background:#fff;color:#222;font:700 7pt "Avenir Next";width:4mm;height:4mm;border-radius:50%;text-align:center;line-height:4mm}
.txt header{display:flex;gap:2.4mm;align-items:baseline;margin-bottom:1.2mm;flex-wrap:wrap}.n{font-size:15pt;line-height:1}.tc{font:600 10pt Menlo}.du{color:#666;font-size:7.8pt}.tag{margin-left:auto;font-size:7.6pt;font-weight:600;padding:.3mm 1.8mm;border-radius:3mm;background:#EFE6D2}.tag.td,.tag.sim.td{background:#D9E6F5}.tag.sim{background:#DDF0E2}.tag.real{background:#FFE08A}
.cue{margin:0 0 1.6mm;color:#333;border-left:.8mm solid #C9BFA8;padding-left:2mm}.s{margin:0 0 .9mm;padding-left:2mm;border-left:.8mm solid #E31C5F}.s.V{border-color:#1E9C97}.s.R{border-color:#E9A21B}.id{font:7pt Menlo;color:#888;margin:0 1mm}.lead{background:#F6F2E8;padding:1.4mm 2mm .6mm;border-radius:1mm;margin-bottom:1.6mm}h5{margin:0 0 .8mm;font-size:8pt}
dl{display:grid;grid-template-columns:11mm 1fr;gap:.3mm 1mm;margin:1.6mm 0 0;font-size:7.9pt;color:#444}dt{font-weight:700}dd{margin:0}
table{border-collapse:collapse;width:100%;font-size:8pt}td,th{text-align:left;vertical-align:top;padding:.8mm 2mm .8mm 0;border-bottom:.15mm solid #ddd}td:nth-child(1),td:nth-child(2){white-space:nowrap}td:nth-child(3){width:45%}tr{break-inside:avoid}.back{break-before:page}'''
H=f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Three Triangles: storyboard</title><style>{css}</style><body>
<div class="cover"><img src="pj/p005_0.jpg"><div><p>Storyboard for a fully animated film about ten years of muon telescopes at Georgia State, and the one that comes next.</p><small>Draft 1, 23 December 2026<br>{len(G)} panels, {nf} frames, {mmss(total)}</small></div></div>
<div class="front"><h1>How to read this</h1><div class="cols"><div>
<p>Every picture cue in the script has one numbered panel, in film order. Where a picture has to move, its panel shows four frames, read left to right and top to bottom.</p>
<h3>On each panel</h3><ul><li><b>Timecode:</b> when the picture starts, at 140 words a minute.</li><li><b>Picture time:</b> animation with nobody talking. The second time includes the lines spoken over it.</li><li><b>Lines:</b> the full dialogue, with the numbers from the recording sheets. Pink is Sawaiz, teal is Vera, amber is Roxy.</li><li><b>Move, Sound, From:</b> what the camera and cutouts do, what we hear, and where the picture or data came from.</li></ul>
<p>Orange dashed arrows show movement. They are not in the film.</p></div><div>
<h3>Four kinds of picture</h3><ul><li><b>Paper:</b> layered cutouts with soft shadows, always moving. The road trip.</li><li><b>Math:</b> thin white lines on black, still unless the idea moves. Yellow is muons and light, blue is weather, white is everything else.</li><li><b>3D render:</b> the real board, frame and tiles from the project's design files.</li><li><b>Photo → drawing:</b> a real lab photograph appears for a second, then its edge tears across and leaves a cutout version behind.</li></ul>
<h3>What is real</h3><p>The colored label on each panel says so. <b>Measured</b> and <b>real data</b> come from instruments. <b>Simulated</b> comes from the project's own Geant4 and ngspice runs. <b>Random numbers</b> are illustrations, and say so on screen. Muon3 has not been built, so its measured row stays empty to the end.</p></div></div></div>
<div class="front"><h1>Cast and vehicles</h1><img class="chars" src="pj/char.jpg"><div class="who"><p><b>Sawaiz.</b> Host. Bleached swoop over dark, short sides; gold glasses; open-collared shirt, blazer and a black coat splashed with pink. Wears aviators and a wide hat on the mountains. Drives the monster truck.</p><p><b>Vera.</b> Physicist. Lab coat, mustard top, teal glasses, a pencil in the bun. Moves half as much as anyone else. Drives the station wagon, except when Roxy has it in pieces.</p><p><b>Roxy.</b> Mechanic. Red curls, spotted headband, dungarees, a wrench never far away. Never quite stands still. Drives the pickup.</p></div></div>
<div class="front"><h1>Chapters</h1><div class="toc">{toc}</div></div>
{body}
<div class="back"><h1>3D shots</h1><p>Frames in this storyboard are draft stills. The film needs each as a moving shot.</p><table><tr><th>Panel</th><th>Time</th><th>Shot</th><th>Made from</th></tr>{T3}</table></div>
<div class="back"><h1>Animations made from data</h1><table><tr><th>Panel</th><th>Time</th><th>Animation</th><th>Source</th></tr>{TD}</table></div>
<div class="back"><h1>Lab photographs</h1><p>These need Georgia State's permission before the film or this storyboard is made public. Photographs with recognizable faces were left out.</p><table><tr><th>Panel</th><th>Time</th><th>Use</th><th>Photograph</th></tr>{TP}</table></div></body></html>'''
open('sb.html','w').write(H)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless=new','--disable-gpu','--no-first-run','--user-data-dir='+os.path.abspath('chr'),'--generate-pdf-document-outline','--no-pdf-header-footer','--virtual-time-budget=20000','--print-to-pdf='+OUT,'file://'+os.path.abspath('sb.html')],capture_output=True,timeout=100)
