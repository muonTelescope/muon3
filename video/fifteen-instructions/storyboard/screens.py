"""Pictures shown on the city's giant screens and walls: real code, simulated curves, real quotes. Run through tex.py."""
import math,random,json
from jet import *
import panels1 as P1
from panels1 import code,axes,curve,WAV,pulseshape,race,venn,pwm,world as wmap,CODE
SC={}
full=lambda s:f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{s}</svg>'
dark=lambda c='#150d28':f'<rect width="{W}" height="{H}" fill="{c}"/>'+''.join(f'<rect y="{i*12}" width="{W}" height="2" fill="#fff" opacity=".035"/>' for i in range(60))
for h in range(15):
    a,b=(0,5) if h<5 else (5,15); SC[f's_code{h}']=full(dark()+T(640,86,'PROGRAM ONE: THE FLAG' if h<5 else 'PROGRAM TWO: THE LOOKOUT',62,WHT,w=0)+R(60,(120+(h-a)*(112 if h<5 else 58)) if h<5 else 112+(h-5)*58,1160,96 if h<5 else 56,'#3a2a78',0)+code(110,190 if h<5 else 155,a,b,64 if h<5 else 44,h,112 if h<5 else 58))
for n in (5,10,15): SC[f's_tower{n}']=f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1000" viewBox="0 0 800 1000"><rect width="800" height="1000" fill="#1d1040"/>'+code(60,90,0,n,52,None,62)+'</svg>'
def gate(f):
    o=dark(); K=[8,30,60,90,140][f]*3; o+=axes(110,330,1100,250)+curve(pulseshape(110,330,1060,215)[:K],YEL,16)+T(1200,110,'PULSE',62,YEL,'end'); o+=axes(110,680,1100,240)+T(1200,470,'FLAG',62,LIME,'end'); q=[(110,680),(160,680)]+([(160,480),(160+[0,120,274,274,274][f],480)] if f else [])+([(434,680),(1190,680)] if f>2 else []); return full(o+curve(q,LIME,16)+(T(297,455,'160 ns',46,WHT) if f>2 else ''))
for f in range(5): SC[f's_gate{f}']=gate(f)
strip=lambda s:s  
for f,v in enumerate((.2,.55,1)): SC[f's_race{f}']=full(race(v))
for f in range(3): SC[f's_venn{f}']=full(venn(f))
for f,(p,s) in enumerate(((330,False),(90,False),(26,True))): SC[f's_pwm{f}']=full(pwm(p,s))
SC['s_map']=full(wmap()); SC['s_map100']=full(wmap(99,76))
SIP=json.load(open('data/sipm.json'))['dark']
def noise(n):
    X=lambda t:170+(t-4)/11*1020; Y=lambda r:600-(math.log10(r)-0)/6*500; o=dark()+pl([(170,60),(170,620),(1220,620)],WHT,8)
    for e in range(0,7): o+=ln(170,Y(10**e),1220,Y(10**e),'#4a3f86',3)+T(155,Y(10**e)+12,['1','10','100','1,000','10,000','100,000','1M'][e],34,WHT,'end',w=0)
    for t in (4,5,6,8,10,12,15): o+=T(X(t),662,t,38,WHT,w=0)
    o+=T(700,706,'the line, in photons',38,WHT,w=0)
    for i,(k,c,l) in enumerate((('1 MHz',CYA,'HEALTHY'),('5 MHz',YEL,'TIRED'),('20 MHz',MAG,'EXHAUSTED'))[:n]):
        p=[(X(int(t)),Y(r)) for t,r in SIP[k]['rate_Hz'].items() if r>0]; o+=curve(p,c,15)+''.join(C(x,y,13,c,6) for x,y in p)+T(p[-1][0]+(0,26,20)[i],p[-1][1]+(62,-14,-34)[i],l,46,c,('middle','start','start')[i])
    return full(o+T(1200,100,'fakes per second (simulated)',44,WHT,'end',w=0)+(ln(X(10),70,X(10),620,LIME,9,1,'22 14')+T(X(10)+14,170,'10',80,LIME,'start') if n==3 else ''))
