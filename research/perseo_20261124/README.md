# Perseo — checkpoint U20–U24, 24 novembre 2026

**Riferimento di ricerca dal 3 dicembre 2026.** Regole U90 con pesi momentum, panieri U91 USA76, EU159 e TR1848 e riserva europea EXSA.DE. Le curve U90 pubblicate si riferiscono ai cataloghi precedenti. [Panieri e verifica degli acquisti](u91/README.md). U75 è il controllo storico. [Decisione di promozione](U90_PROMOZIONE.md) · [Stato corrente](riferimento_ricerca.json)

Archivio della ricerca, non configurazione live. Il ramo parte da main a87e84bc4e53e94a4a4e4c5ecc157e338f2716a3; non modifica le automazioni OLC100.

- u20: codice, risultati dei 107 conti e tutti i 17 stati necessari al replay autonomo; vedere README_U20.md. Il riaddestramento dell'intera catena precedente richiede ancora U19, come dichiarato nel README originale.
- u21: ricerca bibliografica e benchmark ricalcolati.
- u22: filtro economico, esperimento negativo, conservato integralmente.
- u23: nove alternative e selezione annuale comune; 102 conti verificati. Trailing EU e rampa USA sono risultati locali, non una strategia unificata promossa.
- u24: prosecuzione su protezione condizionata e rientro; protocollo e risultati separati.

Gli stati U20 e gli input U22/U23 contengono prezzi, selezioni congelate e conti necessari a riprodurre i test. Non sono link a download privati. I riferimenti ai vecchi archivi nei documenti originali restano soltanto come provenienza. Gli artefatti sono immutati salvo l'esclusione delle cache Python e dei log operativi. Dati ridondanti identici sono deduplicati dal database Git.

Periodo 2 gennaio 2020–1 luglio 2026, EUR per EU/TR e USD per USA. I limiti dei dati e la precedente esplorazione dello storico sono documentati nei rapporti. Non esiste un holdout storico intatto. Nessuna nuova strategia è promossa solo perché vince in un paniere.

## Aggiornamento del 28 novembre 2026

**U44 con addestramento locale per paniere è il riferimento di ricerca per i prossimi test.** La [decisione](U44_PROMOZIONE.md) specifica la variante e il compromesso accettato. U38 resta il controllo storico. I [prossimi esperimenti](PROSSIMI_TEST_U44.md) partono dal conto U44 integrale su USA, Europa e Trade Republic.

| Versione | Evidenza |
|---|---|
| U44 | [Test USA originale](u44/RAPPORTO_PERSEO_U44.md) e [archivio completo](archivi/PERSEO_U44_VETO_ECONOMICO_USA_20261128.zip) |
| U45 | [Verifica comune sulle tre geografie](u45/RAPPORTO_PERSEO_U45.md) e [archivio completo](archivi/PERSEO_U45_VALIDAZIONE_TRE_PANIERI_20261128.zip) |
| U46 | [Replay integrale dal 2020 e test senza ticker imposti](u46/RAPPORTO_PERSEO_U46.md) e [archivio completo](archivi/PERSEO_U46_CAUSALITA_PREVISIONI_ALLOCAZIONE_20261128.zip) |

I tre ZIP conservano i file originali e i risultati di tutte le varianti, inclusi i risultati negativi. Le impronte per verificare gli archivi sono in [SHA256SUMS](archivi/SHA256SUMS). I documenti U44–U46 conservano le conclusioni valide alla data dei singoli test. Lo stato corrente è in [riferimento_ricerca.json](riferimento_ricerca.json).

## U47 · Verifica su U44

I tre esperimenti del piano sono stati eseguiti su USA, Europa e Trade Republic dal 2020. I risultati lasciano U44 come riferimento. Il [rapporto U47](u47/RAPPORTO_PERSEO_U47.md) contiene la diagnosi di overfitting, i confronti di allocazione, la decisione economica e la conferma del rientro. L'[archivio completo U47](u47/PERSEO_U47_TEST_SU_U44_20261128.zip) contiene codice, conti e verifiche. Le [tabelle integrali](u47/results/CONTI_INTERI.csv) riportano tutte le varianti e gli stress.

## U48 · Capacità predittiva e ranking dei ticker

U48 confronta la frequenza di addestramento e una stima della probabilità di vittoria fra candidati del Top 10, mantenendo U44 nel conto di controllo dal 2020 su USA, Europa e Trade Republic. Le alternative non mostrano un miglioramento comune nella selezione. Il [rapporto U48](u48/RAPPORTO_PERSEO_U48.md) e l'[archivio completo](u48/PERSEO_U48_RANKING_TICKER_20261128.zip) conservano prove, codice e risultati, incluso il [calendario predittivo comune](u48/results/CALENDARIO_PREDITTIVO_COMUNE.csv).

## U49 · Quando sostituire il secondo ETF

