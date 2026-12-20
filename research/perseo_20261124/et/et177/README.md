# ET177 A–G · La perdita dei due ETF persiste fino al rinnovo?

20 dicembre 2026 · Chat ETF dopo ET176 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/321ce52e340bee5feccc9c5d32bfa4f37aeaff1f/docs/perseo/esperimenti/2026-12-20_ET177ABCDE_v1.md) · [Previsioni](https://github.com/AM1975MA/Test/commit/323eebc841b1906d343434937f2c9856eee9c2ea) · [Soglia relativa F](https://github.com/AM1975MA/Test/commit/5ef7dd42bf779ea5c4235929bb162e4f46873cf4) · [Scelte F](https://github.com/AM1975MA/Test/commit/0b1a4ba8454776e0395aa9ad5299b39a5afc0631) · [Conti A–F](https://github.com/AM1975MA/Test/commit/be344c86dfd93a0fc967cbfd761740f93b59aa4c) · [Diagnosi G](https://github.com/AM1975MA/Test/commit/2eab14cbc1b12d2d481f95479cc8ac67fdee8454) · [Esito G](https://github.com/AM1975MA/Test/commit/5959e02b387dc4af407e34ea66bc64a9135349d8)

**Conservare UNICA.** Le modifiche non soddisfano i criteri economici. Le prove sul potere predittivo restano inconclusive. Le cinque azioni della combinazione sono troppo poche per generalizzare. Nessuna promozione o operazione. E14 resta candidata. L03 su piani nuovi resta separato.

## 1. Recupero, debolezza di un solo ETF o perdita di entrambi

Il rinnovo è l'apertura del piano nativo successivo, anche se i fondi non cambiano. Dal 2024 i nove rinnovi supplementari TR sono inclusi. A differenza del recupero del saldo in AD05, si misura il rendimento futuro dall'apertura eseguibile. Delle 479 origini di ET176, 14 non hanno le informazioni iniziali sufficienti, 10 mancano del rinnovo finale e una non consente di misurare gli esiti di entrambi. Restano 454 coppie per l'analisi previsionale. Nessuna cancellazione retrospettiva dal conto.

Fra i 98 allarmi simultanei B ci sono 96 rinnovi osservati e 95 con dati di entrambi gli strumenti. Per definire persistente una perdita richiediamo che il rendimento semplice al rinnovo sia peggiore del costo stimato di uscita e rientro e che almeno metà delle aperture valide successive resti sotto l'apertura di decisione. Prezzo e volume positivi agli estremi e ad almeno l'80% delle aperture successive.

| Allarmi B | Validi | Nessun ETF persistente | Uno | Entrambi | Taglio utile se persistono entrambi |
|---|---:|---:|---:|---:|---:|
| USA | 32 | 15 | 10 | 7 | 6 / 7 |
| EU | 32 | 24 | 6 | 2 | 2 / 2 |
| TR | 31 | 19 | 9 | 3 | 3 / 3 |
| Totale descrittivo | 95 | 58 | 25 | 12 | 11 / 12 |

Il risultato retrospettivo non è un segnale eseguibile. I 12 casi appartengono a nove piani. Il taglio isolato migliora il capitale finale in 11 casi, contro 15 su 25 con un solo ETF persistente e 7 su 58 con nessuno. In 47 dei 58 casi entrambi i fondi terminano in positivo. Il modello non segnala in anticipo il taglio congiunto in alcuno dei dodici casi utili a studiare la doppia perdita. [Classi](byclass.csv) · [Segnalazioni](capture.csv).

Sui 96 allarmi con rinnovo effettivo, UNICA guadagna in 64 casi entro cinque sedute o al rinnovo se precedente. In 52 l'utile persiste fino al rinnovo e in 12 svanisce. Dieci perdite diventano guadagni, per 62 finestre finali positive. Il taglio isolato migliora il confronto all'apertura del rinnovo in 33 casi e il saldo a fine conto in 34. Cambia segno TR 26 maggio 2025. Sui soli 69 primi allarmi per piano con durata completa il saldo migliora in 22 casi. Le 98 diramazioni simulano ciascuna un intervento su UNICA, non sono additive. Due TR senza rinnovo sono solo valutate a fine serie. [Recuperi](recoveries.csv).

## 2. Che cosa sappiamo prevedere prima della vendita?

Dal 2020 il campione cresce ogni trimestre per area e usa solo piani già conclusi. La stima distingue nessuno, primo, secondo ed entrambi. Il segnale richiede deterioramento già visibile, probabilità individuale di persistenza sopra il 50% e perdita prevista oltre il costo per dimezzare la singola quota. La soglia è 30 pb più due ticket da 1 divisi per la metà della quota teorica sul patrimonio base noto. L'ETF passa per metà in liquidità. Le difese native e il simulatore determinano gli ordini e gli attriti effettivi. Il primo segnale accettato è valido fino al prossimo rinnovo. Dettagli in [PIANO.md](PIANO.md).

| Area | Origini valutate | Brier a 4 classi | Frequenze storiche | Riduzione MSE rendimenti¹ | Parte comune¹ | Scarto¹ |
|---|---:|---:|---:|---:|---:|---:|
| USA | 153 | 0,6719 | 0,6690 | +0,90% | −1,28% | +4,07% |
| EU | 149 | 0,6544 | 0,6456 | +4,22% | +6,83% | −1,97% |
| TR | 152 | 0,6683 | 0,6535 | +5,45% | +7,97% | −3,94% |

Brier minore è preferibile. ¹ Riduzione dell'errore quadratico medio contro la media storica simmetrica, pesando prima le osservazioni dentro ogni mese e poi i mesi locali. Nella diagnosi G la parte comune è la semisomma dei rendimenti, lo scarto è la semidifferenza. Le riduzioni percentuali hanno denominatori diversi. I segni delle parti sono confermati usando soltanto la prima origine di ciascun piano. Nessun limite inferiore simultaneo positivo. La qualità media della previsione dei rendimenti resta un'ipotesi. La classificazione della persistenza non batte le frequenze storiche. [Misure](scores.csv) · [Incertezza](predictive_bands.csv) · [Scomposizione](split.csv) · [Bande G](split_bands.csv).

Sui 37 ETF indicati da D nelle prime 35 decisioni, soltanto 11 perdono più del costo nominale. Le attese medie degli ETF da ridurre erano −1,00 / −0,72 / −1,70% e gli esiti medi +1,90 / +1,26 / +1,86%. Questa diagnosi successiva distingue l'accuratezza media da quella condizionata alla vendita. [Soglia economica](sell.csv).

## 3. Confronto delle riduzioni e del CAGR

D2 dal 2020. Crescita annua composta sull'intervallo 2 gennaio 2024–2 novembre 2026, 34 mesi di sviluppo, anno di 365,2425 giorni. Conta il patrimonio dopo gli attriti simulati e prima delle imposte. Conti separati in USD per USA e in EUR per EU e TR.

| Variante | USA | EU | TR |
|---|---:|---:|---:|
| UNICA | 67,57% | 28,08% | 65,43% |
| B · ET176, due ETF fino a cinque sedute | 63,48% | 21,36% | 57,83% |
| H · primo allarme fino al rinnovo | 63,00% | 18,69% | 49,18% |
| S · un ETF segnalato | 67,66% | 28,08% | 62,15% |
| P · entrambi segnalati | 67,57% | 28,08% | 65,28% |
| J · prima scelta fra S e P | 67,66% | 28,08% | 62,15% |
| D · debolezza e perdita attesa oltre i costi | 63,29% | 26,87% | 62,49% |
| R · D con rischio superiore alla frequenza storica | 63,10% | 26,87% | 62,49% |
| F7 | 61,51% | 27,55% | 63,46% |

J cambia i pesi 1 / 0 / 4 volte. È identica a S perché l'unico allarme P arriva il 17 aprile 2024 sul piano TR già modificato il 10 aprile. Il +0,09 USA dipende dall'unica seduta del 1° maggio 2026. Togliendo la decisione TR del 4 novembre 2024, il −3,28 diventa +0,70 punti. L'episodio resta incluso. H migliora il calo massimo di 7,67 / 0,19 / 9,65 punti e perde 4,58 / 9,38 / 16,25 punti di CAGR. Valori prima degli arrotondamenti. [Conti](accounts.csv) · [Risultati relativi](gains.csv) · [Attività](activity.csv) · [Omissioni](omissions.csv) · [Anni](years.csv).

Il controllo R è stato fissato dopo aver osservato la rarità dei segnali J e prima dei nuovi esiti. Muove 14 / 9 / 10 piani e differisce da D solo su tre piani USA. G è una diagnosi formulata dopo A–F. Non vi è stata ricerca di soglie per mercato. Le condizioni di candidatura documentate in [decision.csv](decision.csv) falliscono per tutte le regole selettive. Nessuna combinazione sostituisce UNICA.

## Verifiche e limiti

- 108 conti, 23.946 eseguiti simulati dal 2024, 149 omissioni, 98 tagli isolati. Base 15 pb per lato più 1 per ordine, stress a 30 pb, ritardo una seduta e congiunto più 10 pb sugli stop. J su TR perde 3,01 / 3,35 / 3,07 punti negli stress. Nessun miglioramento comune. [Attività simulate senza prezzi](events.csv.gz) · [Controlli](checks.csv) · [Parità giornaliera ed eseguiti contro ET176](parity176.csv).
- 36 stime trimestrali. 30 prove sui prefissi troncati e sulle barre future sostituite. Due tagli precedono la prima origine USA e TR in ciascuna modalità. Le verifiche riguardano il nuovo calcolo, subordinato agli input F29 e alle rettifiche D2. Non certificano disponibilità originaria di ciascuna barra, composizione o distribuzione. Le aperture mancanti su posizioni detenute nella base UNICA restano 0 / 1 / 2. [Formazione](training.csv) · [Prefissi](prefix.csv).
- 12.000 bootstrap sincronizzati a blocchi circolari di 6 mesi, sensibilità 3 e 12, seme 20261212. Massimo standardizzato al 95% per famiglia. Mesi comuni 33 predittivi, 29 alle sole prime origini, 34 contabili. Sugli allarmi congiunti solo nove mesi comuni, lettura descrittiva. Nessun vantaggio simultaneo su UNICA. Le differenze di log rendimento annualizzato sono distinte dai punti di CAGR. Le bande non correggono tutte le esplorazioni di Perseo. [Bande economiche](intervals.csv) · [Concentrazione](robust.csv).
- La revisione indipendente locale ha confermato segnali, orizzonti, pesi, costi e controlli A–F. Il coordinatore ha verificato il deposito e la cronologia dei commit separatamente. La diagnosi G è successiva. Lo storico non costituisce conferma prospettica.
- Condizione di riesame per la ricerca sui rendimenti. Separare errori comuni e relativi sulle sole occasioni di intervento e verificare su piani nuovi un bersaglio economico che consideri gli stop già attivi. Non promuovere gli episodi osservati come regole.

## Replica riservata

Estrarre Perseo_ET177.zip. Dalla radice eseguire `python et177/replica.py`, poi `python et177/report.py` e `python et177/validate_report.py`. Ambiente Python 3.12.16 con pandas 2.2.3, NumPy 2.3.5, SciPy 1.17.0, lxml e dipendenze del motore Q. Usare processi separati come nello script perché il motore F29 ha un proprio modulo common. I 10 input e i 6 file di controllo ET176 sono elencati in [inputs.sha256](inputs.sha256) e [controls.sha256](controls.sha256). Ripristinarli dai percorsi omonimi del pacchetto, incluso l'archivio Q del 13 dicembre. Le decisioni iniziali e il controllo F sono verificati prima del conto. [64 risultati](outputs.sha256) e [diagnosi G](outputsG.sha256) replicati in una cartella separata. Il rapporto interattivo, le quotazioni, i risultati per singolo strumento e gli eseguiti dettagliati rimangono nel pacchetto privato.
