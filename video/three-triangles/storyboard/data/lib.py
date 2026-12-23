import re
RATE=140
def parse(s):
    "chapters: [(title, [items])], item = ('pic',text) | (speaker, vo, text) | ('raw',text)"
    out=[]
    for m in re.finditer(r'(?ms)^## (.+?)\n(.*?)(?=^## |\Z)',s):
        items=[]
        for l in m[2].split('\n'):
            l=l.rstrip()
            if not l or l=='---' or re.match(r'^`\d',l): continue
            a=re.match(r'^\*\*(GRANT|VERA|ROXY)( \(voiceover\))?\*\* `[GVR]\d+` (.*)$',l) or re.match(r'^(GRANT|VERA|ROXY)( \(voiceover\))?: (.*)$',l)
            items.append((a[1],bool(a[2]),a[3]) if a else ('pic',l[2:]) if l.startswith('> ') else ('raw',l))
        out.append([m[1],items])
    return out
words=lambda t:len(re.findall(r"[A-Za-z0-9$][\w'’.,$-]*",re.sub(r'\*','',t)))
def secs(items):
    t=0
    for i in items:
        if i[0]=='pic':
            m=re.search(r'\[(\d+):(\d\d)\]',i[1]); t+=int(m[1])*60+int(m[2]) if m else 0
        elif i[0]!='raw': t+=words(i[2])*60/RATE
    return t
mmss=lambda t:f'{int(round(t))//60}:{int(round(t))%60:02}'
