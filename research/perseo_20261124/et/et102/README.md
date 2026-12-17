# ET102–104 · Il segnale decide bene quando rafforzare il fondo più pesato?

**17 dicembre 2026 · Respingere la modifica.** Il rinforzo selettivo su USA guadagna 4,75 punti di CAGR rispetto a UNICA. La regola meccanica ne guadagna già 3,60. La differenza fra le due dipende da pochi mesi e il rischio di perdita dal picco supera la soglia. Nessuna evidenza comune ai tre mercati. UNICA, E14, V01, raccolte e produzione restano invariate.

[Rapporto in tre pagine](Perseo_ET102-104.pdf) · [174 decisioni](out/decisioni.csv) · [Scheda di prova](https://github.com/AM1975MA/Test/blob/517d9e68ce154345c9e7927f4b46d8f5824d86b5/docs/perseo/esperimenti/2026-12-17_ET102-104_v1.md) · [Piani congelati](https://github.com/AM1975MA/Test/commit/0960f38fdb0f5743bf7b00caeda8902b2927b429) · [Misure e replica](https://github.com/AM1975MA/Test/commit/ebfda1c709d74c39c9bbe44c7d89e6f82cab48a2)

## ET102 · Separare previsione e concentrazione

Il sottogruppo di ET96 era già noto. Questa ricerca di sviluppo confronta il momento scelto per l'aumento con il suo impiego sistematico. Primo piano mensile da gennaio 2022 a ottobre 2026, 58 mesi per mercato. Saldo al 2 novembre 2026. **Nessun nuovo mese completo comune** negli input archiviati. Le strategie hanno gli stessi nomi F7 di UNICA, senza variazioni di riserva, stop e rientri. Lo spostamento dura fino al primo rinnovo F7, anche nello stesso mese.

- **S, selettivo.** Spostare il 10% della quota congiunta verso il fondo già più pesato solo se il modello completo [ET96](../et96/README.md) lo preferiva a mantenere e alla direzione opposta. Altrimenti conservare i pesi di UNICA. Non si trasferisce verso il fondo più piccolo. Il modello stima i contributi di entrambi gli ETF e richiede di superare i maggiori costi attesi e una riserva di 30 pb sulla quota trasferita più due ticket. Segnale congelato sullo stato comune. Restano vincolanti le restrizioni di ciascun conto.
- **M, sistematico.** Lo stesso aumento in tutti i piani ammissibili. Per S e M il limite è 85% della coppia. Occorrono quote iniziali fra 25 e 75%, nessuna parità o blocco e almeno 42 rendimenti congiunti nelle precedenti 63 sedute.
- **R, ridotto.** Come M ma con importo variabile predeterminato dal rapporto storico fra i rischi delle due regole. Procedura sotto. Un moltiplicatore nullo significa astensione.

Il campione parte da 174 origini. Quattro blocchi di riacquisto e tre piani a linea singola lasciano 167 piani idonei. S interviene 52 volte. Su USA e TR manca la scadenza per ottobre 2026, mantenuta nel conto. Restano 165 confronti isolati validi, fra cui 50 scelte S e 115 rinunce. Il conto continuo usa i 58 mesi completi di rendimenti per mercato.

| Paniere | Utili / scelti | Netto medio scelti | Utili / scartati | Netto medio scartati | Perdita evitata / guadagno perso scartando |
|---|---:|---:|---:|---:|---:|
| USA | 22/26 | +76,05 | 13/27 | −14,33 | 1.274,62 / 887,73 |
| Europa | 8/14 | +0,88 | 26/43 | +11,37 | 788,88 / 1.277,76 |
| TR | 5/10 | +2,28 | 22/45 | +4,72 | 1.303,00 / 1.515,53 |

Valori in punti base (pb) sul conto, partendo da UNICA prima degli ordini. L'ultima colonna somma esiti isolati, senza capitalizzazione. Sugli aumenti scelti il rialzo sacrificato sul fondo ridotto è in media 29,75, 27,49 e 44,81 pb. Il costo incrementale medio è 2,24, 0,48 e 1,81 pb. A scadenza mensile invece che al rinnovo F7 cambiano le medie TR, +2,67 pb sulle scelte e +4,25 sulle rinunce. Gli altri due panieri sono invariati.

| Paniere | N | Riduzione MSE vs zero / media storica (pb²) | Segno corretto | Spearman | Dal 2024 vs zero / media (pb²) |
|---|---:|---:|---:|---:|---:|
| USA | 53 | +980 / +664 | 66,0% | +0,255 | +1.944 / +1.209 |
| Europa | 57 | −292 / −175 | 42,1% | −0,191 | −259 / −178 |
| TR | 55 | −237 / +81 | 54,5% | −0,069 | −101 / +422 |

La media di confronto comprende soltanto rinforzi idonei dello stesso mercato con esiti anteriori al trimestre, dal 2020. Le stime trimestrali Ridge di ET96 sono congelate. Date locali e 50 mesi predittivi comuni concordano sui segni del vantaggio. Solo gli USA migliorano rispetto a entrambi i riferimenti. Nessun vantaggio simultaneo confermato.

## ET103 · Quale rischio si sta confrontando?

Il rischio attivo previsto è la quota trasferita per la deviazione standard annualizzata con radice di 252 dello scarto dei rendimenti log giornalieri dei due ETF nelle 63 sedute precedenti. R moltiplica la quota M per la radice del rapporto fra le somme dei rischi attivi al quadrato di S e M nei soli mesi precedenti dal 2022. In assenza di storia si parte da radice di 1/2. Si applicano i costi effettivi della nuova quota. Il rischio realizzato può essere diverso.

| Paniere | Rischio attivo S / M / R | Δ CAGR S−R | Δ CAGR S−M a pari rischio attivo | A pari volatilità totale | Δ log a pari rischio attivo e intervallo simultaneo 95% |
|---|---:|---:|---:|---:|---:|
| USA | 2,99 / 4,14 / 2,55% | +2,89 | +2,13 | +0,57 | +1,38 [−1,19, +3,96] |
| Europa | 0,47 / 1,91 / 0,67% | −0,35 | −0,27 | −0,47 | −0,22 [−1,04, +0,61] |
| TR | 1,90 / 3,14 / 1,85% | +0,75 | +0,01 | +1,53 | +0,01 [−1,53, +1,55] |

Rischio attivo realizzato = deviazione standard dello scarto di rendimento semplice mensile su UNICA per radice di 12. Per equipararlo si riduce a posteriori la parte attiva più volatile e si riaggiunge UNICA. Per la volatilità totale il riferimento è la liquidità a rendimento zero. Le due normalizzazioni sono diagnostiche con rendimenti netti già simulati, senza leva o nuovi ordini. Non sono previsioni realizzabili ex ante. L'ultima colonna usa punti log annualizzati, le tre precedenti punti di CAGR. Su TR la volatilità totale e quella relativa a UNICA portano a letture diverse. S resta sotto UNICA.

## ET104 · Verifica economica

| Paniere | CAGR UNICA / M / S | Δ S−M | Δ S−UNICA base | 30 pb | Ritardo | Congiunto | Calo massimo UNICA / S |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 50,30 / 53,90 / 55,05% | +1,15 | +4,75 | +4,39 | +4,76 | +4,32 | −24,84 / −27,33% |
| Europa | 24,36 / 25,52 / 24,38% | −1,14 | +0,02 | −0,01 | −0,08 | −0,11 | −18,83 / −18,83% |
| TR | 43,69 / 42,90 / 43,23% | +0,34 | −0,45 | −0,49 | −0,81 | −0,84 | −26,31 / −27,15% |

Δ in punti di CAGR, stress rispetto a UNICA nello stesso scenario. USA in USD, EU e TR in EUR. D2, 15 pb per lato più 1 per ordine, prima delle imposte. Stress del costo variabile a 30 pb, una seduta di ritardo, combinazione con ulteriori 10 pb sugli stop. Calo massimo alle aperture. Su F7 in base S aggiunge 8,32 punti USA, 0,60 EU e 0,90 TR. Tutti i 52 aumenti S hanno cambiato gli eseguiti. Il limite di un punto di peggioramento del calo massimo è superato negli USA. EU e TR falliscono il limite di +0,50 punti di CAGR su UNICA e la tenuta agli stress.

**Concentrazione.** Omettendo insieme le tre migliori decisioni di S lo scarto di CAGR su UNICA è +1,96, −0,25 e −1,54 punti. Omettendo le origini senza esito è +5,20 negli USA e −0,15 in TR. Escludendo invece dai confronti appaiati i tre mesi più favorevoli a S rispetto a M, il vantaggio log annuo diventa −0,55, −1,51 e −0,82 punti. Negli USA i tre mesi sono maggio 2024, gennaio 2022 e settembre 2022. In tutti e tre S ha lasciato invariati i pesi. Da gennaio 2024 lo scarto S−M negli USA è circa −0,01 punti log annui. Il 22/26 sulle sole scelte non dimostra efficacia generale.

Intervalli simultanei al 95% per famiglie separate di 6 misure predittive, 12 economiche e 3 a rischio attivo equiparato. 12.000 ricampionamenti circolari sincronizzati, seme 20261212, blocchi di 6 mesi con sensibilità 3 e 12. Fattori di scala ricalcolati per ogni replica. Tutti gli intervalli principali comprendono zero. Il riuso dello storico, i dati di prezzo, le rettifiche, la composizione e l'investibilità storiche non interamente certificate limitano il risultato. Riesame interno, senza verifica indipendente.

**Prossima ipotesi.** Su mesi nuovi verificare anzitutto il valore di astenersi quando si rischia di cedere un forte rialzo. Conservare il confronto sistematico, separare il contributo di ciascun fondo e le rinunce redditizie da quelle costose. Evitare soglie o esclusioni per ticker dedotte da questi episodi. Nessuna nuova raccolta attivata.

## Replica e mappa dei risultati

Da `research/perseo_20261124/et`, eseguire il primo comando per le impronte. Per la seconda modalità ripristinare in `inputs/ETF/` i due archivi privati `Perseo_Q_Ricerca_20261213.zip` e `Perseo_M5_Listwise_Top2_20261211.zip` con [impronte ET55](../et55/inputs.sha256). ET79 verifica gli archivi ed estrae Q in una directory temporanea. Sono necessari i risultati congelati di ET96 presenti nel repository. Ambiente Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Per il rapporto ReportLab 4.4.10 e Inter 400Regular e 700Bold nella cartella configurabile con INTER_DIR.

```bash
bash et102/replica.sh
bash et102/replica.sh full
python3 et102/report.py Perseo_ET102-104.pdf
```

Due calcoli in cartelle separate con gli archivi controllati e i segnali congelati hanno prodotto gli stessi 26 file byte per byte. Controllati i 60 adattamenti di ET96, date, coerenza dei rischi, 120 conti incluse le omissioni e 24 riferimenti completi di ordini e saldi. I dati originari di mercato restano negli archivi autorizzati.

- [Piani](out/plans.csv) e [dettaglio delle proposte](out/details.csv). Il segno in S e M identifica il fondo da aumentare, zero mantiene. R include la scala. In [decisioni](out/decisioni.csv) gli aumenti sono punti di patrimonio obiettivo. Costi positivi e rialzo sacrificato si sottraggono. Celle vuote per casi privi di misura valida. Le colonne in pb sono contributi isolati sullo stesso conto iniziale, prima degli ordini di rinnovo.
- [Errori](out/scores.csv), [calibrazione](out/calibration.csv), [mesi predittivi](out/predictive.csv), [attribuzione](out/attribution.csv), [rischi](out/risk.csv), [parità](out/parity.csv), [serie sintetiche](out/synthetic.csv), [intervalli](out/bands.csv) e [sensibilità](out/sensitivity.csv). Le somme avoided e missed riguardano il vantaggio e il costo ipotetici di rifiutare i rinforzi del gruppo.
- [Conti](out/accounts.csv) selezionando why vuoto per gli scenari principali, [anni](out/annual.csv), [mesi](out/months.csv), [omissioni](out/episodes.csv), [verifiche](out/controls.csv). Le serie choices, nav e orders sono compresse per paniere. I rendimenti grezzi sono frazioni, le colonne vs e dd di accounts sono differenze in punti percentuali.
