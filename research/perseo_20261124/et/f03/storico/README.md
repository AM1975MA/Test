# F03 · Copertura della revisione storica

29 dicembre 2026. Perimetro del solo modulo storico, a partire dalle 685 schede del registro del riesame. I numeri non comprendono le ulteriori verifiche F03 degli altri moduli. Una scheda può raggruppare più varianti dello stesso esperimento.

| Evidenza nuova | Schede | Che cosa dimostra |
|---|---:|---|
| Riesecuzione da input congelati | 1 | ET175, incluse stime, decisioni, pesi, conto ed esiti. La storia prima degli input congelati non è stata rigenerata. |
| Ricalcolo parziale | 202 | Almeno una verifica aritmetica attribuibile, fino alla ricostruzione delle metriche dai saldi. Non equivale alla replica dell’esperimento. |
| Solo date | 33 | Confronto tra campi di data disponibili nei file. |
| Solo documentale | 422 | L’evidenza rimane al livello dell’inventario precedente, compresi protocolli e semplici rinvii. |
| Lacuna | 27 | ET01–04 e 23 voci OLC senza riscontro individuale nel registro. |

In [mappa.csv](mappa.csv) il numero segue l’ordine del registro di partenza. Ogni riga indica l’ambito, la fonte pubblica quando disponibile e le tabelle da consultare. Le colonne formule, celle e date_confrontate comprendono soltanto i file pubblici associati alla scheda. I riscontri dagli archivi privati sono in [archivi.csv](archivi.csv). Le prove di famiglia non trasferiscono il controllo ai singoli ID ospitati sotto la stessa cartella. Una voce documentale non è un esito negativo.

## Che cosa cambia

**ET175.** La copia pubblica troncata di scores.csv non è necessaria alla replica. La riesecuzione del codice originale ha superato i manifesti di 41 input, sei file della stima, due di abbinamento e [64 output](esiti_ET175.csv). Sono comprese le 1.099 righe dati di scores.csv, 810.652 byte, SHA-256 `67fed5ccdcc2ad740bb944ebebbba9a6ed76ac72fdf00a0a8b417dad2c9c1998`. Verificati 120 conti. Da saldi giornalieri il massimo scarto assoluto di CAGR o drawdown è inferiore a 3 × 10⁻¹⁶. Nel confronto storico del 2 gennaio 2024 – 2 novembre 2026 la regola di pesi S mantiene il divario di CAGR da UNICA nel caso base, pari a −0,29 punti su TR, −1,56 negli USA e −0,71 in EU. Il ripristino conferma il rigetto della regola nel protocollo originario. Il registro storico pubblico resta immutato.

**EQ19.** Le due dipendenze di EQ19C corrispondono byte per byte ai conti ampliati di EQ19B. Ciascun file ha 9.100 record. Dalle serie mensili sono stati ricalcolati 9.100 CAGR e saldi finali di B e 2.548 di C. Verificati anche 12 drawdown giornalieri di C, gli otto confronti di C e la parità di cinque mappature fra EQ19B ed EQ19. La correzione di provenienza non rimuove l’incertezza della scelta del secondo ETF.

**ET202B.** La diagnosi privata di 4.667 byte corrisponde al manifesto. I 9.828 percorsi D2 su TR, USA ed EU riconciliano CAGR e massimo calo. Sui cinque gruppi L, P, D2_TR, D2_USA, D2_EU sono riconciliate 360 righe di catalogo o mediane sui 90 panieri per ciascuna di quattro misure, CAGR, calo, Sharpe e Sortino. I due rapporti usano i rendimenti mensili secondo ET202B. Lo scarto massimo sugli aggregati è inferiore a 5 × 10⁻¹². Non sono stati ricalcolati gli ordini dalla graduatoria né la diagnosi sul capitale non positivo.

**W09 e W13.** Per le 6.084 righe di ridge_full.csv.gz recuperate, l’ultima maturazione precede il mese indicato. L’impronta richiesta da W13 è diversa. L’identità del contenuto della versione mancante rimane indeterminata. Il riscontro sul file esistente non risolve la replica stretta.

## Copertura dei controlli automatici

[Coerenza](coerenza.csv) riguarda 469 file del commit 549e217f399f6c6a105cdb850c626179d2b6f22c, [OLC](olc.csv) altri 172 file appartenenti a 19 schede con 18 revisioni puntuali. Sono state registrate 466.859 verifiche elementari, di cui 465.314 associate direttamente alle schede. Si tratta di celle, incluse ripetizioni, valori correlati e verifiche su più campi della stessa riga. Non sono conferme statistiche indipendenti.

La prova include identità esplicite e ricognizione esplorativa di formule compatibili. Per esempio, con capitale iniziale, finale e anni espliciti, sono confrontati il CAGR e il logaritmo della crescita su 10.108 righe ciascuno, senza scarti oltre tolleranza. Quando mancano unità o regole complete, il codice esplora convenzioni di scala, periodo e calendario. Nei rami condizionali scrive solo le formule che coincidono su tutte le coppie finite della tabella. Non usare il numero dei riscontri per calcolare un tasso di successo, né dedurre che non vi siano altri errori. Le tolleranze sono indicate nei due script. Nelle tavole OLC 239.559 confronti riguardano il legame fra cassa, NAV di chiusura ed esposizione, da solo insufficiente a verificare la negoziazione.

[Date pubbliche](date_pubbliche.csv) esamina 2.501.459 confronti di date ISO in 388 file. Altri 67.076 campi non sono confrontabili. Il primo passaggio segnala 526 date posteriori e 5 coincidenti con la data di piano. Il [riesame mirato](riesame_date.csv) individua in tutti e tre i file un secondo istante pertinente. Per ET70, la conoscenza precede ciascuna delle 23 revisioni. Per U63, la lettura dopo cinque sedute precede l’esecuzione, pur seguendo la data di piano. Verificati 984 cicli e 32 dettagli TR, questi ultimi collegati a entrambi i ritardi. I tre avvisi sono spiegati. Le date non attestano gli orari, la disponibilità esterna o l’assenza di altri anticipi.

## Riproduzione

Per la lettura dei dati pubblici sono stati usati Julius e GitHub. Le elaborazioni sui pacchetti privati sono locali. Eseguire i comandi da una copia di questa cartella con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, richieste HTTP tramite requests e Git. Usare un ambiente isolato. Predisporre in ARCHIVI i sei pacchetti elencati con impronta in archivi.csv, in CHECKOUT la revisione indice e in RIESAME l’estrazione privata di Perseo_Verifiche.zip. Per le revisioni OLC è necessario che gli oggetti Git storici siano ancora raggiungibili. I primi due script sul repository indice leggono i CSV senza eseguire il codice recuperato.

```bash
python coerenza.py > coerenza.csv
python date_pubbliche.py > date_pubbliche.csv
python olc.py > olc.csv
python riesame_date.py CHECKOUT > riesame_date.csv
python rigenera_ET175.py ARCHIVI/Perseo_ET175.zip NUOVA
python esiti_ET175.py ARCHIVI/Perseo_ET175.zip NUOVA > esiti_ET175.csv
python archivi.py ARCHIVI NUOVA > archivi.csv
python mappa.py RIESAME/out/registro.csv > mappa.csv
```

Per ET175 il comando usato direttamente è stato `python et175/replica.py` dopo estrazione in cartella nuova. Il programma di avvio qui fornito controlla l’archivio e rimuove gli output preesistenti solo dalla nuova copia prima di lanciare lo stesso comando. Le impronte possono variare con la piattaforma. Ogni prova resta retrospettiva e non modifica il protocollo W21-N.
