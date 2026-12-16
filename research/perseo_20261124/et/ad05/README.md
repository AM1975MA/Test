# Perseo · Quanto vale prevedere il recupero?

**AD05, AD05B e AD05C · 16 dicembre 2026.** Nessuna promozione. UNICA invariata, E14 candidata, V01 ferma e phase1 sospesa. Nessuna operazione reale. [Lettore interattivo](Perseo_AD05_Recupero.html) · [Copia in Library](https://chatgpt.com/library?file_id=libfile_fde3_f-6b2bc72bee4881919ce7005b2d6c5688_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Codice, verifica e dati derivati](https://github.com/AM1975MA/Test/tree/2f2508f2335a981397c0ffc5bf197a3bb8e0423d/research/perseo_20261124/et/ad05/).

**Il pareggio è una soglia legata al passato.** L'esempio più netto viene dall'Europa. In 55 finestre di 9 piani la probabilità stimata di ulteriore deterioramento superava quella di recupero. Nessuna finestra ha visto il conto ombra tornare in pari. Dall'apertura in cui si poteva intervenire il conto è però salito in 38 casi. Il taglio del peso in E14 avrebbe aiutato in 10. Dando lo stesso peso ai nove piani, la perdita già subita era in media del 6,76%, il rendimento successivo era +1,20% e il beneficio del taglio era −0,31 punti. È una lettura descrittiva successiva, con finestre sovrapposte. [Dettaglio](out/risk_plans.csv)

## Come è stata eseguita la prova

[Protocollo AD05](https://github.com/AM1975MA/Test/commit/570d8e527c20cce18e268def902aab0cf7efc724) · [Conti ombra e diramazioni](https://github.com/AM1975MA/Test/commit/03d86ef9dad029229c6b7b566cf8e3289bd5fc9d) · [Previsioni e decisioni congelate](https://github.com/AM1975MA/Test/commit/5d1c00e29050510018c7aa16411fbfa7ec8e25d8) · [Protocollo AD05B](https://github.com/AM1975MA/Test/commit/aabc9711929d5ae1262ae136749c7a18b18e1a75) · [Decisioni di rientro](https://github.com/AM1975MA/Test/commit/5a8739379d0076f694c8b6c862226a4cec88f826) · [Conti AD05B](https://github.com/AM1975MA/Test/commit/dba79b4c8b916760f50622f3f71700fdda1e1927) · [Protocollo AD05C](https://github.com/AM1975MA/Test/commit/fa781b53579aa290c8898fa85a9af60c172aecd5) · [Misure](https://github.com/AM1975MA/Test/commit/81e92cbdd4d9cbb04c47936b7991d24a980390e5).

1. Ricostruiti 246 piani tra gennaio 2020 e ottobre 2026. Il conto ombra Solo parte a ogni piano dal capitale e dalle posizioni di E14, privilegia il favorito e mantiene le difese storiche e le eventuali revisioni. È un portafoglio simulato. Il prezzo puro del singolo ETF può muoversi diversamente.
2. Dalla quinta apertura, segnale a t e prima esecuzione a u, l'apertura successiva. La variazione tra t e u è già avvenuta al momento dell'ordine. Orizzonte fino a cinque intervalli da u, accorciato al cambio di piano. La nuova decisione mensile annulla il vecchio segnale. Il modello non vede la durata futura del piano. Le ultime 174 previsioni, una per piano-paniere, non hanno un intervallo eseguibile. Delle 2.977 totali, 1.154 in 119 piani sono valutabili con saldo a t sotto il capitale di partenza.
3. Ogni mese da gennaio 2022 a ottobre 2026 si usano solo i piani già chiusi, escluso anche il mese precedente. Il campione di addestramento va da 69 a 240 piani. Medie storiche locali e due modelli comuni con indicatore del paniere. Stato conosce saldo, parte negativa, età e volatilità di partenza. Percorso aggiunge distanza dal massimo e dal minimo, tempo dal minimo, rendimenti recenti e variabilità. Logistica e ridge con penalità fissata. Stima su tutte le finestre valide per i rischi e i valori, sui saldi negativi per il recupero, sui soli recuperi per il tempo. [Date limite](out/clocks.csv)
4. La persistenza richiede una perdita residua di almeno il 2% e un finale sotto u. Per recupero si intende un ritorno al capitale di inizio piano almeno una volta da u inclusa. Dei 374 recuperi osservati, 121 sono già avvenuti a u. In 47 finestre coesistono recupero e persistenza. Le due probabilità non sono complementari. Il rialzo massimo misura l'escursione positiva da u, anche quando il pareggio resta lontano. [Copertura](out/coverage.csv)
5. Per stimare il valore del cambio si dirama il motore contabile prima degli ordini a u. Una coppia confronta E14 con il taglio di un terzo del peso del favorito verso liquidità. L'altra confronta il mantenimento del taglio già attivo dall'inizio del piano con il ripristino. Si misurano scarti di rendimento entro l'orizzonte con costi iniziali e intermedi, senza liquidazione forzata. La seconda partenza approssima la storia di chi ha già ridotto. La prova economica ripercorre invece tutta la storia specifica di ciascuna regola.
6. Si ponderano prima le aperture all'interno di ogni piano, poi i piani e infine i tre panieri. Le AUC usano pesi giornalieri inversi al numero di finestre utili del piano. Gli intervalli usano 12.000 ricampionamenti circolari di mesi comuni ai panieri, blocchi di 6 con sensibilità 3 e 12. I mercati e le finestre non sono trattati come repliche indipendenti. Storico già studiato. AD05B è stato definito dopo aver visto l'assenza di tagli in AD05, AD05C dopo i risultati di AD05 e AD05B. Gli intervalli sono condizionati alle previsioni storiche e non correggono per tutta la ricerca precedente.

## AD05 · Rischio, entità e velocità

Ogni cella indica **previsione media / valore osservato** di Percorso sulle finestre in perdita. La velocità è il tempo medio in intervalli di apertura, condizionato al recupero entro l'orizzonte. I valori assoluti della perdita e del rialzo partono da u.

| Paniere | Persistenza | Perdita residua | Rialzo massimo | Pareggio | Tempo |
|---|---:|---:|---:|---:|---:|
| USA | 23,9 / 17,0% | 1,41 / 1,15% | 1,98 / 2,04% | 55,5 / 52,6% | 1,10 / 1,18 |
| EU | 22,4 / 12,8% | 1,23 / 0,93% | 1,31 / 1,90% | 50,9 / 47,9% | 1,13 / 1,16 |
| TR | 27,3 / 21,9% | 1,53 / 1,29% | 1,81 / 2,90% | 46,7 / 49,7% | 1,41 / 1,29 |

**Il modello tende a sovrastimare il rischio residuo.** La stima del tempo ha un errore assoluto medio di 1,13 intervalli. Non rappresenta il tempo atteso sui casi che non tornano in pari. Alla sola quinta apertura le finestre in perdita sono 21, 24 e 31. Qui Percorso peggiora il Brier del recupero rispetto a Stato in tutti e tre i panieri.

| Misura primaria aggregata | Stato | Percorso | Differenza e intervallo simultaneo 95% |
|---|---:|---:|---:|
| Brier persistenza | 0,15110 | 0,15155 | +0,00045 [−0,00063, +0,00153] |
| Brier recupero | 0,17665 | 0,17911 | +0,00246 [−0,00312, +0,00803] |
| Errore assoluto perdita in punti base | 131,03 | 130,51 | −0,53 [−1,83, +0,78] |

Le differenze negative favoriscono Percorso. Intervalli simultanei con il massimo degli scarti standardizzati sulle tre misure. Nessuno dei tre risultati aggregati esclude zero. [Metriche e sensibilità](out/metrics.csv) · [Intervalli](out/paired.csv) · [Calibrazione](out/calibration.csv)

## AD05C · Separare la distanza dalla direzione

| AUC | USA | EU | TR |
|---|---:|---:|---:|
| Pareggio ordinato dal solo saldo | 0,782 | 0,823 | 0,789 |
| Pareggio ordinato da Stato | 0,800 | 0,843 | 0,841 |
| Pareggio ordinato da Percorso | 0,784 | 0,821 | 0,837 |
| Soglia inferiore, stesso punteggio di recupero | 0,759 | 0,664 | 0,697 |
| Finale positivo da u, stesso punteggio | 0,602 | 0,548 | 0,597 |
| Taglio vantaggioso, suo beneficio previsto | 0,393 | 0,483 | 0,440 |
| Rientro vantaggioso, suo beneficio previsto | 0,386 | 0,520 | 0,450 |

Un saldo normalizzato v sotto 1 dista quanto basta per raggiungere 1 al rialzo oppure v² al ribasso in scala logaritmica. Il punteggio di recupero discrimina anche il tocco della soglia inferiore. La distanza aiuta in entrambe le direzioni. L'AUC misura l'ordinamento dei casi, con riferimento casuale 0,50. Lo scarto medio Percorso meno saldo sul pareggio è **+0,0161 [−0,0121, +0,0480]**. Anche i blocchi di 3 e 12 mesi includono zero. Sulle sole finestre complete l'AUC del punteggio di recupero per il segno futuro scende a 0,564, 0,559 e 0,550. Il segnale merita una verifica prospettica contro il saldo. L'inversione a posteriori dei punteggi economici non è stata provata. [Diagnosi](out/distance.csv) · [Intervalli](out/distance_boot.csv)

## AD05 e AD05B · Risultati dei conti

La regola principale richiede insieme persistenza più probabile del recupero e beneficio del taglio superiore a 5 pb di portafoglio. Le due condizioni scattano rispettivamente in 204 e 61 finestre, **mai insieme**. Percorso, Stato e Blocco replicano E14. Questa inattività impedisce di valutare il rientro originario. SoloValore elimina il filtro di probabilità e riduce 1, 10 e 12 volte. [Condizioni](out/gates.csv) · [Cambi](out/changes.csv)

Per isolare il rientro, AD05B conserva gli 11, 4 e 26 tagli di AD04C. Dalla sesta apertura si può indicare il rientro per l'apertura seguente. Pari attende che Solo torni almeno al capitale iniziale. Rientro anticipa se il valore previsto supera 5 pb. Cinque attende cinque intervalli. Un solo rientro a piano. La scadenza mensile prevale sempre.

**CAGR dopo gli attriti e prima delle imposte**, da gennaio 2022 all'apertura del 2 novembre 2026, ultimo piano ottobre. Valuta locale dei conti, capitale simulato iniziale 10.000. Base 15 pb e 1 per ordine.

| Regola | USA | EU | TR |
|---|---:|---:|---:|
| UNICA | 50,30% | 24,36% | 43,69% |
| E14 e regola primaria | 56,87% | 25,16% | 54,44% |
| SoloValore | 56,91% | 24,36% | 53,46% |
| AD04C fino a fine piano | 55,96% | 24,15% | 49,18% |
| Cinque | 56,86% | 24,49% | 52,66% |
| Pari | 56,88% | 24,18% | 53,63% |
| Rientro | 56,75% | 24,18% | 52,19% |

**L'anticipo del modello rispetto a Pari** cambia 6 date USA, nessuna EU e 8 TR. La differenza media mensile di rendimento logaritmico è −0,74 pb [−6,61, +4,36], 0 e −7,89 pb [−25,69, +5,80]. Lo scarto di CAGR è −0,14, 0 e −1,45 punti. Con 30 pb, un giorno di ritardo e 10 pb di attrito sugli stop diventa −0,99, 0 e −2,07 punti. Gli scarti sono calcolati prima dell'arrotondamento. Massimo calo Rientro contro Pari pari a −20,98% contro −20,98% USA, −17,33% contro −17,33% EU e −26,15% contro −23,69% TR.

**Concentrazione in TR.** Sul piano di ottobre 2026 il taglio parte il 9 e il modello torna al peso pieno il 12. Fino al 2 novembre il conto perde il 15,41% contro l'11,28% di Pari, uno scarto di −4,13 punti. Sono due conti continui con storie proprie. Sul calendario mensile, togliendo il peggior mese TR di Rientro rispetto a Pari, lo scarto log medio passa a +0,33 pb. Anche negli USA cambia segno togliendo il mese peggiore. L'evidenza è fragile. Rispetto a E14, Rientro resta sotto su tutti i panieri anche nello stress congiunto e sul periodo base dal 2024.

[Conti AD05](out/accounts.csv) · [Conti AD05B](out/reentry_accounts.csv) · [41 tagli](out/reentry_episodes.csv) · [Scarti e mesi estremi](out/effects.csv) · [Incertezza economica](out/economics_boot.csv)

## Verifica e replica

- Checkout della revisione di questo rapporto con le directory adiacenti et28, et35, et55 e ad04. Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Usare l'archivio privato autorizzato Library ETF/Perseo_ET12_ET14_Ricerca.zip, SHA-256 `342486d033db7b8f13ff9d778e309d7fe69d55b94378f210e258caf0907b9360`. La serie lnvol già congelata proviene da AD04. Nessuna serie di prezzi da riscaricare. [Impronte](inputs.sha256)
- Dalla cartella del rapporto, in una copia di lavoro, eseguire `python replica.py /percorso/alla/cartella/ETF`. Rigenera i risultati e verifica le [58 impronte](results.sha256). Il lettore si rigenera con `python reader.py`. Verifica facoltativa con Playwright e `CHROME=/percorso/chromium python reader_test.py`.
- In [tables](tables/) le chiavi market, month e t collegano variabili, previsioni, decisioni e bersagli. t è l'indice dell'apertura di segnale. La colonna con il nome della regola indica lo stato desiderato per l'apertura seguente, soggetto al cambio piano. I registri di ordini simulati omettono prezzi e quantità. Le serie identiche dei riferimenti sono in [AD04](../ad04/tables/). Gli originali privati restano fuori dal repository.
- [246 piani](out/shadow_check.csv), [42 diramazioni ricalcolate dall'inizio](out/branch_check.csv), [54 conti storici con ordini](out/controls.csv), [81 previsioni a storico troncato](out/prefix.csv) e [180 conti](out/ledger_check.csv) riconciliati. Massimo scarto NAV dai riferimenti inferiore a 0,000001. [Replica da zero](replica.log) · [Verifica lettore](reader_test.log). Autocontrolli, senza revisione indipendente.

**Ripresa.** Conservare congelate le stime. Se si prosegue, confrontare su mesi nuovi il punteggio di recupero contro il saldo per prevedere il segno del rendimento da u e il beneficio netto del cambio. Tenere separati i due bersagli. Nessun automatismo avviato.
