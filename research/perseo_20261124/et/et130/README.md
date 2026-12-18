# Perseo ET130 · Una domanda per layer

18 dicembre 2026 · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-18_ET130_v1.md) · [Schede interattive](Perseo_ET130.html) · [Valori per paniere](Perseo_ET130_layer.csv) · [Controverifica separata](revisione.md)

**La calibrazione della probabilità di estremo è il primo risultato da verificare su dati nuovi.** Rispetto a ET90 l’errore scende del 3,18% in USA, 2,02% in EU e 3,35% in TR. È il solo progresso predittivo che, nei tre panieri, migliora la misura primaria anche senza i tre mesi più favorevoli. Nessuna nuova variante predittiva supera tutte le bande simultanee. Il calcolo giornaliero del budget e la correzione dei pesi dimostrano precisione tecnica. UNICA resta invariata, E14 candidata e V01 ferma. Il conto complessivo non è stato misurato.

## Quindici decisioni di ricerca

Ogni cella segue l’ordine riferimento → variante. La freccia accanto alla metrica indica il verso favorevole. Un punto percentuale (pp) equivale a cento punti base (pb). L01 testa un indicatore di osservabilità. In USA la rappresentatività di L02 resta indeterminata, perché le famiglie con due linee sono equidistanti dalla loro mediana.

| Layer | Misura | USA | EU | TR | Decisione |
|---|---|---:|---:|---:|---|
| L01 · Disponibilità | Errori sul catalogo (%) ↓ | 0,000 → 0,000 | 4,294 → 4,674 | 10,265 → 10,180 | Conservare ET87 |
| L02 · Famiglie | Errore assoluto medio (pb) ↓ | n.d. | 8,505 → 6,660 | 9,952 → 8,443 | Verificare in TR |
| L03 · Ampiezza | Brier ↓ | 0,12952 → 0,12540 | 0,06830 → 0,06692 | 0,08623 → 0,08334 | Prima priorità di verifica |
| L04 · Segno | Brier condizionato ↓ | 0,23712 → 0,23871 | 0,25588 → 0,25273 | 0,23918 → 0,24794 | Separare segno e ordine |
| L05 · Entità | Errore quadratico medio (pp²) ↓ | 9,574 → 9,558 | 4,132 → 4,140 | 5,885 → 5,965 | Isolare i ribassi TR |
| L06 · Incertezza | Punteggio di intervallo (pp) ↓ | 15,429 → 15,407 | 9,618 → 9,558 | 11,669 → 11,719 | Conservare la fascia scalata |
| L07 · Graduatoria | AUC ↑ | 0,7818 → 0,7623 | 0,7933 → 0,8141 | 0,8142 → 0,8142 | Verificare in EU |
| L08 · Rosa | Posti con forte rialzo (%) ↑ | 29,09 → 28,48 | 14,12 → 13,53 | 36,79 → 37,50 | Conservare ET90 |
| L09 · Sostituzione | Errore quadratico medio (pp²) ↓ | 128,338 → 109,024 | 50,185 → 49,893 | 79,937 → 79,279 | Verificare ET111 negli USA |
| L10 · Costi | Errore assoluto medio (pb) ↓ | 0,016251 → 0,017726 | 0,007710 → 0,007758 | 0,007839 → 0,008420 | Conservare ET96 |
| L11 · Dipendenza | Errore quadratico medio (milioni di pb⁴) ↓ | 610,48 → 570,12 | 487,93 → 456,57 | 2.159,72 → 2.122,16 | Vantaggio fragile |
| L12 · Dimensionamento | Scarto assoluto medio (pb) ↓ | 18,74 → 0,00 | 9,42 → 0,00 | 16,06 → 0,00 | Calcolo verificato |
| L13 · Uscita | Saldo netto sulla posizione (pb) ↑ | 60,31 → −22,98 | 40,99 → 31,76 | 24,85 → 59,76 | Conservare F9 come confronto |
| L14 · Rientro | Saldo netto sulla cassa (pb) ↑ | 266,06 → 250,00 | 381,88 → 133,26 | 422,48 → 240,97 | Conservare SHOCK_DEPTH |
| L15 · Esecuzione | Distanza media dai pesi (pb) ↓ | 0,925 → 0,000 | 4,497 → 0,000 | 1,926 → 0,000 | Precisione verificata |

[Filtri e famiglie](dati.md) · [Preventivo ed esecuzione](costi.md) · [Covarianza, budget e scadenza F7](rischio.md) · [Uscita e rientro](uscite.md). Le [45 righe](Perseo_ET130_layer.csv) riportano domanda, confronto, campione, controllo semplice, variazione favorevole, omissioni e limiti. I dieci posti e i due prescelti servono come controlli sperimentali. L’ampiezza ottimale del portafoglio resta una decisione separata.

