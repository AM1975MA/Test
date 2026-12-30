# Verifica dei conti F21

Il verificatore ricostruisce le disponibilità e le quote a partire dalle esecuzioni. Usa i calendari e il riferimento H di F06, le barre di F08, le distanze da W31, il piano Z di F13 e i registri simulati. La contabilità deriva dai controlli di F17–F20. Le funzioni F21 sulle aperture, i limiti di peso, gli stop e le vendite parziali sono implementate separatamente in [rischio.py](rischio.py). Il verificatore non importa il simulatore o gli stimatori.

Dalla radice della [replica](../REPLICA.md), con le asserzioni attive, eseguire

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B f21/audit/collaudo.py
python3 -B f21/audit/verifica.py orig sim8 sim13r sim17r sim21 f21/audit TR USA EU
```

Per ripetere soltanto il controllo su Z e g usare `solo-controlli` al posto di `sim21` nella seconda riga Python e scegliere un’altra cartella di uscita. La verifica completa richiede gli archivi privati dei saldi, degli ordini, dei piani, delle vendite parziali e degli stop cumulativi, oltre ai CSV degli esiti. La revisione delle stime interne è distinta da quella dei conti.

## [Contabilità ed esecuzioni](totali.csv)

Ogni regola comprende 31 composizioni per quattro scenari e quattro ripartenze del solo catalogo nel 2024. Le copie di Z e g devono riprodurre esattamente ogni saldo e ogni eseguito degli archivi originari. Le 768 repliche dei due riferimenti sono conteggiate una volta sola.

- Si ricostruiscono gli intervalli di possesso, la cassa precedente all’asta, gli stacchi e il valore delle quote in apertura. Per ciascun saldo si richiede uno scarto assoluto inferiore a 0,0000001 unità monetarie locali. Si riconciliano gli esiti per periodo.
- Per ogni ordine si verificano quote intere, commissione unica per eseguito, limiti di partecipazione, prezzo massimo di acquisto, ritardo e cassa disponibile senza riciclare il ricavato della stessa asta. Sono inclusi i parziali, le uscite residue e le conferme dei rientri.
- Le ultime 22 aperture valide consecutive fino alla vigilia del piano producono la dispersione delle 21 variazioni giornaliere e i rendimenti a 5 e 21 sedute. Se la finestra è incompleta, il verificatore controlla l’uso della distanza del 9% e della classificazione incerta senza accelerazione. Le condizioni di incertezza e accelerazione sono riesaminate per ogni peso al rinnovo del piano. Si verificano anche le esenzioni attribuite allo stile V e il trasferimento dello stile ai percorsi A e P.
- Il controllo ricostruisce la data di prima entrata e le chiusure ammissibili. Verifica gli stop eseguiti e l’innesco degli allarmi rimasti in coda, anche in mancanza di capienza. Per un titolo che rimane in portafoglio dopo uno stop la coda inizia al primo allarme e rimane attiva fino alla liquidazione. Non si conta un nuovo allarme durante tale periodo. La colonna `cumulativi` conta gli allarmi in cui la soglia è salita grazie alla protezione cumulativa. La colonna `solo_cum` conta il sottoinsieme in cui la protezione giornaliera da sola non sarebbe scattata. Le colonne `soglie_alzate_eseguite` e `solo_cum_eseguiti` richiedono anche l’esecuzione, almeno parziale, nella medesima seduta.
- Per ogni vendita frazionata registrata si ricostruiscono il patrimonio di vigilia, i lotti in essere, le due componenti principali escluse quelle sull’indice e i vincoli di selezione. Si controllano il limite di riduzione netta sul piano libero da blocchi, la quota da rinviare e la quantità venduta tenendo conto dei volumi. La colonna `parziali` conta le decisioni con almeno una quota rinviata. La colonna `parziali_limitate` conta fra queste le vendite eseguite per una quantità inferiore a quella richiesta all’asta.
- Per ciascuna delle 36 coppie fra g e le otto varianti si riscontrano gli eseguiti fino alla vigilia della prima differenza fra pesi, stop cumulativi o vendite parziali e i saldi fino all’apertura di quel giorno. In assenza di differenze il controllo copre l’intero conto. La colonna `coppie` attribuisce ogni confronto alla seconda regola nell’ordine g, S, M, F, C, T, V, A, P. I saldi confrontati in più coppie ricorrono più volte in `saldi_comuni`.

## [Misure dei cataloghi e delle metà](misure.csv)

Sono ricostruiti i dieci criteri storici contro Z e contro g. Il filtro dei mesi forti deriva da H c1. I rendimenti composti moltiplicano i rapporti fra saldi. I costi sono le somme delle commissioni rapportate al saldo iniziale di ciascun mese, in punti percentuali. Le colonne `ord22` e `ord47` riguardano i mesi ordinari nelle finestre comuni di 23 e 47 mesi, con numerosità locali in `n22` e `n44`. Le colonne `tutti30_Z` e `tutti30_g` contano le metà con dieci criteri superati su dieci. Un controllo confrontato con sé stesso ne supera sei, perché per i due rendimenti ordinari e i due costi è richiesto un miglioramento stretto.

Per F21 il controllo misura anche i rendimenti da gennaio 2022 fino a novembre 2023 e dicembre 2024, il massimo calo locale in quei 36 mesi e le sedute con distanza dall’ultimo massimo di almeno 63 sedute. I massimi includono i pareggi. Si conta dal saldo successivo a quello di inizio gennaio 2022 fino al saldo iniziale di gennaio 2025 incluso. La colonna `stallo36` conserva la storia dal 2020, mentre `stallo36_locale` riparte dal primo saldo di gennaio 2022.

## [Collaudo](collaudo.csv) e limiti

Per ciascuna area 38 perturbazioni artificiali introdotte in memoria alterano saldi, ordini, piani, confronti di prefissi, soglie di stop o vendite frazionate. Si verificano anche le commissioni dei mesi sui due intervalli e la durata dello stallo con contatore sequenziale.

Il controllo di quantità usa il tetto del piano ridotto in caso di allarme sistemico acuto. Non ricostruisce tutte le richieste senza eseguito, le giornate successive di difesa, ogni eventuale blocco dell’indice passivo o tutte le circostanze in cui una vendita frazionata avrebbe potuto essere ammessa. L’analisi resta condizionata ai prezzi simulati e alle rotazioni registrate. Non certifica la disponibilità storica sul broker, l’eseguibilità reale o l’indipendenza statistica del campione.
