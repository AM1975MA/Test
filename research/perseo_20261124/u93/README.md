# Perseo U93 · Gestione delle coppie U91

**Il risultato più promettente è lo stop adattivo per ETF. Il riferimento operativo resta la gestione precedente.** A parità di coppie, lo stop adattivo migliora il CAGR nell'intero periodo in ciascun paniere e riduce gli stop da 175 a 65. In Europa il guadagno è inferiore alla soglia del progetto. Su Trade Republic il massimo drawdown storico peggiora di 3,31 punti e il vantaggio di rendimento cambia segno quando l'esecuzione ritarda di un'apertura.

## Confronto a parità di capitale

Dal 2 gennaio 2020 al 2 novembre 2026, 82 cicli completi. Capitale iniziale di 10.000 nella valuta del conto, USD per gli Stati Uniti ed EUR per gli altri due. Ordini simulati con costo dello 0,15% per lato più 1 per titolo. Il massimo drawdown è misurato sull'equity alle aperture locali. Tutte le regole ricevono i medesimi due ETF ad ogni rotazione. EU e TR hanno un ciclo in liquidità per assenza di una coppia valida.

| Paniere | CAGR controllo | CAGR stop adattivo | MaxDD controllo | MaxDD stop adattivo | Stop controllo → adattivo |
|---|---:|---:|---:|---:|---:|
| USA | 20,39% | 22,44% | −36,33% | −33,69% | 99 → 27 |
| EU | 8,04% | 9,38% | −45,09% | −44,02% | 22 → 15 |
| TR | 18,43% | 20,90% | −36,92% | −40,22% | 54 → 23 |

Lo stop di controllo è al 5,5% dalla chiusura precedente. La variante usa tre volte la deviazione standard dei rendimenti log giornalieri del singolo ETF, con finestra di 63 sedute scadute, almeno 50 osservazioni e distanza limitata fra 5,5% e 12%. Un'apertura in gap oltre la barriera è eseguita al prezzo di apertura. Gli altri stop usano il minimo osservato come prova di toccata. Gli ordini di rientro rispettano l'attesa U30. I fill intraday sono simulazioni da barre giornaliere.

![Capitale normalizzato e drawdown alle aperture. La linea verticale segna gennaio 2024.](capitale_drawdown.png)

## Come si è deciso

Il primo protocollo ha fissato sei interventi su pesi, esposizione settimanale e rientro. Dopo aver osservato **solo lo sviluppo**, un secondo protocollo ha fissato tre alternative sulla barriera di stop. Entrambi hanno usato la stessa regola di ammissione e hanno restituito il controllo. L'esito è stato registrato prima di aprire la verifica. La scelta richiedeva un aumento del CAGR in ciascun mercato a 15 e 30 pb/lato, con un peggioramento del massimo drawdown entro 1 punto al costo standard. Per candidare un cambiamento il progetto richiede almeno +2 punti di CAGR in ogni mercato e al massimo 1 punto di peggioramento del drawdown.

I 47 cicli di sviluppo terminano all'apertura del 1º dicembre 2023. Il ciclo successivo matura a gennaio 2024 e fa parte solo del risultato complessivo. La verifica conta 34 cicli da gennaio 2024 al 2 novembre 2026. Perseo ha già studiato queste date in precedenza. Le tabelle successive per le varianti scartate hanno quindi valore diagnostico retrospettivo.

