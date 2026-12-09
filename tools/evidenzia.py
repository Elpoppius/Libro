"""Confronta due versioni dei sorgenti del libro e produce:
- un PDF con le frasi nuove o riscritte evidenziate in giallo e, a margine, il testo precedente o tolto;
- un JSON con le modifiche (file, tipo, pagina stampata attuale, testo vecchio e nuovo);
- un JSON con lo slittamento di pagina delle frasi invariate.
Uso (dalla radice del repository, dopo aver compilato entrambe le versioni come in libro/LEGGIMI-PASSAGGIO.md, punto 7):
  git worktree add ../base COMMIT_ULTIMA_SINCRONIZZAZIONE   # poi compilare anche ../base/libro
  python3 tools/evidenzia.py ../base . modifiche.pdf modifiche.json
Il PDF non ha la copertina: la pagina del lettore coincide con il numero stampato.
"""
import sys, re, json, difflib, html as htmlmod
import pymupdf
from bs4 import BeautifulSoup

BASE, NEW, OUT_PDF, OUT_JSON = sys.argv[1:5]

ORDER = ["book", "saggio", "prima", "parte1"] + [f"cap{i}" for i in range(1, 7)] + ["parte2"] + \
        [f"cap{i}" for i in range(7, 14)] + ["parte3", "cap14", "cap15", "cap16", "cap17", "cap18", "parte4",
        "cap19", "cap20", "cap21", "cap22", "cap23", "parte5", "cap24", "cap25", "apparati"]

SPLIT = re.compile(r'(?<=[.!?;])\s+(?=[«“"(A-ZÀ-ÚÈÉ0-9])|(?<=[.!?][»”])\s+(?=[«“"(A-ZÀ-ÚÈÉ0-9])')


def clean(s):
    s = s.replace("­", "").replace(" ", " ").replace(" ", " ").replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()


def units(root, name):
    """Restituisce (frasi del testo, testi delle note) di un file, nell'ordine."""
    try:
        src = open(f"{root}/libro/{name}.html", encoding="utf-8").read()
    except FileNotFoundError:
        return [], []
    if name == "book":
        src = src.split("<!--CORPO-->")[0]
    soup = BeautifulSoup(src, "html.parser")
    for t in soup(["style", "script", "head"]):
        t.decompose()
    main, notes = [], []
    tags = ["p", "h1", "h2", "h3", "h4", "li", "td", "th", "dt", "dd", "figcaption"]
    for el in soup.find_all(tags):
        if el.find_parent(tags):
            continue
        for fn in el.find_all("span", class_="fn"):
            notes.append(clean(fn.get_text()))
            fn.decompose()
        t = clean(el.get_text())
        if not t:
            continue
        for s in SPLIT.split(t):
            s = s.strip()
            if s:
                main.append(s)
    return main, notes


def key(s):
    """Forma di confronto: minuscole, senza spazi, apostrofi unificati."""
    s = s.replace("’", "'").replace("‘", "'").replace("‐", "-")
    return "".join(ch.lower() for ch in s if not ch.isspace())


