# ET198 ed ET199 · Liquidità e affidabilità storica

22 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Piano depositato prima dei calcoli](https://github.com/AM1975MA/Test/blob/b79412994794222adc1eb2a260b29802e2eda283/research/perseo_20261124/et/et198/PIANO.md) · [Metodo del segnale](SEGNALE.md) · [Revisione indipendente](REVISIONE.md) · [Fonti](FONTI.txt) · [Impronte](RISULTATI.txt).

**Decisione di ricerca.** Mantenere visibile il catalogo completo. Utilizzare L come confronto di capienza nelle simulazioni. Non adottare la sostituzione automatica né il veto adattivo. UNICA resta il riferimento, UO la prima variante per la simulazione futura e X l'alternativa da seguire in parallelo. Nessun avvio di V01 o autorizzazione al conto reale.

## ET198 · Il vincolo sull’ordine

### 1. Qualità e volume

TR, dal 2 gennaio 2024 al 2 novembre 2026. A riproduce i prezzi nominali di ET196, L limita le quote acquistate al 5% della mediana delle 20 sedute precedenti. Q richiede anche dati presenti in 54/60 e 18/20 sedute affidabili, ultima compresa, e sospende gli aumenti se la seduta precedente è anomala. S cerca una linea della stessa famiglia nell'ipotesi di ingresso con ordine da tagliare. Cambia al massimo un titolare per seduta. Gli aumenti successivi sullo strumento già detenuto restano soggetti al limite. Prima di ogni cambio si usano solo eseguiti precedenti, quantità richieste e apertura di riferimento. Si aggiornano il codice e gli avvisi nella sequenza continua del titolare e si ricalcolano gli ordini. La famiglia è una classificazione ricostruita a posteriori.

[Metriche e quattro scenari](out/metriche.csv) · [Pressione sui volumi](out/volume.csv) · [Riduzioni](out/audit_tagli.csv). Nel catalogo base i casi titolo-seduta con scambi lordi sopra il 100% del volume osservato passano da 9 a 3 sommando i tre modelli, senza casi di soli acquisti sopra il 100% con L. Le vendite, compresi gli stop, restano libere. Questi tre casi impediscono di considerare i risultati eseguibili integralmente.

### 2. Sostituzioni e dati mancanti

[Unica occasione condivisa](out/audit_cambi.csv) nel catalogo ordinario il 4 febbraio 2025, famiglia MSCI USA, su UNICA e UO. Per UO, con circa 10.940 euro richiesti a fronte di una capienza stimata di 5.115, il cambio permette un acquisto di circa 10.868 euro. X non cambia. S contro Q migliora il CAGR di 0,33 punti con UNICA e 0,31 con UO. Fra i 90 panieri S batte Q in 47, 48 e 14 casi, senza superare tutti i criteri su alcun paniere. Le 864 sostituzioni totali includono stress e ripetizioni.

**Diagnosi successiva.** Il 6 marzo 2026 la fonte ha solo 563 strumenti con controvalore positivo. Il 9 marzo Q blocca due acquisti per ciascun modello nel catalogo ordinario. La regola riguarda la copertura generale della fonte. Si osserva anche una lacuna il 24 ottobre 2025. Nella verifica Qd si mantengono le ultime 60 sedute affidabili durante la lacuna, continuando a richiedere la quotazione all'esecuzione. Il CAGR torna identico a L sul catalogo ordinario. Sd con sostituzione arriva a 64,81%, 68,34% e 72,99%. Questa verifica esplorativa non sostituisce il test primario e non giustifica l’uso di prezzi obsoleti.

### 3. Confronto operativo

CAGR nominali annui dopo costi simulati. Capitale iniziale 10.000 euro, quote intere con margine temporaneo 5%, un euro per eseguito, 15 punti base per lato più 10 sugli stop. Cassa infruttifera e distribuzioni lorde separate. Imposte escluse. [Confronti appaiati](out/confronti.csv) · [Bande ET198](out/bande198.csv).

| Modello | A | L | Q | S | S batte L sui panieri |
|---|---:|---:|---:|---:|---:|
| UNICA | 62,22% | 64,52% | 62,30% | 62,62% | 29/90 |
| UO | 66,26% | 68,00% | 65,76% | 66,07% | 29/90 |
| X | 72,77% | 72,99% | 71,72% | 71,72% | 11/90 |

Nessuna variante Q o S supera L sul catalogo. Il fatto che L abbia un rendimento storico maggiore di A non valida il 5% come fonte di rendimento. Il vantaggio relativo si inverte togliendo i tre mesi più favorevoli.

## ET199 · Prevedibilità storica adattiva

### 4. Quanto è persistente la capacità di ordinare?

[Metodo](SEGNALE.md) · [Diagnosi](out/segnale_diagnosi.csv) · [Cronologia](out/segnale_storia.csv). Si registra quanto ciascuna famiglia ha rispettato la previsione ORIG a 20 sedute. Si dà maggior peso ai dati recenti, con emivita di 12 mesi e attenuazione per le storie brevi. Il filtro H esclude per un mese il quinto peggiore fra le famiglie classificate con almeno 12 esiti maturi. Le escluse continuano ad aggiornarsi. Su TR, 640 famiglie distinte escluse almeno una volta e 1.022 rientri. La correlazione media fra punteggio storico e accordo futuro dei ranghi è 0,096 su TR, 0,139 su EU e 0,076 su USA.

### 5. Il segnale migliora?

[Misure per area](out/segnale.csv) · [Confronti puntuali](out/segnale_blocchi.csv) · [Anni](out/segnale_anni.csv) · [Mesi completi](out/completi.csv). Il rapporto segnale/rumore è la media delle correlazioni mensili per ranghi (IC) divisa per la deviazione standard campionaria. Extra è il rendimento medio dei primi dieci meno la mediana dell’elenco a 20 sedute, prima dei costi.

| Area | IC intero → H | Segnale/rumore intero → H | Extra intero → H |
|---|---:|---:|---:|
| TR | 0,122 → 0,130 | 0,345 → 0,340 | 1,91% → 2,36% |
| EU | 0,040 → 0,069 | 0,180 → 0,298 | 0,28% → 0,42% |
| USA | 0,108 → 0,124 | 0,346 → 0,348 | 1,04% → 0,66% |

Su TR H supera 90/90 esclusioni casuali abbinate per IC medio e 53/90 per segnale/rumore. L’IC è più variabile. H manca il criterio congiunto contro l’intero. L'Extra migliora in 21/34 mesi. La differenza media è +0,45 punti, intervallo puntuale al 95% da +0,02 a +0,91. Con la stessa mediana di riferimento il vantaggio si riduce a +0,40 punti, intervallo da −0,02 a +0,83. I dati mancanti incidono. Il filtro scarta il 22,00% del decile vincente e la migliore famiglia in 9/34 mesi. In EU il miglioramento è più netto, ma resta una misura di graduatoria. Nessuna simulazione operativa TR è attribuita agli altri mercati.

### 6. La graduatoria si traduce in valore?

H usa L come riferimento di esecuzione. La nuova selezione cambia le famiglie in 15 piani su 43. [Coppie](out/coppie.csv) · [Mesi](out/mesi.csv) · [Dipendenza](out/dipendenza.csv) · [Bande ET199](out/bande199.csv).

| Modello | CAGR L → H | Calo L → H | Sharpe L → H | Sortino L → H | H batte L nei 90 panieri | H batte i 90 casuali sul catalogo |
|---|---:|---:|---:|---:|---:|---:|
| UNICA | 64,52 → 50,71% | 20,17 → 18,43% | 1,848 → 1,424 | 5,646 → 4,452 | 14 | 35 |
| UO | 68,00 → 53,08% | 20,17 → 18,43% | 1,861 → 1,437 | 5,940 → 4,660 | 13 | 35 |
| X | 72,99 → 69,98% | 19,26 → 19,01% | 1,954 → 1,739 | 6,122 → 5,817 | 33 | 53 |

Primo gruppo di 90 con le stesse disponibilità di partenza, secondo con esclusioni casuali di pari numero per gruppo di famiglie mature. H è indicato da L199 nei CSV. A199 ripete il filtro senza capienza e resta sotto A sul catalogo in tutti i modelli. X supera la mediana casuale di 2,52 punti con H ma perde 3,02 punti rispetto al catalogo con L. Settembre 2024 è il mese peggiore in termini relativi. Senza quel mese, il saldo relativo cumulato di X passa da −4,86% a +11,40%. Per UNICA e UO resta negativo. La sensibilità alle poche occasioni mancate sconsiglia un veto automatico.

Le bande simultanee di entrambe le prove includono zero a 3, 6 e 12 mesi. I panieri condividono 34 mesi di mercato già esaminati. I risultati sono simulazioni su volumi e prezzi Xetra indicativi. Mancano quotazioni denaro/lettera, profondità, negoziabilità storica, cessazioni ed eseguiti TR. La revisione verifica il calcolo sullo stesso campione.

**Proposta da approvare separatamente.** Valutare il punteggio come spareggio fra candidati simili, mantenendo visibili i titolari e misurando la variazione sui singoli piani. Confrontare anche il semplice monitoraggio senza intervento e mantenere il test sui nuovi dati separato.
