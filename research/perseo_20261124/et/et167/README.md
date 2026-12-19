# Perseo · ET167 A–E · 19 dicembre 2026

**Mantenere UNICA invariata.** La dinamica dello scostamento dal gruppo non offre un vantaggio direzionale dimostrato rispetto alla sola distanza. La maggiore accuratezza a tre classi con il contesto di gruppo dipende soprattutto dal riconoscimento della fascia neutra.

[Protocollo](https://github.com/AM1975MA/Test/blob/9191f2457920f2ac243a65d093ce81873d5170f4/docs/perseo/esperimenti/2026-12-19_ET167ABCDE_v1.md) · [Impronte precedenti al punteggio](https://github.com/AM1975MA/Test/commit/235aa5afc484fbe2089f468f5e1c23ac568a25fe).

## Perimetro e limiti

Tutti gli 84.278 ETF-piano idonei P01 di ET165–166. Previsioni da gennaio 2024 ai piani di ottobre 2026, 1.080.013 esiti validi su 1.163.740 osservazioni giornaliere. Storico già usato. Non ci sono date P01 successive nell’archivio. Nessun aggiornamento di UNICA o degli altri layer. Conti separati in USD per USA e in EUR per EU e TR. Un punto base (pb) è 0,01 punti percentuali. Gli esiti sovrapposti non sono prove indipendenti.

## A e B · Stati ed escursioni

Distanza z di ET166, scarto di cinque sedute normalizzato rispetto alla prima componente del gruppo, escludendo dal punteggio corrente la famiglia del titolo. Velocità e accelerazione sono differenza prima e seconda giornaliera di z. Per ogni ticker si mantiene la continuità fra piani consecutivi. Un cambio di gruppo può modificare lo scarto. Le derivate non sono attribuite ai ticker appena entrati fino a quando c’è storia sufficiente. Stato da 0 a 7 con bit 4, 2, 1 per distanza, velocità e accelerazione positive. Zeri e valori mancanti non entrano negli otto stati ma restano nel classificatore con imputazione. Escursioni oltre ±1. Si osservano durata, massimo assoluto, somma delle eccedenze e distanza dal picco. La durata si azzera al rientro o alla perdita di osservabilità.

Rendimenti lordi medi in pb da apertura successiva a quinta chiusura per z ≤ −1. Sono osservazioni di ETF-giorno, non operazioni consecutive.

|Durata corrente|USA|EU|TR|
|---|---:|---:|---:|
|1 seduta|34,05|28,88|24,45|
|2–3|36,42|33,28|31,32|
|4–5|31,32|33,57|30,92|
|6 o più|23,62|39,87|19,91|

Il caso USA con z ≤ −1, velocità positiva e accelerazione negativa mostra 58,46 pb lordi su 370 osservazioni. Il percorso log medio relativo al gruppo è −4,09 pb nel 2024, +22,05 nel 2025 e +30,79 nel 2026 parziale. Stato individuato a posteriori, senza conferma negli altri panieri. Nessuna regola operativa. I file states contengono tutti gli stati. In extreme_state il segno è quello della distanza, con valori assoluti 1, 2, 3, 4 per le combinazioni di velocità e accelerazione −−, −+, +−, ++. In depth i tre intervalli del picco sono [1,1,5), [1,5,2) e almeno 2. In duration i codici da 1 a 4 seguono la tabella.

## C · Rientri e persistenza

Primo ingresso con z precedente disponibile, cinque successive letture di z nello stesso piano. Le etichette descrivono il distacco mobile, non il prezzo. Cinque sedute dopo, la finestra che definisce z ha sostituito tutte le osservazioni iniziali. Anche la sola uscita di uno shock dalla finestra può dare un rientro. Il passaggio dal lato opposto ha precedenza. Falso rientro significa aver lasciato la fascia iniziale per poi tornarvi. Gli episodi iniziati vicino al rinnovo non entrano in questa misura.

|Esito|USA|EU|TR|
|---|---:|---:|---:|
|Valutabili / inizi|5.164 / 6.726|9.655 / 12.866|78.455 / 106.973|
|Dentro ±1 alla fine|66,6%|67,7%|68,8%|
|Falso rientro|6,8%|6,6%|6,3%|
|Persiste sullo stesso lato|9,4%|7,4%|7,5%|
|Oltre il limite opposto|17,1%|18,2%|17,4%|

Controllo aggiuntivo sulle quattro classi, Brier multiclass più basso è migliore. Frequenze storiche contro modello dinamico, rispettivamente 0,51352 e 0,51326 in USA, 0,50001 e 0,50006 in EU, 0,48675 e 0,48690 in TR. I punteggi Ridge sono lineari e non calibrati, il valore è la somma media degli errori quadratici rispetto alle quattro indicatrici. Il vantaggio è trascurabile.

## D · Previsione BUY, HOLD, SELL

Classi di ricerca sul rendimento assoluto a cinque sedute. BUY sopra +30 pb, SELL sotto −30 pb, HOLD nel mezzo. Nessuna operazione short. Sei regressioni Ridge multiclasse con penalità 0,01 sulla perdita media. L’etichetta assegnata è quella che massimizza il rapporto fra punteggio e frequenza storica della classe. Per la graduatoria si usa la differenza dei punteggi BUY e SELL senza tale correzione. Punteggi non interpretabili come probabilità. Imputazione media e standardizzazione ricalcolate sulle statistiche cumulative di tutte le osservazioni mature dal 2022. Ultima quinta chiusura antecedente al rinnovo per i 102 aggiornamenti. Primo fit dinamico di ogni paniere replicato su matrice completa entro 10⁻⁶. Nessuna revisione esterna.

|Accuratezza bilanciata su tre classi|USA|EU|TR|
|---|---:|---:|---:|
|Distanza dalla media semplice|32,92%|33,47%|33,52%|
|Sola distanza PCA|32,81%|33,34%|33,47%|
|PCA con moto e otto stati|33,15%|33,93%|33,90%|
|PCA con moto e storia dell’escursione|32,98%|33,98%|33,88%|
|Dinamica da media semplice|33,14%|33,92%|33,83%|
|PCA dinamica e contesto ET165|34,45%|39,41%|38,98%|

Il riferimento uniforme è 33,33%. Differenza primaria dinamica PCA meno sola distanza in punti percentuali e intervalli simultanei al 95% con correzione Bonferroni sui sei confronti principali. USA +0,16 [−1,42, +1,76], EU +0,64 [−0,79, +2,00], TR +0,41 [−0,80, +1,55]. Bootstrap circolare di 2.000 campioni a blocchi di tre rinnovi, ricomputando l’accuratezza sui conteggi.

Con il contesto di forza e diffusione ET165 il richiamo HOLD europeo sale dal 42,64% al 58,66%. La diagnosi separata fuori dalla fascia neutra, con segno del punteggio BUY meno SELL, dà accuratezza bilanciata 50,00%, 49,81%, 49,30% rispettivamente. Il modello non distingue in modo affidabile rialzi e ribassi.

## E · Scelta al rinnovo

Per ciascuna posizione effettivamente aperta di UNICA D2 si mantiene il peso e si cerca nello stesso gruppo, fra il titolare e alternative di altra famiglia con beta entro 0,25 e volatilità tra 0,8 e 1,25 volte, il punteggio maggiore. Si assegna per prima la posizione più pesante evitando duplicazioni di famiglia. Controlli uniformi sullo stesso insieme con 1.000 percorsi. Nessuna previsione a coppie. Confronto isolato sulle cinque sedute, senza stop o rientri successivi da entrambe le parti. Non è un CAGR. La scelta a ordini invariati non implica costi incrementali. La sostituzione aggiuntiva costa 30 pb sul peso cambiato, ticket esclusi. La quantità di capitale con almeno un’alternativa è circa 55% / 95% / 92%.

|Differenza media per rinnovo rispetto a mantenere i titolari, pb|USA|EU|TR|
|---|---:|---:|---:|
|Dinamica PCA, pari ordini|−23,75|−78,16|−82,27|
|Dinamica PCA, sostituzione|−36,67|−103,91|−106,46|
|Intervallo simultaneo|−87,36 a −1,92|−157,07 a −55,42|−217,67 a −28,13|
|Alternativa dinamica media semplice, sostituzione|−38,66|−94,34|−110,31|
|Media dei controlli casuali, sostituzione|−35,90|−72,14|−46,31|
|Controlli che eguagliano o superano la dinamica PCA|518|976|998|
|Regola esplorativa del più debole PCA, z ≤ −1|−29,95|−57,13|+5,42|

**Limite degli esiti al rinnovo.** Nella tabella sui 34 piani le posizioni cambiate senza rendimento completo hanno differenziale lordo posto a zero, costo incluso. La sensibilità sui soli rinnovi interamente osservati della dinamica PCA è −36,67 pb (34 USA), −117,84 pb (25 EU), −124,11 pb (28 TR). L’esito economico negativo rimane anche senza imputazioni. La regola diversa del più debole in TR ha tutti i piani osservati, intervallo da −46,96 a +68,52 pb e risultato −10,72 pb togliendo il rinnovo migliore.

**Combinazione con la rotazione.** Nel primo gruppo in ritardo selezionato dalla diffusione ET165 si sceglie il più debole sotto −1, quando disponibile. In EU su 525 date valutabili il vantaggio lordo sull’insieme degli altri membri esterni alla famiglia è +0,92 pb. Contro gli altri membri simili per rischio scende a −2,92 pb su 461 date. Ai soli rinnovi +20,62 pb contro gli altri simili su 24 date, ma rendimento assoluto lordo del debole −6,37 pb sulle 26 date disponibili. Nessuna convalida su date nuove.

## Decisione e replica

Lasciare congelati i layer e sospendere i cambi di titolare suggeriti dalla dinamica. ET168 proposto per separare la previsione dell’ampiezza da quella della direzione. Prima verificare se il riconoscimento della fascia neutra supera la sola volatilità e riduce i costi senza perdere i forti rialzi. Conferma prospettica quando saranno disponibili nuovi P01.

Eseguire bash et167/replica.sh da et con i file privati e gli archivi estratti ET165 e ET166. NumPy 2.3.5, pandas 2.2.3. Impronte in inputs.sha256 e locked.sha256. I file pred seguono i piani j 24–57, seduta e ticker ET165. Ordine modelli in fit.py. Le matrici cm hanno classi SELL, HOLD, BUY per righe reali e colonne previste. I file legs conservano titolare e scelta, paths i percorsi simulati, complete la sensibilità agli esiti mancanti. Gli archivi originali restano privati.