class Stream:
    """Testo del PDF senza spazi, con la posizione di ogni carattere."""

    def __init__(self, path):
        self.doc = pymupdf.open(path)
        chars, pos = [], []
        for pno, page in enumerate(self.doc):
            H = page.rect.height
            d = page.get_text("rawdict", flags=pymupdf.TEXT_PRESERVE_WHITESPACE | pymupdf.TEXT_MEDIABOX_CLIP, sort=True)
            for b in d["blocks"]:
                for li, line in enumerate(b.get("lines", [])):
                    if line["bbox"][1] < 40 or line["bbox"][3] > H - 34:  # testatine e numeri di pagina
                        continue
                    lchars = []
                    for sp in line["spans"]:
                        if sp["flags"] & 1:  # apice: richiamo di nota
                            continue
                        for c in sp["chars"]:
                            lchars.append((c["c"], c["bbox"]))
                    if lchars and lchars[-1][0] == "‐":  # sillabazione
                        lchars = lchars[:-1]
                    for ch, bb in lchars:
                        k = key(ch)
                        for kk in k:
                            chars.append(kk)
                            pos.append((pno, bb, (pno, id(line))))
        self.text = "".join(chars)
        self.pos = pos

    def find(self, s, start):
        k = key(s)
        if not k:
            return -1, -1
        i = self.text.find(k, start)
        if i < 0 and len(k) > 60:  # tentativo con inizio e fine della frase
            a = self.text.find(k[:30], start)
            if a >= 0:
                b = self.text.find(k[-30:], a)
                if 0 <= b - a < len(k) * 1.3:
                    return a, b + 30
            return -1, -1
        return (i, i + len(k)) if i >= 0 else (-1, -1)


def align(stream, files_units):
    """Trova nel PDF ogni unità, in ordine; restituisce {(file, tipo, idx): (a, b)}."""
    loc, cur = {}, 0
    seq = []
    for name in ORDER:
        m, n = files_units[name]
        if name != "apparati":
            seq += [(name, "t", i, s) for i, s in enumerate(m)]
    for name in ORDER:
        seq += [(name, "n", i, s) for i, s in enumerate(files_units[name][1])]
    seq += [("apparati", "t", i, s) for i, s in enumerate(files_units["apparati"][0])]
    for name, kind, i, s in seq:
        if len(key(s)) < 40:  # le unità brevi si collocano dopo, tra le vicine
            continue
        a, b = stream.find(s, cur)
        if a >= 0 and a - cur < 40000:
            loc[(name, kind, i)] = (a, b)
            cur = b
    # secondo passaggio: le unità mancanti si cercano tra la precedente e la successiva trovate
    keys = [(n, k, i) for n, k, i, s in seq]
    for x, (name, kind, i, s) in enumerate(seq):
        if keys[x] in loc:
            continue
        lo = next((loc[keys[y]][1] for y in range(x - 1, -1, -1) if keys[y] in loc), 0)
        hi = next((loc[keys[y]][0] for y in range(x + 1, len(seq)) if keys[y] in loc), len(stream.text))
        k = key(s)
        a = stream.text.find(k, lo, hi)
        if a >= 0:
            loc[keys[x]] = (a, a + len(k))
        elif len(k) > 60:
            a = stream.text.find(k[:30], lo, hi)
            b = stream.text.find(k[-30:], max(a, 0), hi)
            if a >= 0 and b >= 0:
                loc[keys[x]] = (a, b + 30)
    return loc


base_u = {n: units(BASE, n) for n in ORDER}
new_u = {n: units(NEW, n) for n in ORDER}
bs = Stream(f"{BASE}/libro/build/interno.pdf")
ns = Stream(f"{NEW}/libro/build/interno.pdf")
bloc = align(bs, base_u)
nloc = align(ns, new_u)


def page_of(stream, loc, k):
    if k not in loc:
        return None
    return stream.pos[loc[k][0]][0] + 1  # numero stampato = pagina dell'interno


def record(name, kind, op, oldtxt, new, js):
    ch = {"file": name, "kind": "nota" if kind == "n" else "testo", "op": op,
          "old": oldtxt, "new": [new[j] for j in js if j < len(new)], "new_idx": js}
    if op == "delete":
        j1 = js[0] if js else 0
        anchor = j1 if j1 < len(new) else j1 - 1
        ch["anchor"] = anchor
        ch["anchor_end"] = anchor != j1
        ch["new_idx"] = []
        ch["new"] = []
        ch["page"] = page_of(ns, nloc, (name, kind, anchor)) if anchor >= 0 else None
    else:
        pages = [page_of(ns, nloc, (name, kind, j)) for j in js]
        ch["pages"] = sorted({p for p in pages if p})
        ch["page"] = ch["pages"][0] if ch["pages"] else None
        ch["missing"] = sum(1 for p in pages if not p)
    changes.append(ch)


