# Verifica dei conti F20

Il verificatore ricostruisce la contabilità a partire dagli eseguiti. Usa i calendari e il riferimento H di F06, le barre di F08, le distanze da W31, il piano Z di F13 e i registri simulati. L’implementazione deriva dai controlli di F17–F19. Il verificatore non importa il simulatore o i modelli.

Dalla radice della [replica](../REPLICA.md), con le asserzioni attive, eseguire

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B f20/audit/collaudo.py
python3 -B f20/audit/verifica.py orig sim8 sim13r sim17r sim20 f20/audit TR USA EU
python3 -B f20/audit/rami.py f20/audit TR USA EU
```

Per ripetere soltanto il controllo su Z e g usare `solo-controlli` al posto di `sim20` nella seconda riga Python e scegliere un’altra cartella di uscita. La verifica completa richiede gli archivi privati dei saldi, degli ordini, delle azioni, delle attese, dei rami e degli eventi interni delle stime, oltre ai CSV degli esiti e agli eventi congelati di F19 sotto sim19. I file dei confronti della generazione precedente non producono conti aggiuntivi.

## [Contabilità ed esecuzioni](totali.csv)

Ogni regola comprende 31 composizioni per quattro scenari e quattro ripartenze del solo catalogo nel 2024. Le copie di Z e g devono riprodurre esattamente ogni saldo e ogni eseguito degli archivi originari. Le 768 repliche dei due riferimenti sono conteggiate una volta sola. B, E, L e V mantengono le regole ordinarie di Z quando si astengono. P mantiene quelle di g. Un’astensione esegue il piano di riferimento secondo vincoli e capienza.

- Si ricostruiscono gli intervalli di possesso, la cassa precedente all’asta, gli stacchi e il valore delle quote in apertura. Per ciascun saldo si richiede uno scarto assoluto inferiore a 0,0000001 unità monetarie locali. Si riconciliano gli esiti per periodo.
- Per ogni ordine si verificano quote intere, commissione unica per eseguito, limiti di partecipazione, prezzo massimo di acquisto, ritardo e cassa disponibile senza riciclare il ricavato della stessa asta. Sono inclusi gli stop, i parziali, le uscite residue e le conferme dei rientri.
- Per ogni rotazione si ricavano dai movimenti del conto il patrimonio di vigilia, il prezzo di apertura della posizione detenuta, la liquidità e le quote. Il controllo ricostruisce le due gambe principali, escluso l’indice, con la soglia dell’1% per i piccoli ritocchi. Verifica il limite di riduzione netta del 5% sul piano libero da blocchi. Per Z la colonna `eventi` comprende le rotazioni interne dei percorsi lunghi c1 e c2. Per le cinque varianti include le decisioni esterne, comprese quelle immediate. Per g il registro delle rotazioni non è previsto.
- Il primo rinvio deve seguire la maturazione di almeno dodici eventi interni alla prima seduta del mese del piano, inclusi i cinque giorni di separazione. Per E, L, V e P devono già essere maturate anche otto previsioni emesse con almeno dodici esiti disponibili. Gli eventi di stima sono verificati direttamente contro l’archivio F19.
- Il confronto comprende gli eseguiti fino alla vigilia del primo rinvio e i saldi fino all’apertura di quel giorno, rispetto a g per P e a Z per B, E, L, V. In assenza di rinvii copre l’intero conto. Per le sei coppie ottenute con B, E, L, V, si riscontrano anche le proposte e i saldi fino alla prima divergenza di durata. Se E diverge da B per la prima volta, B deve aver deciso il rinvio ed E deve averlo scartato.
- I giorni effettivi di attesa devono partire dall’asta indicata, essere consecutivi, rispettare la durata concessa e non presentare eseguiti ordinari. Si controllano la stabilità delle posizioni attive obiettivo escluso l’indice e l’interruzione dell’episodio in presenza di uno stop. `abbreviati` conta gli episodi durati meno delle sedute previste, incluse eventuali troncature a fine campione. `stop_in_attesa` conta gli eseguiti di protezione nei giorni di attesa.

## [Misure dei cataloghi e delle metà](misure.csv)

Per ogni area e scenario sono ricostruiti i dieci criteri contro Z e contro g. Il filtro dei mesi forti deriva da H c1. I rendimenti composti moltiplicano i rapporti fra saldi. I costi sono le somme delle commissioni rapportate al saldo iniziale di ciascun mese, in punti percentuali. Le colonne `ord22` e `ord47` riguardano i mesi ordinari nelle finestre comuni di 23 e 47 mesi, con numerosità locali in `n22` e `n44`. Le colonne `tutti30_Z` e `tutti30_g` contano le metà con dieci criteri superati su dieci. Un controllo confrontato con sé stesso ne supera sei, perché per i due rendimenti ordinari e i due costi è richiesto un miglioramento stretto.

## [Rami isolati di P](rami.csv)

Per i percorsi lunghi si verifica la maturazione di ogni episodio a dieci aperture, l’assenza di esiti per le origini incomplete e la durata effettiva dei rinvii. Le coppie di durate contigue che terminano anticipate lo stesso giorno devono coincidere in saldo e spesa. Le colonne con composizioni 1 e 30 separano catalogo e insieme delle metà.

Quando manca un ulteriore rinvio prima dell’apertura finale, il conto continuo replica esattamente il ramo con g scelto da P. Il controllo di saldo e commissioni riguarda le righe `ramo_scelto`, di cui `rinvii_verificati` effettivamente differite. Sul prefisso comune fino al primo rinvio si verifica anche il ramo immediato rispetto al conto g, indicato da `immediato_g`. I due controlli possono riguardare lo stesso episodio. Non tutti i percorsi alternativi sono osservabili nel conto continuo.

La [sensibilità supplementare](omissioni.csv) misura il vantaggio composto di P rispetto a Z e a g, per i soli cataloghi, in punti percentuali. Il confronto esclude per entrambi i conti il singolo mese o i tre mesi più favorevoli a P in termini di differenziale logaritmico. Le posizioni degli altri mesi restano quelle registrate. L’omissione dei tre mesi è una diagnosi aggiuntiva a consuntivo.

## [Collaudo](collaudo.csv) e limiti

Per ciascuna area 42 perturbazioni artificiali introdotte in memoria alterano saldi, ordini, piani, rotazioni, tempi di stima, confronti fra coppie o attese. Si verificano anche le commissioni dei mesi sui due intervalli.

Il controllo di quantità usa il tetto del piano ridotto in caso di allarme sistemico acuto. Non ricostruisce tutte le richieste senza eseguito, le giornate successive di difesa, ogni eventuale blocco dell’indice passivo o la causa esatta di ogni interruzione. L’analisi resta condizionata ai prezzi simulati e alle rotazioni registrate. Non certifica la disponibilità storica sul broker, l’eseguibilità reale o l’indipendenza statistica del campione.
