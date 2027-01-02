# PR7 · Paniere TR completo e trenta metà

2 gennaio 2027 · chat ETF dopo [PR6](../pr6/README.md). [Piano](PIANO.md) · [Supplemento](SUPPLEMENTO.md) · [Replica](REPLICA.md)

## 1. In quali mesi si apre lo scarto?

Riferimento invariato. Due sedute dal piano, 10.000 € il 2 gennaio 2020, fino all’apertura del 2 novembre 2026. Nessun tetto ai volumi, quote intere, 1 € e 15 pb per eseguito più 10 pb sulle uscite protette. Saldi simulati prima delle imposte. Rendimento composto dei gruppi fissi di 22, 47, 13 mesi di PR5. Lo zero richiede che gli input siano già disponibili, manca la prova oraria.

| TR completo | 22 | 47 | 13 | Saldo |
|---|---:|---:|---:|---:|
| G6B | +1,37% | +27,55% | +578,26% | 87.692 € |
| RQK | +6,92% | +27,03% | +578,57% | 92.162 € |
| RQK meno G6B | +5,55 punti | −0,51 punti | +0,32 punti | +4.470 € |

| Media dei 30 conti | 22 | 47 | 13 | Saldo |
|---|---:|---:|---:|---:|
| G6B autonomo | −10,35% | −18,10% | +408,72% | 36.600 € |
| RQK autonomo | −10,00% | −17,91% | +406,21% | 36.701 € |

Il completo supera tutte le 30 metà per entrambi i modelli ai tre ritardi anche guardando solo ai 47 mesi. A due sedute per G6B lo scarto di 51.092 € si ripartisce in 7.388 € nei 22, 26.356 € nei 47 e 17.348 € nei 13. Dicembre 2023, gennaio 2024 e settembre 2024 sono i tre mesi più favorevoli al completo nei sei confronti. Per G6B a due sedute contribuiscono per il 46,79% del divario. Neutralizzando i tre rendimenti dopo la simulazione e ricomponendo i restanti mesi, lo scarto rimane di 17.412 €. Si tratta di due calcoli diversi.

[Saldi, estremi e cali](out/divario.csv) · [Blocchi](out/blocchi.csv) · [Mesi](out/mesi.csv) · [Anni](out/anni.csv) · [Neutralizzazioni](out/senza.csv)

## 2. Titoli disponibili, scelte e gestione

Su 1.848 serie W17 le 15 divisioni separano 1.216 famiglie in metà di 919–929 titoli. L’indice passivo è ammesso anche fuori maschera. Per costruzione rimane disponibile metà del peso attivo del completo. Per G6B a due sedute il 93,61% di quel peso corrisponde a ETF presenti anche nella selezione della metà quando l’ETF è ammesso, a prescindere dal peso assegnato. Il 46,80% del peso iniziale è quindi ancora rappresentato. Non è una percentuale di eseguiti.

| Passaggi a due sedute | Saldo | Variazione |
|---|---:|---:|
| G6B completo | 87.692 € | |
| Cambiare solo i nomi assenti usando le proposte delle metà | 51.789 € | −35.904 € |
| Usare tutte le scelte e i pesi delle metà | 43.171 € | −8.618 € |
| Usare anche le quote indice, i freni e gli stop delle metà | 36.600 € | −6.571 € |

Gli ultimi tre saldi sono medie. Si usano valori prima dell’arrotondamento. Il primo passaggio pesa il 70,27%, 72,07% e 84,59% a ritardi 2, 1, 0. Invertendo l’ordine dei sostituti costa 37.058 € a due sedute. Il peso di un singolo passaggio dipende dal percorso. Mediando i due ordini fra scelta con pesi e gestione sul divario a due sedute, le due componenti valgono 35.989 € e 15.103 €. Senza costi lo scarto sale a 65.709 €. Il rinvio RQK aumenta il divario rispetto a G6B di 4.369 €, 9.144 € e 13.016 € ai tre ritardi. I controlli K, RQ e rinvio spostato sono in tabella.

