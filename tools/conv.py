import os as _os
LIB=_os.environ.get("LIBRO", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "libro"))
import json,sys,re
spec=json.load(sys.stdin); f=_os.path.join(LIB,spec["file"]); s=open(f).read()
def one(old):
    c=s.count(old)
    if c!=1: sys.exit(f"{spec['file']}: {c}x {old[:70]!r}")
for o,n in spec.get("rep",[]):
    one(o); s=s.replace(o,n)
for o in spec.get("del",[]):
    one(o); s=s.replace(o,"")
s=re.sub(r"<p[^>]*>\s*</p>\s*","",s)
s=re.sub(r'<h3 class="sez">Il racconto alla prova</h3>\s*','',s) if spec.get("drop_prova",True) else s
if spec.get("somme"):
    k=s.rfind('<p class="chiusa">'); assert k>0
    s=s[:k]+spec["somme"]+"\n\n  "+s[k:]
if spec.get("move"):
    for frag in spec["move"]:  # move a whole paragraph (identified by fragment) before chiusa
        m=re.search(r'<p>[^<]*?'+re.escape(frag)+r'.*?</p>\s*',s,re.S); assert m,frag
        para=m.group(0).strip(); s=s[:m.start()]+s[m.end():]
        k=s.rfind('<p class="chiusa">'); s=s[:k]+para+"\n\n  "+s[k:]
open(f,'w').write(s)
heads=re.findall(r'<h[34][^>]*>(.*?)</h[34]>',s)
print(spec["file"],"ok |", " / ".join(re.sub('<[^>]+>','',h) for h in heads))
