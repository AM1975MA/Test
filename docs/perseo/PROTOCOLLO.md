# Protocollo per confronti ripetibili

[Indice](README.md) · [Disegno](../superpowers/specs/2026-12-12-perseo-design.md) · [Scheda di registrazione](REGISTRO.md)

**Ambito.** Questo documento conserva il protocollo del 12 dicembre 2026 e le sue soglie. I risultati P00–C01 sono nel [registro](REGISTRO.md). Per le nuove proposte leggere la [linea di ricerca](LINEA_RICERCA.md) e fissare prima degli esiti ogni differenza dal protocollo di riferimento. Per le repliche prevale la scheda datata dell’esperimento. V01 resta ferma.

## Giudizio per componente · 17 dicembre 2026

Per ogni nuova ricerca applicare [una domanda per componente](LAYER.md). Annotare nel registro domanda, metrica locale, confronto, incertezza, azioni modificate e giudizio sul conto in campi distinti. Se un passaggio manca, scrivere «non misurato». Un esito di conto non sostituisce una misura locale. Prima di attribuire una perdita alle vecchie regole incrociare entrambi i modelli con entrambe le regole, su date appaiate, distinguendo adattamento, attività e rischio. Restano valide le schede congelate delle prove storiche.

## P00 e P01 · accettare gli input

- Verificare [i pacchetti e le lacune](STATO.md). Riprodurre prima i generatori già congelati con lo stesso ambiente e lo stesso ordinamento. Confrontare per chiave piano, pesi, timestamp, ordini, commissioni, quantità, saldi e NAV. Richiedere identità degli ID e dei campi discreti, differenze assolute sotto 1e−10 nei pesi e 1e−7 nella valuta del conto. Una corrispondenza del solo CAGR non basta. Riportare la prima divergenza e bloccare i confronti che ne dipendono.
- Creare un ramo di calcolo corretto separato. Auditare il passaggio di mese U76, le cinque formazioni di gennaio F21, le aperture TR di dicembre 2023, le barre di NGAS e la disponibilità dei punteggi degli ultimi mesi europei. Stabilire quali correzioni sono già presenti in ogni versione prima di applicarle. Dove manca il punteggio storico, contrassegnare il ripiego senza stimarlo con dati successivi. Fissare una configurazione comune dei dati per tutti i contendenti, generare F7 e UNICA di controllo sulla stessa configurazione e mostrare il ponte rispetto alla storia originale.
- Verificare cronologia di ingresso, uscita e negoziabilità, identificativo, split, cambio, calendario, distribuzioni e disponibilità del dato per ogni linea. Vietate composizioni odierne retrodatate e sostituzioni di barre all’indietro. Ogni versione rivista deve avere il proprio timestamp. In assenza della versione dell’epoca dichiarare il limite. Una proxy non convalida la fonte originale.
- Troncamento fisico al 14 giugno 2024 e al 30 giugno 2025, poi aggiungere un taglio generato dalla prima data utile di ogni anno. Ricalcolare pannello, caratteristiche, stime e azioni dal prefisso. Eliminare il futuro anche dalle cache. Confrontare decisioni precedenti al taglio e operazioni eseguibili prima del taglio, escludendo liquidazioni forzate artificiali. Sostituire anche le barre successive con valori estremi e verificare invarianti. Nessuna tabella di esiti tra gli input ammessi alla decisione.

## Calendario comune di ricerca

1. Ricostruire gli 82 cicli dal 2 gennaio 2020 al 2 novembre 2026 per le repliche. Per R01 ed E01 la finestra principale parte alla prima apertura locale del 2022 con stato ereditato dal 2020. L’intero periodo e il periodo dal 2023 sono controlli di concentrazione. Né il 2022 né il 2023 sono campioni vergini. Nel confronto storico del log a 21 sedute usare esattamente il denominatore F36, distinto dal nuovo orizzonte fino alla decisione successiva.
2. Rifare il fit all’inizio di ogni trimestre civile su finestra crescente dal 2020. Usare solo etichette con fine **e** disponibilità effettiva strettamente precedenti alla mezzanotte UTC di inizio trimestre. Purga tutte le finestre a cavallo. Eventi con stesso mese dei tre conti restano nello stesso blocco. Servono almeno 12 mesi maturi per conto per ciascun modello. In caso contrario nessun intervento e marcatura di mancata stima. Nessuna ricerca di iperparametri nel primo passaggio.
3. Per la standardizzazione comune usare il campione ammesso da E01, senza esiti futuri. R01 usa il suo sottoinsieme completo soltanto nella perdita. Le analisi di attribuzione delle due perdite richiedono anche una stima E01 sulle stesse date complete di R01, come controllo diagnostico. Pesare 1/3 per conto, poi uguale peso per data locale, poi uguale peso per rappresentante entro data nel fit E01. Una rosa ampia non vale più mesi.
4. Valutare i due modelli su origini abbinate per ciascun confronto. Sulle metriche predittive richiedere almeno otto esiti dei dieci per E01 e tutti gli esiti delle azioni per R01. Elencare esclusioni e differenza tra rendimento osservabile e rendimento del conto. Nell’inferenza simultanea usare l’intersezione delle date mensili valide di tutti i confronti della famiglia. Riportare in parallelo i risultati con tutte le date disponibili per singolo conto. Se il supporto risulta selettivo, incompleto per motivo non spiegato o la conclusione cambia, giudizio sospeso. I conti includono sempre tutte le finestre.
5. Congelare la scheda prima di ogni nuova prova. Se si introduce successivamente una scelta, selezionarla solo in finestre interne cronologiche, con maturazione e trasformazioni ricalcolate a ogni origine. Il confronto esterno resta intatto. Registrare tutti i candidati, inclusi quelli abbandonati.