[Presenza](out/presenza.csv) · [Conti](out/incroci.csv) · [Passaggi](out/passaggi.csv) · [Concentrazione](out/concentrazione.csv)

## 3. Due controlli di sviluppo

### Voto delle metà

Nel completo dimezzare il peso attivo se il titolo riceve meno di otto conferme su 15 porta 90.656 € a due sedute, con +0,84, +1,05, +11,50 punti su 22, 47 e 13. Peggiora il saldo a una seduta. Nelle metà, esclusa la propria e richieste almeno sette conferme su 14, i saldi medi perdono 3.509, 2.636 e 1.944 €. I 47 recuperano circa tre punti ma i 13 ne perdono da 59 a 73. Anche la riduzione proporzionale dello stesso budget evidenzia il costo nei rialzi. Esito sfavorevole per l’adozione. [Dettagli](out/conferma.csv)

### Separare chi calcola il segnale da chi può eseguirlo

Con il piano completo e gli acquisti attivi limitati alla metà, si cerca il sostituto più simile usando le sole 63 variazioni fino alla vigilia. Servono correlazione ≥0,90 e scarto quadratico medio entro metà della deviazione standard. Soglie di G3 senza filtri di volume. Il sostituto resta fino all’uscita, a conflitti o a indisponibilità del prezzo precedente. Due controlli in assenza di corrispondenza, ripiego sulla proposta della metà o in cassa.

| Ritardo | Media G6B autonoma | Ripiego locale | Ripiego in cassa | 22 cassa | 47 cassa | 13 cassa |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 36.600 € | 72.636 € | 73.917 € | −4,99% | +30,12% | +497,41% |
| 1 | 39.459 € | 90.037 € | 93.027 € | −9,01% | +33,66% | +662,90% |
| 0 condizionato | 35.104 € | 76.962 € | 91.933 € | −12,15% | +46,02% | +617,12% |

Entrambi i ripieghi battono la metà autonoma in 30 saldi su 30 ai tre ritardi. A due sedute il recupero del divario iniziale è rispettivamente il 70,53% e il 73,04%. Con il secondo ripiego 29 su 30 migliorano i 47. Rispetto alla semplice cassa per ogni nome mancante (34.918 €), i sostituti portano altri 38.999 €. Tutte le metà ricevono informazioni dal completo e condividono la storia. Le bande simultanee sul saldo comprendono zero. Il test mostra trasferibilità a strumenti simili sul campione. Non dimostra che si possa reperire lo stesso segnale su dati nuovi.

I tre maggiori contributi contabili a due sedute valgono in totale 47.849 € su 51.092 € netti, dopo compensazioni. La classifica è retrospettiva. Escludendo i tre ETF solo dalle operazioni del completo e lasciandone il peso in cassa il saldo scende a 30.370 €. Usando sostituti simili il saldo risale a 83.059 €. Il calcolo dei segnali vede ancora i titoli esclusi. Le rispettive medie dei 30 sono 29.383 € e 36.404 €. Le metà con almeno due di quei tre ETF superano la complementare in 11 casi su 15.

[Sostituti](out/simili.csv) · [Rispetto alle metà autonome](out/rispetto_autonomi.csv) · [Verifiche](out/controlli_proxy.csv) · [Inclusioni](out/presenze3.csv) · [Coppie](out/coppie3.csv)

## Decisione

G6B resta il riferimento e RQK il candidato. Prima di intervenire sul conto, verificare su periodi nuovi se i temi emergono anche togliendo i singoli titoli dalla costruzione delle graduatorie. Mantenere separati i 22 difficili dai 47 e dai 13. Ripetere il confronto con piani datati, senza selezionare il ritardo ex post. Il test TR20 su un paniere distinto di 20 ISIN e con modelli ristimati resta separato. I risultati PR7 derivano da piani conservati e da un catalogo ricostruito a posteriori.
