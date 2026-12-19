# Perseo · Area mensile · Pilota del 19 dicembre 2026

**Domanda.** Quanto varrà in media il mio investimento durante il prossimo mese operativo, rispetto all'apertura di ingresso? L'area media A è la media delle chiusure divisa per il prezzo di ingresso meno uno. Equivale al rendimento atteso uscendo a una chiusura estratta uniformemente o liquidando una quota uguale di titoli a ogni chiusura, senza costi. Il segno indica il lato prevalente per area, non il numero di giorni in utile né il guadagno al rinnovo F. Un salto persistente iniziale pesa più di uno tardivo. A non misura da sola la regolarità o il drawdown.

[Protocollo prima della prova](https://github.com/AM1975MA/Test/blob/21c4d9d862c8c5b97999e02654b726ec31ccba70/research/perseo_20261124/et/area_mese/protocollo.md). Ramo esplorativo separato. ET159 non avviato. L04 e UNICA congelati. Nessun confronto tra coppie.

## Misure realizzate

Somma S delle variazioni percentuali dall'apertura alle chiusure successive e infine al rinnovo. La composizione esatta dà F. Sommare i log rendimenti darebbe esattamente il logaritmo del rapporto finale. L'area usa invece l'ingresso come denominatore fisso e divide per il numero di sedute.

| Mercato | Previsioni | Percorsi validi | Segno S diverso da F | Segno A diverso da F | A positiva e F negativa |
|---|---:|---:|---:|---:|---:|
| USA | 2.343 | 2.343 | 0,77% | 16,39% | 210 |
| EU | 3.440 | 3.214 | 1,21% | 17,33% | 170 |
| TR | 30.466 | 25.398 | 0,91% | 16,16% | 1.923 |

Positivo contro non positivo. A differisce da F in 5.045 casi su 30.955 e S in 288. Anche sostituendo F con l'ultima chiusura le divergenze di A restano tra 14,99% e 15,92%. In Europa EXV5.DE dal 1 luglio al 1 agosto 2025 ha 22 chiusure su 23 in utile, A +3,17%, ultima chiusura −1,19%, F −2,41%. Esempio illustrativo scelto a posteriori.

## Previsione su 33 mesi comuni, gennaio 2024–settembre 2026

Due regressioni ridge identiche per mercato con target A o F. Training mensile crescente dal 2022 con esito scaduto prima della data corrente. Indicatori fino alla chiusura precedente. P01 di ET119, chiusure e aperture secondo ET148/149. Tutti gli idonei ricevono una stima. Esclusi dalla misura 5.294 percorsi non validi o incompleti, senza sostituzione. Possibile distorsione soprattutto TR. Prezzi storici del progetto, rendimenti totali e investibilità storica da verificare.

| Paniere | Accuratezza bilanciata segno A, modello A vs F | Correlazione media con A, modello A vs F | A di tutti | A del 10% superiore modello A vs F | F del 10% superiore modello A vs F |
|---|---:|---:|---:|---:|---:|
| USA | 48,65% vs 48,82% | −0,035 vs −0,026 | 0,77% | 0,83% vs 0,93% | 1,11% vs 1,05% |
| EU | 51,93% vs 50,53% | −0,052 vs −0,091 | 0,19% | −0,03% vs −0,09% | 0,38% vs 0,17% |
| TR | 50,18% vs 49,24% | 0,063 vs 0,047 | 0,51% | 0,73% vs 0,61% | 1,61% vs 1,37% |

Accuratezza bilanciata aggregata sulle righe osservabili. Correlazioni di Pearson tra stime e valori nello stesso mese. Medie mensili equiponderate. Il decimo superiore è arrotondato in alto e determinato prima di scartare gli esiti mancanti. F medio di tutto il paniere USA 1,12%, EU 0,82%, TR 1,01%. Queste misure lorde non simulano il conto.

Intervalli esplorativi al 95% della differenza di A fra i decimi superiori, in punti percentuali, con 5.000 ricampionamenti di blocchi di tre mesi. USA −0,10 [−0,77 a +0,45], EU +0,06 [−0,24 a +0,35], TR +0,12 [−0,36 a +0,63]. Anche per F tutti gli intervalli includono zero. Le migliaia di righe condividono solo 33 mesi di mercato. Storico già usato. Nessuna promozione.

## Replica e ripresa

Eseguire bash area_mese/replica.sh dalla directory ET con i dati indicati in inputs.sha256. Con lo ZIP estratto basta python area_mese/score.py per ricalcolare le misure da pred.csv.gz. Python con NumPy 2.3.5 e pandas 2.2.3. In months.csv la prima lettera indica il valore osservato e la seconda il modello. In summary.csv BA_A e BA_F valutano il segno di A, il suffisso end valuta F. La prossima verifica proposta è distinguere il contributo dei primi giorni dalla capacità di anticipare un guadagno persistente, mantenendo F come controllo.
