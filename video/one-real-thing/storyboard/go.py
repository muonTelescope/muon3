import sys,os,time,traceback; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import style2,jet3d
import scenes
a=sys.argv[sys.argv.index('--')+1:]; W_=set(map(int,a[1].split(','))) if len(a)>1 and a[1]!='all' else None
for n,p in scenes.PAN.items():
    if W_ and n not in W_: continue
    for i,f in enumerate(p['frames']):
        try: jet3d.reset(); f(); jet3d.shoot(f'{a[0]}/p{n:03}_{i}.jpg',*((800,450,6) if a[2:]==['draft'] else ()))
        except Exception as e: print('Error',n,i,repr(e),traceback.format_exc().strip().split('\n')[-3],flush=True)
