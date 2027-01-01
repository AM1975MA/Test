# G8 · Riconoscere quando conviene cambiare ETF

Perseo ETF · 1 gennaio 2027 · [Piano iniziale](PIANO.md) · [Regola di cambio](CAMBIO.md) · [G7](../g7/README.md) · [Criteri di promozione](../g3/PIANO.md)

**Risultato da conservare.** Su TR intero, rispetto a F13 Z, una regola selettiva di rinvio (RQ) migliora capitale finale e 22 mesi ordinari nelle 12 simulazioni di ritardo, quantità e costo. Conserva i 13 mesi eccezionali soltanto nel caso base. Le simulazioni condividono la stessa storia. La strategia resta in osservazione. Nessuna modifica operativa.

## Il confronto principale

10.000 € iniziali, dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Scenario c1, una seduta di ritardo, partecipazione massima 10%. Rendimenti composti dopo i costi simulati e prima delle imposte. Saldo a prezzi di apertura, comprese le quote residue. Lo stallo è il numero di sedute del triennio in cui il conto è sotto il massimo storico da almeno 63 sedute.

| Modello | Saldo € | Calo massimo | 2022–24 | 22 ordinari | 13 forti | Altri 69 | Stallo |
|---|---:|---:|---:|---:|---:|---:|---:|
| H | 68.600 | −25,13% | +144,02% | −7,79% | +810,65% | −24,67% | 398 |
| F13 Z | 96.850 | −23,80% | +145,90% | −5,25% | +803,19% | +7,23% | 319 |
| I150 | 109.090 | −23,23% | +142,21% | −4,65% | +788,37% | +22,80% | 290 |
| G6B | 114.529 | −23,19% | +151,51% | −4,54% | +818,22% | +24,73% | 298 |
| Attendere sempre | 79.125 | −24,65% | +129,94% | +0,84% | +612,17% | +11,10% | 434 |
| ML, forza e costi | 98.865 | −23,69% | +149,03% | +2,32% | +765,06% | +14,29% | 433 |
| G8, modello esteso con H | 93.012 | −23,75% | +135,67% | −4,34% | +764,45% | +7,60% | 390 |
| R, quattro previsioni favorevoli | 100.583 | −23,77% | +153,62% | +2,22% | +765,42% | +16,22% | 382 |
| **RQ, anche tre orizzonti concordi** | **103.457** | **−23,77%** | **+161,01%** | **+0,45%** | **+806,24%** | **+14,16%** | **317** |

[Conti storici](../g7/conti.csv) · [Confronti iniziali](conti.csv) · [R e U](robusto.csv) · [RQ e Q](orizzonti.csv) · [Singoli anni](anni_rq.csv)

I 13 forti sono i mesi identificati a posteriori dal rendimento almeno pari a +10% di H su TR c1. I 22 ordinari sono i mesi non forti da gennaio 2022 a novembre 2023 incluso. I 69 sono il complemento dei 13 sull’intera storia di 82 mesi. I periodi si sovrappongono. Si usa il medesimo calendario anche su USA ed EU.

RQ migliora i 22 di 5,70 punti e i 13 di 3,05 punti rispetto a Z in c1. Resta sotto H e G6B nei forti e sotto G6B per saldo. Sul 2022 passa da −5,66% a −0,87%, nel 2023 da +62,08% a +63,56%, nel 2024 da +60,82% a +60,98%. Lo stallo si riduce di due sole sedute. Il 2026 comprende dieci mesi.

## Che cosa si poteva sapere prima del cambio

