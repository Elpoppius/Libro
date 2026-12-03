import sys,json
pairs=json.load(sys.stdin)
for f,o,n in pairs:
    s=open(f).read(); c=s.count(o)
    if c!=1: sys.exit(f"{f}: {c} occorrenze di {o[:60]!r}")
for f,o,n in pairs:
    s=open(f).read(); open(f,'w').write(s.replace(o,n))
print("ok",len(pairs))
