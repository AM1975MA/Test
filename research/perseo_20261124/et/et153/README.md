# ET153 A–E · Veto sulle scelte UNICA

18 dicembre 2026 · [Protocollo](https://github.com/AM1975MA/Test/blob/2c52ad15de3b6dd9020b708810fe9334a7d5ef1d/docs/perseo/esperimenti/2026-12-18_ET153ABCDE_v1.md) · [Primo blocco delle scelte](https://github.com/AM1975MA/Test/blob/ee28d6d24ef5d469f636564f2f8918eecf911ef8/research/perseo_20261124/et/et153/locked.sha256) · [Perseo_ET153.html](https://chatgpt.com/library?file_id=libfile_fde3_f-614221af6dd48191935f4a32fa26756a_549d1bce98388191a0aeb13709c4eff9&account_id=personal)

**Decisione.** Mantenere UNICA. Il dimezzamento USA limita il calo massimo ma rinuncia a rendimento anche rispetto ai controlli con esposizione equivalente. Il veto integrale non giustifica l'adozione. Nessuna modifica operativa.

## A · Attribuzione

194 intervalli nativi dal 2022, 385 scelte con peso positivo. Conteggio di una scelta per titolo e piano anche se già detenuto. Per titolo si prende il valore prima degli ordini all'apertura successiva di piano meno quello iniziale, meno acquisti netti e commissioni nell'intervallo, diviso per il capitale iniziale. Incluse uscite per stop. Il residuo di altri titoli, comprese vendite di titolari precedenti, chiude il conto in events.csv. Si tratta di contributi osservati in UNICA, non del risparmio garantito da un veto.

Nei 34 piani P01 da gennaio 2024 a ottobre 2026 le 67 scelte per mercato danno rispettivamente USA 44 positive e 23 negative, EU 44 e 23, TR 39 e 28. Di queste scelte 17, 11 e 16 sottraggono almeno un punto di NAV prima del successivo evento. Altri nove eventi TR nel test restano attivi per conto e memoria ma fuori dalle decisioni di veto.

## B–D · Modelli e falsi allarmi

Logistica L2 C=0,25 per mercato, modello e bersaglio. A ogni data si ristima da tutti gli esempi dal 2022 conclusi strettamente prima, da 12 esempi maturi. Imputazione media e standardizzazione solo sul passato, valori limitati a ±4. Pesi iniziali, volatilità delle ultime 63 sedute, rendimenti 5/21/63 e distanza dal massimo su 64 chiusure, ampiezza e segno ET151 della chiusura precedente con indicatore di assenza. Memoria completa in history.csv e pred.csv con conteggi e ultima maturazione verificati. Dopo un avviso di convergenza di L-BFGS, ripetizione con Newton-Cholesky, scarto massimo delle probabilità sotto 0,00000021. Identici tutti i segnali e le assegnazioni casuali. Seconda stima Newton identica per SHA256.

| AUC economica | USA | EU | TR |
|---|---:|---:|---:|
| Peso | 0,428 | 0,536 | 0,551 |
| Peso e prezzi | 0,446 | 0,578 | 0,542 |
| Peso ed ET151 | 0,556 | 0,412 | 0,551 |
| Completo | 0,539 | 0,489 | 0,517 |

Il Brier del completo supera quello della frequenza cumulativa in tutti i mercati, quindi l'errore è maggiore. Per gli orizzonti di prezzo l'obiettivo è la perdita ≥4% da apertura alla chiusura della seduta indicata. Percorsi incompleti esclusi, orizzonti a campioni diversi. [Risultati completi](scores.csv).

| AUC prezzo | USA | EU | TR |
|---|---:|---:|---:|
| 5 | 0,635 | 0,734 | 0,714 |
| 10 | 0,655 | 0,626 | 0,565 |
| 21 | 0,742 | 0,381 | 0,487 |
| 42 | 0,640 | 0,322 | 0,391 |
| 63 | 0,475 | 0,392 | 0,437 |

Si interviene sul titolo con rischio economico massimo se supera il 75° percentile dei punteggi prodotti in precedenza, almeno dieci. Fino al prossimo evento si trasferisce alla riserva il 50% o il 100% della quota senza reintegro. USA 6 perdite rilevanti intercettate su 17, 13 falsi allarmi sui 19 interventi. EU 0/11 con un falso su uno, TR 0/16 con quattro falsi su quattro. Tra i 18 falsi, 17 contributi positivi e uno negativo sotto soglia in valore assoluto. USA UNG febbraio 2025 +28,12% e PPLT dicembre 2025 +23,07% del capitale di inizio intervallo, entrambi penalizzati. Non sommare contributi di intervalli diversi per ricavare il CAGR.

## E · Conti D2

777 percorsi, tre UNICA, sei varianti e 768 controlli. Calendario, posizioni, regole di rischio e rientro, stop e costi D2 come ET152. Stato dal 2020 con 10.000 USD USA o EUR EU/TR. 15 punti base per lato più una unità per ordine. NAV all'apertura da inizio 2024 alla prima di novembre 2026. CAGR su anni effettivi e drawdown massimo giornaliero. Riconciliati UNICA, operazioni, cassa e quantità, errore massimo inferiore a 6 × 10⁻¹¹.

Ogni estrazione permuta i piani entro classi di coppie con stessi pesi e preserva il peso rimosso per intervento. Stesse estrazioni per metà e veto, 128 per mercato. EU solo 17 CAGR distinti. I confronti sono condizionati ex post. La media del peso iniziale richiesto è identica per costruzione. Per il peso effettivo giornaliero dopo le operazioni di apertura e prima degli stop, comparison.csv contiene media semplice (random), interpolazione tra i più vicini (adjacent) e, come sensibilità aggiuntiva, media ponderata per uguagliare l'esposizione con tutti i controlli (balanced, pesi proporzionali all'esponenziale dell'esposizione per un coefficiente risolto numericamente). L'uguaglianza vale sulla media, non sulla sequenza giornaliera. Le metriche casuali sono medie di metriche dei singoli conti. UNICA scalata è una sensibilità ex post a tasso di liquidità zero e senza nuovi costi, con rendimento quotidiano moltiplicato per il rapporto delle esposizioni. Non è un conto D2 aggiuntivo.

| Mercato | Variante | Esposizione | CAGR | Calo max | CAGR casuale bilanciato | Calo casuale | Falsi veto modello / casuale |
|---|---|---:|---:|---:|---:|---:|---:|
| USA | Metà | 75,85% | 48,34% | −16,71% | 54,16% | −22,49% | 68,4% / 74,9% |
| USA | Veto | 62,86% | 29,42% | −25,13% | 41,82% | −20,87% | 68,4% / 75,0% |
| EU | Metà | 90,86% | 27,76% | −18,83% | 27,86% | −18,90% | 100% / 97,1% |
| EU | Veto | 90,35% | 27,46% | −18,83% | 27,64% | −18,97% | 100% / 97,1% |
| TR | Metà | 90,66% | 53,79% | −26,32% | 63,13% | −25,56% | 100% / 57,6% |
| TR | Veto | 86,75% | 41,77% | −26,32% | 60,43% | −25,51% | 100% / 58,0% |

UNICA nativa CAGR e calo USA 67,57% e −24,84%, EU 28,08% e −18,83%, TR 65,43% e −26,31%. Seconda misura ET152 sulle scelte lunghe sotto +4% a cinque sedute. UNICA e metà 52/67, 57/66, 52/67. Veto 39/48, 56/65, 50/63. Ribassi ≥4% da 5, 5, 8 a 3, 5, 7. Le colonne held riportano anche le posizioni effettive. Il minor numero di scelte non garantisce maggiore precisione.

## Replica e ripresa

Eseguire bash et153/replica.sh dopo aver ripristinato le dipendenze ET152, Q D2 in inspect e gli input ET151. Per rigenerare il rapporto basta python et153/report.py nello ZIP estratto. Storico già usato, titoli e prezzi soggetti ai limiti del progetto, nessuna validazione su nuovi mesi. Su piani P01 nuovi verificare un filtro che tenga conto del costo di rinunciare ai vincitori. Non ritarare sullo stesso periodo.