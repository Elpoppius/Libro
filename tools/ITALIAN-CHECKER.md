# Italian Checker

Controllo automatico della lingua del libro, chiesto da Fede il 3 dicembre 2026 («fatti una sorta di Italian Checker»). Il programma segnala soltanto e non corregge niente: ogni segnalazione va letta nel contesto, e la decisione resta a Fede.

```bash
python3 tools/italian_checker.py                         # tutto il libro, riepilogo
python3 tools/italian_checker.py cap2 cap3               # solo alcuni capitoli
python3 tools/italian_checker.py cap4 --dettagli         # ogni occorrenza in contesto
python3 tools/italian_checker.py cap2 cap3 cap4 cap5 cap6 --dettagli --md lavoro/italian-checker/parte-prima.md
```

Si affianca a `tools/ai_scan.py`, che conta le parole-tic (insomma, davvero, non X ma Y…). L'Italian Checker guarda invece la **costruzione delle frasi** e la **norma grammaticale**.

## 1. Grammatica e ortografia

Le regole vengono dalle grammatiche di riferimento e dai pareri dell'Accademia della Crusca.

| Controllo | Regola | Fonte |
|---|---|---|
| *d* eufonica | «ed» e «ad» solo davanti alla stessa vocale (*ed ecco*, *ad andare*); tollerati *ad esempio*, *ad opera* | Accademia della Crusca; L. Serianni, *Grammatica italiana*, UTET, cap. I |
| Accenti | *perché, benché, poiché, né, sé* con l'acuto; *È* maiuscola accentata, non *E'* | Serianni, cap. I; *DOP* |
| Apostrofi | *po'*, *qual è*, *un altro* | Serianni, cap. I; Treccani, «Lingua italiana» |
| *Piuttosto che* | solo nel senso di preferenza, mai per «oppure» | Accademia della Crusca, risposte ai quesiti |
| Congiuntivo | dopo verbi di opinione e giudizio (*credo che, sembra che, è probabile che*) | Serianni, cap. XIV |
| Pleonasmi | *a me mi*, *ma però*, *ma tuttavia* | Serianni, cap. VII |
| *Gli* per *le* | «gli» riferito a una donna è del parlato | Serianni, cap. VII |
| Punteggiatura e virgolette | nessuno spazio prima di , . ; : ! ? »; « » per le citazioni, “ ” per l'uso distanziato; *sé stesso* | regole del libro (`libro/doc/edizione-a-stampa.md`) |

## 2. Sintassi ripetitiva (la «patternizzazione»)

Una costruzione va bene. Diventa un difetto quando torna così spesso che il lettore la sente arrivare. Per ogni tratto il programma conta le occorrenze ogni 1.000 parole e mette ⚠ quando superano la soglia.

| Tratto | Esempio dal libro | Soglia ‰ |
|---|---|---|
| Coda «, e …» in fine frase | «Sembra un paradosso, e in parte lo è.» | 6 |
| «però» fra virgole | «Il Paese, però, resta spaccato in due.» | 1,5 |
| Apposizione «, quello/quella …» | «l'altra faccia, quella degli emigranti» | 1,5 |
| Annuncio «ci porta a» | «La storia del rancio ci porta a un tema…» | 0,5 |
| Aperture fisse dei verdetti | «Il racconto più X è quello di…», «Lo stesso vale per…», «Più sottile è il caso…», «Quanto a…» | 0 (ogni occorrenza è segnalata) |
| «C'è poi» | «C'è poi una guerra che…» | 0,5 |
| Scissa «È … che» | «È in questo sistema che nascono…» | 0,5 |
| «, mentre» avversativo | «Il Nord si industrializza, mentre il Sud…» | 2,5 |
| Primati | «per la prima volta», «il primo caso» | 1 |
| Annunci in avanti | «ritroveremo», «approfondiremo» | 0,8 |
| Raccordi di comodo | «anche», «soprattutto», «intanto», «nello stesso tempo» | 4 / 2 / 1,5 |
| Triadi | «A, B e C» | 6 |

Le soglie sono una prima taratura: il capitolo 2, dopo la prova sulla sintassi del 3 dicembre, non ne supera nessuna, mentre i capitoli 3-6, ancora nella forma precedente, ne superano da tre a cinque. Si possono alzare o abbassare nel codice (lista `SINTASSI`).

## 3. Ritmo

- **Lunghezza delle frasi**: media e variazione per capitolo. Una variazione bassa vuol dire frasi tutte della stessa misura. Le frasi oltre 45 parole vengono elencate.
- **Paragrafi monotoni**: quattro o più frasi quasi della stessa lunghezza, oppure tre o più frasi dello stesso paragrafo chiuse da «, e …».
- **Aperture ripetute**: tre o più frasi del capitolo che cominciano con le stesse due parole, oppure due frasi di fila che aprono allo stesso modo.
- **Indice Gulpease**: è l'indice di leggibilità tarato sull'italiano (Lucisano e Piemontese, 1988), con la formula 89 + (300 × frasi − 10 × lettere) / parole. Sopra 60 il testo è facile per chi ha il diploma, tra 40 e 60 è impegnativo. La divulgazione di qualità sta di solito tra 50 e 60.

## 4. Ripetizioni ravvicinate

Il controllo segnala la stessa parola, o la stessa radice, ripetuta entro 25 parole. Restano esclusi i nomi propri e le parole-tema del capitolo (8 o più occorrenze, come *guerra* nel capitolo 3), perché lì la ripetizione è inevitabile.

## 5. Tempi verbali

Il libro racconta al presente storico. Il controllo segnala i passati remoti (*tenne*, *aiutò*) perché si verifichi che il cambio di tempo sia voluto, come in un ricordo («un reduce raccontò»), e non una svista.

## Modelli di riferimento

I modelli di stile restano quelli fissati con Fede: **Alessandro Barbero, Alberto Grandi, Alberto e Piero Angela**. I loro libri non sono nel repository, perché sono protetti dal diritto d'autore, quindi il programma non li usa come corpus. Ne traduce in controlli alcuni tratti riconosciuti:

- **Barbero**: la frase varia molto di lunghezza (frase lunga narrativa, poi una breve che chiude), quindi conviene una variazione alta. Le persone hanno un nome e i raccordi sono pochi.
- **Piero Angela**: un'idea per frase e un esempio concreto, senza incisi accumulati. Gulpease alto.
- **Alberto Angela**: il racconto procede per scene, e le aperture dei paragrafi cambiano.
- **Grandi**: il mito si smonta con un fatto, non con una formula di verdetto. Da qui viene il controllo sulle aperture fisse dei verdetti.