1. **Origine di H.** Ricostruiti i quattro contributi dalle proposte di F04, dal segnale S11 e dai prezzi corretti F29 attraverso ET182 e i programmi W20, W28 e W29. Le tre varianti D e la variante NO_CLUSTER partono dallo stesso insieme in tutte le 106 formazioni TR, cassa compresa. Accade anche su 83 formazioni USA e 82 EU. Nelle metà TR vi sono 307 divergenze su 3.180. La concordanza grezza non distingue i cambi sul catalogo intero. Orientamento, pesi e uscite possono divergere. Nomi attivi e pesi coincidono con l’archivio F06 in 93 universi, con controlli a 36, 48 e 72 mesi sui tre interi. Restano ereditati gli ingressi a monte di F04 e le difese e modalità iniziali F06. Non è una ricostruzione integrale dalla nascita degli ETF. [Origine](origine.csv) · [Metà](origine_meta.csv).
2. **Decisione.** Per una sostituzione di nomi proposta da H nel piano Z si può tenere l’uscente già posseduto, senza incrementarlo, per cinque sedute al massimo. Si rientra prima se cambia la coppia. Restano in vigore cassa, indice, stop e limiti. Sono esclusi ingressi puri, cambi di solo peso e sostituzioni che coinvolgono il nome indice. La prova riguarda il momento della sostituzione, senza ricercare liberamente un altro ETF.
3. **Stima.** Per ogni evento si confrontano due percorsi con lo stesso passato fino a t+11. Il bersaglio è la differenza logaritmica di patrimonio in punti base dopo i costi. Per ogni previsione si utilizzano solo gli esiti con t+11 già trascorso. La regressione Ridge sceglie la penalità su previsioni precedenti con validazione temporale interna. Prima di 12 esempi e quattro validazioni si conserva Z. Per area e paniere le stime sono separate. Le 90 metà sono 15 coppie complementari per area, con date condivise. [Eventi](eventi.csv) · [Previsioni](previsioni.csv) · [Protocollo aggiuntivo](APPROFONDIMENTO.md).
4. **Regola RQ.** Si attende se le quattro previsioni ML sono favorevoli con uno e due giorni di ritardo e limiti del 10% e dell’1%, e se l’entrante è più debole su tutte e tre le finestre di 5, 21 e 63 intervalli completi, con dividendi. Per più scambi si usa la media dei differenziali. Altrimenti si esegue il piano. I 13 e i 22 mesi non entrano nelle stime. La condizione sui tre orizzonti è stata introdotta dopo l’esame di due decisioni del 2022. [Protocollo e falsificazioni](ORIZZONTI.md). La ricerca su [momentum veloce e lento](https://www.sciencedirect.com/science/article/pii/S0304405X23001034) e [costi di rotazione](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf) motiva i confronti. Nessuno dei due lavori valida questa regola sugli ETF TR.

## Che cosa può ingannare

- Su 93 proposte TR, 77 sono valutabili dopo il periodo iniziale. Confrontando i quattro scenari, 17 favoriscono sempre l’attesa, 22 sempre il cambio, 36 hanno indicazioni opposte e 2 includono pareggi senza inversione. Nei 22 ordinari le proporzioni sono 7, 7, 16 e 0. [Segni](segni.csv). Le [decisioni con informazione futura](diagnosi_futuro.csv) servono solo a misurare il problema e non sono strategie disponibili.
- RQ in c1 ha ragione su 6 degli 11 rinvii e 37 dei 66 cambi con un pareggio. Sono 43 risposte giuste contro 42 del cambio sistematico. In v2 indovina 8 rinvii su 11 ma perde in media 20,54 pb per rinvio isolato. Le dimensioni di perdite e guadagni contano più della frequenza di successo. I rendimenti locali a 11 sedute non si sommano ai risultati dei conti concatenati. [Esiti locali](segnale.csv).
- Con la regola precedente R, omettere il rinvio del 4 aprile 2022 porta i 22 da +2,22% a −2,11%. Omettere invece il 4 luglio riporta i 13 a +806,07% e lo stallo a 290. RQ conserva il primo e non attua il secondo. Disabilitando i rinvii in entrambe le date, a previsioni invariate, RQ c1 produce −4,12% nei 22 e +803,49% nei 13. Con interventi solo dal 2023, −4,47% e +803,02%. Gli esiti maturi restano nel successivo addestramento. [Rimozioni singole](incidenza.csv) · [Prove temporali](falsificazioni.csv).
- Nelle 30 metà TR c1 solo 4 migliorano il saldo, 10 i mesi ordinari e 1 contemporaneamente saldo, ordinari e stallo senza perdere i forti. Nessuna coppia intera soddisfa tutti e quattro. In c2 sono 8 i saldi migliori. Su USA intero c1 il saldo passa da 101.528 a 102.869 USD con un solo rinvio, su EU da 25.424 a 25.317 € con due. [Dettaglio](orizzonti_meta.csv).
- La media mensile logaritmica RQ meno Z in c1 è +8,05 pb. Banda simultanea esplorativa al 95% da −11,50 a +27,60 pb. Usati 4.999 ricampionamenti circolari di blocchi di sei mesi con sensibilità a tre e dodici. Correzione interna per ciascuna famiglia di prove, non per l’intero programma Perseo né per la scelta successiva della regola. Senza i tre migliori mesi differenziali nei 22, il vantaggio si riduce a +0,01 punti in c1 e diventa −0,28 in c2. [Bande](orizzonti_bande.csv).

## Liquidità su Trade Republic

| Ritardo e limite | Saldo Z → RQ | 22 Z → RQ | 13 Z → RQ | Stallo Z → RQ |
|---|---:|---:|---:|---:|
| 1 seduta, 10% | 96.850 → 103.457 € | −5,25 → +0,45% | +803,19 → +806,24% | 319 → 317 |
| 2 sedute, 10% | 76.884 → 80.741 € | +0,04 → +5,74% | +595,15 → +593,14% | 355 → 355 |
| 1 seduta, 1% | 60.372 → 61.109 € | −6,17 → −4,10% | +560,61 → +555,26% | 360 → 357 |
| 2 sedute, 1% | 46.277 → 46.724 € | −3,42 → −0,92% | +397,00 → +393,44% | 367 → 364 |

Si applicano 1 unità monetaria fissa più 15 pb per lato, con scarto sugli stop di 10 pb. In s1 e s2, al limite dell’1%, 1 più 30 pb e 50 pb sugli stop. Partecipazione massima rispetto al minore fra la mediana delle 20 sedute precedenti e il volume finale del giorno. Il volume finale non è conoscibile all’apertura. Serve a limitare le quantità simulate e non entra nella previsione del giorno. Il [controllo a cinque limiti](capienza_rq.csv) include anche 3%, 0,3% e 0,1% a costi normali. Le 12 combinazioni distinte sono queste dieci e i due stress, senza contare due volte i casi già calcolati.

Per H, 948 eseguiti simulati su 95 ISIN trovano riscontro nelle barre giornaliere e nell’anagrafe. Per RQ c1, 1.086 su 94 ISIN. In 546 delle 1.081 combinazioni strumento-seduta RQ supera la soglia diagnostica dell’1% del volume o della mediana. Sul controvalore il 54,17% supera già l’1% della mediana nota, un ulteriore 6,93% supera la soglia solo rispetto al volume finale. Il 61,10% indica quanta parte del controvalore richiede verifica. Non è una stima della quota ineseguibile. In 7 su 82 finestre di uscita indipendenti di cinque aperture rimangono quote al limite 10%, in 34 all’1%. [H e Z](sede.csv) · [RQ](liquidita_rq.csv) · [Costi e volumi](volumi_c1.csv).

Il broker descrive [modalità di instradamento diverse](https://support.traderepublic.com/it-it/925) e il carattere indicativo del [prezzo per un ordine di mercato](https://support.traderepublic.com/it-it/901). Le condizioni correnti non ricostruiscono quelle storiche. Una [misura di liquidità Xetra](https://cashmarket.deutsche-boerse.com/cash-en/trading/etfs-etps/xetra-liquidity-measure-etfs) non sostituisce le quotazioni sulla sede pertinente. Mancano denaro e lettera con ora e quantità, profondità e conferme di esecuzione. Nessuna esecuzione storica verificata sul broker. Il fascicolo privato contiene i tracciati TR_RQ_requisiti_c1.csv e TR_RQ_requisiti_c2.csv, con campi mancanti vuoti. Nessun ordine reale.

## Decisione e riproducibilità

**Mantenere Z come riferimento.** RQ è una pista per un controllo futuro a parametri bloccati. Mancano +10 punti nei 22, 40 sedute di stallo in meno, conservazione dei 13 in entrambi i ritardi, diffusione sulle metà, banda positiva e riscontri di esecuzione. Non cambiare i parametri sui medesimi episodi. Sulle nuove date complete confrontare la perdita economica evitata con il costo di mancare rialzi, includendo i rinvii che non cambiano l’eseguito.

Per la replica da dati congelati estrarre dal fascicolo privato g8/, i quattro file g8priv/w2*.py e le risposte g8priv/tc/out*.json e g8priv/tcrq/out*.json in una cartella pulita. Eseguire `bash g8/run.sh /percorso/archivi` con i [16 archivi](ingressi.sha256), Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, matplotlib 3.10.8, g++ con C++17, unzip e sha256sum. I [programmi storici](storici.sha256) seguono la [revisione di partenza](https://github.com/AM1975MA/Test/tree/859880d725926aef456109dbd4dfa88b5ea0be95/research/perseo_20261124/et). Gli [archivi supplementari](supplementari.sha256) servono alla ricognizione. Gli archivi di mercato restano privati e separati.

Eseguite le fasi sullo spazio già preparato con G7. Verificati 189 archivi intermedi della base, [216 curve](collaudo.csv), [30 tabelle](tabelle.sha256) e [impronte dei percorsi privati](percorsi.sha256). Lo script completo di estrazione non è stato rilanciato da zero. TradingCalc su sole serie anonime di rendimenti giornalieri simulati ha riconciliato rendimento geometrico a 252 sedute, volatilità, Sharpe e massimo calo per [12 conti G8](controllo_tc.csv) e [12 RQ](controllo_rq.csv), errore assoluto massimo inferiore a 3 × 10⁻¹⁵. Lo script ricontrolla localmente le risposte archiviate. Il controllo riguarda il calcolo delle statistiche.