[Protocollo iniziale](PROTOCOLLO.md) · [Secondo protocollo](PROTOCOLLO_STOP.md) · [Scelte congelate prima della verifica](https://github.com/AM1975MA/Test/commit/e7cc85ec75f9cbfc7f78f3eb0c8af953287f642d) · [Esito delle prime sei varianti](results/ammissione.csv) · [Esito delle tre varianti sugli stop](results/ammissione_stop.csv)

## Verifica 2024–2026 e sensibilità all'esecuzione

| Paniere | CAGR controllo | CAGR stop adattivo | Δ CAGR standard | Δ CAGR a 30 pb | Δ CAGR con 1 apertura di ritardo, 15 pb | MaxDD controllo → adattivo |
|---|---:|---:|---:|---:|---:|---:|
| USA | 22,73% | 27,94% | +5,21 pp | +6,88 pp | +11,62 pp | −28,68% → −22,53% |
| EU | 9,42% | 9,81% | +0,39 pp | +0,49 pp | +0,07 pp | −21,92% → −21,92% |
| TR | 31,13% | 34,83% | +3,70 pp | +4,61 pp | −3,11 pp | −27,94% → −27,81% |

Con 10 pb addizionali di slippage per stop, i vantaggi di CAGR sono +5,82, +0,42 e +4,09 punti rispettivamente. Ripartendo tutti con 10.000 alla prima apertura del 2024 e mantenendo le posizioni in proporzione e lo stato dei segnali, i vantaggi standard diventano +5,37, +0,36 e +3,70 punti. Nel periodo di verifica il cambio di barriera elimina un solo stop europeo, da 5 a 4.

Gli intervalli simultanei al 95% della differenza **media mensile** fra stop adattivo e controllo sono USA [−1,03; +1,75], EU [−0,05; +0,12] e TR [−1,21; +2,01] punti. Abbiamo ricampionato gli stessi blocchi circolari di sei mesi nei tre panieri, con 6.000 repliche e massimo scarto standardizzato sui 27 confronti principali. Le stime sono descrittive su una storia già esplorata.

Il confronto con la coppia semplice è rilevante. Con gli stessi 10.000 e i pesi 50/50 riallineati al cambio di composizione, i CAGR 2024–2026 sono 31,23% USA, 13,95% EU e 32,21% TR. Lo stop adattivo supera quel riferimento soltanto su TR nel periodo. La prova pubblicata U92 usava 100.000 iniziali, riallineamento mensile e un altro trattamento degli acquisti non eseguibili. Il raccordo conserva esplicitamente le due serie.

[Metriche e cinque scenari di esecuzione](results/confronti.csv) · [Intervalli appaiati](results/intervalli.csv) · [Confronto a pari capitale nel 2024](results/conferma_capitale_comune.csv) · [Raccordo con U92](results/ponte_u92.csv)

## Dove nasce il rischio aggiuntivo

Su TR i due conti toccano lo stesso picco il 30 marzo 2022 e lo stesso minimo il 14 marzo 2023. Il peggioramento di 3,31 punti viene principalmente dai produttori di petrolio e gas (IS0D, −3,45 punti) e dall'azionario energia europeo (SPYN, −0,83). I minori costi recuperano 0,22 punti. L'attribuzione rivaluta quantità, cassa, fill e commissioni e riconcilia la differenza di capitale fra picco e minimo. I due ETF servono a spiegare l'episodio e non entrano nella regola.

Il filtro settimanale TREND, che dimezza ciascuna gamba con rendimenti a 63 e 126 sedute entrambi negativi, riduce il massimo drawdown completo di 5,95 punti negli USA, 7,09 in EU e 2,78 su TR. Il CAGR varia rispettivamente di −4,37, −0,03 e −0,94 punti. Cambiare settimanalmente il peso del titolo più forte o scaglionare di più il rientro lascia un CAGR completo inferiore al controllo nei tre mercati.

Dopo aver visto la verifica abbiamo isolato il meccanismo della perdita potenziale. All'inizio del mese, per un ETF con barriera più ampia, la nuova regola riduce il capitale nella proporzione 5,5%/distanza dello stop. La parte residua resta liquida. Sul periodo completo il massimo drawdown si riduce di 8,89 punti in USA, 1,49 in EU e 0,76 su TR, mentre il CAGR cambia di −4,45, +0,30 e −4,62 punti. Nel 2024–2026 il drawdown TR passa da −27,94% a −17,47% e il CAGR dal 31,13% al 29,09%. Abbiamo verificato a parte l'effetto del solo congelamento mensile della barriera. Questa estensione usa date già esaminate e resta esplorativa.

[Episodi di drawdown](results/episodi.csv) · [Contributi per ETF e costi](results/attribuzione_drawdown.csv) · [Protocollo del budget di perdita](BUDGET_RISCHIO.md) · [Dimensionamento e ablazione](results/budget_confronti.csv)

## Dati, limiti e riproduzione

Il controllo ricostruisce le regole sui soli panieri geografici U91 e sulle coppie pubblicate, con i pesi momentum mensili U90, PROFIT_RAMP, stop e cooldown per correlazione, rientro SHOCK_DEPTH e riserva U75. La partecipazione di mercato usa le linee locali osservate; per i fattori USA si usa al più la data precedente all'ordine locale. Il saldo disponibile resta in cassa a rendimento zero. La riserva esterna U75 non si attiva in alcuna delle 249 fotografie mensili, inclusa quella terminale. Le vecchie curve U90 si riferiscono a universi diversi. Gli OHLC e gli ISIN sono quelli archiviati dal progetto, con i limiti U91 sulla disponibilità storica TR e le fonti Xetra per le esecuzioni europee. I ticket e l'impatto sono convenzioni del backtest.

Il conto indipendente ricavato da quantità, fill e spese differisce dal motore di meno di un milionesimo dell'unità monetaria. Il prefisso troncato al 1º dicembre 2023 riproduce segnali, ordini e NAV di sviluppo. Gli acquisti al di fuori della coppia autorizzata sono zero. Il conto conserva i rinvii quando manca un'apertura osservata. Il calendario geografico comprende l'intera storia ricostruibile in comune su 82 cicli.

Copia locale necessaria degli archivi documentati in `../u92/bars.py` e dell'archivio originale `PERSEO_U30_RIENTRO_DOPO_STOP_20261125.zip`, verificato per SHA-256 nel caricatore. Eseguire i comandi dalla directory U93. Scegliere una directory temporanea vuota per WORK. I file dei fornitori non sono redistribuiti.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python ../u92/bars.py "$INPUTS" "$BARS"
for m in USA EU TR; do python run.py dev "$m" --work "$WORK" --bars "$BARS" --inputs "$INPUTS" --reentry "$ARCHIVIO_U30"; done
python run.py freeze --work "$WORK"
for m in USA EU TR; do python run.py devstop "$m" --work "$WORK" --bars "$BARS" --inputs "$INPUTS" --reentry "$ARCHIVIO_U30"; done
python run.py freezestop --work "$WORK"
for m in USA EU TR; do python run.py all "$m" --work "$WORK" --bars "$BARS" --inputs "$INPUTS" --reentry "$ARCHIVIO_U30"; done
python verify.py "$WORK"
python capitale.py "$WORK" "$ARCHIVIO_U30"
python diagnosi.py
python attribuzione.py "$WORK"
python budget.py "$WORK" "$ARCHIVIO_U30"
```

[Coppie e pesi iniziali](results/coppie.csv) · [Segnali settimanali](results/segnali.csv.gz) · [Ordini standard](results/ordini_standard.csv.gz) · [NAV giornaliero](results/nav_giornaliero_standard.csv.gz) · [Rendimenti mensili](results/rendimenti_mensili.csv.gz) · [Audit dei conti](results/audit.csv) · [Controllo dei prefissi](results/prefisso.csv)
