# Perseo · ET70–72 e diagnosi ET72B

16 dicembre 2026 · [Rapporto PDF](Perseo_ET70-72.pdf) · [Protocollo](https://github.com/AM1975MA/Test/commit/b3d65e1a83a6b62aaae8a0c87a4cd226699d812d) · [Diagnosi successiva](https://github.com/AM1975MA/Test/commit/4fa2860783ec6fea2e5f440b8ce69b709efd1f01)

**Verdetto.** Previsione inconclusiva e filtro economico respinto. UNICA invariata, E14 candidata. Nei 12 mesi in cui NETTO avrebbe aumentato il peso del secondo ETF su Trade Republic, il filtro intercetta i tre cambi anticipati. Esclude anche tre piani stabili. Uno di questi, novembre 2023, pesa più degli altri cinque interventi insieme.

## ET70 · Prima di stimare il rischio

[Calendario riconciliato](https://github.com/AM1975MA/Test/commit/78b81c0d39431f0f6a6ebcc565f2bb2900268d25) · [Piani](out/labels.csv) · [Revisioni](out/revisions.csv) · [Ingressi](out/signals.csv)

La verifica comprende 82 piani per mercato da gennaio 2020 a ottobre 2026, 246 in tutto. I primi 24 mesi precedono la valutazione. Si osserva il primo cambio della coppia o del suo ordine per peso E14, prima delle difese e prima del piano seguente. Il 2 novembre 2026 è la data di chiusura del confronto. L’ulteriore piano europeo sulla medesima apertura è escluso perché non ha un esito successivo.

Dal 2022 i piani congelati USA ed Europa non cambiano anticipatamente. Non si può stimare la capacità di distinguere gli eventi in questi mercati. Su TR ci sono 20 revisioni in 18 mesi dei 58. Alla prima variazione si sostituisce un solo ETF 13 volte, entrambi 5 volte, mai soltanto l’ordine. A posteriori il primo cambio si verifica dopo 1 seduta in 3 mesi, dopo 2 in 3 e dopo 5 in 12. Il calendario futuro delle revisioni è escluso dalle variabili.

## ET71 · Quanto sa il modello prima dell’apertura?

[Previsioni congelate](https://github.com/AM1975MA/Test/commit/09d495025ff06a79f984c53bbfe4cbd62068b1ab) · [Stime](out/fits.csv) · [Metriche per anno e periodo](out/metrics.csv) · [Allarmi](out/alarms.csv) · [Calibrazione](out/bins.csv) · [Rotazioni](out/rotations.csv)

Il modello PIANO usa la frequenza degli ultimi 12 piani maturi, il disaccordo con i primi due ranghi ORIG, la novità della coppia e la distanza relativa a 21 sedute rapportata alla volatilità a 63. Logistica locale, penalità 10, nessuna taratura. Fit espansivo, esclusi il mese precedente e tutti i piani non conclusi prima dell’inizio del mese stimato. Frequenze con un evento e un mancato evento iniziali. Con una sola classe storica si usa STORIA. Per la quota persa si moltiplica la probabilità per la quota media persa nei cambi già maturati.

Per i primi due ranghi richiediamo tutte le date T00 strettamente anteriori all’ingresso, compresa la data della classifica. Il controllo passa su 82 piani USA e TR ciascuno e su 3 EU. Sugli altri 79 piani EU si applica il valore neutro 0,5. L’assenza di cambi EU comporta il ritorno alla sola frequenza. I piani storici sono input archiviati. La replica non ricertifica i dati originari di mercato o la disponibilità in tempo reale dei vecchi punteggi.

| Previsione TR, 58 mesi | Brier | Perdita log | AUC | RMSE durata, sedute su 21 |
| --- | ---: | ---: | ---: | ---: |
| STORIA, tutti i piani maturi | 0,2318 | 0,6735 | 0,394 | 8,29 |
| RECENTE, ultimi 12 maturi | 0,2166 | 0,6236 | 0,606 | 7,98 |
| PIANO, modello principale | 0,2083 | 0,6166 | 0,617 | 7,82 |
| TEMPO, solo frequenza recente nella logistica | 0,2277 | 0,6623 | 0,504 | 8,18 |
| SENZA_ROSA, controllo senza ranghi | 0,2050 | 0,6073 | 0,631 | 7,75 |

La probabilità media di PIANO è 24,4%, contro una frequenza osservata del 31,0%. Il Brier scende del 10,1% rispetto a STORIA e del 3,8% rispetto a RECENTE. La radice dell’errore quadratico medio (RMSE) sulla durata scende di 0,17 sedute equivalenti rispetto a RECENTE. Prevedere sempre un piano pieno ha un RMSE peggiore (9,61 sedute), ma un errore assoluto medio migliore (5,32 contro 6,48). Nella tabella delle metriche la perdita logaritmica infinita di MAI è intenzionale, perché assegna probabilità nulla a eventi osservati.

L’allarme scatta sopra la frequenza storica del paniere. Su TR si contano 11 cambi intercettati, 7 mancati, 20 falsi allarmi e 20 mesi stabili senza allarme. Precisione 35,5%, sensibilità 61,1%. Il Brier di 10 su 57 slittamenti ciclici di PIANO è almeno altrettanto buono. Gli otto [intervalli predittivi](out/intervals.csv) includono zero a tutte le lunghezze di blocco. A sei mesi la riduzione del Brier ha intervallo simultaneo al 95% da −0,0103 a +0,0573 contro STORIA e da −0,0365 a +0,0530 contro RECENTE.

## ET72 · Valore economico del preavviso

[Conti e codice](https://github.com/AM1975MA/Test/commit/e5b5072e323a503b60a88d2637621dcdebc1a52b) · [Rendimenti e rischio](out/accounts.csv) · [Scarti](out/contrasts.csv) · [Contributi](out/contributions.csv) · [Soglie](out/gates.csv)

NETTO, congelata in ET68, assegna il 75% al secondo ETF nei mesi selezionati e mantiene E14 altrove. FILTRO conserva E14 quando scatta l’allarme. BREVE usa il solo confronto RECENTE contro STORIA. FUTURO è un controllo irrealizzabile che evita le scelte seguite da un cambio noto a posteriori. Nessuna politica disabilita la revisione intermedia effettiva.

CAGR dei conti simulati da gennaio 2022 a ottobre 2026 con stato ereditato dal 2020. Iniziali 10.000 unità, costo 15 punti base per lato più 1 per ordine, prima delle imposte. Conti separati. Su USA ed Europa FILTRO, NETTO ed E14 coincidono rispettivamente al 56,87% e 25,16%.

| TR | E14 | NETTO | FILTRO | FUTURO |
| --- | ---: | ---: | ---: | ---: |
| Ordinario | 54,44% | 55,34% | 55,09% | 56,26% |
| 30 punti base per lato | 47,72% | 48,56% | 48,34% | 49,46% |
| Una seduta di ritardo | 45,86% | 48,52% | 47,26% | 47,98% |
| Stress congiunto | 39,27% | 41,81% | 40,61% | 41,32% |

Su TR il CAGR di FILTRO supera E14 di 0,65 punti e perde 0,25 punti rispetto a NETTO, con calcoli prima dell’arrotondamento. BREVE rinuncia a tutti i 12 interventi. Con costi doppi il calo massimo del filtro è 26,45%, contro 29,62% di NETTO. Con una seduta di ritardo la perdita di CAGR rispetto a NETTO aumenta a 1,26 punti. Lo scarto annualizzato di crescita logaritmica rispetto a NETTO è −0,158 punti, intervallo simultaneo da −3,022 a +2,706. Senza i tre mesi più favorevoli al filtro, annualizzando sui 55 mesi residui, è −1,625 e lo scarto contro E14 è −1,906.

Le famiglie separate di otto confronti predittivi e nove economici usano 12.000 ricampionamenti mensili appaiati per ciascuna lunghezza di blocco (6, 3, 12). Quattro confronti economici su nove hanno percorsi identici. Le bande sugli altri cinque includono zero. Si tratta di ricerca sullo stesso storico già esaminato.

## ET72B · Il costo dei falsi allarmi

[924 conti simulati](https://github.com/AM1975MA/Test/commit/0435e7ff8ab6757619c3f3c64df41f7d3316afe8) · [Dodici decisioni](out/active_TR.csv) · [Confronto esatto](out/exact.csv) · [Per numero di cambi evitati](out/conditional.csv) · [Conto continuo](out/false_alarm.csv)

Si mantengono 6 scelte tra le 12 di NETTO. Le combinazioni sono 924, tutte simulate con gli stessi costi e difese. 428 (46,32%) raggiungono o superano il CAGR del filtro, compreso il filtro stesso. La mediana è 54,89%. Nel controllo supplementare registrato dopo il risultato principale, 84 combinazioni intercettano tutti e tre i cambi. Fra queste, 51 raggiungono il filtro, 44 raggiungono NETTO e 61 raggiungono E14. Questa è una distribuzione condizionata alla storia osservata, senza indipendenza fra conti.

Nei sei interventi bloccati, partendo ogni volta dallo stesso saldo E14, cinque scelte avrebbero reso complessivamente 6,96 punti in meno di E14. Novembre 2023 avrebbe reso 9,91 punti in più. Il beneficio dei tre veti corretti somma 2,91 punti, quello dei tre falsi allarmi −5,86. Queste somme descrivono gli episodi e non sono rendimenti composti. Nel conto continuo i contributi annualizzati di crescita logaritmica rispetto a NETTO sono +0,613 punti nei tre piani con cambio, −0,770 nei tre stabili e −0,001 negli altri piani.

## Replica e controlli

Da `research/perseo_20261124/et`, in una copia pulita del ramo, ripristinare in `inputs/ETF/` i tre archivi privati `Perseo_ET12_ET14_Ricerca.zip`, `Perseo_ET20_Ricerca.zip` e `Perseo_Q_Ricerca_20261213.zip`. [Impronte ET55](../et55/inputs.sha256), [preparazione AD03](../ad03/replica.py), [dipendenze](inputs.sha256). Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Usare Linux con supporto a fork. Il comando rigenera gli esiti e verifica le impronte.

```bash
bash et70/replica.sh
```

Per controllare soltanto l’integrità dei risultati depositati senza dati privati, usare `(cd et70 && sha256sum -c SHA256SUMS)`. Per il rapporto, `python et70/report.py` con ReportLab 4.4.10 e i font Inter e Merriweather sotto `FONT_ROOT`.

La replica completa in una nuova directory ha riprodotto per SHA-256 tutte le 27 tabelle aperte e 58 compresse. La [revisione indipendente](review.py) ricostruisce calendario, ingressi e probabilità con una seconda implementazione, usa il motore contabile congelato ET35 e verifica 72 percorsi con 33.352 ordini, 216 riepiloghi e 51 righe di intervalli. Sui 924 sottoinsiemi verifica combinazioni, NAV, commissioni di 460.152 ordini e conteggi. Nessuna quotazione originale nei file degli ordini.

## Ripresa

La previsione del cambio e il costo di rinunciare al sovrappeso sono domande distinte. Una futura prova può valutare il valore netto nei primi cinque giorni e nel residuo del piano con entrambi i valori stimati all’origine. La concentrazione osservata a cinque sedute rende questa proposta esplorativa. Registrarla prima delle nuove date e preservare il confronto con NETTO ed E14. Gli schemi per [previsioni](out/future.csv) ed [esiti](out/future_results.csv) 2027–28 sono vuoti. Nessuna automazione o operazione reale.
