# ET130 · Dipendenza e dimensionamento

[Protocollo](../../../../docs/perseo/esperimenti/2026-12-18_ET130_v1.md) · [Confronti mensili](out/rischio.csv) · [Dettaglio per piano](out/rischio_piani.csv) · [Copertura e controlli F7](out/rischio_diagnosi.csv) · [Replica](rischio.py)

## Come leggere la verifica

Il paniere determina la valuta, USD per USA ed EUR per EU e Trade Republic (TR). Un mese ha un voto. I due ETF di ciascuna coppia restano quelli del piano. Le sessioni di ogni prova iniziano alla data di apertura e terminano al primo rinnovo F7. La previsione ignora la durata futura del piano. Il confronto isola due misure di rischio e una diagnosi del differenziale fra titolari.

- **L11.** Qual è la covarianza giornaliera fra i due titolari UNICA fino al rinnovo F7? Si usano rendimenti semplici fra aperture consecutive, con ultima apertura previsionale strettamente anteriore alla decisione. La nuova stima è la media delle covarianze campionarie a 63 e 126 sedute. Il riferimento usa 63 sedute. Controlli a 126 sedute e zero. Per ogni finestra servono almeno 10 rendimenti comuni e l'80% di copertura. Scartare ogni rendimento con un estremo mancante impedisce di comprimere i buchi. La covarianza è in punti base al quadrato, l'errore quadratico medio in punti base alla quarta.
- **L12.** Quali quote rispettano oggi il budget nominale U93? Per ogni linea si moltiplica il peso nativo del giorno per 0,055 diviso per la distanza dello stop. La distanza giornaliera usa tre deviazioni standard dei log-rendimenti sulle 63 sedute precedenti, tra il 5,5% e il 12%, con ripiego al 5,5% sotto 50 osservazioni. ET129 congela il divisore all'inizio del piano. La nuova regola lo aggiorna prima di ogni apertura. Il controllo semplice mantiene i pesi nativi. Si misura lo scarto assoluto fra somma dei pesi per le rispettive distanze correnti e 5,5% della quota congiunta nativa. Si calcola prima la media giornaliera entro piano, poi la media fra UNICA e la versione di PO a pesi uguali, infine la media sui mesi. Scarti sotto 0,00001 pb sono nulli. La quota esclusa resta liquida. Nessun peso nullo viene riattivato.
- **Diagnosi ET99.** Quanto rende in più il primo titolare UNICA rispetto al secondo fino al rinnovo F7? Su ciascuna coppia con esito mensile ET129 si controllano identità, differenziale previsto ed esito del mese. Poi si confrontano zero, stima ET99 e metà della stima iniziale a scadenza F7. Si usano rendimenti lordi dalle aperture iniziali alle due scadenze. Il controllo isola l'orizzonte dal resto del conto, senza transazioni, commissioni o stop.

## L11 · La media delle finestre migliora la stima, ma il vantaggio dipende da pochi mesi

Errore quadratico medio in **milioni di pb⁴**. Il file mensile riporta i valori senza riscalamento, in pb⁴.

| Paniere | Piani | Zero | 63 sedute | 126 sedute | Media 63 e 126 | Riduzione rispetto a 63 |
|---|---:|---:|---:|---:|---:|---:|
| USA | 57 | 771,60 | 610,48 | 568,83 | 570,12 | 6,61% |
| EU | 58 | 614,97 | 487,93 | 468,52 | 456,57 | 6,43% |
| TR | 39 | 3.286,09 | 2.159,72 | 2.148,68 | 2.122,16 | 1,74% |

Nei 39 mesi comuni il miglioramento rispetto a 63 sedute rimane positivo nei tre panieri. Togliendo a ciascuno i tre mesi più favorevoli alla media delle due finestre, il vantaggio si inverte ovunque. Negli Stati Uniti la sola finestra a 126 sedute ha anche un errore lievemente inferiore alla media. La variante resta un'ipotesi. La prova non copre i 18 rinnovi TR di una, due o cinque sedute, troppo brevi per misurare la covarianza. A ottobre 2026 manca il rinnovo F7 seguente in USA e TR.

## L12 · L'aggiornamento giornaliero elimina lo scarto nominale e aumenta i movimenti richiesti

Sui 348 piani il nuovo fattore coincide con il precedente all'apertura. Dopo l'apertura cambia la distanza U93 e la revisione giornaliera ripristina per costruzione il budget assegnato. La versione congelata rispetta il budget esattamente in 2.592 giornate-piano, lo supera in 1.905 e resta sotto in 2.225. La revisione lo rispetta in tutte le 6.722 giornate-piano osservate. Le giornate sulle due configurazioni condividono lo stesso calendario e non forniscono repliche indipendenti.

