# Perseo · Quando conviene il secondo ETF?

**AD03 e AD03B · 16 dicembre 2026.** La coppia E14 attenua le perdite rispetto al solo favorito e rende più del favorito con una quota in cassa, in media. I segnali di qualità e stabilità del percorso non hanno previsto con sufficiente affidabilità quando escludere il secondo ETF. La regola prudente ha preso 12 decisioni di esclusione, 6 corrette. Soglie economiche respinte per entrambe le regole, vantaggio predittivo inconclusivo. UNICA resta il riferimento, E14 candidata. V01 ferma e phase1 sospesa.

[Protocollo AD03](https://github.com/AM1975MA/Test/commit/0733d63d5b0968cc469bac5debd743594eb2ac29) · [Segnali](https://github.com/AM1975MA/Test/commit/1f037c78da5bf42cbe11fdafaf23c9ffe2c8e1c1) · [Previsioni prima dei conti](https://github.com/AM1975MA/Test/commit/f94c0c72e9e0841f3c3c6c9376afb5fa9c00911e) · [Conti](https://github.com/AM1975MA/Test/commit/0b4427a3d34f93aa6e6cd0125d5a79435076c2e5) · [Risultati e scheda AD03B](https://github.com/AM1975MA/Test/commit/fc7983f447d847a71342fd6cce63449099fb060a) · [Controlli e dati AD03B](https://github.com/AM1975MA/Test/commit/a907f6e86631acff81f7c15fdf104e9af58e86f0) · [Lettore interattivo privato](https://chatgpt.com/library?file_id=libfile_fde3_f-c1523683bc94819190cc9a4313b72093_549d1bce98388191a0aeb13709c4eff9&account_id=personal).

## Quanto vale il secondo ETF?

Tre simulazioni per piano partono dal medesimo stato contabile. E14 mantiene la coppia. Solo attribuisce al favorito il 100% iniziale prima delle protezioni. Cassa mantiene il peso del favorito di E14 e lascia liquida la quota del secondo. Tutte le regole mantengono lo stesso monitoraggio dei due titolari, anche a peso zero, e seguono i ruoli aggiornati secondo ET35. Per questo il controllo Solo può differire da quello di AD02. Nessuna selezione di nuovi titoli. La domanda di ET64–66 sul vincitore lordo è distinta da questa verifica sul conto.

Differenze medie in punti percentuali di rendimento semplice, da un piano al successivo. Il minimo è la peggiore variazione rispetto all'inizio del piano alle aperture, compreso il valore iniziale. Il segno positivo sul minimo indica una perdita attenuata.

| Piani | Numero | Saldo E14 meno Solo | Saldo E14 meno Cassa | Minimo E14 meno Solo | Minimo Cassa meno Solo |
|---|---:|---:|---:|---:|---:|
| USA | 58 | −0,73 | +0,71 | +0,36 | +0,80 |
| Europa | 58 | −0,24 | +0,50 | +0,09 | +0,75 |
| TR | 58 | −0,40 | +0,88 | +0,44 | +1,01 |
| USA con minimo Solo sotto −5% | 12 | +2,06 | +0,37 | +1,77 | +2,49 |
| Europa con minimo Solo sotto −5% | 13 | +0,21 | −0,61 | +0,63 | +2,08 |
| TR con minimo Solo sotto −5% | 17 | +1,09 | −0,38 | +1,09 | +2,27 |

Il gruppo sotto −5% è selezionato **a posteriori** sull'esito di Solo. Nei 42 episodi dei tre panieri la cassa ha attenuato il minimo di Solo 42 volte. E14 lo ha attenuato 32 volte. Il vantaggio rispetto alla concentrazione può quindi dipendere dalla minore quota del favorito. Rispetto alla cassa, il secondo ETF migliora il saldo medio sull'insieme dei piani. La selezione sugli esiti non permette di prevedere questi episodi e i mercati condividono periodi ed esposizioni. [Dettaglio, mediane, differenze log e conteggi](out/contribution.csv) · [738 episodi con stato iniziale comune](out/episodes.csv). I saldi degli episodi non vanno concatenati.

## Le probabilità distinguono i mesi?

Si stima la probabilità che la coppia E14 termini il piano con un saldo netto più alto. L'errore di Brier è la media delle differenze al quadrato fra probabilità e risultato. Più basso è meglio. Le parità valgono mezzo esito. BASE usa la quota del secondo, rendimento relativo a 21 e 63 sedute, correlazione e rapporto delle volatilità. PERCORSO aggiunge la regolarità tra nove blocchi di sette giorni, il rendimento per unità di movimento assoluto e la frequenza con cui il secondo regge nelle giornate negative del favorito.

| Confronto di E14 | Paniere | PERCORSO | BASE | Frequenza locale | 50% fisso |
|---|---|---:|---:|---:|---:|
| Solo | USA | 0,2465 | 0,2450 | 0,2402 | 0,2457 |
| Solo | Europa | 0,2442 | 0,2449 | 0,2416 | 0,2457 |
| Solo | TR | 0,2513 | 0,2494 | 0,2545 | 0,2500 |
| Cassa | USA | 0,2535 | 0,2563 | 0,2482 | 0,2457 |
| Cassa | Europa | 0,2403 | 0,2437 | 0,2413 | 0,2457 |
| Cassa | TR | 0,2474 | 0,2503 | 0,2526 | 0,2500 |

Per il bersaglio principale contro Solo il modello completo stima anche l'entità del vantaggio. L'errore quadratico sullo scarto finale logaritmico supera quello della previsione zero in tutti e tre i panieri. [Errori e AUC](out/skill.csv) · [Previsioni](out/forecasts.csv) · [Coefficienti](out/coefficients.csv) · [Esiti](out/labels.csv). Nelle previsioni le colonne booleane delle regole indicano il passaggio a Solo. Le probabilità sono sempre a favore di E14.

Per la scelta contro Cassa il miglioramento di Brier rispetto a BASE è di 0,00278, 0,00344 e 0,00297. Resta positivo anche eliminando il singolo mese o lo strumento che più lo favorisce in ciascun ruolo. In USA peggiora in tre anni su cinque. In Europa otto delle tredici scelte di cassa cadono nel 2022. In TR migliora in ciascun anno dal 2023, senza vantaggio economico rispetto a E14. [Omissioni](out/b_omit.csv) · [Anni](out/b_yearly.csv). Tutti gli intervalli simultanei sul vantaggio di Brier comprendono lo zero, sia nella prova iniziale sia nella successiva.

## Cosa cambia nei conti autonomi

CAGR e massimo calo dal picco in percentuale alle aperture dal 3 gennaio 2022 al 2 novembre 2026. Piani gennaio 2022 – ottobre 2026. Il piano può iniziare dopo la prima apertura mensile. Partenza con 10.000 USD in USA e 10.000 EUR per ciascun altro conto nel 2020. Ogni strategia conserva il proprio stato di cassa e di investimento. Costi di 15 pb per lato più 1 per ordine, prima delle imposte. Conti storici simulati.

| Regola | USA | Europa | TR |
|---|---:|---:|---:|
| UNICA | 50,30 / −24,84 | 24,36 / −18,83 | 43,69 / −26,31 |
| E14 | 56,87 / −20,98 | 25,16 / −17,33 | 54,44 / −26,25 |
| Solo | 66,41 / −27,92 | 28,43 / −22,87 | 58,22 / −30,37 |
| Cassa | 45,91 / −19,97 | 19,02 / −17,12 | 42,01 / −22,54 |
| 90/10 | 63,35 / −25,67 | 27,13 / −20,65 | 57,79 / −28,77 |
| 50/50 | 46,61 / −21,39 | 21,74 / −15,56 | 48,62 / −24,50 |
| BASE prudente | 55,87 / −26,75 | 25,16 / −17,33 | 54,44 / −26,25 |
| Momentum relativo | 66,41 / −27,92 | 28,43 / −22,87 | 58,16 / −30,37 |
| Diretto | 57,00 / −27,92 | 24,48 / −20,02 | 58,16 / −27,45 |
| **AD03 Prudente** | **58,32 / −27,92** | **24,95 / −17,33** | **54,68 / −26,25** |
| AD03B BASE o cassa | 56,31 / −20,98 | 23,51 / −17,34 | 49,69 / −26,25 |
| AD03B frequenza o cassa | 56,87 / −20,98 | 25,11 / −17,33 | 46,31 / −26,25 |
| **AD03B E14 o cassa** | **54,72 / −20,71** | **25,25 / −17,33** | **51,44 / −26,25** |

**AD03.** Diretto sceglie Solo se probabilità sotto il 50% e previsione del saldo log più metà del minimo log concordano. Prudente richiede anche 375 conferme su 500 ristime a blocchi. Sui 58 piani per mercato, 3 esclusioni corrette su 6 negli USA, 2 su 4 in Europa e 1 su 2 in TR. Mancano rispettivamente 6, 8 e 10 interventi per il minimo di 12. Il filtro di stabilità non risolve il problema del costo degli errori. In marzo 2026 negli USA con PALL e KRE la concentrazione peggiora il saldo di 4,97 punti e il minimo di 6,34. In aprile con XSD e KBE il saldo migliora di 15,87 punti sul piano isolato. Senza il miglior mese civile di ciascun conto, lo scarto log cumulato rispetto a E14 è negativo in tutti e tre. La rimozione è una diagnosi contabile, senza ricalcolare i percorsi successivi. [Tutte le esclusioni](out/switches.csv) · [Omissioni per titolo](out/omit.csv) · [Soglie](out/gates.csv).

Su 1.000 calendari casuali con identico numero di esclusioni, 454 USA, 703 Europa e 451 TR raggiungono o superano il vantaggio log medio di Prudente negli episodi. Considerando anche il minimo, i conteggi salgono negli USA a 649 e in TR a 541, mentre in Europa scendono a 678. Sui conti autonomi, 27, 39 e 26 delle 57 rotazioni del calendario raggiungono o superano il CAGR di Prudente. Sono controlli sullo stesso storico. [Sorteggi](out/random.csv) · [Rotazioni](out/rotations.csv) · [Mesi determinanti](out/robustness.csv).

**AD03B.** Approfondimento scelto dopo aver visto i risultati di AD03. A parità di peso programmato del favorito, si lascia liquida la quota del secondo quando la probabilità che E14 batta Cassa è sotto il 50%. Scelte corrette 3 su 8, 7 su 13 e 9 su 21. Le decisioni discordano da BASE in 8, 7 e 20 piani. Il CAGR varia rispetto a E14 di −2,15, +0,09 e −3,00 punti. In Europa con una seduta di ritardo lo scarto diventa −0,60 punti. Gli scarti sono calcolati prima degli arrotondamenti. [Controlli](out/b_gates.csv) · [Stress](out/b_stress.csv) · [Conti](out/b_accounts.csv).

## Verifiche e limiti

- D2, 23–80 mesi di stima progressiva. Esclusione del mese precedente e degli esiti non ancora maturati prima del mese della decisione. Un solo ingresso incompleto, Europa novembre 2021, 49 sedute comuni e pesi pari. Imputazione nella stima, nessuna esclusione nel campione valutato. Gli otto tagli e le perturbazioni dei dati successivi in predict.py verificano il modello su input storici congelati. I 246 segnali sono ricalcolati su prezzi anteriori. Non è un audit completo del fornitore o dell'universo originario.
- 12.000 bootstrap per lunghezza su mesi comuni di USA, EU e TR in blocchi circolari di 6, 3 e 12. Bande simultanee al 95% da massimo standardizzato per famiglie di nove. Valore positivo favorevole alla nuova regola. Gli intervalli di crescita log annua contro E14 includono zero in ogni caso. In AD03B, solo a 12 mesi, gli intervalli contro Cassa fissa escludono lo zero in Europa e TR. [AD03](out/intervals.csv) · [AD03B](out/b_intervals.csv). L'analisi non corregge per tutte le ricerche storiche del progetto.
- 234 simulazioni di conto su sei scenari, 405.756 valorizzazioni, 95.212 ordini simulati inclusi gli anni di inizializzazione e le ripetizioni. Confronti con ET35 e con gli ordini e i saldi di ET55. Il controllo con BFGS sulle 696 probabilità differisce di al massimo 1,02 × 10⁻⁸. CAGR e cali ricalcolati entro 5 × 10⁻¹⁵. Esposizione ricostruita dalla cassa in [checks.csv](out/checks.csv). Un giorno di valorizzazione precedente in Europa e nove in TR per E14 base. [Conti](out/accounts.csv) · [Stress](out/stress.csv) · [Annuali](out/yearly.csv) · [Ordini e saldi](tables/).
- Storico già esaminato. Date di ricezione, universo negoziabile, rettifiche e prezzi effettivamente ottenibili non certificati. Verifiche interne, senza revisore esterno. Prima di ogni nuovo test separare il rischio di perdita del favorito dalla convenienza di investire la quota liberata, usando un calendario futuro fissato in anticipo. Nessun aggiornamento o ordine.

## Replica

Da questa cartella su Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Asserzioni attive. I primi due comandi usano solo i dati pubblicabili del repository. Il terzo richiede gli archivi autorizzati Perseo_ET12_ET14_Ricerca.zip, Perseo_ET20_Ricerca.zip e Perseo_Q_Ricerca_20261213.zip nella stessa directory. Il quarto rigenera il lettore interattivo. Per verificare anche i selettori in Playwright, eseguire qa_mobile.py dalla directory del file HTML, impostando CHROMIUM_PATH se necessario. Verificate le larghezze di 360 e 960 pixel.

~~~bash
sha256sum -c outputs.sha256
python check.py
python replica.py /percorso/archivi
python mobile.py /tmp/Perseo_AD03_Secondo_ETF.html
~~~

Replica integrale riuscita, 47 file identici. [Log](replica.log) · [Codice e dati di controllo](inputs.sha256) · [Archivi privati](../et55/inputs.sha256) · [Risultati](outputs.sha256). Le quotazioni e i prezzi unitari restano negli archivi privati. Il primo tentativo di controllo del prefisso ha richiesto la gestione di una sequenza vuota al primo piano europeo del 2020. Corretto prima dei nuovi esiti, senza modifiche al protocollo.
