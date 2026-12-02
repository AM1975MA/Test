# U87 — Quanto vale cambiare il secondo ETF?

**La sostituzione mensile non supera il criterio comune.** Su 58 cicli, la ridge peggiora il rendimento medio di 254 punti base al mese negli USA e di 53 in Europa. Su Trade Republic guadagna 23 pb nel conto mensile, ma l’intervallo al 95% comprende zero. Ritardare di una seduta riduce il vantaggio TR a circa 1 pb. La variante Faber cambia meno spesso la coppia. Anche per essa il risultato dipende dal paniere.

## Esperimento mensile

Dal gennaio 2022 all’apertura del 2 novembre 2026 la coppia di controllo conserva i titoli U44. La quota rischiosa viene divisa fra le due gambe. La riserva mantiene il piano U75 originale. I pesi effettivi cambiano coi prezzi tra le rotazioni. Nelle occasioni in cui l’archivio del genitore non identifica due slot ammissibili, il simulatore lascia in liquidità la quota senza coppia in tutti i bracci. Succede 4 volte negli USA, 24 in Europa e 12 su TR nei 58 cicli. U44 esegue anche stop e rientri durante il mese e può detenere altri strumenti quando il piano contiene più di due esposizioni. Questi risultati riguardano il conto mensile diagnostico. Il pacchetto nativo della stessa ricerca verifica separatamente l’effetto dell’esecuzione U44 sulle scelte congelate.

15 pb per lato più un’unità monetaria per ordine. Valute USD negli USA ed EUR negli altri conti. Δ è il differenziale medio dei rendimenti netti mensili rispetto al controllo della stessa sede. Intervalli marginali al 95%, bootstrap a blocchi di sei mesi. Per il drawdown si usano le valutazioni a ogni apertura.

| Paniere | Modello | Cambi / 58 | Δ mensile in pb [IC 95%] | CAGR | MaxDD |
|---|---|---:|---:|---:|---:|
| USA | Coppia U44 | 0 | 0 | 60,44% | −31,61% |
| USA | Faber con filtro costi | 33 | −128,36 [−235,40; −29,36] | 37,46% | −32,40% |
| USA | Ridge | 52 | −254,47 [−434,35; −74,45] | 17,90% | −37,04% |
| Europa | Coppia U44 | 0 | 0 | 24,82% | −21,20% |
| Europa | Faber con filtro costi | 3 | −14,66 [−40,16; −0,0025] | 22,71% | −21,51% |
| Europa | Ridge | 13 | −52,85 [−105,34; −9,61] | 17,42% | −21,20% |
| TR | Coppia U44 | 0 | 0 | 22,14% | −27,73% |
| TR | Faber con filtro costi | 10 | +52,70 [−1,93; +132,92] | 29,67% | −24,22% |
| TR | Ridge | 31 | +23,38 [−47,23; +92,63] | 25,17% | −27,12% |

Il controllo Faber ordina le alternative per media dei rendimenti totali a 1, 3, 6, 9 e 12 mesi completati. La pendenza stimata sui mesi passati converte la differenza di punteggio in un extra-rendimento mensile atteso per il confronto con i costi. Una pendenza nulla genera astensione. La ridge aggiunge volatilità e rango nativo, con 18 mesi formativi minimi e coefficiente di penalità fisso. I fit hanno dato una stima utilizzabile per 54 rotazioni USA, 16 europee e 32 TR. Il primo ETF e il calendario di protezione rimangono quelli della coppia originaria.

## Accuratezza della scelta

Il conto valuta ogni ciclo, incluse le astensioni. Per le misure di cattura si richiedono entrambi gli ETF di riferimento, almeno tre esposizioni distinte e tutti gli esiti delle alternative ammesse. Il vincitore è quello col miglior rendimento apertura-apertura del mese fra prima gamba, seconda originaria e sostituti ammissibili. Il recupero dei due migliori conta quanti dei due sono in portafoglio, diviso due. Per l’IC di Spearman si considera il solo ordinamento della seconda gamba, sulle date con punteggi non costanti e almeno tre titoli classificabili con esito disponibile.

| Paniere | Metodo | Mesi cattura | Vincitore nella coppia | Recupero dei due migliori | IC medio (mesi) |
|---|---|---:|---:|---:|---:|
| USA | Coppia U44 / rango nativo | 54 | 16,67% | 11,11% | +0,052 (54) |
| USA | Faber con filtro costi | 54 | 14,81% | 10,19% | +0,027 (35) |
| USA | Ridge | 54 | 16,67% | 12,04% | +0,084 (54) |
| Europa | Coppia U44 / rango nativo | 24 | 16,67% | 25,00% | −0,002 (25) |
| Europa | Faber con filtro costi | 24 | 16,67% | 25,00% | +0,138 (4) |
| Europa | Ridge | 24 | 8,33% | 18,75% | +0,023 (16) |
| TR | Coppia U44 / rango nativo | 28 | 3,57% | 3,57% | +0,014 (37) |
| TR | Faber con filtro costi | 28 | 7,14% | 8,93% | +0,083 (11) |
| TR | Ridge | 28 | 7,14% | 7,14% | −0,022 (32) |

Prima della calibrazione e del filtro economico il punteggio Faber grezzo ottiene un IC medio di +0,036 negli USA (54 date), +0,128 in Europa (25) e +0,073 su TR (37). In mesi con alternative, la mediana delle esposizioni sostituibili è di 143 USA, 115 EU e 649 TR. Gli esiti fra sedi condividono esposizioni. Il catalogo TR e le famiglie storiche sono ricostruzioni.