## Cosa cambia nella previsione

L03–L09 confrontano modelli su mesi successivi alla taratura a partire dal 2024. Le regole fisse usano gli eventi disponibili dal 2022. I mesi finali differiscono fra gli strumenti. Nessun parametro usa i risultati del trimestre in corso. Ogni trimestre e paniere parte dalle stesse alternative e dalla stessa regola di selezione. I risultati storici erano già stati esaminati. Il controllo è interno.

- **L03 · Probabilità di estremo.** Sulle 52.270 previsioni con esito, un estremo è uno scarto di almeno cinque punti dalla mediana dei rappresentanti. Si parte dalla somma delle probabilità ET90 di forte rialzo e forte ribasso. Per ogni intervallo di dieci punti di probabilità si calcola lo scarto fra frequenza osservata e probabilità prevista. Si sommano i residui medi dei mesi maturi e si divide per il numero dei mesi presenti nella fascia più sei. Si aggiunge alla stima di partenza zero, metà o l’intera correzione e si limita il risultato fra zero e uno. Nella verifica, la correzione piena è scelta in tutti i piani EU e TR. In USA è piena per 28 piani e dimezzata per sei. I [residui](lock/residui.csv) e le [scelte](lock/scelte.csv) sono congelati. I vantaggi di Brier senza i tre mesi migliori sono 0,00267, 0,00091 e 0,00220. Sul calendario comune di 33 mesi il segno rimane positivo.
- **L04 · Segno.** Sui soli estremi, la probabilità al 50% ha Brier 0,25. N di ET122 lo supera in precisione in USA e TR. In EU la variante riduce il Brier da 0,25588 a 0,25273 ma resta peggiore del 50%. Fra le sole coppie a rischio simile in EU la precisione di ordinamento mensile passa dal 63,0% al 64,5% su 77 coppie in 17 mesi. Questo controllo ha una popolazione diversa e non certifica la probabilità del segno.
- **L05 · Entità condizionata.** La stima cambia separatamente per rialzo, ribasso e centro. Solo fra i ribassi forti il MSE scende in tutti i panieri, dell’1,1%, 5,0% e 18,4%. In TR scende da 8,565 a 6,986 pp², con 1.779 casi. Per i rialzi TR sale da 17,632 a 18,210. Conservare il risultato sui ribassi per una verifica specifica. La misura aggregata pesa i casi entro mese. I valori condizionati pesano i mesi che presentano quel particolare scenario.
- **L06 · Fascia all’80%.** Il punteggio d’intervallo somma larghezza e dieci volte la distanza di ciascun esito esterno dal limite violato. La taratura seleziona il 90% della larghezza originale in tutti i 102 piani, ma la copertura scende dall’80,6 / 81,4 / 79,5% al 76,2 / 76,6 / 75,4%. Conservare i quantili scalati originali.
- **L07 e L08 · Ordine e rosa.** Fra gli stessi dieci criteri, L07 ottimizza la concordanza di tutte le coppie rialzo contro altro esito. L08 ottimizza la precisione dei dieci posti. In EU l’AUC passa da 0,793 a 0,814 in 30 mesi, mentre la rosa perde due rialzi su 340 posti in 34 mesi. Si tratta di due selezioni e coperture distinte. In TR la rosa guadagna due rialzi e perde dodici ribassi su 280 posti. Il richiamo medio dei rialzi scende dal 5,24 al 5,01%. La precisione e il richiamo usano denominatori diversi.
- **L09 · Sfidante contro titolare.** Il confronto sulle proposte ET118 usa il differenziale lordo tra le due linee alla scadenza ET111. Su 24, 32 e 27 casi il MSE migliora del 15,05%, 0,58% e 0,82% rispetto a ET99. In TR la previsione zero è più precisa di entrambe. In tutti i mercati il vantaggio si inverte togliendo i tre mesi migliori. Nei 19 mesi comuni solo gli USA migliorano.

## Cosa cambia nella scelta

Questi tre incroci descrittivi mantengono le stesse opportunità nei quattro abbinamenti. L’interazione è la differenza tra l’effetto con la seconda regola a valle e quello con la prima. I [dettagli mensili](out/incroci.csv) conservano anche il numero di cambi. I moduli con una misura unicamente tecnica non vengono trasformati automaticamente in ordini.

