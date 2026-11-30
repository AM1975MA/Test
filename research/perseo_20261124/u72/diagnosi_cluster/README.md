# Quale decisione limita la scelta dei vincitori?

Ho ripreso le coppie della regola finale U72 in tutte le 82 rotazioni locali da gennaio 2020 a ottobre 2026. Per ciascun cluster, il suo rappresentante in questo controllo è il primo ETF del gruppo nella graduatoria U72 congelata per quel mese. Ho verificato che ognuno dei due ETF effettivamente scelti fosse proprio il rappresentante del suo cluster. Il gruppo è il cluster di correlazione storico già usato per il veto. Le sue dimensioni e la sua composizione cambiano.

### Primi due assoluti del mese successivo

| Dentro la rosa dei primi 100, su 164 posti | USA | Europa | TR |
| --- | ---: | ---: | ---: |
| Decisioni U72 effettive | 17 | 19 | 15 |
| Stessi due gruppi scelti da U72, ETF migliore con il senno di poi | 20 | 28 | 16 |
| Stesso rappresentante U72 di ogni gruppo, due gruppi migliori con il senno di poi | 129 | 86 | 89 |
| Gruppi e titoli scelti perfettamente a posteriori | 142 | 129 | 116 |

Per superare il 70% servono 115 centri. Sulla rosa ristretta TR bisognerebbe catturare almeno 115 dei 116 centri accertati disponibili. Nell’intera graduatoria il massimo sale da 116 a 132. Tenendo un solo rappresentante per gruppo, il limite sull’intera graduatoria è 131 USA, 89 Europa e 103 TR. Sulla rosa dei primi 100, anche assegnando un successo potenziale a ciascun esito di prezzo ignoto, un solo rappresentante per gruppo dà al massimo 90 centri in Europa e 96 su TR. Sull’intera graduatoria il limite ottimista con un solo rappresentante è 93 in Europa e sale a 150 su TR, dove entrano strumenti con esiti ignoti. Per questo il limite di 103 su TR descrive i successi accertati. Per inseguire i primi due assoluti prenderei in esame anche rappresentanti alternativi.

### Miglior quarto del paniere

| Dentro la rosa dei primi 100, su 164 posti | USA | Europa | TR |
| --- | ---: | ---: | ---: |
| Decisioni U72 effettive | 69 | 65 | 73 |
| Stessi due gruppi, ETF perfetto al loro interno | 77 | 81 | 78 |
| Stessi rappresentanti, scelta perfetta dei gruppi | 164 | 160 | 164 |

I limiti dicono dove cambiare la decisione per rendere possibile un miglioramento. Scoprire a posteriori i due gruppi giusti fra molti ha per costruzione più libertà di cercare due ETF in gruppi già fissati. Nei primi 100 ci sono in media 53 gruppi USA, 34 Europa e 48 TR. I due gruppi scelti contengono in media rispettivamente 2,3, 4,1 e 3,0 candidati ciascuno. Questi limiti non stimano quanto sia prevedibile il gruppo. Anche spostando acquisto e vendita di una seduta, un ETF perfettamente scelto nei due gruppi effettivi dà solo 15, 28 e 16 centri assoluti.

### Esperimento suggerito

Formare i gruppi nell’intero catalogo locale deduplicato prima di abbreviare la lista. Prevedere per ogni gruppo la probabilità che almeno uno dei suoi candidati finisca nei primi due assoluti, usando inizialmente una rosa per gruppo fissata a un massimo di due rappresentanti preordinati. Misurare il tasso anche a parità di numero di rappresentanti e contro un controllo basato sulla sola dimensione. Mantenere il quarto migliore come misura parallela. Usare caratteristiche economiche e comportamentali misurabili alla singola data senza trasferire l’identificativo numerico di un cluster da un mese o mercato all’altro. Un segnale nuovo da mettere alla prova è la conferma della forza relativa da parte di strumenti con esposizione equivalente negli altri panieri, aggiornati prima dell’ordine e ricondotti a una sola famiglia economica. Esporre copertura e risultati anche per i gruppi senza conferme esterne.

Tenere fissa la scelta attuale del ticker nella prima prova, cambiare unicamente l'ordine dei gruppi, confrontare con U72 sulle stesse rotazioni. Nella seconda prova riaddestrare anche la scelta fra i due rappresentanti, usando solo esiti locali maturi. Isolare quanto aggiunge la conferma fra mercati con un controllo identico che usa soltanto dati locali. Confrontare centri assoluti, centri nel quartile, qualità dell’intera graduatoria e copertura alle due esecuzioni. Stimare le differenze appaiate per blocchi di mesi. I periodi passati servono a sviluppare il modello. La promozione richiede conferma su date successive. Il confronto economico resta a pesi e gestione identici, dopo la verifica della previsione.

[Esiti mensili](MESI.csv.gz) · [Totali per periodo, esecuzione e perimetro](SINTESI.csv) · [Calcolo](diagnosi.py). Per replicare dalla directory di replay, eseguire il comando seguente con gli input descritti nel [README U72](../README.md).

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python "$U72/diagnosi_cluster/diagnosi.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI" --out "$OUT"
```

Le righe optimistic=0 contano solo successi accertati; optimistic=1 tratta come potenziali successi gli esiti non disponibili. La modalità ottimista fornisce un limite largo e non ricostruisce un ordinamento congiunto degli esiti mancanti. I campi random_member sono successi attesi scegliendo uniformemente un ETF nei due gruppi effettivi o in due gruppi distinti uniformi. Nessun nuovo modello è stato addestrato per calcolare questi limiti.
