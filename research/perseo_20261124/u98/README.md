# Perseo U98 · Previsione della traiettoria del singolo ETF

5 dicembre 2026. A ogni origine settimanale il modello osserva l'ultima chiusura e produce in anticipo tutte le 21 chiusure successive in forma di rendimento cumulato. In questa fase la decisione riguarda esclusivamente la qualità della previsione.

**Decisione.** Conservare il profilo storico del ticker come riferimento per il livello della curva. L'informazione sulla direzione è debole. La velocità recente, il cambio di pendenza e la ricerca di forme passate simili, provati separatamente, falliscono il criterio comune di miglioramento. Una fascia corretta per la volatilità recente stima meglio l'ampiezza in media, con evidenza più incerta negli USA. La previsione delle svolte resta aperta.

![Traiettoria EXSA osservata, previsione e verifica sulle 21 chiusure](traiettoria_EXSA.png)

Il grafico usa un ETF e un criterio di data fissati prima della verifica: EXSA.DE, ultima origine con un percorso interamente osservabile. Alla chiusura del 28 settembre 2026 il profilo storico prevedeva +0,38% a 21 sedute, il modello con curvatura +0,61%. L'esito del 27 ottobre è +0,87%. Il prezzo è però sceso di circa il 2% durante la prima metà, mentre le due previsioni erano quasi piatte. La fascia azzurra è calcolata separatamente intorno all'ultima chiusura e mira a contenere l'intero percorso nell'80% degli episodi. Questo esempio illustra la differenza tra anticipare il livello finale e anticipare i passaggi intermedi. [Valori del grafico](risultati/esempio_EXSA.csv)

## 1. Dati e popolazione osservabile

Il costruttore U92 verifica i quattro archivi con SHA-256. I cataloghi includono 159 linee EU, 76 USA e 1.848 TR. Hanno almeno una chiusura 157, 76 e 1.846 linee, rispettivamente. Abbiamo verificato ordinamento, unicità di date e ticker, positività dei prezzi e discontinuità. I salti superiori al 25% sono segnalati e conservati negli esiti. Dal 2020 se ne osservano zero in EU, tre in USA e due in TR. Le chiusure mancanti tra la prima e l'ultima quotazione disponibile dal 2020 sono il 2,57% delle celle europee, lo 0% delle statunitensi e l'11,79% di quelle TR. Il 4–6 dicembre 2023 solo 10 linee europee su 143 hanno chiusura. Sono buchi nelle serie ricostruite su quel calendario; alcune assenze possono riflettere calendari diversi.

Per ciascuna prima seduta della settimana si richiedono 64 chiusure osservate, compresa quella corrente. Ogni famiglia di replica conta una volta. Si sceglie la linea valida con più alto controvalore mediano a 63 giorni; a parità si ordina per ticker. Un controvalore completamente assente viene dopo quelli osservati. Lo stato di ciascuna linea viene addestrato sulla propria storia. Una curva con una chiusura futura mancante esce dalla valutazione. Non si sceglie una replica in base a tale informazione.

| Verifica dal 2024 | Famiglie-origine con storia di prezzo valida e orizzonte maturabile | Curve complete | Copertura |
|---|---:|---:|---:|
| Europa | 12.558 | 12.179 | 97,0% |
| USA | 10.388 | 10.388 | 100,0% |
| Trade Republic | 81.630 | 73.583 | 90,1% |

Sono 144 origini per paniere, dal 2 gennaio 2024 al 28 settembre 2026. Un'origine è la data a cui nasce la previsione. L'ultimo esito completo cade il 27 ottobre. L'archivio è troncato al 2 novembre. Le settimane e gli strumenti condividono informazione; i conteggi sono osservazioni ETF-data. L'universo è condizionato ai cataloghi disponibili a posteriori e selezionare solo i futuri interamente osservati può sottorappresentare strumenti sospesi o cessati. [Qualità per ticker](risultati/qualita_ticker.csv) · [Copertura per origine](risultati/copertura_origini.csv) · [Sedute con molti buchi](risultati/date_con_buchi.csv) · [Salti di prezzo](risultati/salti_25.csv)