| Domanda | USA | EU | TR |
|---|---:|---:|---:|
| L03 con segno N, riduzione Brier del forte rialzo | 0,000820 | 0,000146 | 0,000825 |
| L03 con segno L04 ritarato, stessa riduzione | 0,000752 | 0,000104 | 0,000527 |
| Rosa L08 con selettore ORIG, variazione del saldo forti fra i due (pp) | +1,52 | +1,47 | +8,93 |
| Rosa L08 con selettore N, stessa variazione (pp) | +1,52 | +1,47 | +7,14 |
| L09, cambi su proposte a soglia zero | 10/24 | 0/32 | 0/27 |
| L09, cambi su proposte dopo soglia di costo | 10/24 | 0/32 | 0/27 |

Con le due soglie di L09, ET99 non cambia titolare nei casi valutabili. ET111 selezionato negli USA produce gli stessi dieci cambi con entrambe. Il saldo medio per proposta, con la quota assegnata e il preventivo di costo incrementale, è +117,37 pb. Marzo 2026 pesa il 72,8% del saldo cumulato. In un controllo descrittivo aggiuntivo, senza i tre saldi migliori la media è −16,06 pb. Sono importi stimati localmente. Non comprendono il percorso del conto.

La [diagnosi al rinnovo F7](rischio.md) conclude il controllo indicato da ET129. Sulle stesse 170 coppie di titolari, dimezzare il differenziale ET99 non supera insieme ET99 e zero in alcun mercato. Questo confronto tra due titolari è distinto da L09. Per L12 la revisione giornaliera centra il budget nominale con più movimenti di peso. Per L15 il riallineamento richiede dieci ordini per correggere cinque piani. Non si può inferire da questi due risultati un beneficio di portafoglio.

## Incertezza, verifiche e replica

Le [misure locali](out/sintesi.csv) danno un voto a ciascun mese valido del mercato. Le [date comuni](out/comuni.csv) sono una sensibilità. Vantaggio positivo a favore della variante. Le [bande simultanee](out/bande.csv) coprono 38 confronti primari con almeno 24 mesi e differenze variabili. Si usano 12.000 ricampionamenti circolari a blocchi di 3, 6 e 12 osservazioni, seme 130, massimo degli scarti assoluti standardizzati. Si sincronizza il percentile di partenza fra le serie di lunghezze diverse. Una seconda lettura ricampiona il calendario comune mantenendo le assenze. Quest’ultima include zero anche negli USA per L03 a blocchi di sei mesi. Le bande riguardano il percorso già stimato e non ricostruiscono una storia di selezione alternativa a ogni replica. Le ricerche precedenti non rientrano nella correzione.

[Varianti](out/varianti.csv) con segno di perdita, quindi valori negativi per AUC e precisione, [diagnosi](out/diagnosi.csv) e [parità ET122](out/parita.csv) su 78.540 casi. Le sigle L050, L051 e L052 identificano rispettivamente rialzo, ribasso e centro. Le frequenze di cambiamento del punteggio e di miglioramento tecnico usano 10⁻⁵ pb in L10, L12 e L15. Il primo deposito delle misure usava per questi soli conteggi la tolleranza numerica generale. Correzione del conteggio L10 fatta a parità di errori grezzi, bande e decisioni.

[Registrazione](https://github.com/AM1975MA/Test/commit/e88df45ec7cd8aea2b6e37f55263ef60e8a1c29f) · [Regole fisse](https://github.com/AM1975MA/Test/commit/351304c65edb722efd0ea162908152af761c69d9) · [Scelte trimestrali](https://github.com/AM1975MA/Test/commit/88e99287c2b28ebc8a2e0192597a74fa4c755ae7) · [Misure](https://github.com/AM1975MA/Test/commit/ff69d7efb234e7419b944406d088347dc387e85a). Con [ambiente](environment.txt) e [input](inputs.sha256) del genitore, ripristinare nella cartella inputs/ETF gli archivi privati Q, M5 e ET09 e in inputs o inputs/ETF quelli ET05 ed ET08. Le tre impronte di ET05/08/09 sono controllate in [ET126](../et126/exit/compare.py). Nessuna serie privata nel repository. Dalla cartella research/perseo_20261124/et eseguire il comando seguente.

```bash
bash et130/replica.sh
```

**Prossimo controllo.** All’arrivo di nuove scadenze confrontare la calibrazione di L03 con ET90 a universo invariato, poi misurare il forte rialzo tenendo fisso il segno. Per L04 confrontare probabilità condizionata e 50% senza filtri di portafoglio. Le osservazioni già programmate restano separate.
