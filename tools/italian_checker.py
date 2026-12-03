#!/usr/bin/env python3
"""Italian Checker: controllo di grammatica, sintassi ripetitiva e ritmo per «Identità italiana».

Uso (dalla radice del repository):
  python3 tools/italian_checker.py                  # tutto il libro, riepilogo
  python3 tools/italian_checker.py cap2 cap3        # solo alcuni capitoli
  python3 tools/italian_checker.py cap2 --dettagli  # con ogni occorrenza in contesto
  python3 tools/italian_checker.py --md report.md   # scrive il rapporto in Markdown

Le regole e le fonti sono spiegate in tools/ITALIAN-CHECKER.md.
Il controllo segnala, non corregge: ogni segnalazione va letta nel contesto.
"""
import os, re, sys, statistics, collections

LIB = os.environ.get("LIBRO", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "libro"))
TUTTI = ["saggio", "prima"] + [f"cap{i}" for i in range(1, 22)]

# ---------------------------------------------------------------- testo
def testo(nome):
    p = os.path.join(LIB, nome + ".html")
    if not os.path.exists(p):
        return None
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<span class="fn">.*?</span>', "", s, flags=re.S)        # note
    s = re.sub(r"<blockquote.*?</blockquote>", "", s, flags=re.S)        # epigrafi
    s = re.sub(r'<p class="ep-fonte">.*?</p>', "", s, flags=re.S)
    paras = []
    for m in re.finditer(r"<(p|h[1-6])([^>]*)>(.*?)</\1>", s, flags=re.S):
        tag, attr, body = m.groups()
        t = re.sub(r"<[^>]+>", "", body)
        t = (t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&#39;", "'"))
        t = re.sub(r"\s+", " ", t).strip()
        if not t or tag != "p" or re.search(r'class="(cap-|ep-)', attr):
            continue
        paras.append(t)
    return paras

def frasi(par):
    # spezza su . ! ? seguiti da spazio e maiuscola (o virgolette)
    parti = re.split(r"(?<=[.!?…»])\s+(?=[«“A-ZÀÈÉÌÒÙ0-9])", par)
    return [p.strip() for p in parti if len(p.strip()) > 2]

def parole(s):
    return re.findall(r"[A-Za-zÀ-ÿ']+", s)

# ---------------------------------------------------------------- A. grammatica e ortografia
# Ogni regola: (nome, regex, spiegazione breve, fonte)
GRAMMATICA = [
    ("d eufonica fuori norma", r"\b[Ee]d (?![eEèéÈ])[a-zà-ù]|\b[Aa]d (?![aAàÀ])[a-zà-ù]",
     "ed/ad solo davanti alla stessa vocale (ed ecco, ad andare); ammessi «ad esempio», «ad opera»",
     "Accademia della Crusca; Serianni, Grammatica italiana, I.42"),
    ("perchè/benchè con accento grave", r"\b(perchè|benchè|poichè|affinchè|finchè|nè|sè)\b",
     "i composti di «che» e «né», «sé» vogliono l'accento acuto", "Serianni, I.176-177; DOP"),
    ("pò / qual'è / un'altro", r"\b(pò|qual'è|qual'era|un'altro|un'altra volta)\b|\bun' [a-z]+o\b",
     "«po'» con apostrofo, «qual è» senza, «un altro» senza apostrofo", "Serianni, I.62-72; Treccani"),
    ("E' al posto di È", r"(^|[.!?] )E' ", "la maiuscola accentata è «È»", "Serianni, I.172"),
    ("piuttosto che = oppure", r"\bpiuttosto che\b",
     "corretto solo come comparativo (preferenza); non vale «oppure»", "Accademia della Crusca, risposte sul tema"),
    ("indicativo dopo verbi d'opinione", r"\b(penso|credo|ritengo|suppongo|sembra|pare|è probabile|è possibile|è difficile|è facile|immagino) che [^.;,]{0,40}?\b(è|sono|era|erano|ha|hanno|aveva|avevano|fa|fanno|va|vanno|può|possono)\b",
     "dopo verbi di opinione e giudizio la norma scritta vuole il congiuntivo", "Serianni, XIV.47-58"),
    ("a me mi / ma però", r"\ba me mi\b|\bma però\b|\bma tuttavia\b", "pleonasmi del parlato", "Serianni, VII.36; Treccani"),
    ("gli per «a lei / a loro (f.)»", r"\b(?:alla|una) (?:donna|madre|ragazza|moglie)[^.]{0,40}\bgli\b",
     "«gli» femminile è dell'uso parlato; nello scritto «le»", "Serianni, VII.32"),
    ("spazio prima della punteggiatura", r" [,.;:!?»]", "nessuno spazio prima di , . ; : ! ? »", "norme redazionali"),
    ("doppio spazio", r"  ", "spazio doppio", "norme redazionali"),
    ("virgolette miste", r"\"", "solo « » per le citazioni e “ ” per l'uso distanziato", "regola del libro"),
    ("sé stesso / se stesso", r"\bse stess[oaie]\b", "il libro usa «sé stesso» (forma raccomandata da Serianni)", "Serianni, I.177; regola del libro"),
]

# ---------------------------------------------------------------- B. sintassi ripetitiva
# soglia = occorrenze ogni 1.000 parole oltre cui il tratto diventa una formula
SINTASSI = [
    ("coda «, e …» in fine frase", r", e [^,.;:!?]{2,90}[.!?]$", 6.0, "frase",
     "proposizione principale + virgola + «e» + chiosa: è il tic più frequente"),
    ("«però» fra virgole", r", però,", 1.5, "testo", "inciso avversativo sempre nella stessa posizione"),
    ("apposizione «, quello/quella …»", r", quell[oaie] (di|che|del|della|dei|delle|in|tra|degli)\b", 1.5, "testo",
     "si annuncia un nome generico e lo si spiega dopo la virgola"),
    ("annuncio «ci porta a / porta a»", r"\b(ci|lo|la) porta(no)? (a|al|alla|ai|alle|dentro)\b", 0.5, "testo",
     "frase di passaggio che annuncia invece di dire"),
    ("aperture di verdetto", r"^(Il racconto più \w+ è|Lo stesso vale|Più (sottile|interessante|complicato) è|Diverso è il caso|Quanto a(l|lla|i|gli|lle)?\b|Il caso d\w+ .{0,40} è più)", 0.0, "frase",
     "le sezioni di giudizio si aprono sempre con le stesse formule"),
    ("«C'è poi / Ci sono poi»", r"^(C'è|Ci sono) (poi|anche)\b", 0.5, "frase", "elenco travestito da racconto"),
    ("«È … che» (scissa)", r"^È (in|qui|lì|così|questo|questa|da|con|per)\b[^.]{0,60}\bche\b", 0.5, "frase", "frase scissa d'enfasi"),
    ("«mentre» avversativo", r", mentre\b", 2.5, "testo", "contrasto sempre costruito con «, mentre»"),
    ("«per la prima volta / il primo»", r"\b(per la prima volta|il primo (caso|momento|esempio)|la prima (forma|volta in cui))\b", 1.0, "testo",
     "ogni episodio presentato come primato"),
    ("annunci in avanti", r"\b(ritroveremo|tornerà spesso|approfondiremo|vedremo|torneremo)\b", 0.8, "testo",
     "rimando al seguito del libro"),
    ("«anche» ", r"\banche\b", 4.0, "testo", "avverbio di raccordo usato come collante"),
    ("«soprattutto»", r"\bsoprattutto\b", 2.0, "testo", "gerarchia ripetuta"),
    ("«intanto / nello stesso tempo»", r"\b(intanto|nello stesso tempo|negli stessi anni|nello stesso anno|lo stesso giorno)\b", 1.5, "testo",
     "raccordo temporale di comodo"),
    ("triade «A, B e C»", r"\b\w{4,}, (?:\w+ ){0,2}\w{4,} e (?:\w+ ){0,2}\w{4,}\b", 6.0, "frase", "elenco a tre"),
]

FUNZIONALI = set("""il lo la i gli le un uno una di a da in con su per tra fra e o ma se che chi cui non più meno
del dello della dei degli delle al allo alla ai agli alle dal dallo dalla dai dagli dalle nel nello nella nei negli nelle
sul sullo sulla sui sugli sulle col coi è sono era erano ha hanno aveva avevano essere avere anche come quando dove
questo questa questi queste quello quella quelli quelle suo sua suoi sue loro ci si ne lo già poi però molto molti
molte poco tutto tutti tutte stesso stessa ancora così dopo prima sempre solo""".split())

# passato remoto in un racconto al presente storico
REMOTO = r"\b(fu|furono|ebbe|ebbero|fece|fecero|disse|dissero|tenne|tennero|venne|vennero|nacque|nacquero|morì|morirono|\w{3,}(arono|irono|erono)|\w{3,}(ò|ì)(?= ))\b"
REMOTO_ESCLUSI = {"però", "più", "ciò", "può", "così", "lì", "sì", "giù", "già", "perciò", "cioè", "poiché"}

# ---------------------------------------------------------------- analisi
def gulpease(fr):
    lettere = sum(len(re.sub(r"[^A-Za-zÀ-ÿ]", "", f)) for f in fr)
    pw = sum(len(parole(f)) for f in fr)
    return 89 + (300 * len(fr) - 10 * lettere) / pw if pw else 0

def apertura(f):
    w = re.sub(r"[«“”»,;:]", "", f).split()
    return " ".join(w[:2]).lower() if len(w) >= 2 else ""

def analizza(nome):
    paras = testo(nome)
    if paras is None:
        return None
    tutte = [f for p in paras for f in frasi(p)]
    txt = " ".join(paras)
    nparole = len(parole(txt))
    r = {"nome": nome, "parole": nparole, "frasi": len(tutte), "gram": [], "sint": [], "rip": [], "ritmo": [], "tempi": []}

    for nomeR, rx, spieg, fonte in GRAMMATICA:
        for m in re.finditer(rx, txt):
            if nomeR == "d eufonica fuori norma" and re.match(r"[Aa]d (esempio|opera|oggi)", txt[m.start():m.start() + 12]):
                continue
            r["gram"].append((nomeR, ctx(txt, m.start(), m.end()), spieg, fonte))

    for nomeS, rx, soglia, ambito, spieg in SINTASSI:
        occ = []
        if ambito == "frase":
            for f in tutte:
                if re.search(rx, f):
                    occ.append(f if len(f) < 220 else f[:217] + "…")
        else:
            for m in re.finditer(rx, txt):
                occ.append(ctx(txt, m.start(), m.end()))
        dens = len(occ) / nparole * 1000 if nparole else 0
        r["sint"].append((nomeS, len(occ), dens, soglia, spieg, occ))

    # aperture ripetute: stesso inizio (due parole) per 3+ frasi nel capitolo, o 2 di fila
    ap = collections.Counter(apertura(f) for f in tutte)
    for a, n in ap.most_common():
        if n >= 3 and a and a.split()[0] not in {"il", "la", "i", "le", "gli", "lo", "l'", "un", "una"} | {"nel", "nella"}:
            r["ritmo"].append(f"{n} frasi cominciano con «{a}…»")
    for i in range(1, len(tutte)):
        if apertura(tutte[i]) and apertura(tutte[i]) == apertura(tutte[i - 1]):
            r["ritmo"].append(f"due frasi di fila aprono con «{apertura(tutte[i])}…»: «{tutte[i][:80]}…»")

    # ritmo: lunghezza delle frasi
    lung = [len(parole(f)) for f in tutte]
    if lung:
        r["lung_media"] = statistics.mean(lung)
        r["lung_dev"] = statistics.pstdev(lung)
        r["lunghe"] = [f[:120] + "…" for f in tutte if len(parole(f)) > 45]
        r["gulpease"] = gulpease(tutte)
    for p in paras:
        fp = frasi(p)
        if len(fp) >= 4:
            lp = [len(parole(f)) for f in fp]
            if statistics.pstdev(lp) < 4:
                r["ritmo"].append(f"paragrafo monotono ({len(fp)} frasi tra {min(lp)} e {max(lp)} parole): «{p[:80]}…»")
            code = sum(1 for f in fp if re.search(r", e [^,]{2,90}[.!?]$", f))
            if code >= 3:
                r["ritmo"].append(f"{code} frasi su {len(fp)} chiuse da «, e …» nello stesso paragrafo: «{p[:80]}…»")

    # ripetizioni ravvicinate (stessa radice di 6 lettere entro 25 parole)
    orig = parole(txt)
    w = [x.lower() for x in orig]
    freq = collections.Counter(w)
    visti = {}
    for i, x in enumerate(w):
        # salta parole brevi o funzionali, nomi propri e parole-tema del capitolo (8+ occorrenze)
        if len(x) < 6 or x in FUNZIONALI or orig[i][0].isupper() or freq[x] >= 8:
            continue
        rad = x[:7] if len(x) >= 8 else x
        if rad in visti and i - visti[rad][0] <= 25:
            r["rip"].append(f"«{visti[rad][1]}» … «{x}» a {i - visti[rad][0]} parole: …{' '.join(orig[max(0, visti[rad][0] - 4): i + 3])}…")
        visti[rad] = (i, x)

    # tempi verbali: passato remoto fuori dal presente storico
    for p in paras:
        for m in re.finditer(REMOTO, p):
            if m.group(0).lower() in REMOTO_ESCLUSI or len(m.group(0)) < 3:
                continue
            r["tempi"].append(ctx(p, m.start(), m.end()))
    return r

def ctx(t, a, b, n=70):
    return "…" + t[max(0, a - n):b + n].strip() + "…"

# ---------------------------------------------------------------- uscita
def stampa(rs, dettagli, out):
    W = out.write
    W("# Italian Checker · rapporto\n\n")
    W("Indice Gulpease: sopra 60 testo facile per chi ha il diploma, 40-60 impegnativo. Soglie dei tratti sintattici in occorrenze ogni 1.000 parole; ⚠ quando le supera.\n\n")
    W("| testo | parole | frasi | media parole/frase | variazione | Gulpease | errori | tratti oltre soglia |\n|---|---|---|---|---|---|---|---|\n")
    for r in rs:
        oltre = sum(1 for s in r["sint"] if s[1] and s[2] > s[3])
        W(f"| {r['nome']} | {r['parole']} | {r['frasi']} | {r.get('lung_media', 0):.1f} | {r.get('lung_dev', 0):.1f} | {r.get('gulpease', 0):.0f} | {len(r['gram'])} | {oltre} |\n")
    for r in rs:
        W(f"\n## {r['nome']}\n\n")
        W("**Grammatica e ortografia**\n\n")
        if not r["gram"]:
            W("- nessuna segnalazione\n")
        for n, c, s, f in r["gram"]:
            W(f"- {n}: {c} ({s}; {f})\n")
        W("\n**Sintassi ripetitiva**\n\n")
        for n, k, d, sog, spieg, occ in r["sint"]:
            if not k:
                continue
            seg = " ⚠" if d > sog else ""
            W(f"- {n}: {k} ({d:.1f}‰, soglia {sog}){seg}. {spieg}\n")
            if dettagli and (d > sog or sog == 0):
                for o in occ:
                    W(f"    - {o}\n")
        W("\n**Ritmo**\n\n")
        for x in r["ritmo"]:
            W(f"- {x}\n")
        for x in r.get("lunghe", []):
            W(f"- frase oltre 45 parole: «{x}»\n")
        if dettagli and r["rip"]:
            W("\n**Ripetizioni ravvicinate** (stessa radice entro 25 parole)\n\n")
            for x in r["rip"]:
                W(f"- {x}\n")
        elif r["rip"]:
            W(f"- ripetizioni ravvicinate: {len(r['rip'])} (vedi --dettagli)\n")
        if r["tempi"]:
            W("\n**Passato remoto nel racconto al presente** (verificare che sia voluto)\n\n")
            for x in (r["tempi"] if dettagli else r["tempi"][:5]):
                W(f"- {x}\n")

def main():
    args = [a for a in sys.argv[1:]]
    dettagli = "--dettagli" in args
    md = None
    if "--md" in args:
        md = args[args.index("--md") + 1]
        args.remove(md)
    nomi = [a for a in args if not a.startswith("--")] or TUTTI
    rs = [r for r in (analizza(n) for n in nomi) if r]
    if md:
        with open(md, "w", encoding="utf-8") as f:
            stampa(rs, dettagli, f)
        print("scritto", md)
    else:
        stampa(rs, dettagli, sys.stdout)

if __name__ == "__main__":
    main()