## 2. Componenti testate una per volta

**Percorso centrale.** Il controllo piatto ripete l'ultima chiusura. Il riferimento locale impara i 21 rendimenti cumulati medi delle curve già concluse di quel ticker, ciascuna espressa in unità di volatilità conosciuta alla propria origine. Il profilo viene regolarizzato verso zero e riportato in unità di rendimento usando la volatilità corrente. Prima di 24 esempi maturi si torna al percorso piatto. Si sono confrontate memoria espandente e due emivite esponenziali di 52 e 156 settimane. La memoria espandente ha il minor errore medio relativo sui tre mercati nello sviluppo. La riduzione media aggregata nello sviluppo è 0,24%; sul solo TR peggiora dello 0,06%.

**Velocità.** Al riferimento locale si aggiunge solo il movimento normalizzato sulle ultime 1, 5, 21 o 63 sedute. Su ogni finestra si confrontano separatamente una risposta lineare e tre stati di movimento. Tra gli otto candidati vince nello sviluppo la versione a tre stati su 63 sedute, ma il profilo storico da solo fa meglio sulla media dei tre mercati.

**Curvatura.** Si riparte dal riferimento locale e si aggiunge solo la differenza tra il movimento della seconda e della prima metà di una finestra. Si testano 10, 20 e 60 sedute, ciascuna con risposta lineare o a tre stati. Il candidato congelato è la risposta lineare a 60 sedute. La V osservata viene definita separatamente: prima metà in calo e seconda in rialzo, ciascuna di oltre mezza volatilità del segmento. Questa verifica riguarda una definizione specifica della forma.

La regola, la finestra e il metodo vengono scelti con origini dal gennaio 2020 e intero esito maturato entro dicembre 2023. I fit includono la storia precedente disponibile, anche prima del 2020; a ogni data entrano solo esempi con ventunesima chiusura strettamente precedente. Nello sviluppo tutti i candidati di ciascun passaggio usano le stesse osservazioni. Le scelte sono state salvate prima di aprire la rispettiva verifica. Il protocollo della curvatura è successivo alla lettura dell'esito della velocità; la sua verifica resta esplorativa rispetto all'intera ricerca sul periodo.

[Protocollo iniziale](PROTOCOLLO.md) · [Tutte le memorie](risultati/sviluppo_base.csv) · [Tutti gli otto candidati di velocità](risultati/sviluppo_velocita.csv) · [Protocollo della curvatura](PROTOCOLLO_CURVATURA.md) · [Tutti i sei candidati di curvatura](risultati/sviluppo_curvatura.csv)

## 3. Guadagno di precisione sulle 21 chiusure

Il punteggio principale calcola l'errore assoluto del log-rendimento cumulato a ognuna delle 21 sedute, lo divide per la volatilità storica a 63 giorni e per la radice della scadenza, poi attribuisce peso uguale a ciascuna scadenza, famiglia e infine origine. Il miglioramento è una riduzione percentuale della perdita media rispetto al controllo dichiarato. Gli intervalli al 95% ricampionano differenze appaiate in blocchi circolari di 13 origini, 5.000 repliche. Sono intervalli marginali, condizionati ai candidati scelti.

| Componente e relativo controllo | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| Profilo storico rispetto al percorso piatto | +1,15% [+0,03; +2,22] | +2,00% [+0,61; +3,44] | +0,98% [+0,30; +1,75] |
| Velocità rispetto al profilo storico | −0,43% [−0,75; −0,14] | −0,15% [−0,48; +0,16] | −0,64% [−1,45; −0,12] |
| Curvatura rispetto al profilo storico | −0,33% [−0,98; +0,29] | +0,11% [−0,21; +0,44] | −0,34% [−0,73; +0,01] |
| Percorsi analoghi rispetto al profilo storico | −0,14% [−0,74; +0,45] | −0,52% [−1,18; +0,08] | −0,53% [−1,44; +0,02] |