for n in (1,2,3): SC[f's_noise{n}']=noise(n)
def twice(f):
    o=dark()+axes(110,620,1100,520)+ln(110,430,1210,430,WHT,6,1,'22 14')+T(1200,412,'the line',46,WHT,'end'); q=[(110+i*10,620-(430*math.exp(-((i-22)/11)**2) if i<22 else 430*math.exp(-((i-22)/15)**2))-(240*math.exp(-((i-66)/8)**2) if f else 0)-0) for i in range(110)]; o+=curve(q,RED if f else YEL,16); X=[]
    for a,b in zip(q,q[1:]):
        if a[1]>430>=b[1]: X.append(b)
    return full(o+''.join(C(x,y,26,LIME,9)+T(x-20,y-50,i+1,90,LIME) for i,(x,y) in enumerate(X))+T(1200,110,'ABOVE 130 PHOTONS' if f else 'AFTER',60,WHT,'end')+T(1200,690,'sketch of the simulated shape',34,WHT,'end',w=0))
SC['s_twice1']=twice(1); SC['s_twice0']=twice(0)
def rail(f):   # signal creeping over the line
    o=dark()+T(1200,250,'the line',46,WHT,'end')+ln(80,280,1220,280,WHT,6,1,'22 14'); b=[560,430,225][f]; q=[(80+i*6,b-150*math.exp(-((i-60)/6)**2)*(1 if i<60 else 1)-(150*(math.exp(-(i-60)/14)) if i>=60 else 0)*0) for i in range(190)]; return full(o+curve(q,[LIME,YEL,RED][f],18)+T(110,110 if f<2 else 600,['0.1 µA: fine','1 µA: hmm','1.3 µA: stuck'][f],70,[LIME,YEL,RED][f],'start'))
