# ET197 · Serve restringere il paniere prima della selezione?

22 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Piano preregistrato](https://github.com/AM1975MA/Test/blob/6142b94bd2803e53b6a177f356a49c97d86acf33/research/perseo_20261124/et/et197/PIANO.md) · [Segnale](SIGNALS.md) · [Revisione](REVISIONE.md) · [Fonti](FONTI.txt) · [Risultati](RISULTATI.txt).

**Decisione.** Tenere il catalogo A per la ricerca su TR. La deduplicazione C è utile per leggere la rosa. Il filtro D accresce la copertura dei prezzi ma fallisce sia sul segnale sia sul conto. Nessuno dei 12 confronti supera tutti i criteri. Resta la priorità di ET196 per la verifica futura simulata, con UNICA riferimento, UO prima variante, X in parallelo. Nessuna promozione reale.

## 1. Quali ETF rimangono?

[34 elenchi per variante](out/universi.csv) dal 2 gennaio 2024 al 2 novembre 2026. A ha 1.848 codici. B, qualità e liquidità, ne ha 640,5 in mediana. C, un rappresentante per famiglia, 1.313,5. D, combinazione, 461,5. E è la mediana fra 90 controlli a priorità casuale fissa con la stessa numerosità mensile di D nei gruppi ET195. Per C ed E si richiede almeno un controvalore positivo nel prefisso affidabile disponibile dal settembre 2023. Soglie come in [ET196](../et196/PANIERE.md). E ha meno famiglie e ricambio inferiore. Ogni mese D ha 48 ingressi e 43 uscite mediani contro 12 e 7 per E. Il gruppo residuale «altro» limita il dettaglio settoriale.

## 2. Quale passaggio modifica la scelta?

Segnali di fonte e cluster di area invariati. Nuova ammissibilità mensile, ricostruzione delle proposte F7, filtro nativo, coppie, pesi DIN e avvisi O_7. Uguali condizioni precedenti al 2024. C conserva le famiglie dei 43 piani ordinari, D solo in 23. Sulle [86 posizioni di A](out/esclusioni.csv) nessuna viene esclusa per continuità insufficiente dei dati. 24 non raggiungono 150.000 euro di scambi mediani e solo una delle loro famiglie trova un sostituto. Altri due codici sono sostituiti per duplicazione. Questi sono conteggi di piano, una posizione può ricorrere più volte. La diagnosi è successiva al test e non stima il contributo causale di ciascuna regola.

## 3. Migliora il segnale?

[Graduatorie ORIG](out/segnali.csv) · [Incertezza](out/segnali_blocchi.csv). La disponibilità degli esiti a 20 sedute sale dal 92,23% al 99,87%. Il rapporto fra media e deviazione delle correlazioni mensili scende da 0,345 a 0,318. D batte solo 28 controlli su 90 su questa misura. Scarta in media il 49,23% delle famiglie del decile migliore di A e la migliore assoluta 14 mesi su 34. C scarta in media lo 0,14% del decile. Il vantaggio dei primi dieci rispetto alla propria mediana cresce in D, con differenze incerte.

## 4. Quanto cambia il conto?

[Metriche e stress](out/metriche.csv) · [Ordini](out/operazioni.csv) · [Pressione sui volumi](out/volume.csv). CAGR nominali annui al netto dei costi simulati, prima delle imposte. E riporta la mediana per modello. Calo massimo misurato alle aperture.

| Modello | A | B | C | D | E | Calo A → D | D batte E |
|---|---:|---:|---:|---:|---:|---:|---:|
| UNICA | 62,22% | 34,90% | 62,34% | 34,84% | 39,81% | 25,83 → 31,48% | 34/90 |
| UO | 66,26% | 35,82% | 66,39% | 35,68% | 40,76% | 25,85 → 31,48% | 33/90 |
| X | 72,77% | 49,75% | 72,81% | 49,74% | 53,30% | 24,82 → 32,38% | 35/90 |

Diecimila euro, quote intere e distribuzioni lorde separate. Costi e stress del [piano](PIANO.md). Il filtro vale dal primo piano utile. Nella verifica aggiuntiva chiusa il blocco degli aumenti scatta dalla prima apertura, senza forzare liquidazioni. D resta sotto E nei tre modelli anche con il blocco, la capienza del 5% o D2 rettificato. UO con D registra 5 combinazioni titolo-seduta su 244 con quantità lorda oltre il 10% del volume osservato contro 28 su 238 per A. Oltre il 100% si passa da 3 a zero. Il turnover annuo, metà del controvalore scambiato rapportato al patrimonio alle singole aperture, sale da 16,84 a 17,06 volte. La concentrazione degli acquisti per gruppo (somma dei quadrati delle quote) sale da 0,138 a 0,151. Il conteggio di settimane ferme resta 76 su 148. Il costo in euro scende anche perché il conto cresce meno.

## 5. Quanto regge la conclusione?

[Confronti](out/confronti.csv) · [Bande](out/bande.csv) · [Mesi](out/mesi.csv) · [Dipendenza](out/dipendenza.csv). I 12 intervalli simultanei al 95% includono zero con blocchi di sei e tre mesi. Con dodici mesi B e D risultano inferiori ad A su UNICA e UO. I 90 controlli hanno in comune i mesi di mercato. Settembre 2024 è il mese più penalizzante. Per UO il rendimento di A è +17,67% e quello di D −3,60%. Anche togliendo i tre mesi più sfavorevoli a D, il suo rendimento relativo cumulato resta negativo sui tre modelli.

Limiti di ET196 confermati. Composizione del catalogo e famiglie a posteriori, strumenti cessati e disponibilità storica TR non certificati, volumi Xetra indicativi e assenza di spread ed eseguiti del conto. Nessuna estrapolazione dei CAGR. Prossima ipotesi da approvare separatamente, valutare la capienza sulla dimensione dell’ordine dopo il ranking, con eventuale sostituzione nella stessa famiglia o riduzione della quantità. Misurare separatamente il costo delle mancate esecuzioni e la perdita di opportunità.

## Replica

In una cartella vuota predisporre input ed et197 come descritto in [FONTI.txt](FONTI.txt), con input a fianco della cartella lab e la cartella et197 all’interno di lab. Eseguire da lab il comando `bash et197/replica.sh` con Bash, unzip, sha256sum, g++, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0. [prepara.py](prepara.py) materializza le modifiche a partire dai sorgenti congelati. I file tmp197 nel pacchetto privato includono maschere, previsioni, piani, simulazioni e movimenti. I CSV riportano i rendimenti in frazioni. Per rigenerare il rapporto da lab eseguire `python et197/rapporto.py`.
