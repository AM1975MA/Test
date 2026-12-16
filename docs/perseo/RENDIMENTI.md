# E01 · quanto rendimento attendersi da ogni ETF

> **Specifica di replica.** Il test originario E01 è stato respinto sui prezzi. In ET79 la ristima di Ridge a scadenza mensile serve da controllo. [Stato](STATO.md) · [Nuove priorità](LINEA_RICERCA.md)

[Indice](README.md) · [Riscontro numerico](F36.md) · [Azioni ammesse](RANKING.md) · [Protocollo](PROTOCOLLO.md)

**Domanda.** Possiamo battere sia la previsione zero sia una media storica semplice sui titoli che arrivano veramente alla scelta? E possiamo stimare bene la differenza fra sfidante e titolare? I due confronti separano un miglioramento del mercato complessivo da quello utile a scegliere i nomi.

## Bersaglio e unità

Per l’evento mensile t, usare l’apertura locale eseguibile prevista dal piano F7 e l’apertura della successiva decisione F7, anche inframensile. Congelare tale calendario per tutte le alternative, indipendentemente dallo stop del candidato. La data finale effettiva è nota solo all’esito. Vietato inserirla tra i predittori. L’ultima finestra abbreviata resta nel conto e fuori dalle metriche della previsione.

Il bersaglio R è il rendimento **semplice** lordo della linea nella valuta del conto, in frazione di uno, a parità di capitale. Ricostruire il valore finale con quantità corrette per eventi societari e distribuzioni effettivamente spettanti entro la finestra, convertite una volta, diviso il valore iniziale meno uno. Se la serie include già una componente, non riaggiungerla. Dichiarare se la serie consente solo rendimento di prezzo, distinguere linee coperte dal cambio, conservare audit di conversione. Se la riconciliazione manca, aprire una prova separata di prezzo e sospendere la conclusione sul rendimento totale. Una perdita totale documentata vale −1. Un dato assente resta mancante.

A parte, mantenere il log a 21 sedute esattamente come in F36, per il confronto storico. Non trasformare una media dei log in una media semplice tramite la sola esponenziale. Per esiti equiprobabili +50% e −50% la media aritmetica è zero, la crescita geometrica è circa −13,40%. Nella stima primaria conservare le code per intero ed esplicitare la loro incidenza nel MSE.

## Una previsione composta, due fonti d’errore

Per ogni conto e data definire I come insieme dei rappresentanti F32 disponibili **prima** dell’esito, uno per famiglia. Per il training richiedere almeno 20 rappresentanti e almeno l’80% di esiti validi, annotando la composizione mancante. Sia J il sottoinsieme con esito valido. Misurare la sensibilità sul sottoinsieme di eventi con copertura integrale. Selezione e previsione usano sempre I.

1. **Livello comune.** Per ogni evento maturo fare la media aritmetica degli R in J. Contare una sola osservazione per data e conto. Stimare il livello previsto m come media dei livelli storici locali e della media dei livelli storici dei tre conti equiponderati, con pesi fissati 50/50. Nessuna informazione contemporanea sulle performance future. È una stima semplice da confutare. Le medie locali pure restano un controllo obbligatorio.
2. **Differenze relative.** Standardizzare gli otto campi F32 specificati in [R01](RANKING.md) sul training, con peso uguale per conto, data e rappresentante entro data. Sottrarre da x e da R le medie di sezione sui medesimi J nel solo training. Stimare una ridge senza intercetta. Minimizzare metà MSE ponderato più 0,10 volte metà norma quadratica dei coefficienti, pesi totali uno. Nessun troncamento del bersaglio. Stimare lo scarto futuro d per ogni linea usando x corrente meno la media degli x in I, moltiplicata per i coefficienti.
3. **Ricostruzione.** Per ogni ETF la previsione è m + d. La media delle previsioni su I deve coincidere con m entro 1e−12. Se un campo non è disponibile applicare la regola congelata del pannello F32. Una colonna critica non ricostruibile sospende la proposta. Una previsione semplice inferiore a −1 è un errore da segnalare e rende la proposta inutilizzabile. Conservare il valore grezzo per l’audit.
4. **Decisione in ombra.** Usare la stessa regola di R01 con s pari al peso per la differenza fra medie previste meno il costo incrementale. La componente comune si cancella. Un abbassamento del MSE dovuto solo a m non modifica lo scambio. Se un modello cambia solo il livello, evitare di attribuirgli un nuovo ordine.

