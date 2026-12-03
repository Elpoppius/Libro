# Identità italiana

Sorgenti dell'edizione a stampa (17 × 24 cm) del libro di Federico Brogno *Identità italiana. Come l'Italia si racconta, e che cosa dicono i fatti*.

Da leggere prima di lavorare:
1. `LEGGIMI-COORDINAMENTO.md`: come si lavora sul repository da più account e il registro delle modifiche.
2. `libro/LEGGIMI-PASSAGGIO.md`: stato del lavoro, regole di contenuto e di stile, come si ricompila.
3. `libro/doc/edizione-a-stampa.md`: tutte le decisioni prese e le fonti verificate.

## Contenuto

- `libro/`: saggio, capitoli (`cap1.html` … `cap21.html`), apparati, CSS, caratteri, script di impaginazione (`build_wp.py`, `segnalibri.py`), copertina già pronta in `build/copertina.pdf`.
- `tools/`: strumenti di revisione (`mrep.py` per le sostituzioni esatte, `ai_scan.py` per il controllo dello stile, `italian_checker.py` per grammatica, sintassi ripetitiva e ritmo (vedi `tools/ITALIAN-CHECKER.md`), `dump.py`, `conv.py`, `ctx.py`, `scan.py`, `show.py`).
- `lavoro/`: materiali di lavoro delle singole conversazioni (ritmo, fonti, osservazioni sul capitolo 2).

## Ricompilare

```bash
pip install weasyprint pyphen pymupdf
cd libro
mkdir -p node_modules && cp -r fonts/@fontsource node_modules/
python3 -W ignore build_wp.py
qpdf --empty --pages build/copertina.pdf build/interno.pdf -- build/identita-italiana-prova-di-stampa.pdf
python3 segnalibri.py
```
