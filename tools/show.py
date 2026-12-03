import re,sys
s=open(sys.argv[1]).read()
s=re.sub(r'<span class="fn">.*?</span>','[n]',s,flags=re.S)
s=re.sub(r'\s*<div class="cap-open">.*?</div>\s*','\n',s,flags=re.S)
print(s)