### Stato comune e percorsi separati

Per P02, il training e ogni confronto predittivo di R01 ed E01 congelare all’inizio di ogni evento lo stato del **medesimo conto UNICA di controllo** nello scenario base. Usare quello stato anche per i preventivi di costo. Nessuna scelta di un candidato può cambiare le sue successive etichette o il suo campione di addestramento. Confrontare le politiche sulle stesse proposte. Tenere un indicatore distinto se la decisione netta in C01 diverge per effetto del percorso.

Per C01 ripartire dallo stato ereditato della rispettiva simulazione. Mantenere fissi calendario F7, pannello, punteggi per titolo, pesi obiettivo UNICA e parametri. Ricalcolare ammissibilità, preventivi al costo base, selezione, vincoli e ordini dallo stato effettivo di ciascuna politica in ciascuno scenario. Una data può quindi cambiare esito per via della cassa o di uno stop precedente. Non riportare mai lo stato autonomo in training. In caso di uscita dal piano di controllo registrare la prima divergenza.

## C01 · valore economico e vincoli

USA in USD, EU e TR in EUR. Conti separati da 10.000, massimo due posizioni, regola comune senza scelta per mercato.

| Scenario | Attrito e momento di esecuzione |
|---|---|
| base | 15 pb per lato più 1 in valuta del conto per ciascun ordine eseguito |
| cost | 30 pb per lato, ticket invariato |
| lag | Costi base, una seduta locale di ritardo |
| joint | 30 pb, una seduta di ritardo e altri 10 pb sugli stop, ticket invariato |

Riutilizzare i quattro scenari del motore F36 con gestione nativa di lotti, cassa, stop, riserva e mancate aperture. Bloccare la ricostruzione se la specifica non coincide con gli eseguiti di controllo. Usare il costo preventivato per scegliere e il costo effettivo per contabilizzare. Mai sommarli nel NAV. Nessuna sostituzione retroattiva. Controllare anche disallineamenti di orario USA–Europa, festività e prezzi non negoziabili. Con valore patrimoniale non positivo fermare i log e dichiarare il fallimento di rischio.

Calcolare il CAGR su giorni effettivi con anno di 365,2425 giorni, il MaxDD alle aperture come minimo del NAV diviso il massimo progressivo meno uno, turnover, ticket, esposizione, stop, tempo sott’acqua e contributi per anno. Rendimenti al netto degli attriti modellati, prima delle imposte. Ricostruire la curva dagli eseguiti e mantenere gli effetti successivi di ogni ordine fino al termine. Scomporre singolo cambio, tre mesi più favorevoli, migliori famiglie e periodi senza cambi. Le omissioni simulate separatamente non si sommano.

## Incertezza e regole di decisione

**Ricerca retrospettiva.** Seme 20261212, 12.000 campioni con rimpiazzo di blocchi circolari di mesi, lunghezza principale 6 e sensibilità 3 e 12. Campionare gli stessi indici temporali per tutte le colonne di una famiglia, preservando la dipendenza EU–TR. Per orizzonti sovrapposti confrontare anche origini distanziate senza sovrapposizione. Nessun conteggio di righe, coppie o ETF come prove indipendenti. Con meno di 24 mesi comuni dare solo descrittive. Il minimo è una cautela di progetto, non una garanzia di potenza.

| Famiglia | Vettore di differenze positive se migliora |
|---|---|
| Predittiva primaria, 9 colonne | Tre riduzioni del rimpianto R01 contro piano e sei riduzioni del MSE E01 contro zero e media locale, sempre per conto |
| Economica primaria, 12 colonne | R01 ed E01 contro UNICA e F7 sui tre conti, base. Usare 12 volte la media degli scarti log mensili, separata dalla differenza di CAGR |
| Diagnostiche | ORIG, costo solo, ridge diretta, controlli con date identiche, ACCORDO, IC, soglie, anni e stress. Non selezionare un vincitore da queste statistiche |