In Europa l'errore assoluto medio lungo il percorso, espresso in punti percentuali di rendimento cumulato, passa da 2,12 a 2,08. Per gli USA passa da 2,62 a 2,57 e per TR da 2,26 a 2,23. Il vantaggio europeo del riferimento locale interessa il 59% dei ticker con almeno 24 valutazioni, contro il 78% negli USA e il 52% in TR. La misura di **forma interna**, ottenuta togliendo la retta tra inizio e fine di ciascuna curva, non mostra un miglioramento comune del profilo storico. Questo limita ciò che si può attribuire alla previsione della traiettoria.

Quando all'origine è già osservabile una discesa seguita da una risalita, la correzione di curvatura aumenta l'errore del 2,86% su 883 casi EU, dell'1,20% su 806 casi USA e del 3,12% su 5.142 casi TR. L'intervallo include zero negli USA. Le date con almeno un episodio del sottogruppo pesano uguale. La frequenza futura di svolte rimane un obiettivo aperto.

| Direzione a 21 sedute | Profilo storico | Prevedere sempre salita | Accuratezza bilanciata del profilo storico |
|---|---:|---:|---:|
| Europa | 59,6% | 61,6% | 53,7% |
| USA | 61,0% | 62,7% | 53,5% |
| Trade Republic | 58,0% | 65,1% | 52,8% |

Una previsione priva di segno riceve mezzo punto. L'accuratezza bilanciata attribuisce lo stesso peso alla capacità di riconoscere rialzi e ribassi. Il profilo storico riduce un poco l'errore di livello ma molte delle sue indicazioni di rialzo coincidono con la tendenza prevalente del periodo. [Punteggi e incertezza](risultati/confronti_appaiati.csv) · [Risultati per ciascuna delle 21 sedute](risultati/orizzonti.csv) · [Curvatura nelle inversioni già osservabili](risultati/curvatura_appaiata.csv) · [Dispersione tra ticker](risultati/dispersione_ticker.csv)

### Quando il passato dello stesso ETF ha avuto una forma simile

Il confronto aggiuntivo usa come sola nuova informazione la sequenza di sette scostamenti del prezzo dalla retta tra inizio e fine. Si confrontano 21 o 63 sedute di storia e 12 o 36 precedenti dello stesso ticker. Per tutti gli analoghi, anche l'ultima chiusura del loro esito deve precedere la prima delle ultime 63 sedute correnti. Il modello corregge il profilo medio del ticker secondo quanto i percorsi successivi dei vicini si discostavano dal resto del suo archivio. Il fit non usa ticker esterni. Gli esiti di analoghi contigui possono sovrapporsi fra loro.

Nel 2020–2023 viene scelto il candidato con 63 sedute e 36 precedenti. In verifica l'errore del percorso aumenta in tutti i panieri, come riportato sopra. Anche l'errore sulla forma interna aumenta: +0,38% EU, +0,54% USA e +0,30% TR. Il controllo che legge al contrario i sette punti della forma corrente produce errori complessivi vicini, con intervalli appaiati che includono zero in tutte le sedi. Qui la somiglianza visiva tra curve passate non dimostra somiglianza affidabile tra le loro continuazioni. [Specifica e controllo inverso](PROTOCOLLO_ANALOGHI.md) · [Confronti appaiati](risultati/analoghi_appaiati.csv) · [Evidenza per ticker e origine](risultati/dettaglio_analoghi.zip)

![Forme storiche simili di EXSA e divergenza dei rispettivi percorsi successivi](analoghi_EXSA.png)

