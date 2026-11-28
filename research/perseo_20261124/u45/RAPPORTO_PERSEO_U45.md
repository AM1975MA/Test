# Perseo U45 · Il veto U44 alla prova sui tre panieri

28 novembre 2026

**U44 non supera la validazione come metodo comune.** Con la stessa regola addestrata separatamente nei tre mercati, il CAGR sale su USA, Europa e Trade Republic, ma il massimo drawdown migliora soltanto negli USA. L'addestramento congiunto sui tre panieri riduce il CAGR in tutti e tre. Per la ricerca successiva U38 resta il riferimento comune.

## Confronto omogeneo con U38

Periodo dal 1º settembre 2022 al 1º luglio 2026, con stop, rientri e regole contabili U38. I risultati principali includono 15 punti base per lato più un'unità monetaria per ordine. Il catalogo Trade Republic è quello originale da 1.846 strumenti negoziabili. L'attivazione locale avviene il 1º giugno 2022 negli USA e il 1º settembre 2022 in Europa e su Trade Republic. Tutti i conti sono confrontati dalla seconda data.

| Paniere | CAGR U38 | CAGR veto locale | Δ CAGR | MaxDD U38 | MaxDD veto locale | Δ MaxDD |
|---|---:|---:|---:|---:|---:|---:|
| USA | 56,89% | 62,61% | +5,72 pp | −26,49% | −20,33% | +6,15 pp |
| Europa | 38,78% | 40,55% | +1,77 pp | −25,42% | −25,64% | −0,22 pp |
| Trade Republic | 54,07% | 54,27% | +0,19 pp | −26,58% | −26,95% | −0,36 pp |

Le differenze sono calcolate prima di arrotondare. Una differenza positiva nel MaxDD indica una riduzione del drawdown. A 30 punti base il quadro rimane lo stesso. Sul Trade Republic il guadagno di CAGR scende a +0,05 pp, con MaxDD peggiore di 0,36 pp. Aggiungendo una seduta di ritardo alle decisioni già fissate, l'Europa conserva +1,36 pp di CAGR ma perde 1,35 pp di MaxDD. Anche nello stress congiunto U44 il MaxDD migliora soltanto negli USA.

## Trasferibilità del modello

| Addestramento con le stesse soglie U44 | Δ CAGR USA | Δ MaxDD USA | Δ CAGR Europa | Δ MaxDD Europa | Δ CAGR TR | Δ MaxDD TR |
|---|---:|---:|---:|---:|---:|---:|
| Locale per ciascun paniere | +5,72 | +6,15 | +1,77 | −0,22 | +0,19 | −0,36 |
| Condiviso sui tre panieri | −2,94 | −0,16 | −1,20 | +0,70 | −4,89 | −0,01 |
| Solo sugli altri due panieri | +0,86 | −0,15 | −2,52 | −0,01 | −2,69 | +0,20 |

Differenze da U38 in punti percentuali a 15 punti base per lato. Ogni addestramento condiviso attribuisce lo stesso peso a ogni mese e ripartisce quel peso tra gli eventi del mese. Tutte le etichette usate nel fit sono mature prima della decisione. La soglia di utilità prevista è 20 punti base, con probabilità di danno grave inferiore al 35%. La sostituzione richiede inoltre una probabilità almeno del 55% che la seconda proposta sia debole.

Il riferimento mensile è U38. Il veto può confermare il secondo ETF proposto, mantenere per cinque sedute un ETF già detenuto oppure sostituire il secondo ETF per il ciclo mensile. In Europa e su Trade Republic ho preso gli sfidanti dalla graduatoria locale U19, con data strettamente precedente all'apertura. La proposta rimane quella U38, che può includere un proxy o un ripiego. L'opportunità di intervento è stata valutabile su 45 delle 46 date per gli USA, 36 per l'Europa e 39 per Trade Republic. I test continui comprendono anche i mesi in cui la regola lascia operare U38.

## Origine del vantaggio negli USA

| Paniere | Sostituzioni | Mantenimenti | Interventi peggiori di U38 sui rami appaiati | AUC del filtro locale | Brier filtro / frequenza storica |
|---|---:|---:|---:|---:|---:|
| USA | 3 | 12 | 6 su 15 | 0,496 | 0,250 / 0,228 |
| Europa | 11 | 0 | 4 su 11 | 0,558 | 0,260 / 0,247 |
| Trade Republic | 1 | 17 | 10 su 18 | 0,509 | 0,271 / 0,243 |

