# Perseo U63 · Accelerazione e scelta locale

30 novembre 2026. **L'accelerazione era già nel modello.** Lo schema congelato TR 2026 contiene due misure esplicite a 5/21 e 21/63 sedute, anche come percentile relativo o scarto dalla distribuzione. Il ramo Hybrid usa anche l'accelerazione del gruppo di strumenti simili. Tutti i 12 modelli Extra Trees TR 2026 ispezionati impiegano variabili di accelerazione nei loro nodi. Contare i nodi documenta l'uso effettivo, senza attribuire loro la variazione della previsione del singolo ETF. [Verifica](results/QA.json) · [Dettaglio](results/USO_FEATURE_TR.csv)

### Le due selezioni del catalogo TR

Il Top 2 locale sono i primi due ETF per punteggio Perseo tra i candidati TR. Il piano U44 è misto e può portare in TR le esposizioni scelte in USA attraverso proxy locali. Nel luglio 2026 il ranking TR sceglieva XSMI (azionario Svizzera) e CD91 (miniere d'oro), mentre il piano U44 conteneva WMIN (miniere globali) e VVSM (semiconduttori). Le graduatorie locali U19 su TR usano anche gruppi di strumenti costruiti a partire dal riferimento europeo. Nessun titolo USA viene imposto al conto che impiega la sola graduatoria locale. U44 e il conto locale sono modelli diversi. [Regole di trasferimento](../u20/RAPPORTO_PERSEO_U20.md)

### Era possibile accorgersi dello scarto?

Ho congelato una misura unica: rendimento logaritmico delle ultime 21 sedute meno quello delle 21 precedenti. Confronto la media dei nomi del piano con quella dei primi due locali, anche in agosto quando il piano includeva tre prodotti. Si decide usando esclusivamente le chiusure antecedenti l'apertura. La misura 21/21 è aggiuntiva rispetto agli indicatori già presenti.

| Decisione TR | Accelerazione piano / locale, punti log | Rendimento successivo piano / locale |
|---|---:|---:|
| Luglio | −14,31 / −3,35 | −8,86% / +0,02% |
| Agosto | +0,23 / +0,85 | +15,27% / +30,87% |
| Settembre | +28,85 / +32,24 | −8,43% / −3,03% |
| Ottobre | +5,33 / +6,41 | −8,36% / −14,46% |

La nuova regola sceglieva il locale in tutti e quattro i mesi, con tre decisioni favorevoli. A pesi uguali e prima di costi e protezioni avrebbe dato +8,57% rispetto a −11,85% del piano. In agosto bastavano 0,62 punti di differenza tra le accelerazioni per decidere. In ottobre sbagliava. Ritardando di una seduta gli stessi piani, la differenza di rendimento cumulato si riduce da 20,42 a 8,00 punti. Attendere cinque sedute per decidere avrebbe portato a −7,70%. Le due accelerazioni preesistenti, ricostruite sulle serie U59 di ogni singolo prodotto, davano indicazioni opposte tra loro in tutti i quattro mesi. I valori del 30 giugno coincidono con gli input U19 originali. Nel file si trovano entrambi i segnali e le serie per strumento. [Titoli e segnali](results/TR_TITOLI.csv)

Nello storico da gennaio 2020 a giugno 2026, limitando alle date in cui entrambe le alternative sono misurabili, la stessa regola contro il piano ottiene circa 0,00 punti log al mese negli USA (71 mesi), −0,57 in Europa (44) e −0,41 su TR (52). Gli intervalli al 95% della specifica primaria includono lo zero. I quattro mesi finali erano già stati esaminati. I prezzi TR sono proxy Xetra. Per il confronto puro di selezione i nomi del piano sono congelati per il ciclo, inclusi i titolari iniziali soggetti a mantenimento temporaneo.

### Risultato senza scelte importate

La seconda prova sceglie sempre tra i primi dieci del singolo paniere con 75% del rango nativo e 25% del rango di accelerazione. Prima di commissioni il valore medio mensile della coppia rispetto alla classifica locale iniziale peggiora di 0,14 punti log negli USA, 0,22 in Europa e 0,08 su TR. Da luglio a ottobre su TR il differenziale è −0,22 punti log al mese. Il segnale che spiega lo scarto fra selezione mista e locale non migliora la coppia già scelta all'interno di TR.

A 15 pb per lato più un'unità per ordine, nel conto locale equiponderato senza stop né difesa, il CAGR storico passa dal 43,88% al 41,54% negli USA, dal 20,18% al 16,77% in Europa e dal 13,03% all'11,41% su TR. Su TR i quattro cicli recenti passano da +7,54% a +6,42% netti. Gli arrivi a mercato, i pesi e i costi sono identici nei due bracci. Le aperture assenti rinviano l'ordine secondo le stesse regole U62. **Nessuna promozione del sovrappeso 25% dell'accelerazione.** [Confronti predittivi](results/SINTESI.csv) · [Conto locale](results/CONTO_RANKING_LOCALE.csv)

### Riproduzione

Preparare i prezzi come in [U62](../u62/README.md), incluse le serie per ISIN in cache_tr/frames prodotte da U59. Per verificare gli alberi occorre anche PERSEO_U19_MODELLI_TR.zip, con gli hash originali nel manifest TR_2026. Dalla directory di lavoro dei prezzi eseguire in ordine test_accelerazione.py, verifica.py e conto_locale.py, ciascuno con --inputs seguito dal percorso degli archivi. Il protocollo è stato fissato prima del calcolo del nuovo segnale. La tabella per strumento sugli indicatori già esistenti e la verifica degli alberi sono diagnostiche. [Protocollo](PROTOCOLLO.md) · [Tutti i cicli](results/CICLI.csv) · [Tutte le graduatorie](results/RANKING.csv)
