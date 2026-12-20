# Perseo · ET178 A–E · 20 dicembre 2026

**Conservare UNICA.** La stima del vantaggio economico di ciascuna azione non migliora il CAGR in nessuno dei tre panieri. Sono negativi tutti i 21 scarti osservati per sette varianti e tre panieri in base. Il calo massimo europeo migliora di 6,82 punti con V. E14 resta candidata. Nessuna modifica operativa.

[Riepilogo della chat e dei 15 layer, ET172–178](CHAT_ETF.md) · [Piano anteriore ai risultati](https://github.com/AM1975MA/Test/blob/5f29e5b492517e797aaa766e0a9b37d3b2a81c50/docs/perseo/esperimenti/2026-12-20_ET178ABCDE_v1.md) · [Scelte fissate prima del confronto](https://github.com/AM1975MA/Test/blob/b2e26bda8ced657b76c2887d455a73ff16b336fe/research/perseo_20261124/et/et178/decisions.csv) · [Conto](gains.csv) · [Criteri economici](decision.csv) · [Criteri previsivi](local_decision.csv) · [Precedente ET177](https://github.com/AM1975MA/Test/blob/1fad836bd8b32d614e6f1fe0f91849fce7c8a10b/research/perseo_20261124/et/et177/README.md)

## Mandato della chat ETF dopo ET177

1. **Simulare le cinque azioni. Completato.** Dal 2020, 382 origini USA, 386 EU e 393 TR. Per ciascuna ripartire dallo stesso stato preapertura di UNICA con saldo, posizioni, blocchi, stop e controllore dei rientri. Mantenere, dimezzare una delle due quote spostandola in cassa prima delle protezioni, dimezzare entrambe dopo le protezioni o azzerare l’esposizione residua. Al rinnovo ripristinare il piano nativo. Il vantaggio locale è il log del rapporto fra patrimoni all’apertura successiva al rinnovo. Sono inclusi i costi e una seduta ulteriore, senza costi ipotetici aggiuntivi. [Motore](engine.py) · [Simulazioni](branches.py).
2. **Prevedere il beneficio netto. Eseguito, evidenza insufficiente.** Ridge multirisposta per paniere, penalità 0,25, 36 aggiornamenti trimestrali. Solo esempi maturi alla fine del trimestre precedente. Pari peso ai mesi di origine, coppie scambiate a metà peso. A inizio piano e ogni cinque sedute locali si sceglie il massimo positivo. Solo la prima azione non nulla è ammessa fino al rinnovo. Degli 111 piani nel periodo, V interviene su 81. 80 hanno una quota attiva. Le 479 verifiche comprendono 14 origini prive di regressori e 15 senza orizzonte completo. 450 misure locali su 106 piani e 449 nei 33 mesi comuni. Il conto include tutti i piani. [Stime](predictions.csv) · [Formazione](training.csv) · [Copertura](coverage.csv).
3. **Confrontare le scelte sul conto. Completato, respinte per il CAGR.** F7, UNICA e J di ET177 sono i controlli. V è la regola primaria. N esclude l’uscita, S può ridurre un ETF, H dimezza entrambi, X esce. C conferma V con i due sottoperiodi e T stima il beneficio dai rendimenti ET177. È sempre ammesso mantenere. Nessuna ottimizzazione a posteriori. [Scelte per azione](per_action.csv) · [Attività](activity.csv) · [Conti](accounts.csv) · [Ordini senza quotazioni](events.csv.gz).
4. **Ricomporre solo se positivo. Condizione non raggiunta.** Nessun paniere raggiunge +0,50 punti di CAGR. V resta inferiore a UNICA nei 9 confronti sotto stress e a F7 e J nei tre confronti di base per ciascun controllo. V supera T in EU e TR. La graduatoria ORIG, i piani F7, i pesi di UNICA, gli stop, i rientri e il protocollo D2 rimangono invariati. V01, phase1 e casuale restano sospesi. Il controllo [L03 su piani nuovi](https://github.com/AM1975MA/Test/blob/711f05f81d40523776e4bbd5a5224cf2a9d30286/research/perseo_20261124/et/et174/AVANTI.md) resta distinto.

## Dal 2 gennaio 2024 al 2 novembre 2026

Conti separati su 34 mesi di sviluppo. CAGR dopo gli attriti e prima delle imposte. Massimo calo alle aperture. D2 a 15 pb per lato più 1 per ordine, liquidità infruttifera. Stress con 30 pb, ritardo di una seduta e combinazione con ulteriori 10 pb sugli stop. Calcoli sui valori non arrotondati.

| Paniere | UNICA | V | Δ punti CAGR | Calo UNICA | Calo V | Ordini UNICA / V | Azioni utili / mature |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 67,57% | 59,20% | −8,37 | −24,84% | −24,43% | 254 / 267 | 9 / 29 |
| EU | 28,08% | 27,37% | −0,70 | −18,83% | −12,01% | 145 / 181 | 11 / 27 |
| TR | 65,43% | 60,23% | −5,20 | −26,31% | −26,32% | 231 / 237 | 8 / 23 |

| Δ punti CAGR sullo stesso UNICA | USA | EU | TR |
|---|---:|---:|---:|
| V costo 30 pb | −7,72 | −1,12 | −4,64 |
| V ritardo | −4,99 | −0,12 | −2,29 |
| V congiunto | −4,45 | −0,56 | −1,84 |
| N senza uscita, base | −3,82 | −0,90 | −6,56 |
| S solo singolo, base | −2,92 | −2,98 | −7,05 |
| H solo dimezzamento, base | −0,72 | −2,07 | −7,65 |
| X solo uscita, base | −6,52 | −4,12 | −14,48 |
| C conferma, base | −1,02 | −4,27 | −4,36 |
| T dai rendimenti, base | −5,30 | −3,09 | −14,29 |

### Dove si perde il vantaggio

- Sui 79 interventi maturi, beneficio previsto medio +27,1 pb log e realizzato −31,9 pb. Era −35,3 prima del rinnovo. La seduta e gli ordini successivi non spiegano da soli il deficit. 28 utili, 50 dannosi, uno neutro. 6 utili su 26 riduzioni del primo ETF, 9 su 28 del secondo e 13 su 25 uscite. Il taglio congiunto aiuta in 177 delle 450 occasioni ma non massimizza mai da solo il patrimonio. V non lo sceglie mai. [Scelte](choices.csv) · [Diagnosi locale](diagnosis.csv).
- Sulle opportunità dei mesi comuni, −6,51 / −16,61 / −18,49 pb log medi rispetto a mantenere. Errore migliorato in 6 confronti su 9 e beneficio scelto in 2 su 6, senza limiti inferiori simultanei positivi. All’inizio dei piani, 29 mesi comuni e un limite inferiore favorevole per il solo errore USA contro zero. [Bande](local_bands.csv) · [Medie su tutti i mesi disponibili per area](local.csv).
- Fra i 98 allarmi simultanei, 95 misure locali per ET178 e 95 classificazioni valide per ET177, 94 comuni. In Europa entra il 10 novembre 2025 ed esce il 15 ottobre 2026 per le diverse maturazioni. Nei 12 episodi doppi di ET177, 11 tagli congiunti avrebbero aiutato a questo orizzonte. Con scelta libera V suggerisce 2 uscite, 2 tagli del secondo e 8 mantenimenti. Entrambe le uscite arrivano a piano già impegnato. Nel conto risultano 5 tagli individuali attivi e 7 mantenimenti su quelle date. I 12 episodi riguardano 10 piani e sono definiti a posteriori. [Allarmi](alerts.csv) · [Scelte presenti sul conto](double.csv).
- Omissioni singole a scelte successive fisse, 81 per V, 81 per N e 44 per C. V supera UNICA in 0 / 2 / 0 omissioni. Senza il 10 febbraio 2025 l’Europa va a +2,17 punti, senza il 9 maggio 2025 a +0,05. Le uscite sono incluse nel risultato ufficiale. Esclusi i tre mesi più favorevoli per area, crescita relativa annualizzata di V −6,93 / −4,08 / −7,39%. [Omissioni](omissions.csv) · [Robustezza](robust.csv) · [Anni e primi 24 mesi](years.csv).
- 12.000 ricampionamenti circolari sincronizzati, seme 20261212, blocchi 6 con sensibilità 3 e 12, massimo standardizzato simultaneo al 95%. Famiglia economica primaria di 12 confronti e 18 diagnostici separati. Famiglie previsive da 9 e 6 confronti, ripetute alle prime origini. Per V contro UNICA negli USA la banda annualizzata in log a 6 mesi è [−10,05%, −0,20%]. Resta negativa a 12 e include zero a 3. EU e TR includono zero in tutti e tre i casi. Gli intervalli non sono differenze di CAGR e non coprono l’intera esplorazione Perseo. [Bande economiche](intervals.csv).
- **Riesame.** Per cambiare scelta servono decisioni osservate su dati nuovi, con esiti netti positivi tra le azioni ammissibili. Un obiettivo di contenimento del drawdown in Europa richiede un criterio di rischio distinto. L’uso ripetuto dello storico, i dati di disponibilità originaria e i rendimenti totali limitano le conclusioni. Nessun ordine reale.

## Controlli e replica

La revisione indipendente dei file locali conferma cronologia dei regressori, pesi, costi, durata, risultati e ricampionamenti. Il controllo remoto dei commit è separato. Le due metà di C condividono un piano in 7 stime su 36. La regola rimane congelata e la conferma va interpretata con cautela. [Sovrapposizioni](shared_plans.csv).

- 1.161 rami di controllo, 15 ricalcoli integrali di confronto e 98 ricalcoli del taglio congiunto contro ET177, errore massimo inferiore a 7 × 10⁻¹⁶. 120 conti e 26.300 eseguiti nel periodo. 36 percorsi di controllo replicati esattamente contro ET177, inclusi pesi e ordini. Nel periodo, in base, una valutazione con prezzo precedente in EU e due su TR per UNICA e V, nessun ordine con volume segnalato. [Verifiche](checks.csv) · [Parità](parity177.csv).
- 30 verifiche della stima su futuri troncati e alterati. [Controllo tecnico successivo](https://github.com/AM1975MA/Test/blob/46c5c28e7999d7b6258525efbb13c2704909b267/research/perseo_20261124/et/et178/CONTROLLO.md) su 60 percorsi con prezzi successivi alterati e piani fissi. Patrimonio alla data, quote, cassa, ordini e protezioni invariati. Il primo confronto letterale della riga intera fallisce in 28 test su 30 che alterano l’apertura seguente. Le sole differenze riguardano campi di risultato dell’intervallo aperto in quella riga e concluso alla successiva apertura. Sono esclusi dai regressori. Conservando anche la seduta seguente, le 30 verifiche dell’intera riga passano. I controlli non ricostruiscono da zero l’universo e i segnali a monte. [Dettaglio](engine_prefix.csv).
- Estrarre l’archivio privato Perseo_ET178.zip. Dalla radice eseguire in ordine `python et178/replica.py`, `python et178/audit_extra.py`, `python et178/report.py` e `python et178/validate_report.py`. Ambiente Python 3.12.16 con pandas 2.2.3, NumPy 2.3.5, SciPy 1.17.0, lxml e dipendenze del motore Q. Ripristinare gli [input](inputs.sha256) dai corrispondenti percorsi dell’archivio, incluso Perseo_Q_Ricerca_20261213.zip. La replica in cartella separata ha verificato [24 file congelati](frozen.sha256), [65 risultati](outputs.sha256), [6 controlli aggiuntivi](extra.sha256) e rapporto HTML identico. Quotazioni, percorsi e importi completi e rapporto interattivo restano nel pacchetto privato.