La figura mostra i precedenti effettivamente selezionati all'origine europea fissata. A sinistra si vedono le curve complete, mentre la distanza del modello usa i sette punti interni. A destra gli esiti dei precedenti sono riportati alla scala di volatilità corrente. [Date, maturazione e distanze dei singoli precedenti](risultati/precedenti_esempio_EXSA.csv)

## 4. Quanto può oscillare il prezzo

In un esperimento distinto il centro della previsione resta fisso all'ultima chiusura. Si costruisce una fascia che mira a contenere l'intero percorso nelle 21 sedute nell'80% degli episodi. Il controllo usa il quantile storico per ETF del massimo scostamento assoluto dal punto di partenza, corretto per la radice del tempo. Il candidato modifica soltanto la scala: normalizza gli episodi storici con la volatilità nota alla loro origine e applica quella corrente alla nuova previsione. La memoria della volatilità è scelta tra 10, 21 e 63 giorni sullo sviluppo. Vince 21 in tutti i panieri.

| Misura dal 2024 | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| Copertura simultanea, fascia storica | 87,84% | 81,82% | 84,61% |
| Copertura simultanea, volatilità a 21 giorni | 79,89% | 78,67% | 81,26% |
| Riduzione perdita quantile, scala comune | 12,06% [4,58; 19,77] | 7,03% [−2,50; 15,61] | 10,06% [1,13; 19,75] |

La perdita quantile a 0,8 penalizza gli scostamenti sotto e sopra la fascia con pesi appropriati al livello richiesto. Per eliminare la diversa unità di volatilità tra ticker entrambe le perdite sono divise per la stessa stima a 63 sedute. Il confronto include anche la perdita in unità di rendimento. Servono almeno 24 curve pregresse complete: per la fascia sono valutati 11.858 episodi EU, 10.328 USA e 64.119 TR. L'estremo superiore medio a 21 sedute è +9,27% in EU, +11,97% negli USA e +10,27% su TR. La copertura è vicina all'obiettivo in tutte le sedi; negli USA l'intervallo per il vantaggio di precisione attraversa zero. Resta una candidata per la dispersione, sotto la soglia fissata per l'ammissione comune. [Protocollo della fascia](PROTOCOLLO_AMPIEZZA.md) · [Selezione su sviluppo](risultati/sviluppo_ampiezza.csv) · [Copertura e ampiezze](risultati/conferma_ampiezza.csv)

## Controlli e riproduzione

Interrompendo le serie fisicamente al 30 giugno 2025 si ritrovano gli stessi ticker rappresentativi, previsioni e fasce (verifica SHA-256 dei vettori a ogni origine), errori, esiti valutabili e classificazioni del prefisso. I numeri fuori dalla finestra di stima sono retrospettivi; il progetto conosceva già gli anni 2024–2026. Il controllo temporale non certifica la composizione originaria dei cataloghi né tutte le eventuali revisioni storiche delle quotazioni. Una decisione metodologica di questo test è usare la prima seduta settimanale per l'origine e la chiusura per l'osservazione. I risultati riguardano quella convenzione.

Gli archivi contengono le misure per ticker, origine e orizzonte, i punteggi per forma e, per l'Europa, i percorsi previsti e realizzati dell'ETF di esempio. [Europa](risultati/dettaglio_EU.zip) · [USA](risultati/dettaglio_USA.zip) · [Trade Republic](risultati/dettaglio_TR.zip) · [Verifiche sul prefisso](risultati/verifica_prefisso.csv) · [Prefisso della curvatura](risultati/verifica_prefisso_curva.csv)

Dalla radice del repository, con le barre U92 ricostruite mediante i quattro archivi citati in u92/bars.py, eseguire il seguente script. Richiede Python con NumPy, pandas e Matplotlib. CACHE contiene EU.npz, USA.npz e TR.npz. WORK è una directory temporanea.

```bash
bash research/perseo_20261124/u98/riproduci.sh "$CACHE" "$WORK"
```
