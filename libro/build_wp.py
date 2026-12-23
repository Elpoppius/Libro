"""Impagina l'interno con WeasyPrint: note a piè di pagina, sillabazione italiana (pyphen), apostrofi tipografici."""
import re, pathlib, weasyprint
from weasyprint.text.fonts import FontConfiguration
FC = FontConfiguration()
D = pathlib.Path(__file__).resolve().parent
html = (D / "book.html").read_text()
ORDER = ["saggio", "prima", "parte1"] + [f"cap{i}" for i in range(1, 7)] + ["parte2"] + [f"cap{i}" for i in range(7, 14)] + ["parte3", "cap14", "cap15", "cap16", "cap17", "cap18", "parte4", "cap19", "cap20", "cap21", "cap22", "cap23", "parte5", "cap24", "cap25", "apparati"]
corpo = "".join((D / f"{k}.html").read_text() + "\n" for k in ORDER if (D / f"{k}.html").exists())
html = html.replace("<!--CORPO-->", corpo)
# nell'indice, i capitoli non ancora scritti restano senza numero di pagina
html = re.sub(r'<a href="#([\w-]+)">(.*?)</a>', lambda m: m.group(0) if f'id="{m.group(1)}"' in html or m.group(1) == "note" else m.group(2), html)
css = (D / "book.css").read_text()
css = css.replace("hyphens: manual", "hyphens: auto").replace(".woff2\") format(\"woff2\")", ".woff\") format(\"woff\")").replace('.woff2) format("woff2")', '.woff) format("woff")')
root = re.search(r":root \{(.*?)\n\}", css, re.S).group(1)
vars_ = dict(re.findall(r"(--[\w-]+):\s*([^;]+);", root))
for _ in range(3):
    css = re.sub(r"var\((--[\w-]+)\)", lambda m: vars_[m.group(1)], css)
css += """
/* WeasyPrint */
p { hyphenate-limit-chars: 6 3 3; orphans: 2; widows: 2; }
.sez + p, .sottosez + p { orphans: 3; }
.frontespizio { display: block; position: relative; height: 186mm; }
.fr-editore { position: absolute; bottom: 0; left: 0; margin: 0 !important; }
.cap-open { display: block; height: auto; break-after: page; }
.nr { font-size: 6.8pt; line-height: 0; vertical-align: super; margin-left: .4pt; }
.capitolo { break-before: page; }
.note-gruppo { font: 600 7.6pt/11pt Plex, sans-serif; letter-spacing: .14em; text-transform: uppercase; margin: 7mm 0 2.6mm; break-after: avoid; string-set: captitle attr(data-rh); }
.note-libro ol { margin: 0; padding-left: 6mm; font-size: 8.8pt; line-height: 11.8pt; }
.note-libro li { margin-bottom: 1.6mm; text-align: left; hyphens: auto; }
.note-libro li::marker { font-size: 8.4pt; }
.fine { page: front; break-before: left; height: 1mm; }
.note-cap ol { margin: 0; padding-left: 6mm; font-size: 8.8pt; line-height: 11.8pt; }
.note-cap li { margin-bottom: 1.6mm; text-align: left; hyphens: auto; }
.note-cap li::marker { font-size: 8.4pt; }
"""
def typo(seg):
    return re.sub(r"'", "’", seg)
parts = re.split(r"(<[^>]+>)", html)
inbody = False
for i, s in enumerate(parts):
    if s.startswith("<"):
        if s.startswith("<body"): inbody = True
        continue
    if inbody: parts[i] = typo(s)
