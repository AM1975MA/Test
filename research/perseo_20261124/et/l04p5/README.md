# L04P5 · Geometria delle correlazioni e stabilità del segno

24 dicembre 2026 · Perseo ETF · Ricerca retrospettiva · [Piano iniziale](https://github.com/AM1975MA/Test/blob/84a9ab75b6f079467a9ef9af1609874632903cc9/research/perseo_20261124/et/l04p5/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/eb16a222283418b92a2de4dd6783a4fdfe79cc14) · [Punteggio primario](https://github.com/AM1975MA/Test/commit/04ced00a8021956a5a7a98f234545b55254e45cd)

**Decisione. Manteniamo il segnale di settore S.** Sulla selezione TR, Geo evita 43 falsi cambi ma perde 51 inversioni che S coglieva e ne aggiunge 29 diverse. Il saldo è di 22 inversioni in meno. Il veto già disponibile in P4, applicato da solo, ottiene quattro falsi in meno e quattro inversioni in più rispetto a Geo. Nessun aggiornamento operativo.

## 1 · Prevedere il regime delle 20 sedute successive

A ogni apertura confrontiamo la correlazione media delle ultime 20 sedute con la mediana dei sei blocchi di 20 precedenti. Il regime cambia se la correlazione delle 20 sedute future passa dall'altro lato della soglia fissata prima dell'apertura. La seconda domanda è se gli ETF in rialzo passeranno da maggioranza a minoranza o viceversa. Si prevede una transizione tra due finestre, senza stimare il giorno della svolta.

**Il modello semplice B batte la geometria completa G nella previsione della sincronizzazione in tutte e tre le aree.** Il Brier misura l'errore quadratico medio delle probabilità, quindi valori minori sono migliori. F è la frequenza storica smussata. Allarme da 50% in su. Le bande riguardano la differenza G meno B.

| Area | Transizioni colte da G | Falsi allarmi | Brier F | Brier B | Brier G | Banda 95% a 6 mesi |
|---|---:|---:|---:|---:|---:|---:|
| TR | 2 su 15 | 2 | 0,2610 | 0,2444 | 0,2737 | +0,0027 a +0,0606 |
| USA | 5 su 15 | 9 | 0,2561 | 0,2335 | 0,2971 | +0,0156 a +0,1111 |
| EU | 1 su 13 | 2 | 0,2458 | 0,2577 | 0,2779 | −0,0063 a +0,0482 |

B usa correlazione e quota di rialzi correnti, distanza con segno e distanza assoluta dalla soglia. Abbiamo aggiunto separatamente concentrazione nei primi autovalori e rango effettivo, rotazione delle direzioni principali, concordanza dei segni e dispersione. Nessuna aggiunta isolata migliora il Brier strutturale di B in alcuna area. G le combina tutte. In TR, limitandosi alle finestre distanti almeno 0,03 dalla soglia su entrambi i lati temporali, restano 21 osservazioni e G manca tutti e sette i cambi.

### Il cambio della maggioranza dei rialzi è più informativo?

| Area | Cambi colti da G | Falsi allarmi | Brier F | Brier B | Brier G | AUC di G |
|---|---:|---:|---:|---:|---:|---:|
| TR | 3 su 15 | 7 | 0,2530 | 0,2840 | 0,2857 | 0,449 |
| USA | 8 su 12 | 7 | 0,2621 | 0,2300 | 0,2172 | 0,727 |
| EU | 10 su 15 | 7 | 0,2728 | 0,2688 | 0,2512 | 0,649 |

USA ed EU migliorano in media, ma il vantaggio su entrambi i riferimenti non supera i criteri di incertezza del piano. Su TR manca anche il miglioramento medio.

**Diagnosi a esiti noti.** Nelle date in cui la maggioranza cambia davvero, la quota media mensile di inversioni A2 è 51,6% contro 35,8% su TR, 47,4% contro 42,0% negli USA e 59,5% contro 35,0% in EU. Per il cambio di sincronizzazione TR le quote sono invece 39,7% contro 44,8%. La direzione collettiva descrive meglio le inversioni su TR, ma è osservata nella stessa finestra dell'esito. Questa associazione non prova un anticipo né una causa. Si pesano ugualmente i mesi con coppie osservabili.

[Regimi e varianti](regimes.csv) · [Confronti e bande](contrasts.csv) · [Sensibilità](reg_sensitivity.csv) · [Relazione con gli ETF](association.csv) · [Date e probabilità](outcomes.csv)

## 2 · Quali cambi del singolo ETF vengono evitati?

A2 è il decile di ampiezza prevista da L03. Ogni coppia riguarda lo stesso ETF selezionato in due rinnovi adiacenti, con movimenti assoluti di almeno il 3% dall'apertura alla ventesima chiusura e volumi positivi ogni seduta. Un falso cambio è una variazione del segno previsto mentre il segno reale rimane stabile. Include sia un danno, da previsione corretta a errata, sia la correzione di un errore precedente. L'inversione esatta richiede entrambi i segni giusti. Contiamo anche le singole inversioni perse e quelle aggiunte.

**Geo** applica il veto StopV3 di P4 quando G stima meno del 50% di probabilità di cambio della sincronizzazione. Se il movimento precedente si è chiuso, il settore lo aveva colto, ora inverte la previsione e il gruppo prima si oppone poi rientra, il veto mantiene il verso precedente. Altrimenti resta S.

| Area | Stabili / inversioni reali | Falsi S → Geo | Danni S → Geo | Esatte S → Geo | Perse / nuove | Accuratezza bilanciata S → Geo |
|---|---:|---:|---:|---:|---:|---:|
| TR | 852 / 584 | 325 → 282 | 148 → 76 | 146 → 124 | 51 / 29 | 59,89% → 60,17% |
| USA | 72 / 54 | 21 → 19 | 10 → 9 | 6 → 6 | 0 / 0 | 47,01% → 47,53% |
| EU | 74 / 60 | 29 → 24 | 18 → 12 | 16 → 16 | 4 / 4 | 56,25% → 56,41% |

Su TR i danni scendono di 72 e le correzioni aumentano di 29, da 177 a 206. Geo interviene 195 volte su 22 date. Tutte le 51 perdite derivano dal secondo segno della coppia. Tutte le 29 nuove inversioni derivano dalla correzione del primo segno. Tenendo identica la prima previsione di S si passa da 146 a 95 esatte. Il veto StopV3 da solo dà 278 falsi, 72 danni e 128 esatte.

| TR A2 · variazione rispetto a S | Punti percentuali | Banda simultanea 95% a 6 mesi |
|---|---:|---:|
| Falsi su coppie stabili | −5,05 | −13,96 a +3,85 |
| Danni su coppie stabili | −8,45 | −15,59 a −2,53 |
| Esatte su inversioni | −3,77 | −10,48 a +4,61 |
| Accuratezza bilanciata | +0,28 | −1,76 a +2,55 |

La riduzione dei danni ha il sostegno più forte. La riduzione dei falsi complessivi rimane incerta. Il calo osservato delle inversioni esatte su TR persiste togliendo a turno ciascun anno. Negli USA il dato puntuale soddisfa i vincoli ma si basa su appena sei inversioni colte e due falsi evitati. In EU il saldo invariato nasconde quattro perdite. Nessuna area supera l'insieme dei controlli.

[Risultati completi](summary.csv) · [Origine dei cambi](origins.csv) · [Bande e anni omessi](bands.csv) · [Anno per anno](annual.csv)

## 3 · Verifiche di robustezza

- **Campione.** Sui cataloghi interi le esatte scendono da 436 a 419 su TR, da 47 a 37 negli USA e da 90 a 85 in EU. I falsi scendono rispettivamente da 1.624 a 1.345, da 102 a 91 e da 151 a 139. Nei 90 panieri sovrapposti per area, Geo rispetta i vincoli puntuali inclusa la conservazione di ogni inversione già colta in 0 casi TR, 52 USA e 3 EU. Sono sottoinsiemi correlati. F7 offre solo cinque coppie TR.
- **Tempi ed esiti.** Su TR A2 con finestre disgiunte i falsi passano da 285 a 242 e le esatte da 135 a 113. Con esiti EQ17 a previsioni ferme si passa da 367 a 322 e da 188 a 169. Sulle 165 coppie con scambi regolari in entrambi i periodi, i falsi salgono da 26 a 31 e le esatte scendono da 23 a 13.
- **Copertura.** Le matrici richiedono 40 rendimenti scambiati su 40 recenti e almeno 18 su 20 in ciascuno dei cinque blocchi più lontani. La quota mediana della rosa è 68,3% TR, 100% USA e 85,3% EU. Scende sotto il 40% in otto date TR e cinque EU. Il minimo TR è 21 strumenti, appena l'1,75%. Nel [controllo successivo](COPERTURA.md) con almeno 18 su 20 in ogni blocco, senza interpolazione, la mediana TR sale al 72,5%. Cambia un allarme strutturale TR e restano 282 falsi e 124 esatte. La scarsa rappresentatività nelle date peggiori resta un limite.
- **Concentrazione.** Su TR la variante che inverte il criterio di veto dà 321 falsi e 150 esatte, senza perdite. In EU il veto basato sulla direzione dà 25 falsi e 20 esatte, senza perdite. Ciascuna modifica sei decisioni su due date. Annullando solo gli interventi del 4 marzo 2025 su TR o del 3 settembre 2024 in EU il rispettivo vantaggio scompare. In entrambi i casi le quattro esatte aggiunte correggono il primo segno. Nessuna scelta retrospettiva della regola.
- **Calendario.** Spostando circolarmente gli allarmi di Geo, 11 dei 33 spostamenti TR, 8 USA e 27 EU ottengono insieme falsi, danni e perdite non superiori ed esatte non inferiori al calendario osservato. È un controllo descrittivo a posteriori, senza uso previsionale o valore di test formale.

[Panieri](baskets.csv) · [Disgiunte](disjoint.csv) · [Regolarità](sensitivity.csv) · [Copertura](coverage.csv) · [Date omesse](omit.csv) · [Traslazioni](shifts.csv) · [Controlli successivi](CONTROLLO.md)

## 4 · Protocollo e replica

Per ciascuna area 55 rinnovi P01 da aprile 2022, di cui 21 di avvio e 34 di verifica da gennaio 2024 a ottobre 2026. A ogni apertura d si usano prezzi fino a d−1 e si addestra soltanto su casi la cui ventesima seduta è anteriore a d. Modello logistico ridge con penalità 0,20 e standardizzazione ricalcolata sullo storico concluso. Una riga per rinnovo e per bersaglio, 204 previsioni per modello nelle tre aree. Le migliaia di ETF non moltiplicano le osservazioni di regime. Test su storico già esplorato con dati rivisti, senza campione prospettico indipendente.

Bootstrap circolare appaiato sulle previsioni fissate, 10.000 repliche con blocchi di 3 e 6 mesi. Bande simultanee al 95% entro area e lunghezza per due confronti di Brier o quattro metriche del segno. Servivano un vantaggio robusto su entrambi i riferimenti per il regime e, per il segno, meno falsi e danni, nessuna perdita di inversioni né nel saldo né nei singoli eventi e perdita di accuratezza bilanciata inferiore a due punti. Le altre varianti sono esplorative.

Il [riscontro indipendente](audit.txt) ricalcola la geometria con decomposizione ai valori singolari e le probabilità con un secondo ottimizzatore. Lo scarto massimo delle probabilità è 1,25 × 10⁻⁸. [Previsioni del controllo di copertura](https://github.com/AM1975MA/Test/commit/e14c095bb54d5e6a96fcfeb3fa27cbb81b5c23b5). Nell'archivio privato Perseo_L04P5.zip estrarre tutti i file e dalla radice eseguire `bash p5/replica.sh` in una copia di lavoro. Ambiente della prova con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0, Bash e GNU sha256sum. La replica verifica input, previsioni e tabelle. Altre librerie numeriche possono modificare le ultime cifre. Le serie e le decisioni per strumento sono incluse solo nel pacchetto privato.

**Condizione per riaprire la prova.** Su nuove date verificare prima se si riesce ad anticipare il passaggio della maggioranza dei rialzi su TR oltre i due riferimenti. Solo in seguito valutare un filtro sul singolo ETF, mantenendo il vincolo di zero inversioni già colte perse.
