import sys, json
# uso: python3 rep.py file.html < coppie.json  (lista di [vecchio, nuovo])
f=sys.argv[1]; pairs=json.load(sys.stdin)
s=open(f).read(); miss=[]
for a,b in pairs:
    n=s.count(a)
    if n!=1: miss.append((n,a[:70])); continue
    s=s.replace(a,b)
open(f,'w').write(s)
print(f, 'ok', len(pairs)-len(miss), 'miss', miss)