html = "".join(parts)
# note a fine libro: i richiami restano nel testo, il testo delle note va nella sezione "Note", raggruppato per capitolo
gruppi = []
def endnotes(chap):
    notes = []
    def sub(m):
        notes.append(m.group(1)); return f'<sup class="nr">{len(notes)}</sup>'
    chap = re.sub(r'<span class="fn">(.*?)</span>', sub, chap)
    # il richiamo resta attaccato alla parola che lo precede, mai a inizio riga
    chap = re.sub(r'([^\s<>]{1,2})(<sup class="nr">\d+</sup>)', r'<span style="white-space: nowrap">\1\2</span>', chap)
    if notes:
        num = re.sub(r"<[^>]+>", "", re.search(r'<p class="cap-num">(.*?)</p>', chap).group(1)).strip()
        tit = re.sub(r"\s+", " ", re.sub(r"<br>", " ", re.search(r'<h2 class="cap-titolo[^"]*">(.*?)</h2>', chap, re.S).group(1))).strip()
        etichetta = f"{num} · {tit}"
        rh = "Note · " + num.lower()
        items = "".join(f"<li>{n}</li>" for n in notes)
        gruppi.append(f'<h3 class="note-gruppo" data-rh="{rh}">{etichetta}</h3><ol>{items}</ol>')
    return chap
html = re.sub(r'<section class="capitolo(?! apparati)[^"]*".*?\n</section>\n', lambda m: endnotes(m.group(0)), html, flags=re.S)
sezione_note = ('<section class="capitolo apparati note-libro" id="note"><header class="app-apertura"><p class="cap-num">Apparati</p>'
                '<h2 class="cap-titolo app-titolo">Note</h2></header>'
                '<p class="app-intro">Le note sono raggruppate per capitolo e numerate da capo in ciascuno. Il numero del capitolo è ripetuto in testa a ogni pagina.</p>'
                + "".join(gruppi) + '</section>\n')
html = html.replace('<section class="capitolo apparati" id="glossario">', sezione_note + '<section class="capitolo apparati" id="glossario">', 1)
html = html.replace('<link rel="stylesheet" href="book.css">', "")
# id a ogni titoletto (escluso "Note"), per controllarne la posizione sulla pagina
cnt = [0]
def addid(m):
    cnt[0] += 1
    return f'<{m.group(1)} class="{m.group(2)}" id="h{cnt[0]}">'
html = re.sub(r'<(h3|h4) class="(sez|sottosez|app-sez)">(?!Note<)', addid, html)
# un h4 che segue subito un h3 viaggia con lui: decide l'h3
legati = set(re.findall(r'</h3>\s*<h4 class="sottosez" id="(h\d+)">', html))
def render(h):
    return weasyprint.HTML(string=h, base_url=str(D) + "/").render(font_config=FC, stylesheets=[weasyprint.CSS(string=css, base_url=str(D) + "/", font_config=FC)])
PAGE_H = 240 * 96 / 25.4
FONDO = PAGE_H - 25 * 96 / 25.4          # fine dell'area di testo
SOGLIA = {"h3": 175, "h4": 140}           # spazio minimo (px) sotto il titoletto, circa 8 e 6 righe
capi = [m.start() for m in re.finditer(r'<section class="(?:capitolo|parte)', html)]
def capitolo_di(pos):
    return sum(1 for c in capi if c <= pos)
spinti = set()
for giro in range(14):
    doc = render(html)
    da_spingere = {}
    for p in doc.pages:
        for a, v in p.anchors.items():
            y = v[1]
            if not re.fullmatch(r"h\d+", a) or a in legati or a in spinti: continue
            tag = re.search(rf'<(h3|h4)[^>]*id="{a}"', html)
            if FONDO - y < SOGLIA[tag.group(1)]:
                k = capitolo_di(tag.start())
                if k not in da_spingere or tag.start() < da_spingere[k][1]:
                    da_spingere[k] = (a, tag.start())
    if not da_spingere: break
    for a, _ in da_spingere.values():
        spinti.add(a)
        html = html.replace(f'id="{a}">', f'id="{a}" style="break-before: page">', 1)
    print("giro", giro + 1, "spostati", len(da_spingere))
doc.write_pdf(D / "build" / "interno.pdf")
print(len(doc.pages), "pagine;", len(spinti), "titoletti portati a pagina nuova")