| Paniere | Giornate-piano | Scarto pesi nativi (pb) | Scarto ET129 (pb) | Scarto aggiornato (pb) | Movimento ET129 → aggiornato (punti %) |
|---|---:|---:|---:|---:|---:|
| USA | 2.422 | 188,43 | 18,74 | 0 | 7,25 → 16,59 |
| EU | 2.462 | 24,20 | 9,42 | 0 | 5,13 → 10,19 |
| TR | 1.838 | 254,33 | 16,06 | 0 | 0,00 → 6,48 |

Il movimento teorico è la somma delle variazioni assolute giornaliere dei due pesi obiettivo all'interno di ogni piano, espressa in punti percentuali di capitale e poi mediata fra piani. Esclude il cambio iniziale e la liquidità. Il turnover effettivo dipenderebbe anche da prezzi, stop e vincoli di ribilanciamento. Le giornate si fermano al primo rinnovo o all'ultima seduta disponibile prima del saldo.

| Paniere | Quota investita ET129 → aggiornata | Concentrazione HHI ET129 → aggiornata |
|---|---:|---:|
| USA | 76,83% → 77,39% | 0,5724 → 0,5715 |
| EU | 89,84% → 89,83% | 0,5546 → 0,5537 |
| TR | 74,54% → 74,29% | 0,5561 → 0,5567 |

L'HHI somma i quadrati delle quote relative al solo capitale investito. La precisione giornaliera è un'identità del piano. Si può usare il calcolo come diagnostica degli scostamenti. Prima di disporre un ribilanciamento occorre misurare quanto budget si recupera al netto dei nuovi ordini. La perdita effettiva può superare il rischio nominale, per esempio quando un prezzo apre oltre la soglia.

## Diagnosi F7 · Dimezzare la stima non batte entrambi i controlli in alcun paniere

Errore quadratico medio dei differenziali lordi in punti percentuali².

| Paniere | Coppie | Zero | ET99 | Metà ET99 |
|---|---:|---:|---:|---:|
| USA | 57 | 276,288 | 275,327 | 275,680 |
| EU | 58 | 29,249 | 30,049 | 29,592 |
| TR | 55 | 61,634 | 61,048 | 61,297 |

L'ordine dei tre metodi si conserva sui 55 mesi comuni. In TR 18 rinnovi avvengono in anticipo. Su questi soli casi l'errore di ET99 a F7 vale 8,392 contro 8,465 prevedendo zero e 8,371 dimezzando la stima. Il sottogruppo è piccolo. Il calo dell'errore rispetto alla scadenza mensile dipende anche dalla durata dell'esposizione. Il vantaggio nel prevedere un differenziale e il risultato del trasferimento di peso in [ET129](../et129/README.md) possono avere segni diversi. Nessuna indicazione di variare i pesi.

## Controlli e replica

Il [secondo calcolo](rischio_check.py) usa le date di rinnovo dell'archivio Q e le serie di [ET126](../et126/build.py). Per L11 ricalcola le covarianze senza riempire i dati assenti. Per L12 ricostruisce le due allocazioni dall'allocazione nativa e dalla selezione PO, ripete le finestre da 64 chiusure per ciascuna giornata e controlla budget, frequenze e movimento dei pesi. Per F7 ricava il differenziale direttamente dalle due aperture. Le differenze massime sulle misure sono inferiori a 2,24 × 10⁻¹⁴ in termini relativi per L11, 3,42 × 10⁻¹² pb in valore assoluto per L12 e 2,51 × 10⁻¹² punti percentuali² in valore assoluto per F7. È una controverifica di calcolo sugli stessi input.

Dalla cartella di ricerca `et`, con gli [input ET129](../et129/inputs.sha256), le [coppie](../et129/out/pairs.csv), gli [esiti dei titolari](../et99/out/scored_held.csv) e i rispettivi programmi, eseguire i comandi seguenti.

```bash
python3 -B et130/rischio.py --lock
python3 -B et130/rischio.py --score
python3 -B et130/rischio_check.py
```

Le impronte per mese e piano fissano identificativi, stime e quote giornaliere su ogni periodo ricostruito. La seconda fase ripete il calcolo e controlla le impronte prima di leggere le perdite. Per la determinazione dei pesi giornalieri si usa soltanto quanto era noto prima della singola apertura.
