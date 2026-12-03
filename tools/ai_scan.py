import os as _os
LIB=_os.environ.get("LIBRO", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "libro"))
import re,sys,collections
files=["saggio","prima"]+[f"cap{i}" for i in range(1,21)]+["apparati"]
P={
 "non X, ma Y": r"\bnon\b[^.;:]{1,80}?,\s+ma\b",
 "non solo… ma": r"\bnon solo\b",
 "è qui/lì che": r"\b[EeÈè] (qui|lì|proprio qui|proprio lì|questo|questa|così) che\b",
 "pseudo-scissa 'quello che… è'": r"\b[Qq]uello che [^.]{3,60}? è\b",
 "insomma": r"\binsomma\b",
 "del resto": r"\bdel resto\b",
 "non a caso": r"\bnon (a|per) caso\b",
 "in fondo/di fatto/in realtà": r"\b(in fondo|di fatto|in realtà|a ben guardare)\b",
 "davvero": r"\bdavvero\b",
 "proprio": r"\bproprio\b",
 "però": r"\bperò\b",
 "quindi/dunque": r"\b(quindi|dunque)\b",
 "verdetto regge": r"\bregg(e|ono|eva)\b",
 "metafore-tic": r"\b(specchi|paradoss|filo ross|cortocircuit|bussola|cartina di tornasole|DNA|tassello|mosaico|tessuto|intreccia|ponte tra|cuore del|chiave di lettura|al centro di)",
 "alla prova": r"\balla prova\b",
 "invece": r"\binvece\b",
 "a sua volta": r"\ba (sua|loro) volta\b",
 "chiasmo/antitesi bastano": r"\b(non basta|non bastano|basta però|bastano però)",
 "più di quanto": r"\bpiù di quanto\b",
 "frase che inizia con E": r"(?<=[.!?] )E [a-zà-ù]",
 "domande retoriche": r"\?",
 "due punti": r":",
 "c'è poi / ecco": r"\b(c'è poi|ecco)\b",
 "vero e proprio": r"\bver[aoie] e propri[aoie]\b",
 "peccato che": r"\b[Pp]eccato che\b",
 "il punto è/la verità è": r"\b(il punto|la verità|la risposta|la domanda) è\b",
 "fa(nno) i conti": r"\bfa(nno)? i conti\b",
 "simbolo/emblema": r"\b(simbolo|emblema|emblematic)",
 "Fin qui… interpretazione": r"Fin qui (i dati|i fatti)",
 "Tirando le somme": r"Tirando le somme",
 "cioè": r"\bcioè\b",
 "anche": r"\banche\b",
 "elenco a tre": r"\b\w+, (?:il |la |lo |l'|i |gli |le |un |una )?\w+ e (?:il |la |lo |l'|i |gli |le |un |una )?\w+\b",
}
def txt(f):
    s=open(f"{LIB}/{f}.html").read()
    s=re.sub(r'<span class="fn">.*?</span>','',s,flags=re.S)
    s=re.sub(r'<blockquote.*?</blockquote>','',s,flags=re.S)
    s=re.sub(r'<[^>]+>',' ',s); s=re.sub(r'\s+',' ',s)
    return s
tot=collections.Counter(); words=0
rows=[]
for f in files:
    t=txt(f); w=len(t.split()); words+=w
    c={k:len(re.findall(v,t)) for k,v in P.items()}
    tot.update(c); rows.append((f,w,c))
print(f"Parole totali (senza note, epigrafi): {words}")
for k in P: print(f"{k:32s} {tot[k]:5d}  ({tot[k]/words*1000:.1f}‰)")
if len(sys.argv)>1:
    k=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 40
    for f,_,_ in rows:
        t=txt(f)
        for m in re.finditer(P[k],t):
            a=max(0,m.start()-90); print(f"[{f}] …{t[a:m.end()+60]}…"); n-=1
            if n<=0: sys.exit()
