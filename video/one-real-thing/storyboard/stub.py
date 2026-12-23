"""Loads scenes.py without Blender, to list its lettering and its panel notes."""
import ast,sys,types,hashlib
SAY={}; key=lambda t,c,s:'t_'+hashlib.md5(f'{t}|{c}|{s}'.encode()).hexdigest()[:10]
def load():
    m=types.ModuleType('jet3d'); src=open('jet3d.py').read(); t=ast.parse(src)
    class At:
        def __init__(s,*a,**k):pass
        def __enter__(s):return s
        def __exit__(s,*a):pass
    class V(tuple):
        def __new__(c,a=(0,0,0)): return tuple.__new__(c,a)
        def __add__(a,b): return V(x+y for x,y in zip(a,b))
        def __sub__(a,b): return V(x-y for x,y in zip(a,b))
        def __mul__(a,k): return V(x*k for x in a)
        x=property(lambda s:s[0]);y=property(lambda s:s[1]);z=property(lambda s:s[2])
    for n in t.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): setattr(m,n.name,lambda *a,**k:None)
    m.say=lambda t,loc=None,h=0,c='#FFFFFF',st='plain',rot=None:SAY.setdefault((t,c,st),1)
    exec("INK,LIME,ORG,MAG,CYA,YEL,PUR,RED,WHT,CON,SKIN,KHA,BLK='#130b20','#B4EE1F','#FF6B14','#FF2F87','#12C9E8','#FFD60A','#5A2FC2','#E8262F','#FFFFFF','#C9C3D6','#D8A06C','#8a7842','#1f1830'",m.__dict__)
    import math,random,json,os
    m.rg=lambda *a,**k:None; m.DIM={}; m.at=At; m.V=V; m.math=math; m.random=random; m.json=json; m.os=os; m.HERE='.'; m.OBJ=[]; m.can=lambda *a,**k:(lambda:None); m.nz=lambda a:V(a); m.STUB=SAY; m.J=m
    st=types.ModuleType('style2'); st.G=dict(on=False,noink=False,wire=None,gray=None,check=False,chead=False,costume=None); h=types.ModuleType('hero'); h.hand2=h.skate2=lambda *a,**k:None; h.C=h.T_=h.L_=lambda *a,**k:None; h.SKD=.475; sys.modules['style2']=st; sys.modules['hero']=h
    sys.modules['jet3d']=m; import importlib; return importlib.import_module('scenes')
def says():
    s=load()
    for n,p in s.PAN.items():
        for f in p['frames']: f()
    return {key(*k):k for k in SAY}