for f in range(3): SC[f's_rail{f}']=rail(f)
def dash_(on):
    o=dark('#0d2a2a'); 
    for i,(a,b) in enumerate((('BIAS','69.5 V'),('TEMP','31 °C'),('POWER','5.0 V'),('LOG','OK'))): o+=R(70+(i%2)*400,60+(i//2)*200,370,170,'#123c3a',7,r=14)+T(100+(i%2)*400,125+(i//2)*200,a,50,WHT,'start',w=0)+T(100+(i%2)*400,200+(i//2)*200,b,60,LIME,'start',w=0)+C(400+(i%2)*400,105+(i//2)*200,24,LIME,6)
    return full(o+R(880,60,340,370,'#123c3a',7,r=14)+C(1050,240,120,LIME,10)+pl([(990,245),(1035,290),(1115,190)],WHT,26)+R(70,470,1150,200,'#123c3a',7,r=14)+T(110,610,'MUONS',110,WHT,'start',w=0)+T(1180,620,on,150,RED if on=='0' else LIME,'end',w=0))
SC['s_dash0']=dash_('0')
def drops(n):
    q=random.Random(5); o=dark()+pl([(90,40),(90,640),(1230,640)],WHT,8); v=[q.gauss(9480,97) for _ in range(24)]
    for i in range(min(n,24)): h=(v[i]-9000)/900*560; o+=R(110+i*46,640-h,36,h,CYA if i%2 else '#0fa6c0',5)
    y=640-(480)/900*560; return full(o+(ln(90,y-60,1230,y-60,YEL,6,1,'18 12')+ln(90,y+60,1230,y+60,YEL,6,1,'18 12')+T(1220,y-84,'± 97',64,YEL,'end') if n>=24 else '')+T(660,700,'one bar an hour, about 9,480 each (axis starts at 9,000; example)',36,WHT,w=0))
SC['s_drops0']=drops(9); SC['s_drops1']=drops(24)
def wob(n):
    o=dark()+pl([(110,40),(110,620),(1230,620)],WHT,8); f=lambda x:110+x*1100; q=[(f(i/100),590-520/math.sqrt(1+i*.6)*1) for i in range(101)]; q=[(x,620-(620-y)*.0-520*(1/math.sqrt(1+i*.35))) for i,(x,y) in enumerate(q)]
    o+=curve(q,ORG,16)+T(900,330 if n else 430,'the wobble',66,ORG)+T(1220,690,'muons counted',46,WHT,'end',w=0)
    if n: i0,i1=3,int(((1+3*.35)*4-1)/.35); o+=''.join(C(*q[i],24,YEL,9) for i in (i0,i1))+T(q[i0][0]+60,q[i0][1]-10,'1×',72,YEL,'start')+T(q[i1][0]+16,q[i1][1]-46,'4× the muons, half the wobble',58,YEL,'start')
    return full(o)
SC['s_wob0']=wob(0); SC['s_wob1']=wob(1)
def stormp(n,seed):
    q=random.Random(seed); N=158*60*n; o=dark()+pl([(120,40),(120,650),(1240,650)],WHT,8); Y=lambda v:215-v*105; X=lambda h:120+h/240*1110; dip=lambda h:0 if h<72 else -.03*math.exp(-(h-72)/60)*min(1,(h-72)/8)
    v=[100*(q.gauss(N*(1+dip(h)),math.sqrt(N*(1+dip(h))))/N-1) for h in range(240)]
    for i in range(1,-4,-1): o+=ln(120,Y(i),1240,Y(i),'#4a3f86',3)+T(108,Y(i)+12,f'{i}%'.replace('-','−'),36,WHT,'end',w=0)
    o+=''.join(f'<circle cx="{X(h):.1f}" cy="{Y(a):.1f}" r="8" fill="{CYA}" stroke="{INK}" stroke-width="2"/>' for h,a in enumerate(v)); m=[(X(h+2.5),Y(sum(v[h:h+6])/6)) for h in range(235)]
    return full(o+(curve(m,LIME,10) if n>=24 else pl(m,INK,14)+pl(m,LIME,7))+T(1220,120,f'{n} STATION'+('S' if n>1 else ''),84,YEL,'end')+T(1230,700,'ten days, invented 3% storm: an example, not data',38,WHT,'end',w=0))
for n in (1,4,24,100): SC[f's_storm{n}']=stormp(n,3+n)
def sc(rows,h=440): return f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="{h}" viewBox="0 0 1280 {h}"><rect width="1280" height="{h}" fill="#1a1130"/>'+''.join(T(50,(i+.72)*h/len(rows),r[0],h/len(rows)*.56,WHT,'start',w=0)+(T(1230,(i+.75)*h/len(rows),r[1],h/len(rows)*(.68 if len(r[1])<9 else .5),r[2],'end',w=0) if r[1] else R(930,(i+.16)*h/len(rows),300,h/len(rows)*.68,'none',6,ink=WHT,x_='stroke-dasharray="22 16"')) for i,r in enumerate(rows))+'</svg>'
SC['s_score0']=sc([('PRICE PER BOARD','$24.08',ORG),('FAKE HITS','???',MAG),('REAL HITS','???',CYA)]); SC['s_score1']=sc([('COUNTING CHIP','$0.85',LIME),('IT WAS','$13.59',CON)],300)
F_=[('COUNTING CHIP','$13.59 → $0.85',LIME),('BOARD','$24.08 → $12.22',LIME),('BAD ROAD','2.8 → 0.01 photons',LIME),('INSTRUCTIONS','15',YEL)]
SC['s_final1']=sc(F_[:2]+[('','.','#1a1130')]*2,560); SC['s_final2']=sc(F_,560); SC['s_final3']=sc([('MUONS CAUGHT','',WHT)],200); SC['s_grid']=sc([('PIXEL-PERFECT?','YES',LIME)],200)
SC['s_unread']=full(dark()+T(640,250,'PRESSURE SENSOR',110,WHT,w=0)+T(640,430,'READS: 0',190,RED,w=0)+T(640,580,'121 checks in the emulator',56,LIME,w=0))
SC['s_ohm1']=full(f'<rect width="{W}" height="{H}" fill="#d8b04a"/>'+T(640,330,'33k   2.7p',210,INK,w=0)+T(640,560,'BEFORE',120,RED,w=0)); SC['s_ohm2']=full(f'<rect width="{W}" height="{H}" fill="{LIME}"/>'+T(640,330,'39k   4.7p',210,INK,w=0)+T(640,560,'AFTER',120,'#1a5a1a',w=0))
def stencil():
    b=json.load(open('data/board.json')); o=dark('#0f5a34'); X=lambda x:640+(x-15.7)*74; Y=lambda y:20+(y-0)*31
    for t in b['tracks']:
        if t['layer']==0 and all(7.9<p[0]<23.5 and p[1]<22.5 for p in (t['a'],t['b'])): o+=f'<line x1="{X(t["a"][0]):.0f}" y1="{Y(t["a"][1]):.0f}" x2="{X(t["b"][0]):.0f}" y2="{Y(t["b"][1]):.0f}" stroke="{YEL}" stroke-width="{max(7,t["w"]*34):.0f}" stroke-linecap="round"/>'
    for p in b['parts']:
        if 7.9<p['x']<23.5 and p['y']<22.5: o+=R(X(p['x0']),Y(p['y0']),(p['x1']-p['x0'])*74,(p['y1']-p['y0'])*31,'#2a2048',5)
    return full(o)
SC['s_chan']=stencil()