Per colonna calcolare stima T e deviazione standard s delle repliche. In ogni replica prendere il massimo sulle colonne del valore assoluto di (T* − T) / s. Il quantile 95% dei massimi moltiplicato per s fornisce la semilarghezza simultanea. Una colonna con s nullo è descrittiva e non può qualificare un metodo. Se tale colonna è essenziale per il verdetto, sospenderlo. Due famiglie distinte non garantiscono copertura congiunta al 95% di entrambe. In caso di confronto globale ricalcolare un unico massimo su tutte le colonne con supporto comune. [Romano e Wolf](https://doi.org/10.1111/j.1468-0262.2005.00615.x) discutono il controllo dei confronti multipli. Qui si propone una soglia simultanea a un solo passaggio.

**Per passare da R01 o E01 alla candidatura.** Richiedere vantaggio puntuale in tutti i propri confronti primari, almeno un limite inferiore simultaneo positivo per ciascun tipo di controllo, nessun danno significativo e nessuna inversione del segno del vantaggio puntuale sulle date comuni di sensibilità. Presentare anche il controllo su tutti gli eventi in ombra. Se l’obiettivo fallisce, conservare comunque le misure del conto come diagnostica. Non scegliere il metodo in base al solo CAGR.

**Per entrare in osservazione prospettica.** Riprendere lo schermo F36 contro UNICA, in ogni conto. Servono ΔCAGR base ≥ +0,50 punti percentuali, ΔCAGR ≥ 0 in ciascuno stress, peggioramento di MaxDD ≤ 1 punto in ogni scenario e somma degli scarti log positiva dopo aver escluso i tre mesi più favorevoli nel singolo conto. Inoltre almeno un limite inferiore simultaneo economico sopra zero contro UNICA, nessun limite superiore sotto zero e nessuna regressione puntuale di CAGR base contro F7. Ripetere l’analisi per omissione delle singole decisioni e verificare che una sola non inverta il segno del vantaggio contro UNICA. Se passano entrambi, scegliere il più semplice da replicare, E01, secondo la precedenza fissata qui. Ogni altra combinazione richiede una nuova registrazione. Nessuna modifica alla strategia effettiva.

## V01 · conferma futura

Registrare una sola politica e il controllo, configurazione, costi, data di avvio e numero di mesi prima di emettere previsioni future. Stimare ex ante i mesi necessari con simulazione di potenza su blocchi dei dati di sviluppo, preservando la frequenza dei cambi. Usare come minimo utile +0,50 punti di CAGR, alternativa di progetto +1,00 punto, potenza congiunta obiettivo 80%, confronti simultanei sui tre conti. Determinare la numerosità prima del primo esito, sopra il minimo di 24 mesi, ed esplicitare la potenza ottenibile se il campione richiesto è impraticabile. Senza piano di potenza la raccolta resta osservativa.

Per dimensionare V01 estrarre insieme blocchi di sei mesi dei tre conti per la politica candidata e i due controlli, incluse le maschere di decisioni discordanti contro UNICA. Simulare una maggiorazione log costante solo nei mesi con decisioni discordanti. Per conto, porre g pari al CAGR di UNICA sulla storia di sviluppo a mesi interi e f pari alla quota di quei mesi. Sommare in ciascun mese discordante [log(1 + g + 0,01) − log(1 + g) − 12 × media degli scarti log storici] / (12 × f) allo scarto log storico del candidato. Con f nullo la potenza non è stimabile. La maggiorazione impone l’alternativa sulla media di sviluppo, senza cancellare la variabilità tra repliche.

Sulle durate 24, 36, …, 120 mesi, eseguire 2.000 campioni esterni per durata. In ciascuno calcolare i limiti inferiori simultanei contro UNICA sui tre conti con 12.000 repliche interne a blocchi. Seme radice 20261212 e flussi deterministici separati per durata e replica. Annualizzare con 12 mesi per anno nella simulazione di potenza. Scegliere la prima durata con probabilità simulata congiunta di superare le tre soglie almeno 80%, riportando l'errore Monte Carlo. Se manca, classificare V01 come osservazione. L’80% riguarda solo le tre prove di efficacia contro UNICA. Rischio, F7 e stress restano condizioni indipendenti di accettazione, quindi la probabilità complessiva di qualificarsi può essere inferiore.

Sigillare prima dell’apertura prevista ID, orario verificabile, input, previsioni, piano, ripiego e hash del registro precedente su un supporto con data opponibile e accessi adeguati. Una data locale da sola non basta. Appendere in seguito esiti, eseguiti simulati e cause di scostamento. Nessuna interruzione opportunistica. Se mutano protocollo o universo creare una nuova versione e separare le prove.

All’unico riesame finale usare il medesimo ricampionamento appaiato sulle **differenze di CAGR** ricalcolate per le serie dei tre conti a durata comune. Per il verdetto richiedere limiti inferiori simultanei oltre +0,50 punti per ciascun conto contro UNICA, nessuna perdita contro F7, limiti di rischio e stress rispettati. Pochi eventi, stime instabili o intervalli ancora compatibili con la soglia significano **inconclusivo**. Una candidatura favorevole richiede comunque una decisione distinta prima di ogni applicazione reale.