| Confronto preregistrato | Che cosa deve spiegare |
|---|---|
| Zero, media locale di tutti gli eventi maturi | Soglia minima. Usare gli stessi eventi e unità, senza annualizzare le singole previsioni |
| Solo m, poi m + d | Informazione aggiunta dalle differenze fra strumenti |
| Ridge diretta con intercetta libera, stessi campi, pesi e penalità | Beneficio della separazione tra livello e differenze |
| R01 con la stessa rosa, poi i controlli storici | Costo di scegliere tramite il valore atteso rispetto all’obiettivo di ranking |

**Verifica primaria E01.** MSE sui primi dieci ORIG predefiniti contro zero e contro la media locale, su identica maschera osservata, senza riempire i vuoti. Per ogni data mediare prima gli errori quadratici delle linee. Poi mediare i mesi entro conto. Riportare il guadagno percentuale come 100 × (1 − MSE modello / MSE controllo). Se il denominatore è nullo dare solo lo scarto assoluto. Per l’inferenza usare la differenza di perdite mensili. Un giudizio di miglioramento richiede il [controllo congiunto](PROTOCOLLO.md).

## Diagnostica della scala e della selezione

- Sulla stessa maschera calcolare la media degli errori al quadrato e la varianza degli errori con divisore n. La loro somma deve uguagliare il MSE. La prima misura l’errore sul livello, la seconda sulle differenze. Ripetere su universo, primi dieci, singoli vincitori e proposte di cambio. Per un solo nome la varianza è zero per costruzione.
- Per i differenziali verificare il MSE contro zero, l’errore medio, la pendenza e l’intercetta realizzato su previsto con pesi per data. Ideali 1 e 0. Se la varianza dei punteggi è nulla la pendenza è indefinita. Confrontare errori prima e dopo la scelta del massimo, a peso e supporto identici. Mostrare stime negative e positive separatamente, quota di errori oltre il 15% in log solo quando definito e contributo delle tre date peggiori.
- Se il segnale relativo migliora ma il massimo è sistematicamente ottimistico, aprire **E02** in un protocollo distinto. Usare solo previsioni storiche emesse fuori dal training per la proposta vincente, prima del veto, con risultati già maturi. Stimare una pendenza comune vincolata tra 0 e 1 sullo scarto previsto, senza intercetta, confrontandola con 0, 1 e F7. Escludere qualunque ricalibrazione sui medesimi esiti di valutazione. Meno di 24 mesi maturi con proposta comportano mantenimento della stima iniziale con avviso di incertezza. E02 resta sospeso in questa versione.
- Se anche i controlli semplici vincono, registrare il fallimento. Nuovi dati puntuali hanno priorità rispetto a nuove profondità degli alberi. Un eventuale confronto non lineare richiede un protocollo successivo, stessa lista di caratteristiche e budget di ricerca fissato prima del risultato.

## Riferimenti metodologici

[Gneiting, Making and Evaluating Point Forecasts](https://arxiv.org/abs/0912.0902) motiva la coerenza tra quantità stimata e perdita di valutazione. [Gu, Kelly e Xiu, Empirical Asset Pricing via Machine Learning](https://doi.org/10.1093/rfs/hhaa009) offre un confronto di modelli per rendimenti azionari. La trasferibilità a ETF, mercati sovrapposti e poche decine di mesi va verificata. I pesi e la penalità qui proposti sono scelte sperimentali, senza rivendicazioni di ottimalità.
