# Verifica dei conti F19

Il verificatore ricostruisce la contabilità a partire dagli eseguiti. Usa il calendario e il riferimento H di F06, le barre di F08, le distanze da W31, il piano Z di F13 e i registri simulati. Non importa il simulatore né i modelli di F19.

Dalla radice della replica, con le asserzioni attive, eseguire

```bash
export OPENBLAS_NUM_THREADS=1
python3 -B f19/audit/collaudo.py
python3 -B f19/audit/verifica.py orig sim8 sim13r sim17r sim19 f19/audit TR USA EU
```

Per ripetere soltanto il controllo su Z e g usare `solo-controlli` al posto di `sim19` e scegliere un’altra cartella di uscita. La verifica completa richiede gli archivi privati dei saldi, degli ordini, delle azioni, delle attese e degli eventi interni delle stime, oltre ai CSV degli esiti. Tutti i percorsi usano gli stessi identificativi, pesi e quote di Z.

## [Conti, esecuzioni e rinvii](totali.csv)

Ogni regola comprende 31 composizioni per quattro scenari e quattro ripartenze del solo catalogo nel 2024. Le copie di Z e g in F19 devono riprodurre esattamente ogni saldo e ogni eseguito degli archivi originari. Le repliche non aumentano il numero di conti distinti.

- La verifica ricostruisce gli intervalli di possesso, la cassa precedente all’asta, gli stacchi e il valore delle quote in apertura. Per ciascun saldo richiede uno scarto assoluto inferiore a 0,0000001 unità locali. Riconcilia anche le misure degli esiti CSV per i vari periodi.
- Per gli ordini controlla quote intere, commissioni, limiti di partecipazione, prezzo massimo di acquisto, ritardi e capienza di cassa senza usare gli incassi della stessa asta. Verifica gli stop compresi i parziali, le uscite residue e le conferme dei rientri.
- Per ogni rotazione registrata ricava dal conto il patrimonio di vigilia, il prezzo di ingresso del detenuto, la liquidità e le quote. Ricalcola le due gambe principali, escluso l’indice, con la soglia dell’1% per i piccoli ritocchi. Verifica il limite di riduzione netta del 5% sul piano libero da blocchi. Per Z la colonna `eventi` comprende le rotazioni interne dei percorsi lunghi c1 e c2. Per le otto varianti include le decisioni esterne, comprese quelle immediate. Per g il registro delle rotazioni non è previsto.
- Verifica che il primo rinvio sia successivo alla maturazione di almeno dodici eventi interni alla prima seduta del mese, inclusi i cinque giorni di separazione. Per R richiede sempre tre sedute dopo tale soglia. Confronta gli eseguiti fino alla vigilia del primo rinvio e i saldi fino all’apertura di quel giorno, rispetto a g per P e a Z per le altre regole. In assenza di rinvii il confronto copre l’intero conto.
- I giorni effettivi di attesa devono partire dall’asta indicata, essere consecutivi, rispettare la durata concessa e non presentare eseguiti ordinari. Si controllano la stabilità delle posizioni attive obiettivo escluso l’indice e l’interruzione dell’episodio in presenza di uno stop. `abbreviati` conta gli episodi durati meno delle sedute previste, incluse eventuali troncature a fine campione. `stop_in_attesa` conta gli eseguiti di protezione nei giorni di attesa.

## [Misure dei cataloghi e delle metà](misure.csv)

Per ogni area e scenario sono ricostruiti i dieci criteri contro Z e contro g. Il filtro dei mesi forti deriva da H c1. I rendimenti composti moltiplicano i rapporti fra saldi. I costi sono le somme delle commissioni rapportate al saldo iniziale di ciascun mese, in punti percentuali. Le colonne `ord22` e `ord47` riguardano i mesi ordinari nelle finestre comuni di 23 e 47 mesi, con numerosità locali in `n22` e `n44`. Le colonne `tutti30_Z` e `tutti30_g` contano le metà con dieci criteri superati su dieci. Un controllo confrontato con sé stesso ne supera sei, perché per i due rendimenti ordinari e i due costi è richiesto un miglioramento stretto.

## [Collaudo](collaudo.csv) e limiti

Per ciascuna area 35 perturbazioni artificiali introdotte in memoria alterano saldi, ordini, piani, rotazioni, tempi di stima o attese. Si verificano anche le commissioni dei mesi sui due intervalli.

Il controllo di quantità usa il tetto del piano ridotto in caso di allarme sistemico acuto. Non ricostruisce tutte le richieste senza eseguito, le giornate successive di difesa, ogni eventuale blocco dell’indice passivo o la causa esatta di ogni interruzione. L’analisi resta condizionata ai prezzi simulati e alle rotazioni registrate. Non certifica la disponibilità storica sul broker, l’eseguibilità reale o l’indipendenza statistica del campione.
