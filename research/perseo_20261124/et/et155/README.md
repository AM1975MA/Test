# ET155 A–E · 19 dicembre 2026 · Contributo al capitale

[Protocollo](https://github.com/AM1975MA/Test/blob/3fae2c99e35ef0c98123a40532843e870363d892/docs/perseo/esperimenti/2026-12-19_ET155ABCDE_v1.md) · [Blocco prima dei conti](https://github.com/AM1975MA/Test/blob/b4b37c9d62c510bcf2d53f1f598e99eb5d187740/research/perseo_20261124/et/et155/locked.sha256) · [Perseo_ET155.html](https://chatgpt.com/library?file_id=libfile_fde3_f-64e1d387b5308191a7517f5b8bac2345_549d1bce98388191a0aeb13709c4eff9&account_id=personal)

UNICA resta riferimento. 34 piani gennaio 2024–ottobre 2026, storico noto. Memoria cumulativa dal 2022, solo esiti conclusi prima della data, altri layer congelati.

A–C. Tutti i 58.030 ETF-piano idonei P01 dal 2022. Nel test 37.519 previsioni, 37.081 esiti e 72.969 applicazioni dei pesi del piano. 191 posizioni UNICA coperte su 201, altre mantenute. La quota di contributo assoluto con errore di segno scende negli idonei USA/EU/TR da 41,67/39,59/51,86 a 40,86/38,41/48,00%. I quantili 10/50/90 riducono la perdita media rispetto a quelli storici sugli idonei, ma sulle scelte UNICA peggiorano in EU. Intervallo centrale sulle scelte UNICA con copertura 70,7/79,1/68,2%.

D–E. 38 dimezzamenti e 2 esclusioni. 27 interventi dannosi su 40, sette grandi rialzi penalizzati tutti oltre il 90° percentile previsto. 128 sorteggi per variante e mercato con stesse azioni e pesi, stesse date sorteggiate fra varianti, ponderazione ex post per esposizione effettiva media. 1.152 controlli nominali, percorsi coincidenti riutilizzati. Costo isolato D2 rispetto al mantenimento in punti del singolo piano, non cumulabile come CAGR.

|Mercato|CAGR UNICA / graduale / caso %|DD UNICA / graduale / caso %|Costo graduale / caso (pt)|Beneficio graduale / caso (pt)|
|---|---|---|---|---|
|USA|67,57 / 52,44 / 61,84|−24,84 / −24,85 / −24,41|31,89 / 17,75|0,61 / 5,50|
|EU|28,08 / 28,07 / 25,04|−18,83 / −14,41 / −16,92|7,07 / 12,18|6,37 / 4,37|
|TR|65,43 / 56,75 / 56,61|−26,31 / −26,32 / −23,96|25,01 / 29,37|6,56 / 9,02|

Verifica supplementare esplorativa dopo gli esiti, senza ribilanciare l’esposizione. Togliendo a turno i 13 interventi EU il peggior DD è −17,02%. Togliendo insieme quelli del 3 giugno e 1° luglio 2024 il CAGR è 25,56% e il DD −18,90%. Minimo sempre il 5 agosto 2024. Vantaggio concentrato in un episodio. Verificare su nuove date.

Replica con bash et155/replica.sh dalla directory et nel workspace completo con input privati e dipendenze ET152–154. Per rigenerare il rapporto dal solo archivio usare python et155/report.py con pandas. File results.csv per tutte le varianti, balance.csv per i pesi, audit.csv per le verifiche di previsione, actions.csv per gli interventi, europe.csv per la sensibilità.