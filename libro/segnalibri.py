"""Segnalibri del PDF finale: parti, capitoli numerati e apparati.
Legge l'indice generato da WeasyPrint su interno.pdf e lo riscrive pulito
sul PDF unito, con la copertina in testa."""
import sys, pymupdf as fitz
interno, finale = "build/interno.pdf", "build/identita-italiana-prova-di-stampa.pdf"
OFF = len(fitz.open("build/copertina.pdf"))
PARTI = {"1861–1945": "Parte prima · 1861–1945", "1945–oggi": "Parte seconda · 1945–oggi",
         "Lo zoom": "Parte terza · Lo zoom", "Le altre Italie": "Parte quarta · Le altre Italie", "Dove andiamo": "Parte quinta · Dove andiamo"}
APPARATI = ["Note", "Glossario", "Cronologia essenziale", "Bibliografia", "Nota di metodo e verifica dei fatti"]
FRONTE = {"Indice": "Indice", "Le istantanee e la chiave": "Saggio introduttivo · Le istantanee e la chiave",
          "Centosessant’anni in poche pagine": "Prima di cominciare · Centosessant’anni in poche pagine"}
toc = [[1, "Copertina", 1]]
n, in_parte, app = 0, False, False
for lvl, t, p in fitz.open(interno).get_toc():
    if lvl == 1: toc.append([1, "Frontespizio", p + OFF]); continue
    if lvl != 2: continue
    t = t.replace(" ", " ").strip(); p += OFF
    if t in FRONTE: toc.append([1, FRONTE[t], p])
    elif t in PARTI: toc.append([1, PARTI[t], p]); in_parte = True
    elif t in APPARATI:
        if not app: toc.append([1, "Apparati", p]); app = True
        toc.append([2, t, p])
    elif in_parte:
        n += 1; toc.append([2, f"{n} · {t}", p])
d = fitz.open(finale); d.set_toc(toc)
try: d.set_pagemode("UseOutlines")
except Exception as e: print("pagemode:", e)
d.save(finale + ".tmp")
import os; os.replace(finale + ".tmp", finale)
print(f"{len(toc)} segnalibri, {n} capitoli")
