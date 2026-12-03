import re,sys
f=sys.argv[1]; s=open(f).read()
s=re.sub(r'<span class="fn">(.*?)</span>',lambda m:'[n]',s,flags=re.S)
i=0
for m in re.finditer(r'<(p|h3|h4)([^>]*)>(.*?)</\1>',s,re.S):
    t,a,c=m.groups()
    if 'cap-num' in a or 'cap-date' in a or 'ep-fonte' in a: continue
    c=re.sub(r'\s+',' ',re.sub(r'<(?!/?i>)[^>]+>','',c)).strip()
    cls=re.search(r'class="([^"]+)"',a); cls=cls.group(1) if cls else ''
    print(f"{i:02d} {t}{('.'+cls) if cls else ''}: {c}")
    i+=1
