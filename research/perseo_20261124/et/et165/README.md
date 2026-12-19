# Perseo · ET165 A–E · 19 dicembre 2026

**La partecipazione merita una verifica autonoma sulle rotazioni europee. La PCA non offre un miglioramento robusto.** UNICA e gli altri layer restano congelati. Nessun nuovo CAGR. [Protocollo](https://github.com/AM1975MA/Test/blob/2f7a944ffbd110e3a5a4a3bc72aba633830d5412/docs/perseo/esperimenti/2026-12-19_ET165ABCDE_v1.md) · [Previsioni bloccate prima della misura](https://github.com/AM1975MA/Test/commit/63e26b9d204ffabfafd904d9de9d223cd5e4d9d6).

## Lettura pratica

Un gruppo è in ritardo quando nelle cinque sedute precedenti ha avuto una forza relativa cumulata non positiva. Il recupero richiede un percorso medio superiore al paniere nelle cinque sedute successive all’ingresso, a partire dall’apertura. Un gruppo può quindi recuperare terreno anche perdendo meno del mercato. Per il singolo ETF il riferimento è il suo gruppo.

Tre domande bastano per leggere il segnale di partecipazione. Quanto è rimasto indietro il gruppo? Quante famiglie del gruppo battono il mercato? La partecipazione si sta allargando o si concentra su pochi strumenti? Il modello considera anche la dispersione. Non è emersa una soglia universale di maggioranza o accelerazione. Le etichette sono statistiche e possono riflettere valuta, paese, durata o settore.

### A · Sensibilità al calendario

Primo decile del modello completo ET164 su TR. Differenze in punti base del percorso medio log di cinque sedute. Prima del rinnovo si usa il vecchio piano, senza anticipare il nuovo. Si osservano 33 rinnovi con sedute precedenti valutabili, 34 da zero in avanti.

|Sedute dal rinnovo|−3|−2|−1|0|+1|+2|+3|
|---|---:|---:|---:|---:|---:|---:|---:|
|Rispetto al paniere|14,20|20,74|13,76|7,26|−5,87|−6,92|12,71|
|Rispetto ai controlli per rischio|8,38|4,17|1,38|1,26|1,18|−2,22|1,38|

Al rinnovo 202 controlli su 1.000 raggiungono ET164. Non scegliere retrospettivamente la data migliore. Il calendario P01 termina in ottobre 2026. Non sono disponibili nuove date indipendenti in questo archivio.

### B e C · Rotazione e diffusione

Tutti gli 84.278 ETF-piano idonei del 2022–2026. Al rinnovo si costruiscono gruppi disgiunti sulle famiglie P01, con metodo di Ward sulle distanze da correlazioni di rendimenti depurati dal movimento medio. Numero iniziale pari alla radice arrotondata delle famiglie. Si riallocano gruppi con meno di quattro famiglie al gruppo più correlato tra quelli sufficientemente grandi. Le repliche restano nel test ma insieme valgono una famiglia nella media. I gruppi cambiano solo al rinnovo. Si usano tutti i prezzi precedenti disponibili. Valori mancanti nei rendimenti centrati entrano come zero per correlazioni e PCA. Sulle somme storiche i buchi contribuiscono zero. La partecipazione a cinque giorni richiede cinque rendimenti osservabili. Nessun uso delle classificazioni retrospettive di ET163.

|2024–ottobre 2026|USA|EU|TR|
|---|---:|---:|---:|
|Gruppi medi per rinnovo|9,0|10,3|31,8|
|Stabilità fra rinnovi, indice di Rand corretto|0,993|0,914|0,797|
|Esiti validi ETF rispetto al gruppo|53.960|103.607|919.891|
|Gruppi in ritardo valutabili, osservazioni|3.264|3.625|11.586|
|ETF in ritardo valutabili, osservazioni|26.710|49.974|458.864|

Si scartano dalle etichette dei gruppi le date con meno del 60% di peso osservato nel gruppo. Il percorso assoluto è quello di ET164, media dei cinque log rapporti fra chiusure e apertura iniziale. Si sottrae il percorso del paniere ponderato per famiglie per il test tra gruppi B, quello del gruppo per il test interno I. Ogni ETF riceve la sua previsione. I gruppi includono il titolo e le repliche nel computo della media. Per I si confrontano solo titoli del medesimo gruppo. Nessuna coppia come esempio di addestramento.

### D · Quale informazione anticipa i recuperi

Sei modelli lineari Ridge su etichetta binaria, penalità 0,01, soglia 0,5 per il segno. Addestramento su tutti gli esiti relativi non nulli maturi, valutazione primaria sui ritardatari. A ogni rinnovo si ricalcolano media, scala e coefficienti con le statistiche cumulative dal 2022. Nessun azzeramento. Standardizzazione e imputazione alla media solo dal training. I punteggi non sono probabilità calibrate.

AUC media per seduta. 0,50 è il riferimento casuale. Per I si fa prima la media tra gruppi con almeno un successo e un insuccesso. Per B si valutano 609, 668 e 703 giornate rispettivamente, per I 710, 719 e 714.

|Input|USA tra|EU tra|TR tra|USA dentro|EU dentro|TR dentro|
|---|---:|---:|---:|---:|---:|---:|
|Forza a 5 e 21 sedute|0,472|0,494|0,503|0,496|0,498|0,498|
|Con accelerazione a 5|0,467|0,501|0,500|0,497|0,497|0,497|
|Con diffusione|0,496|0,539|0,504|0,498|0,500|0,494|
|Solo PCA 1|0,494|0,505|0,490|0,485|0,485|0,499|
|Solo PCA 3|0,480|0,505|0,485|0,499|0,488|0,504|
|Diffusione e PCA|0,483|0,545|0,482|0,499|0,493|0,492|

Diffusione include forza e accelerazione, saldo dei segni relativi delle famiglie a 1 e 5 sedute, variazione del saldo a 5, dispersione e interazione del saldo con la forza a 5. Diagnosi supplementare aggiungendo un input per volta in EU. Il saldo a 5 porta l’AUC da 0,501 a 0,522, quello a 1 a 0,510, la variazione a 0,508 e la dispersione a 0,505. Senza condizionare sulla forza, il semplice aumento del saldo produce recuperi nel 48,86% dei casi contro 50,40% quando non aumenta. Nessuna regola meccanica di acquisto.

### PCA e semplicità

PCA dei rendimenti relativi standardizzati sullo storico precedente al piano, tra gruppi e separatamente sui membri di ciascun gruppo. Si ricostruisce il movimento di ogni serie con la prima componente oppure le prime tre. Si usano forza e accelerazione della ricostruzione, invarianti al cambio di segno degli autovettori. Il modello completo include entrambe le versioni.

|Quota media storica rappresentata|USA|EU|TR|
|---|---:|---:|---:|
|Tra gruppi, una componente|50,7%|37,5%|36,6%|
|Tra gruppi, tre componenti|75,1%|63,1%|58,3%|
|Dentro i gruppi, una componente|49,3%|39,9%|34,7%|
|Dentro i gruppi, tre componenti|82,8%|70,3%|58,4%|

Sono quote di variabilità storica, non percentuali di successo.

### E · Verifica del valore aggiunto

Differenza primaria di AUC dopo aver aggiunto la PCA alla diffusione. Intervalli simultanei al 95% con correzione Bonferroni su sei confronti e 2.000 campioni bootstrap circolari di blocchi di tre rinnovi.

|Paniere|Tra gruppi|Dentro i gruppi|
|---|---:|---:|
|USA|−0,0130 [−0,0398, +0,0124]|+0,0017 [−0,0182, +0,0199]|
|EU|+0,0059 [−0,0466, +0,0583]|−0,0069 [−0,0173, +0,0023]|
|TR|−0,0212 [−0,0375, −0,0041]|−0,0018 [−0,0050, +0,0015]|

In EU l’AUC tra gruppi della diffusione è 0,519 / 0,534 / 0,568 nel 2024, 2025 e 2026 parziale. Accuratezza bilanciata 51,41%, con PCA 51,87%. Il test supplementare sul primo gruppo sceglie il miglior punteggio fra i ritardatari prima di vedere l’esito e richiede almeno due candidati valutabili. Su 718 date EU la diffusione ottiene 55,57% contro il 50,04% atteso scegliendo a caso tra i ritardatari, differenza descrittiva con intervallo a blocchi da +2,82 a +8,58 punti, senza correzione per le analisi aggiuntive. Con PCA 54,87%. Per anno la diffusione ottiene 57,48%, 50,60%, 59,15%. In media +4,44 punti base di percorso rispetto agli altri candidati inclusa la selezione, ma −0,58 nel 2025. Ai rinnovi 19 successi su 34. In USA 47,95% contro 49,29%, TR 49,22% contro 48,49%. Date sovrapposte e storico riutilizzato.

Per il primo decile ETF somma a peso uguale dei punteggi tra e dentro. Confronto diagnostico con 1.000 percorsi casuali giornalieri di pari numerosità per cella, quartili di beta e volatilità individuale ex ante, costi esclusi. Le celle non garantiscono la stessa covarianza. Gli esiti mancanti non si sostituiscono. Copertura del decile completo 100%, 97,0% e 91,8%. In TR per ET164 una data senza esiti del decile è omessa. Il numero di percorsi che raggiungono il modello completo è 355 / 385 / 1.000. Rendimenti in punti base del percorso medio, non rendimenti di un conto.

|Differenza giornaliera rispetto al caso per rischio|USA|EU|TR|
|---|---:|---:|---:|
|ET164 completo|−3,18|+3,13|+2,81|
|ET165 diffusione|+0,83|−0,93|−0,78|
|ET165 diffusione e PCA|+0,42|+0,17|−2,04|

**Ripresa proposta ET166.** Verificare su nuove date il recupero del primo gruppo EU senza PCA, confrontando forza e diffusione per famiglie. Misurare separatamente il rendimento del gruppo e la scelta dell’ETF al suo interno, includendo costi e rischio prima di qualsiasi proposta operativa.

### Replica

Dalla directory et usare bash et165/replica.sh nel workspace con ET164 ricostruito e archivio Q privato. Verifiche di maturazione e conteggi per 204 aggiornamenti, verifica diretta del primo fit dei sei casi con errore sotto 3,0 × 10⁻⁸, controllo indipendente delle AUC al rinnovo. I messaggi di media indefinita riguardano dati non disponibili o confronti con una sola classe. Nessuna revisione esterna. Predizioni nel pacchetto privato per piano, seduta, indice di gruppo o ticker, colonne strength, accel, breadth, pc1, pc3, full. I file per piano contengono indici ticker Q, g per l’appartenenza e first per la prima seduta. I dati Q restano privati. File summary e tests per i criteri principali, control per il calendario, readout, yearly, renewal e ablation per le analisi aggiuntive.