def refine(op, old, new, i1, i2, j1, j2):
    """Dentro un blocco sostituito accoppia le frasi simili (riscritte) e separa quelle nuove o tolte."""
    if op == "insert":
        return [("insert", i1, i1, list(range(j1, j2)))]
    if op == "delete":
        return [("delete", i1, i2, [j1])]
    pairs, last = [], j1 - 1
    for i in range(i1, i2):
        best, bj = 0.0, None
        for j in range(last + 1, j2):
            r = difflib.SequenceMatcher(None, key(old[i]), key(new[j]), autojunk=False).ratio()
            if r > best:
                best, bj = r, j
        if bj is not None and best >= 0.45:
            pairs.append((i, bj))
            last = bj
    out, pi, pj = [], i1, j1
    for i, j in pairs + [(i2, j2)]:
        if pi < i and pj < j:
            out.append(("replace", pi, i, list(range(pj, j))))
        elif pi < i:
            out.append(("delete", pi, i, [pj]))
        elif pj < j:
            out.append(("insert", pi, pi, list(range(pj, j))))
        if i < i2:
            out.append(("replace", i, i + 1, [j]))
        pi, pj = i + 1, j + 1
    return out


changes, shifts = [], []
for name in ORDER:
    for kind, idx in (("t", 0), ("n", 1)):
        old, new = base_u[name][idx], new_u[name][idx]
        sm = difflib.SequenceMatcher(None, [key(x) for x in old], [key(x) for x in new], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                for a, b in zip(range(i1, i2), range(j1, j2)):
                    pb, pn = page_of(bs, bloc, (name, kind, a)), page_of(ns, nloc, (name, kind, b))
                    if pb and pn:
                        shifts.append((name, kind, pn, pb))
                continue
            for sub in refine(op, old, new, i1, i2, j1, j2):
                op_, i1_, i2_, js = sub
                record(name, kind, op_, old[i1_:i2_], new, js)


# ---- PDF evidenziato ----
src = ns.doc
MW = 250  # larghezza della colonna a margine, in punti
out = pymupdf.open()
pages_out = []
for p in src:
    r = p.rect
    np_ = out.new_page(width=r.width + MW, height=r.height)
    np_.show_pdf_page(pymupdf.Rect(0, 0, r.width, r.height), src, p.number)
    np_.draw_line((r.width, 0), (r.width, r.height), color=(.8, .8, .8), width=.5)
    pages_out.append(p.number)
W = src[0].rect.width
notes_y = {}  # pagina -> y libero nella colonna


def line_rects(a, b):
    groups = {}
    for pno, bb, lid in ns.pos[a:b]:
        g = groups.setdefault(lid, [pno, list(bb)])
        g[1] = [min(g[1][0], bb[0]), min(g[1][1], bb[1]), max(g[1][2], bb[2]), max(g[1][3], bb[3])]
    return [(pno, pymupdf.Rect(r)) for pno, r in groups.values()]


pending = {}


def margin(pno, y, label, text, color):
    pending.setdefault(pno, []).append((y, label, text, color))


def layout():
    import math
    colw = MW - 20
    for pno, items in pending.items():
        page = out[pno]
        H = page.rect.height
        items.sort(key=lambda t: t[0])
        for fs in (6.6, 6.0, 5.5, 5.0, 4.6, 4.2, 3.8):
            hs = []
            for y, label, text, color in items:
                n = len(label) + 1 + len(text)
                lines = max(1, math.ceil(n * 0.52 * fs / colw))
                hs.append(lines * fs * 1.3 + 2)
            pos, prev = [], 24
            for (y, *_), h in zip(items, hs):
                pos.append(max(y, prev))
                prev = pos[-1] + h + 4
            limit = H - 24
            for i in range(len(pos) - 1, -1, -1):
                pos[i] = min(pos[i], limit - hs[i])
                limit = pos[i] - 4
            if pos[0] >= 20:
                break
        for i, ((y, label, text, color), h) in enumerate(zip(items, hs)):
            top = pos[i]
            bottom = pos[i + 1] - 3 if i + 1 < len(pos) else H - 20
            body = htmlmod.escape(text)
            css = "* {font-family: sans-serif; font-size: %.1fpt; line-height: 1.25;} b {color: #%02x%02x%02x;}" % ((fs,) + tuple(int(c * 255) for c in color))
            rect = pymupdf.Rect(W + 10, top, W + MW - 10, bottom)
            page.insert_htmlbox(rect, f"<b>{label}</b> {body}", css=css, scale_low=0)
            page.draw_rect(pymupdf.Rect(W + 7, top, W + 8.2, min(bottom, top + h)), color=color, fill=color, width=0)
            if abs(top - y) > 3:  # filo dal punto della modifica alla nota spostata
                page.draw_line((W - 2, y + 4), (W + 6, top + 4), color=color, width=.4)


for ch in changes:
    name, kind = ch["file"], "n" if ch["kind"] == "nota" else "t"
    if ch["op"] in ("insert", "replace"):
        first = None
        for j in ch["new_idx"]:
            k = (name, kind, j)
            if k not in nloc:
                continue
            for pno, rect in line_rects(*nloc[k]):
                pg = out[pno]
                annot = pg.add_highlight_annot(rect)
                annot.set_colors(stroke=(1, .9, .2))
                annot.update()
                del annot, pg
                if first is None:
                    first = (pno, rect.y0)
        if first:
            if ch["op"] == "replace":
                margin(first[0], first[1], "Prima:", " ".join(ch["old"]), (.75, .45, 0))
            else:
                margin(first[0], first[1], "Nuovo" + (" (nota)" if kind == "n" else ""), "", (.2, .55, .2))
    else:
        k = (name, kind, ch.get("anchor", -1))
        if k in nloc:
            a, b = nloc[k]
            pno, bb, _ = ns.pos[b - 1] if ch.get("anchor_end") else ns.pos[a]
            page = out[pno]
            x, y = bb[0], bb[1]
            page.draw_line((x - 1.5, y - 1), (x - 1.5, bb[3] + 1), color=(.85, .1, .1), width=1.4)
            margin(pno, y, "Tolto" + (" (nota)" if kind == "n" else "") + ":", " ".join(ch["old"]), (.85, .1, .1))

layout()
def etichetta(name, kind):
    if name.startswith("cap"):
        e = "Cap. " + name[3:]
    else:
        e = {"saggio": "Saggio", "prima": "Prima di cominciare", "apparati": "Apparati", "book": "Pagine iniziali"}.get(name, name)
    return ("Note, " + e.lower() if e.startswith("Cap") else "Note") if kind == "nota" else e


toc, visti = [], set()
for ch in sorted(changes, key=lambda c: c.get("page") or 0):
    p = ch.get("page")
    lab = etichetta(ch["file"], ch["kind"])
    if p and (p, lab) not in visti:
        visti.add((p, lab))
        toc.append([1, f"p. {p} · {lab}", p])
out.set_toc(toc)
out.subset_fonts()
out.save(OUT_PDF, garbage=4, deflate=True, deflate_fonts=True)

json.dump({"changes": changes, "shifts": shifts,
           "unmatched_new": sum(1 for n in ORDER for kind in "tn" for i in range(len(new_u[n][0 if kind == "t" else 1])) if (n, kind, i) not in nloc),
           "total_new": sum(len(new_u[n][0]) + len(new_u[n][1]) for n in ORDER)},
          open(OUT_JSON, "w"), ensure_ascii=False, indent=1)
print("modifiche", len(changes), "pagine evidenziate", len({c.get('page') for c in changes}))