## Sensibilità e contributi

| Paniere | Metodo | Δ a 30 pb/lato | Δ con ritardo di una seduta, 15 pb | Δ con ritardo e 30 pb |
|---|---|---:|---:|---:|
| USA | Faber | −124,44 | −147,30 | −150,23 |
| USA | Ridge | −255,79 | −277,32 | −278,65 |
| Europa | Faber | −14,38 | −13,17 | −12,90 |
| Europa | Ridge | −53,33 | −37,05 | −37,59 |
| TR | Faber | +52,62 | +48,59 | +48,53 |
| TR | Ridge | +21,77 | +0,96 | −0,57 |

Valori in pb per ciclo. Con ritardo, il differenziale medio della ridge TR attraversa zero fra 15 e 30 pb, con interpolazione a circa 24,46 pb per lato. Le altre combinazioni mantengono lo stesso segno entro l’intervallo osservato. Lo stress cambia il costo utilizzato dal filtro e quello addebitato all’eseguito. Nel conto TR la ridge guadagna rispetto al controllo 13,57 punti percentuali a luglio 2026 e 11,29 a maggio 2024. Perde 10,40 punti a giugno 2026. Per Faber, ottobre e dicembre 2022 contribuiscono rispettivamente +11,02 e +9,14 punti. I contributi sono differenze di rendimento dell’intero conto per ciclo.

## Dati, verifica e riproduzione

I panieri nominali comprendono 149 strumenti USA, 165 europei e 1.846 TR. Gli archivi U76 forniscono graduatoria, idoneità e data di pubblicazione simulata. U69/U64 identificano i cloni. I cluster sono ricalcolati a ogni rotazione con la funzione U46 sui rendimenti già conclusi dei rappresentanti locali. Il secondo U44 rimane l’alternativa anche quando il genitore ha formato la coppia tramite un trasferimento da altro paniere. Le fonti esterne hanno le sette impronte in `results/INPUT_ESTERNI.csv`. Il codice legge da Git i dati del commit identificato nel protocollo anche nel checkout sparse. Per la ricostruzione delle quotazioni devono essere presenti nel checkout le directory U76, U75, `u59/results` e `archivi`. I sette file esterni possono trovarsi anche in sottocartelle dello stesso percorso.

Con Python 3.12, pandas 2.2, NumPy 2.3 e SciPy, dalla directory U87 eseguire i comandi seguenti. La cartella indicata da `--cache` deve essere vuota al primo avvio. Il processo ricostruisce le barre rettificate con il codice del progetto e mette in cache tre pannelli. Per usare un’altra revisione di input occorre una cache separata.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python studio.py --inputs /percorso/archivi --cache /tmp/perseo_u87_cache
python verifica.py --cache /tmp/perseo_u87_cache
sha256sum -c SHA256SUMS
```

La verifica indipendente somma le quantità acquistate e vendute e i movimenti di cassa, ricostruisce le NAV dalle aperture e verifica commissioni, identità di esposizione e veto di cluster per gli ordini sostitutivi. Sono riconciliati 36 conti con errore massimo di 0,000006 unità. Troncando i pannelli al 15 ottobre 2024 si riproducono 7.305 righe di confronto USA, 3.100 EU e 18.865 TR, oltre alle scelte e alle NAV delle rotazioni complete fino a inizio ottobre. Il prefisso lavora sulle classifiche e sui prezzi archiviati. Le revisioni storiche del fornitore e l’idoneità personale del cliente TR restano fuori dalla verifica.

Gli output `CANDIDATI_*` comprendono tutte le righe del catalogo per data e la causa di esclusione. `PREVISIONI_*` contiene rendimenti realizzati `y`, maturità `end`, data dell’ultimo esito del fit `latest`, stime e feature dei titoli classificabili. `SCELTE_*`, `ORDINI_*`, `NAV_*` e `MESI_*` consentono di ricostruire decisione, movimento e differenza netta. Le sintesi dei tre panieri sono raccolte in [SINTESI.csv](results/SINTESI.csv) e [RANKING.csv](results/RANKING.csv). I tagli storici sono retrospettivi. Per un eventuale uso come regola comune servono osservazioni successive al congelamento e il superamento delle soglie del [protocollo](PROTOCOLLO.md).


## Esecuzione nativa della scelta del secondo titolo

Il ricalcolo degli stop e dei rientri U44 sui primi 54 cicli valutabili (gennaio 2022–luglio 2026) conferma che la sostituzione del secondo ETF non supera il criterio comune. Con Faber e filtro dei costi ricalcolato sul conto nativo il differenziale medio mensile è −82,23 pb negli USA, −1,34 in Europa e +11,38 su TR. Per la ridge i tre valori sono −221,27, −54,92 e −21,24 pb. Nel conto TR il segno positivo del modello ridge nel simulatore mensile semplificato non si conserva. Il primo conto mantieneva il calendario U75 originario anche dopo una sostituzione. Qui sono archiviate entrambe le ipotesi (calendario congelato e adattato) e il controllo riproduce il genitore. [Risultati](nativo/results/SINTESI.csv) · [Controllo U75](nativo/results/PARITA_U75.csv) · [Motore](nativo/replay_nativo.py)

Il codice usa come identificatore Git pubblico degli input `97efcdda3c03bebac2abcaa048c5bd804cd7ec1e`. Per gli input U44–U86 il suo contenuto corrisponde al commit locale usato nel protocollo originale.
