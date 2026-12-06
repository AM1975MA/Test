# Perseo · Quando accettare lo sfidante del combinato

**7 dicembre 2026.** Il combinato batte U109 su Trade Republic perché le sostituzioni vincenti sono più frequenti e rendono di più. Tre scelte già indicate da DIREZIONE spiegano l'intero vantaggio economico rispetto a U109. Sui tre panieri nessuna delle due condizioni fissate prima dell'analisi supera i criteri di adozione. U109 resta il riferimento.

[Protocollo registrato prima dei risultati](https://github.com/AM1975MA/Test/commit/cf66c79ede96e4d664988ffbcd94b2085cc01f83) · [Decisioni e intervalli tra piani](risultati/piani.csv) · [Tutti gli scenari](risultati/scenari.csv)

## Quanto valeva sostituire il titolare?

Per ogni sostituzione del combinato abbiamo acquistato idealmente lo sfidante e confrontato i rendimenti lordi dei due ETF dall'apertura del piano all'apertura del piano locale successivo. Ogni scelta pesa una volta. Nel conto effettivo l'esposizione dipende anche dalla quota, dagli stop, dalla riserva e dalle operazioni precedenti.

| Paniere | Sfidante migliore del titolare | Vantaggio medio lordo per sostituzione | Media quando vince | Media quando perde | Δ CAGR netto del conto vs U109 |
|---|---:|---:|---:|---:|---:|
| USA | 15/41 | −3,72 pp | +8,45 pp | −10,75 pp | −2,28 pp |
| Europa | 19/40 | −0,85 pp | +4,59 pp | −5,78 pp | −2,56 pp |
| Trade Republic | 28/50 | +1,72 pp | +10,12 pp | −8,98 pp | +3,69 pp |

Negli USA il combinato propone da solo quattro sostituzioni che DIREZIONE avrebbe evitato. Una sola batte il titolare, con uno spread medio di −12,31 punti sulle quattro. Il passaggio da EDV a DBO nel novembre 2023 costa 18,86 punti lordi sulla gamba, quello da XLK a BNO nel maggio 2026 ne costa 31,33. In Europa, nelle nove occasioni in cui i due modelli cambiano entrambi il titolare ma scelgono strumenti diversi, la scelta del combinato batte il titolare solo due volte. Lo spread medio è −2,93 punti. I contributi europei più negativi all'intero differenziale di conto per singolo ETF provengono da EXV3.DE (tecnologia) e EXV9.DE (viaggi e tempo libero).

Il combinato aumenta gli ordini da 618 a 693 negli USA, da 446 a 485 in Europa e da 623 a 695 su TR. L'attribuzione additiva agli ordini, alle esposizioni e ai costi ricostruisce il differenziale di log-crescita su tutto il periodo. Moltiplicato per 100, il contributo dei costi è −2,30 negli USA, −2,05 in Europa e −4,16 su TR. Prima di quel contributo i rispettivi differenziali sono −8,57, −12,68 e +23,94. Il segno nei tre conti si spiega già con le esposizioni. Questa scomposizione valorizza le operazioni effettive e ripartisce il log-rendimento giornaliero in proporzione al P&L di ciascuna voce. Un replay a commissioni nulle potrebbe produrre un percorso diverso.

[Spread per scelta](risultati/cambi.csv) · [Attribuzione per ETF e costi](risultati/attribuzione_etf.csv) · [Attribuzione per tipo di decisione](risultati/attribuzione_scelte.csv)

## Le tre scelte decisive su Trade Republic

Dai tre migliori mesi del conto rispetto a U109 abbiamo individuato i piani che vi hanno contribuito maggiormente. In un replay separato abbiamo mantenuto il titolare U109 soltanto in quelle date, ricalcolando ordini, costi e patrimonio per tutto il periodo.

| Piano locale | Titolare → sfidante | Spread lordo fino al piano successivo | CAGR del combinato annullando solo questa scelta |
|---|---|---:|---:|
| 9 febbraio 2023 | iShares MSCI South Africa → Amundi MSCI Turkey | +26,62 pp | 27,32% |
| 2 ottobre 2024 | SPDR US Technology → VanEck Crypto and Blockchain Innovators | +16,66 pp | 27,76% |
| 4 novembre 2024 | SPDR US Technology → WisdomTree Blockchain | +32,20 pp | 28,12% |

**Annullando tutte e tre le scelte, il CAGR scende dal 29,26% al 24,76%, contro il 25,57% di U109.** Il massimo drawdown del combinato resta al −27,29%. Tutte e tre erano state indicate anche da DIREZIONE. Il differenziale rispetto a U109 è quindi concentrato in scelte condivise. Il filtro di forza a 63 sedute ne avrebbe conservata una su tre. Le date sono selezionate a posteriori per l'attribuzione. In una verifica distinta, omettere per entrambi i conti gli interi mesi di febbraio 2023, ottobre 2024 e novembre 2024 porta il differenziale a −0,61 punti di CAGR.

[Replay delle tre sostituzioni](risultati/controfattuale_TR.csv) · [Sensibilità ai mesi migliori](risultati/concentrazione.csv)

## Cosa aggiungono le nuove variabili rispetto a DIREZIONE?

DIREZIONE ottiene CAGR del 40,18%, 16,37% e 23,38% rispettivamente. Il combinato migliora su questa politica in tutti e tre i mercati. Per isolare il meccanismo abbiamo ricalcolato tutti gli otto conti ottenuti abilitando le tre modalità di disaccordo. La media del contributo marginale sui sei ordini possibili di abilitazione (valore di Shapley) ripartisce le interazioni e ricostruisce il differenziale finale.

| Modifica rispetto a DIREZIONE | USA | Europa | TR |
|---|---:|---:|---:|
| Mantiene il titolare quando DIREZIONE vorrebbe cambiare | +3,70 | +7,55 | +17,66 |
| Cambia quando DIREZIONE manterrebbe il titolare | −14,59 | −4,98 | +5,60 |
| Sceglie un altro sfidante quando entrambi cambiano | +20,91 | +2,83 | +8,54 |

Unità: 100 × differenza di log-crescita cumulata, 2020–2026. L'uso più uniforme del combinato è il veto. Abilitando solo il veto rispetto a DIREZIONE si ottengono CAGR di **40,95%, 17,66% e 26,86%**. I primi due restano inferiori a U109. Questa scomposizione serve a spiegare gli esiti dopo averli osservati.

[Otto conti USA](risultati/conti_attribuzione_USA.csv) · [Europa](risultati/conti_attribuzione_EU.csv) · [Trade Republic](risultati/conti_attribuzione_TR.csv)

## Condizioni disponibili prima dell'apertura

La forza richiede che nelle 63 sedute locali fino alla chiusura nota lo sfidante abbia reso più del titolare. L'accordo richiede che DIREZIONE e COMBINATO indichino proprio lo stesso sostituto. In assenza della condizione si conserva la scelta U109. Entrambe le regole sono fisse, senza ottimizzazione per paniere.

| CAGR netto, 2 gennaio 2020 – 2 novembre 2026 | USA | Europa | TR |
|---|---:|---:|---:|
| U109 | 44,53% | 19,85% | 25,57% |
| Combinato sempre abilitato | 42,25% | 17,29% | 29,26% |
| Combinato con forza a 63 sedute | 42,01% | 17,46% | 28,15% |
| DIREZIONE con la stessa forza a 63 sedute | 41,70% | 17,77% | 22,82% |
| Accordo sullo stesso ETF | 44,00% | 20,18% | 27,77% |

L'accordo riduce i cambi a 28, 26 e 33 e porta i massimi drawdown a −24,93%, −27,12% e −25,96%. In Europa il suo piccolo vantaggio su U109 (+0,33 punti di CAGR) diventa −0,36 escludendo il 2025. Su TR i +2,20 punti del caso base si riducono a +1,49 con costi doppi, +1,38 con una seduta di ritardo e +0,54 senza il 2025. Negli USA resta sotto U109 anche nel caso base. La forza a 63 sedute migliora su U109 soltanto su TR.

Tutti i 15 intervalli simultanei al 95% includono zero. Per l'accordo contro U109 i differenziali medi mensili in punti di log-rendimento sono −0,030 [−0,419; +0,359] negli USA, +0,023 [−0,401; +0,448] in Europa e +0,145 [−0,642; +0,931] su TR. La soglia economica richiedeva almeno due punti di CAGR in ciascun mercato. Nessuna delle due condizioni la raggiunge sui tre mercati.

[Confronti e intervalli](risultati/intervalli_15.csv) · [Costi, ritardo e sottoperiodi](risultati/periodi.csv)

## Validazione e riproduzione

- Stessi 82 intervalli mensili e identiche regole di esecuzione del genitore. Il modello emette le prime scelte nel 2022. Negli 82 mesi sono compresi quelli iniziali in cui si segue U109. I prezzi sono quelli rettificati dell'archivio di progetto. Il catalogo TR ha ammissibilità storica ricostruita. Costi di 15 o 30 pb per lato più un'unità per ordine, prima delle imposte. I test su tre panieri sono dipendenti, in particolare TR ed Europa.
- Bootstrap circolare di 12.000 repliche con blocchi di sei mesi comuni ai tre conti e correzione simultanea su 15 differenze di log-rendimento mensile netto. L'incertezza si riferisce a questo esperimento retrospettivo. Gli intervalli di attribuzione tra piani possono comprendere gli effetti di scelte precedenti, anche quando il piano corrente conserva il titolare.
- Identici segnali con gli input troncati al 14 giugno 2024. Verificati ordini e NAV per i 27 abbinamenti fra tre regole, tre scenari e tre conti. Massimo scarto di NAV sul prefisso inferiore a 0,000000001 unità monetarie. L'attribuzione per strumento, fill degli stop e commissioni riconcilia ogni variazione giornaliera di patrimonio dei nove conti originali con uno scarto inferiore alla stessa tolleranza.
- Sorgenti e versioni ereditati dal [test genitore](../spettro_momenti/). Gli archivi input_USA.zip, input_EU.zip e input_TR.zip conservano gli intermedi del genitore consumati in questa verifica. Estrarli nella radice di ricerca contenente spettro_momenti. Gli stati e i prezzi rettificati U110 si preparano con il [protocollo del genitore economico](../econofisica/README.md). [Impronte input](FONTI.sha256).
- Con Python 3.12, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0, impostare PERSEO_WORK agli stati di replay, INPUT_PERSEO ai cinque archivi nativi e lanciare [riproduci.sh](riproduci.sh). Se i moduli U109 si trovano in una radice separata, impostare PERSEO_PROJECT a quella radice. I risultati contengono segnali, NAV e ordini per regola, mercato e scenario.
