# Copia di riferimento dei sorgenti

Dal 3 dicembre 2026 la copia unica dei sorgenti è il repository GitHub **Elpoppius/Libro**. Ogni conversazione, su qualunque account:
- prima di toccare un file fa `git pull` (o clona il repository se non l'ha ancora fatto);
- applica le modifiche come sostituzioni esatte (`cd libro && python3 ../tools/mrep.py`, JSON [[file, vecchio, nuovo], ...], ogni "vecchio" presente una sola volta), senza sovrascrivere un file intero;
- ricompila il PDF e controlla che non restino pagine quasi vuote;
- annota qui sotto, nel registro, che cosa ha applicato, e aggiorna `libro/doc/edizione-a-stampa.md` se cambia una decisione;
- fa subito commit e `git push`, con un messaggio che dica capitolo e richiesta di Fede. Se il push è rifiutato, `git pull --rebase` e di nuovo push.

Le prove di stampa non stanno nel repository: si rigenerano (vedi `libro/LEGGIMI-PASSAGGIO.md`, punto 7) e si mandano a Fede in chat.

## Registro
- 20:57 creata dallo zip originale (thread "Riprendere la revisione del libro").
- 21:15 ritmo delle frasi, capp. 2-21 (154 sostituzioni) e colophon completato in book.html (thread "Riprendere la revisione del libro"). Le sostituzioni sono in /mnt/project-files/ritmo/.
- 21:13 colophon: riga sull'aiuto dell'IA (richiesta di Fede).
- 21:20 fonti deboli: 12 sostituzioni nei capp. 10, 14, 15, 16, 17, 18 (Olivetti, Brixa, stranieri nemici, Isola, Natale, Cavedagna, centro storico di Bologna, San Gennaro, GSPI, Sigonella), approvate da Fede (thread "Rafforzare le fonti deboli"). JSON in /mnt/project-files/fonti/.
- 21:25 epigrafe cap. 9: Pasolini sostituito con Pertini, 9 luglio 1978 (scelta di Fede; thread "Rafforzare le fonti deboli").
- 3 dic 08:55 repository GitHub creato da Fede; caricati sorgenti, strumenti (con percorsi relativi al repository) e materiali di lavoro, senza le prove in PDF (conversazione principale, primo account).
- 3 dic 08:56 verifica dal secondo account: testo identico alla copia del 2 dic, build dal repository 203 pagine con Garamond e Bodoni; test di scrittura riuscito.
- 3 dic 10:30 rimandi in avanti sostituiti con «lo approfondiremo più avanti / dopo / più tardi» in saggio e capp. 1, 2, 10, 11, 15, 17, 20 (15 sostituzioni); cap. 14 accorciato di tre righe (pagina 119 quasi vuota); capitolo 2 validato da Fede (conversazione principale, primo account).
- 3 dic 12:05 capitolo 3 validato; nuova norma sui numeri (lettere fino a cento e cifre tonde, cifre per gli altri); convertiti 5 numeri lunghi nei capp. 3, 5, 9, 15, 17 (conversazione principale, primo account).
- 3 dic 12:10 norma sui numeri estesa ai titoletti: «750 grammi di pane» (cap. 3), «950 calorie» (cap. 5), «110 litri l'anno» (cap. 9), «211 euro a testa» (cap. 19) (conversazione principale, primo account).
- 3 dic 12:25 somme del cap. 4 riscritte come analisi (che cosa emerge) invece che come riepilogo, su indicazione di Fede: prova in attesa del suo sì prima di estenderla agli altri capitoli (conversazione principale, primo account).
- 3 dic 13:00 somme riscritte come analisi nei capp. 1-16 e 19; 17, 18, 20 e 21 invariati (conversazione principale, primo account).
- 3 dic 15:00 capitolo 5 validato; sottotitoli «Fuori», «In Italia», «In America» sostituiti con titoli a tema in 18 capitoli (conversazione principale, primo account).
- 3 dic 15:20 cap. 6: «nell'agosto» senza anno diventato «il 12 agosto» (Sant'Anna di Stazzema); somme ridotte a un'idea sola; chiusa di fine Parte prima riscritta come bilancio della parte, non come riepilogo (conversazione principale, primo account).
- 3 dic 15:30 cap. 6: nuovo sottotitolo «Una minoranza in armi», somme tolte, chiusa come sintesi del concetto e della Parte prima; cap. 13: chiusa come sintesi della Parte seconda; regola della sintesi finale nella guida (conversazione principale, primo account).
- 3 dic 16:35 revisione della Parte prima (richiesta di Fede, «Sistema»): capp. 2-6 senza le formule «per la prima volta / che ritroveremo» nelle somme; cap. 3 mobilitati «quasi sei milioni» come nel cap. 2, con la fonte; chiuse dei capp. 2 e 4 non più identiche all'apertura del capitolo dopo; tolti doppioni (cap. 3 «ottimo e abbondante» e statue e sussidiari, cap. 5 Alleati e Repubblica, cap. 6 pasta dei Cervi e «due propagande»); cap. 6 cronologia Roma-Sant'Anna; cap. 13 chiusa senza la contraddizione con il cap. 4 (thread "Rivedere le correzioni della prima parte").
- 3 dic 16:50 sintassi del cap. 2 in prova (richiesta di Fede: «patternizzazione»): 22 sostituzioni, solo forma, contenuto invariato; tolti «, e» in coda di frase, «però» incisi, «quello/quella» in apposizione, «ci porta a», le aperture fisse dei verdetti («Il racconto più… è quello di», «Più sottile è il caso»). Da estendere ai capp. 3-6 dopo il sì di Fede (thread "Rivedere le correzioni della prima parte").
- 3 dic 17:20 nuovo strumento tools/italian_checker.py con la guida tools/ITALIAN-CHECKER.md (richiesta di Fede: «Italian Checker»): grammatica (Serianni, Crusca), sintassi ripetitiva con soglie, ritmo, Gulpease, ripetizioni ravvicinate, passati remoti. Rapporto della Parte prima in lavoro/italian-checker/parte-prima.md. Nessun testo del libro modificato (thread "Rivedere le correzioni della prima parte").
- 3 dic 17:45 sintassi di saggio e cap. 1 (Fede: «ti approvo tutte le proposte, se passano il Checker»): 49 sostituzioni, ognuna verificata con tools/italian_checker.py (nessuna aggiunge segnalazioni); nuova chiusa del cap. 1 al posto dell'elenco di quello che segue. Elenco in /mnt/project-files/revisione/saggio-cap1-proposte.md (thread "Rivedere le correzioni della prima parte").
- 3 dic 17:55 saggio: tre frasi della revisione sintattica riportate a una forma più scorrevole («In Italia, però…», «Il legame che tiene…», «La povertà, d'altra parte…») e soggetto esplicito in «la sua lettura aiuta» (Fede: «le tue proposte le accolgo»).
- 3 dic 18:40 revisione dei capp. 7-21 (Fede: «Sistemare tutto», dopo l'analisi in lavoro/revisione-7-21/): somme senza doppioni del giudizio, chiuse che non anticipano il capitolo dopo, rimandi con numero di capitolo tolti, Lübbe presentato nel cap. 12, formule dei verdetti variate, cap. 20 con nuovo attacco (previsioni ISTAT), cap. 21 «almeno quanto le sue guerre», cap. 9 «cala di due quinti», cap. 11 Halloween, cap. 15 «sé stessa». 230 sostituzioni in lavoro/revisione-7-21/*.json, riepilogo in correzioni-capp-7-21.md; tutti i capitoli 7-21 sotto le soglie dell'Italian Checker tranne cap. 8 (triadi) e cap. 11 («approfondiremo più avanti»). Build 198 pagine + copertina (thread "Rivedere le correzioni della prima parte").