Il Brier è peggiore della frequenza storica in tutti e tre i panieri. Il filtro condiviso ha AUC di 0,669 in Europa e 0,655 su Trade Republic, ma il conto che lo usa perde CAGR in entrambi. La capacità di distinguere una proposta debole va quindi verificata insieme alla qualità del sostituto e al valore monetario dell'intervento.

Negli USA le sostituzioni scelte battono tutte le 12 estrazioni casuali sulle stesse date, con i mantenimenti previsti dal veto. In Europa ne battono 5 su 12. Su Trade Republic si osservano 8 esiti inferiori e 4 pareggi, a fronte di una sola sostituzione effettiva. Sullo stato appaiato U38 quella sostituzione vale da sola +6,74 punti di log rendimento di conto al termine del ciclo, contro −6,27 punti complessivi dei 17 mantenimenti. La migliore sostituzione negli USA è EWZ a marzo 2025, +8,20 punti di log rendimento. URA a febbraio 2026 vale −6,16 punti. Questi valori misurano i rami sullo stesso stato del conto. Il CAGR deriva invece dai conti continui, in cui ogni intervento può influenzare le posizioni successive.

Come diagnosi ex post, ho rigiocato ciascun conto lasciando agire U38 nella sola data della migliore sostituzione locale. Negli USA il guadagno di CAGR scende da +5,72 a +2,34 pp e il vantaggio di MaxDD si azzera di fatto. In Europa resta +0,64 pp di CAGR con MaxDD peggiore di 0,23 pp. Su Trade Republic il Δ CAGR passa da +0,19 a −2,52 pp. Il vantaggio osservato dipende quindi in misura rilevante da pochi episodi.

Il controllo europeo con il solo filtro economico, senza il filtro di debolezza del secondo ETF, guadagna +2,97 pp di CAGR e +0,71 pp di MaxDD. La stessa regola perde 8,32 pp di CAGR negli USA e 4,12 pp su Trade Republic. La sostituzione sistematica con il primo sfidante ammissibile e il mantenimento sistematico a cinque sedute riducono il CAGR in tutti i panieri.

## Limite di validazione e criterio per i prossimi test

I prezzi del catalogo originale Trade Republic permettono il confronto comune fino all'apertura del 1º luglio 2026. Questi dati erano già disponibili durante lo sviluppo della famiglia Perseo. La simulazione è causale nell'ordine dell'informazione, mentre la conferma prospettica su tutti e tre i panieri resta da ottenere. I 1.684 rami appaiati servono a valutare le azioni. L'incertezza del conto è stimata per blocchi sincronizzati di sei mesi, così lo stesso periodo di mercato riceve lo stesso trattamento nelle tre serie. Gli intervalli empirici al 95% del vantaggio annualizzato in log rendimento del veto locale attraversano zero in ciascun paniere. L'intervallo per la media dei tre panieri va da −1,59 a +5,34 punti.

La base U38 è stata verificata contro i risultati archiviati per ciascuna delle 12 combinazioni paniere e scenario di esecuzione, e sulla sequenza giornaliera nello scenario principale. Per le simulazioni con intervento ho verificato che le curve coincidano con U38 fino alla prima apertura eseguita e che il massimo scarto di riconciliazione contabile sia inferiore a 3 × 10⁻¹⁴.

Per i prossimi esperimenti, ogni ipotesi deve partire da una regola e soglie fissate sui tre panieri, uno stesso periodo comune, un conto di riferimento riprodotto per mercato e condizioni di esecuzione comparabili. La promozione come metodo comune richiede un contributo ripetibile nei singoli panieri, con il compromesso ammesso tra crescita e drawdown stabilito prima del test. Un buon risultato regionale rimane una diagnosi di ricerca.

Fonti di prosecuzione [U44](https://chatgpt.com/library?file_id=libfile_fde3_f-5cc06e5820d08191ab9f476118a38f83_549d1bce98388191a0aeb13709c4eff9&account_id=personal), [U38](https://chatgpt.com/library?file_id=libfile_fde3_f-925de2588cd0819197ed86770746610f_549d1bce98388191a0aeb13709c4eff9&account_id=personal), [U40](https://chatgpt.com/library?file_id=libfile_fde3_f-362ed7a4bbc48191aa597c91a0e39ee5_549d1bce98388191a0aeb13709c4eff9&account_id=personal), [U42](https://chatgpt.com/library?file_id=libfile_fde3_f-5c227b635b3081919ae23f1740b6e274_549d1bce98388191a0aeb13709c4eff9&account_id=personal), [riesame predittivo](https://chatgpt.com/library?file_id=libfile_fde3_f-b90ccb2bc6fc8191b393a457ec90e1b1_549d1bce98388191a0aeb13709c4eff9&account_id=personal).