U49 misura il valore del calendario delle sostituzioni tenendo fisso il migliore concorrente nativo ammissibile. Il [rapporto U49](u49/RAPPORTO_PERSEO_U49.md), l'[archivio completo](u49/PERSEO_U49_QUANDO_CAMBIARE_20261128.zip) e le [curve sintetiche](u49/results/CONTI_INTEGRALI.csv) documentano i tre panieri dal 2020, 109 conti e il confronto fra scelta della data e scelta del titolo. U44 resta il riferimento.

## U50 · Conferma intermercato e ranking nella rosa di quattro

U50 riesamina i quattro sostituti ammissibili U49 con ETF affini degli altri panieri. Il [rapporto](u50/RAPPORTO_PERSEO_U50.md) riporta il confronto con prezzi locali e conferme permutate, il controllo di stabilità e il modello a due stadi. Tutti i conti conservano U44. L'[archivio completo](u50/PERSEO_U50_CONFERMA_INTERMERCATO_20261128.zip) contiene codice, risultati e controlli sui tre panieri dal 2020.

## U51 · Ranking del primo ETF e della coppia

U51 valuta la scelta del primo ETF, del secondo e della coppia a partire dalla graduatoria nativa, dalla storia di cluster e da quella individuale. La [prova su solo A](u51/RAPPORTO_PERSEO_U51.md) con graduatoria nativa migliora i conti di Europa e Trade Republic nei quattro scenari e replica U44 negli USA. Il [pacchetto completo](u51/PERSEO_U51_RANKING_INTEGRALE_20261129.zip) conserva tutti i conti e le verifiche. I risultati restano ricerca retrospettiva.

## U52 · Decisione sulla promozione

U52 replica la scelta di A di U51, la estende alla prima data disponibile e misura la scelta della coppia dal conto pre-ordine. L'avvio anticipato perde CAGR in Europa e peggiora il MaxDD su Trade Republic. Il modello congiunto non mostra vantaggio replicabile sui tre panieri. **U44 resta il riferimento di ricerca.** Il [rapporto](u52/RAPPORTO_PERSEO_U52.md) e il [pacchetto completo](u52/PERSEO_U52_CONFERMA_COPPIA_20261129.zip) riportano tutti i risultati.

## Riesame della ricerca e proposta successiva

Il [riesame al 29 novembre 2026](riesame_20261129/RIESAME_PERSEO.md) confronta le evidenze archiviate, ricostruisce la sequenza U20–U52 e mantiene U44 locale come riferimento. Sono disponibili la [matrice delle versioni](riesame_20261129/MATRICE_VERSIONI.md), l'[indice dei rami](riesame_20261129/INDICE_GITHUB.csv) e il [disegno proposto per U53](riesame_20261129/PROPOSTA_U53.md).

## U53 · Rientro dopo uno stop

Il [rapporto U53](u53/RAPPORTO_PERSEO_U53.md) confronta quattro destinazioni allo stesso rientro U44. L'ETF simile migliora il conto europeo nei quattro scenari. I conti USA e Trade Republic e l'analisi di concentrazione mantengono U44 locale come configurazione di ricerca comune. Il [pacchetto completo](u53/PERSEO_U53_RIENTRO_20261129.tar.xz) contiene codice, curve e prove.

## U54 · Momento del rientro

Il [rapporto U54](u54/RAPPORTO_PERSEO_U54.md) confronta un'attesa di una o tre sedute e un'attesa con conferma, sempre sullo stesso ETF. In 48 conti e 139 rientri appaiati emerge un vantaggio di CAGR USA per la conferma con esecuzione ordinaria, che si inverte con una seduta di ritardo. U44 locale resta il riferimento. Codice, protocollo e tabelle sono in [U54](u54/README.md).

## U55 · U53 Europa fuori campione

Il [rapporto U55](u55/RAPPORTO_PERSEO_U55.md) ricostruisce il ranking LOCAL U19 europeo da luglio a ottobre 2026 e confronta U53 con U44 fino al 12 novembre. I due rientri su VVSM.DE non trovano un ETF con volatilità ammissibile secondo U53. I conti coincidono nei quattro scenari. U44 resta il riferimento e U53 resta una candidata alla verifica su nuovi rientri.

## U56 · Estensione europea senza LSEG

Il [rapporto U56](u56/RAPPORTO_PERSEO_U56.md) estende il confronto su EU165 fino al 26 novembre. Nelle dieci sedute aggiunte non si osservano nuovi stop o rientri. U44 e U53 coincidono nei quattro scenari.

## U57 · Accordo dei modelli da ETF Trader V2

Il [rapporto U57](u57/RAPPORTO_PERSEO_U57.md) confronta il trasferimento Stage19 su 48 conti e il consenso sui sostituti di B in 203 stati U50. La concentrazione su A guadagna CAGR solo negli USA con l'esecuzione immediata a fronte di un drawdown più profondo. Le sostituzioni proposte su B perdono contro il mantenimento nei tre panieri. U44 resta il riferimento.
