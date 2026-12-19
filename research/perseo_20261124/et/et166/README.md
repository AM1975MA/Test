# Perseo · ET166 A–E · 19 dicembre 2026

**Il distacco anticipa un certo recupero relativo negli USA. Da solo non giustifica un ordine di acquisto o vendita.** Il gruppo europeo scelto con la diffusione rimane più interessante della variante arricchita con la struttura PCA. Nessuna promozione, UNICA e layer operativi congelati.

[Protocollo](https://github.com/AM1975MA/Test/blob/36eb25629c2cb1b4c8d2e0c8989156986138fcfb/docs/perseo/esperimenti/2026-12-19_ET166ABCDE_v1.md) · [Impronte delle previsioni prima della misura](https://github.com/AM1975MA/Test/commit/fc4ed052f487f71da60851211bc317e5b374d6b5).

## A · Verifica della rotazione europea

Tutti gli 84.278 ETF-piano idonei di ET165. Stesso calendario Q D2, gruppi Ward statistici aggiornati al rinnovo. Apprendimento cumulativo dal 2022, valutazione dai piani 2024 a ottobre 2026. Non sono disponibili nuovi piani P01. Ricalcolo storico, nessuna conferma indipendente. Il recupero richiede che il percorso medio log di cinque chiusure rispetto all’apertura di ingresso superi quello del paniere dopo cinque sedute di forza relativa non positiva.

Il primo gruppo EU scelto dalla diffusione recupera in 399 date su 718 (55,57%) contro il 50,04% atteso scegliendo a caso tra i gruppi in ritardo. Ai rinnovi 19 su 34. Percentuali su cinque calendari distanziati di cinque sedute 59,4 / 56,2 / 52,1 / 52,4 / 57,6%. Per anno ET165 57,48 / 50,60 / 59,15% (ultimo parziale). Differenza media di percorso rispetto agli idonei in ritardo +4,44 punti base. Rispetto a mille controlli condizionati per rischio +5,87 punti base nelle date confrontabili (85,1%). Tre controlli raggiungono il punteggio, su uno storico condiviso.

## B–D · Struttura dei gruppi

PCA su 63 variazioni log giornaliere di chiusura per famiglia, centrate e normalizzate a norma unitaria. I dati mancanti centrati valgono zero. Le finestre locali descrivono lo stato presente, il training non perde osservazioni mature. Livelli di concentrazione della prima componente, entropia normalizzata, log rapporto tra primi due autovalori e partecipazione effettiva normalizzata, pari all’inverso della somma delle quarte potenze dei pesi diviso per le famiglie. Dinamica mediante differenze a cinque sedute e angolo fra primi autovettori corretto per il segno arbitrario. Se i primi autovalori sono vicini l'orientamento può risultare instabile.

Ridge su esito binario, penalità 0,01, normalizzazione sul training. A ogni rinnovo solo esiti con quinta chiusura precedente alla prima apertura del piano. 102 aggiornamenti per modello, nessun esempio di training su coppie. Replica del modello base ET165 verificata entro 10⁻⁶. Gruppo in ritardo selezionato prima di conoscere gli esiti, almeno due gruppi valutabili. Le date disponibili possono differire di un giorno tra varianti.

|Recupero del primo gruppo|USA|EU|TR|
|---|---:|---:|---:|
|Diffusione ET165|47,95%|55,57%|49,22%|
|Più livelli PCA|47,95%|49,65%|48,52%|
|Più dinamica PCA|49,08%|53,20%|50,56%|
|Più entrambi|49,65%|51,32%|49,79%|
|Variazione su date comuni, punti percentuali|+1,69|−4,32|+0,56|
|Intervallo simultaneo|−5,43 a +7,12|−9,30 a +0,78|−3,30 a +4,68|

Nessun incremento robusto. I controlli per rischio di gruppo usano le mediane di beta e volatilità dei membri. Il controllo USA ha solo il 30,2% di copertura per la base.

## E · Allontanamento di un ETF dal gruppo

Alla chiusura precedente si misura lo scarto cumulato delle ultime cinque sedute rispetto al movimento atteso. La prima componente è stimata sulle 63 sedute anteriori a queste cinque. Dal suo punteggio giornaliero viene esclusa l’intera famiglia del titolo. I pesi storici sono stimati sul gruppo incluso il titolo. La regressione individuale del rendimento log sul fattore dei compagni ha intercetta e richiede almeno 50 osservazioni e il 60% dei compagni disponibili. Lo scarto è diviso per la deviazione standard giornaliera dei residui moltiplicata per radice di cinque. La scala è descrittiva, non un test di normalità.

z ≥ +1 indica forza inattesa, z ≤ −1 debolezza inattesa. Si entra ipoteticamente all’apertura successiva e si valuta la quinta chiusura. 1.080.013 esiti validi su 1.163.740 origini ETF-giorno. Si richiedono apertura, cinque chiusure e volumi positivi. Il conteggio degli eventi include ripetizioni dello stesso ticker in giorni vicini.

|Misura|USA|EU|TR|
|---|---:|---:|---:|
|Deboli / forti valutabili|8.725 / 8.653|15.978 / 15.312|124.328 / 123.359|
|Probabilità storica di rialzo dei deboli|56,94%|58,26%|57,97%|
|Probabilità storica di rialzo dei forti|54,35%|55,73%|56,93%|
|Rendimento medio debole, pb|33,63|32,04|27,58|
|Rendimento medio forte, pb|11,15|19,64|23,56|
|Deboli positivi oltre 30 pb|48,09%|49,76%|48,64%|
|Forti positivi oltre 30 pb|45,30%|46,58%|47,42%|
|Log rendimento forte meno debole, stesso gruppo e giorno, pb|−19,84|−7,49|−6,52|
|Intervallo simultaneo, pb|−38,92 a −1,11|−21,25 a +6,07|−17,71 a +4,00|
|Media semplice dei compagni al posto della PCA, pb|−13,13|−8,43|−8,03|
|Solo primo attraversamento, PCA, pb|−3,38|−3,34|−8,84|

Le medie semplici dei rendimenti per evento differiscono dal confronto primario logaritmico. Per il confronto primario si richiedono forti e deboli nello stesso gruppo e nella stessa data, con pari peso ai gruppi e poi alle date. 709 / 718 / 713 date. Bootstrap circolare di 2.000 campioni a blocchi di tre rinnovi, correzione Bonferroni sui sei confronti principali. Lo storico riutilizzato e le prove precedenti restano un limite.

Negli USA il differenziale è −14,50, −24,38 e −20,82 pb nei tre anni. Nei cinque calendari distanziati varia da −34,97 a −8,29 pb. Rispetto alla media semplice la differenza su date comuni è −6,32 pb con intervallo da −17,59 a +1,94. Il contributo esclusivo della PCA resta incerto. Con soglia ±2 il differenziale USA è −25,12 pb con intervallo che include zero. Anche il primo attraversamento da sotto soglia, rispetto al giorno precedente, non supera il controllo in nessun mercato. Al rinnovo il gruppo può cambiare.

Diagnosi aggiuntiva USA sui casi persistentemente sotto −1. Se il distacco aumenta si osserva +38,08 pb medi, se diminuisce +28,68 pb. Per i forti persistenti +4,95 e +11,41 pb. Nessuna conferma indipendente di questi sottogruppi. Un restringimento dello scarto e un rialzo assoluto sono eventi diversi.

### Rischio e costi

Controlli casuali per singolo evento tra altri ETF del gruppo esclusa famiglia, beta entro 0,25 e volatilità tra 0,8 e 1,25 volte, 1.000 estrazioni per evento su esiti disponibili. Vantaggio log medio dei deboli +6,89 / +4,56 / +3,89 pb, copertura 84,46 / 93,90 / 97,38%. Forti −5,14 / −3,07 / −3,47 pb. I sorteggi condividono la stessa storia e i costi dipendono dalle operazioni effettive.

Con 15 pb per lato sottratti linearmente, i rendimenti medi dei deboli scendono a +3,63 / +2,04 / −2,42 pb prima di ticket e imposte. Non si detraggono due volte i costi nel confronto tra alternative. Nessuna simulazione short o di capitale composto. Selezionare un fondo invece di un altro e disinvestire una posizione già aperta sono decisioni diverse. La quota di rialzi dei forti resta oltre il 50% in ogni paniere.

Esempi storici nel file examples, il distacco massimo in ciascuna direzione per giorno, selezionato prima dell’esito. Il 3 gennaio 2024 USA, VTV a +3,25 ha poi perso lo 0,19%, MTUM a −2,06 ha guadagnato il 2,79%. Appartengono a gruppi diversi e illustrano solo la scala.

### Verifiche e ripresa

La verifica SVD ha riprodotto 298 distacchi con errore massimo inferiore a 1,2 × 10⁻⁷ dopo avere allineato il trattamento dei dati mancanti nel calcolo di verifica. Nessuna revisione esterna. Restano i limiti storici di ammissibilità, prezzi rettificati e sovrapposizione degli esiti. Proposta ET167 su nuove date, verificare separatamente il vantaggio della sostituzione a rinnovo già previsto e il recupero dei deboli nel gruppo scelto con diffusione, con confronto semplice e costi incrementali.

Da et eseguire bash et166/replica.sh con NumPy 2.3.5 e pandas 2.2.3, previsioni P01 et119 e archivi privati Q ed ET165 nelle posizioni di inputs.sha256. I blocchi per piano contengono S (livelli, variazioni e angolo), Z (PCA, media), path e end (percorso medio e terminale log), ymd (date di entrata). Ordinamento degli strumenti in et165, campo tick negli indici dell’archivio Q. Le matrici pred seguono l’ordine base, levels, change, full. I file turn mostrano le diagnosi di movimento, matched i controlli, spread e group_summary gli intervalli. random conserva totali per estrazione e giorno. I dati Q non sono inclusi.
