import re,sys,glob
files=sys.argv[1:]
for f in files:
    s=open(f).read()
    s=re.sub(r'<span class="fn">.*?</span>','',s,flags=re.S)
    s=re.sub(r'<blockquote.*?</blockquote>','',s,flags=re.S)
    if 'apparati' in f:
        s=s[s.find('id="glossario"'):s.find('id="cronologia"')]+s[s.find('id="metodo"'):]
    paras=re.findall(r'<p[^>]*>(.*?)</p>',s,flags=re.S)
    out=[]
    for p in paras:
        t=re.sub(r'<[^>]+>','',p)
        for m in re.finditer(r'([^,.;:()]{3,40}), ([^,.;:()]{3,40}) e ([^,.;:()]{3,40})[.,;:)]',t):
            seg=m.group(0)
            if re.search(r'\d{3,}',seg): continue
            out.append('T| '+seg.strip()[:140])
        sents=re.split(r'(?<=[.!?»])\s+',t.strip())
        firsts=[x.split(' ')[0] for x in sents if x]
        for w in set(firsts):
            if firsts.count(w)>=3 and w.lower() not in ('il','la','nel','nella','i','le','in','un','una','gli','lo','l’','l\'','a','e'): out.append('A| anafora "'+w+'": '+t[:90])
        last=sents[-1] if sents else ''
        if 2<len(last.split())<9 and len(sents)>2: out.append('C| '+last)
        if re.search(r'\bnon [^.,;]{1,35}, ma ',t): out.append('N| '+re.search(r'[^.]{0,40}\bnon [^.,;]{1,35}, ma [^.]{0,40}',t).group(0))
    print('=====',f,len(out)); print('\n'.join(out))
