# L04P12 · Traiettorie PCA e potenziali anticipatori
24 dicembre 2026. **Esito: nessuna candidatura.** Lock-in accantonato. UNICA, S, ORIG e F7 invariati. 
Piano predepositato: https://github.com/AM1975MA/Test/commit/058377dc8173fea719a2075ae7ee6aa494bd70a4

## Domanda e disegno
Gli ETF che si discostano dal centro del proprio cluster anticipano il segno del resto? Dati EQ17 corretti; 1848 TR, 76 USA, 159 EU. 357 origini settimanali 2020–2026 per area, 148 esterne 5 gennaio 2024–30 ottobre 2026. Cluster complete-linkage mensile a correlazione 0,80, quattro famiglie minime (quasi duplicati ≥0,995), storico minimo e trenta rendimenti recenti validi. Peso uguale per famiglia; scelto il 20% arrotondato per eccesso delle famiglie più distanti/dinamiche nel piano PCA; esclusi integralmente dal rendimento da prevedere. Il movimento è rappresentato mediante tre momentum standardizzati 5/10/20, due componenti e vettori di posizione, velocità e accelerazione ricostruiti nello spazio originale: invarianti a segno e rotazione della base usata nella settimana. PCA ricostruita a ogni osservazione usando i 126 giorni conclusi prima degli ultimi venti (127 righe effettive incluse agli estremi), non una visualizzazione con assi identici fra settimane. 
Modelli: B mercato esterno al cluster e momentum/volatilità del resto; R aggiunge divergenze grezze dei candidati; P aggiunge geometria PCA. Ridge di probabilità, rinnovi mensili e scelta annidata fra 3 penalità, solo esiti interni già maturati; orizzonti dall'apertura seguente alla chiusura H. Identico target per B/R/P. Brier, BA (media dei richiami per verso), AUC. Nessun tuning esterno. Il segno relativo è differenza fra rendimento del resto del cluster e mercato esterno al cluster. Copertura dei target rigorosa su tutti i titoli del resto, mercato valutato sulle linee con esito disponibile: possibile selezione ex post delle righe valutabili. 
I leader sono candidati geometrici e NON strumenti dimostrati anticipatori con un test di causalità. Non è stato applicato un vero selettore di lead-lag storico persistente. 

## Segno assoluto: accuratezza bilanciata (%)
| H | TR B | TR R | TR P | USA B | USA R | USA P | EU B | EU R | EU P |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|51,30|51,39|51,25|49,43|48,93|50,23|49,43|48,13|48,75|
|2|56,26|56,00|55,91|50,85|49,59|50,23|53,40|53,78|52,37|
|5|50,37|50,56|50,89|50,00|49,88|48,50|50,74|49,92|51,57|
|10|49,93|50,11|50,35|50,00|50,00|50,03|49,98|50,24|51,49|
|20|50,04|50,02|50,00|50,64|50,64|49,22|49,93|51,17|50,25|

Il Brier di P peggiora rispetto a R su tutti e 15 i confronti assoluti (USA H5 praticamente parità). TR H20 da 0,2386 a 0,2389: differenza R-P −0,00026, banda simultanea a sei mesi [−0,00046;−0,00003]. EU H1 anch'essa interamente negativa. Nessun orizzonte con beneficio robusto. I 9672 cluster-date TR esterni danno da 9507 a 7061 esiti validi rispettivamente a H1/H20. H20 P chiama rialzo in tutti gli esiti valutabili, richiamo ribassi 0%, BA 50%. H2 AUC TR R 0,5776, P 0,5745. Non confondere BA e richiamo degli estremi delle prove P10/P11.

## Segno relativo al mercato
TR P a H2 BA 51,91%, R 51,79%. Guadagno Brier R-P +0,00014 con banda corretta a sei mesi [−0,00020;+0,00053]. H20 +0,00022, banda [−0,00048;+0,00092]; BA P 49,59%. USA e EU non confermano un vantaggio robusto. Nessun confronto relativo o assoluto ha limite inferiore positivo su entrambi i blocchi e passa tutti i criteri. Test di permutazione esplorativo (200 permutazioni di correzioni incrementali fra i cluster della stessa data, non un test causale; non sostituisce le bande temporali). 
## Copertura
| Area | Osservazioni 2020–26 | Esterne | ETF partecipanti unici storico | Media ETF coperti per settimana esterna | Media cluster |
|---|---:|---:|---:|---:|---:|
|TR|18241|9672|1434|799,4|65,35|
|USA|1788|712|63|36,8|4,81|
|EU|2888|1359|146|88,0|9,18|

Varianza mediana conservata circa 92% nei vettori di momentum, non equivale a informazione predittiva. I 90 panieri per area sono sensibilità pesate: mantengono target e previsione del catalogo, pesano la quota dei destinatari presenti e richiedono almeno un leader presente, con ultima rosa storica disponibile (P10). Non sono backtest di cluster ricostruiti dentro ogni paniere, né osservazioni indipendenti. TR vittorie Brier P vs R a H1/H2/H5/H10/H20: 40/90, 1/90, 0/90, 0/90, 0/90. 
Il registro leader_frequency mostra solo frequenza di selezione geometrica, non capacità di anticipare. Per TR 1115 strumenti con almeno 30 apparizioni: mediana frequenza leader 20%; forte eterogeneità, senza prova che sia predittiva né di stabilità per regime. 
## Conclusione e ripresa
Non integrare. La distanza e la dinamica geometrica non portano un miglioramento oltre le divergenze grezze, né sul segno assoluto né su quello relativo. Non esclude un leader temporale vero. Se si riapre, prima stimare test statistico del lead-lag residuo su famiglie indipendenti, selezionando leader per correlazioni direzionali a ritardo positivo stabili in due sottoperiodi passati, includendo controlli a ritardo inverso e placebo. Separare continuazione comune da riassorbimento; poi prevedere il resto esclusi leader e famiglia. Non cercare nuove configurazioni PCA sui medesimi esiti.
## Replica
Python, NumPy/pandas/SciPy/sklearn. Estrarre archivio EQ17 e soli priv2/*.npz da P10 (impronte input.sha256 e prior.sha256; dati originali restano in Library). Da radice eseguire python p12/run.py, python p12/score.py, PERSEO_PRIOR=priv2 python p12/audit.py. Verificare hash delle previsioni prima dello scoring (score.py registra locked.sha256 dopo il fit). Conservati campioni privati, punteggi, origini/limiti di fit, metriche, bande, controlli, codice. Audit locale controlla esclusione dei leader, validità degli orizzonti, compatibilità dei prezzi su campioni e finestre mature; non è revisione indipendente.

Archivio privato: https://chatgpt.com/library?file_id=libfile_fde3_f-d45f51bba1cc8191aeec6fef5ae1aa5c_549d1bce98388191a0aeb13709c4eff9&account_id=personal · SHA256 b9ba92335977d45f4e174df0281a08f4f85f02a282d76087b9bb6ff05f48c36e
