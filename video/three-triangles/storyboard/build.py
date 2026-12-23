import sys,importlib,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from pc import svg
def run(mods,only=None):
    J=[]
    for m in mods:
        for n,p in importlib.import_module(m).PAN.items():
            if only and n not in only: continue
            for i,f in enumerate(p['frames']): b=f'p{n:03}_{i}'; open(b+'.svg','w').write(svg(f)); J.append(b)
    def go(b): 
        r=subprocess.run(f'rsvg-convert {b}.svg -o {b}.png && magick {b}.png grain.png -compose multiply -composite -quality 88 pj/{b}.jpg && rm {b}.png',shell=True,capture_output=True,text=True); return b,r.stderr
    os.makedirs('pj',exist_ok=True)
    with ThreadPoolExecutor(4) as X:
        for b,e in X.map(go,J):
            if e: print(b,e[:200])
    print(len(J),'frames')
if __name__=='__main__': run(sys.argv[1].split(','),set(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 else None)
