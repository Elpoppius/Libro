import os as _os
LIB=_os.environ.get("LIBRO", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "libro"))
import re,sys,glob
pat=re.compile(sys.argv[1]); files=sys.argv[2:] or sorted(glob.glob(LIB+'/cap*.html'))+[LIB+'/saggio.html',LIB+'/prima.html']
for f in files:
    s=open(f).read()
    for m in pat.finditer(s):
        a=s.rfind('. ',0,m.start()); a=max(a, s.rfind('>',0,m.start()) if s.rfind('<p',0,m.start())>a else a)
        b=s.find('. ',m.end()); b2=s.find('</p>',m.end()); b=min(x for x in [b,b2] if x>0)
        print(f"[{f.split('/')[-1]}] {s[a+1:b+1].strip()}")
