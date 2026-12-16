# Perseo · Quanto si può anticipare la perdita del favorito?

**AD04, AD04B e AD04C · 16 dicembre 2026.** Il segnale più interessante arriva alla quinta apertura negli USA. Il modello segnala sei delle otto perdite ancora possibili e riduce l'errore di Brier del 22,7% rispetto alla sola volatilità iniziale. Il campione contiene appena otto eventi. La riduzione automatica del peso del favorito penalizza il rendimento composto in tutti i panieri. **Conservare il segnale USA in osservazione. Respingere la regola di allocazione.** UNICA invariata, E14 candidata, V01 ferma e phase1 sospesa.

[Lettore privato per telefono](https://chatgpt.com/library?file_id=libfile_fde3_f-3e2659865a248191a604db0915a673ec_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Esperimento precedente AD03](../ad03/README.md) · [Controlli](out/checks.csv) · [Replica](replica.log).

| Fase | Scheda prima del calcolo | Previsioni prima del conto | Risultati |
|---|---|---|---|
| AD04 · inizio piano | [Protocollo](https://github.com/AM1975MA/Test/commit/0175f47aa6f444771dbd308fbfc8123bc65ea153) | [174 stime](https://github.com/AM1975MA/Test/commit/59c752a48819cdc78b8f6f8c115fc5d3ed3f5442) | [Conti e avvisi](https://github.com/AM1975MA/Test/commit/1ee0451e9a31a2cec21a31a6e5b122e58947204e) |
| AD04B · soglia relativa | [Estensione](https://github.com/AM1975MA/Test/commit/93066c76ceb099b71a45a4205afc49342fe0f065) | [Posizioni nella storia locale](https://github.com/AM1975MA/Test/commit/de3d957fe33f99909667e5207c0d8cfcd4ecf895) | [Conti e avvisi](https://github.com/AM1975MA/Test/commit/1ee0451e9a31a2cec21a31a6e5b122e58947204e) |
| AD04C · quinta apertura | [Estensione](https://github.com/AM1975MA/Test/commit/f8468e4706c13a8891e51f616ff9978d18f49b17) | [Previsioni condizionate](https://github.com/AM1975MA/Test/commit/abaef31fd8eab51397f319195918d8e2784c9215) | [Conti e avvisi](https://github.com/AM1975MA/Test/commit/a3721cf8de92d04a90e4f467f0163d919724a065) |

## Quale perdita misuriamo

Da gennaio 2022 a ottobre 2026, 58 piani per mercato su D2 già studiato. All'avvio del piano il conto Solo riparte dal saldo e dalle posizioni di E14, attribuisce al favorito il 100% prima delle difese e segue le revisioni di ruolo ET35. La perdita si verifica quando il saldo a un'apertura scende sotto il 95% del capitale di inizio piano, fino all'apertura del piano successivo inclusa. Si stima questo rischio per decidere se ridurre di un terzo la quota residua del favorito in E14, mantenendo il secondo ETF e lasciando libera la differenza in cassa. Il conto usato come indicatore e quello che riceve gli interventi sono distinti.

| Eventi su 58 piani | USA | Europa | TR |
|---|---:|---:|---:|
| Solo oltre il 5% almeno una volta | 12 | 13 | 17 |
| Solo ancora sotto la soglia alla fine | 7 | 4 | 10 |
| E14 oltre il 5% almeno una volta | 10 | 11 | 17 |
| E14 ancora sotto la soglia alla fine | 6 | 5 | 8 |
| ETF iniziale senza stop, su finestre complete | 14/58 | 14/57 | 22/57 |

Metà dei 42 episodi Solo recupera la soglia entro la scadenza. La perdita del singolo titolo può divergere da quella del conto per le difese, la liquidità e i cambi di ruolo, presenti in 18 piani TR. Due finestre con aperture incomplete sono escluse soltanto dal controllo sul titolo fisso. [Esposizioni](out/exposures.csv) · [Confronti a stato identico](out/episodes.csv). Le date dei panieri si sovrappongono. I 174 piani non sono 174 mesi indipendenti.

## AD04 · Prima dell'apertura

Il modello aggiunge alla volatilità iniziale del favorito il suo aumento recente, la quota di variabilità al ribasso, la distanza dal massimo, l'aumento della volatilità del mercato di riferimento e la frequenza di perdite in finestre passate di 21 sedute. Stima logistica per la probabilità e Ridge per la profondità e l'eccesso oltre soglia. Stima crescente da 23 a 80 mesi per mercato. Esclusione del mese precedente e di qualsiasi esito ancora aperto all'inizio del mese. Soglia comune di allarme pari a un terzo, fissata attribuendo a un evento mancato il doppio del costo di classificazione di un falso avviso. Il costo economico effettivo viene misurato a parte.

| Paniere | Brier completo | Sola volatilità | Frequenza locale | Rilevati | Falsi avvisi |
|---|---:|---:|---:|---:|---:|
| USA | 0,1693 | 0,1660 | 0,1711 | 0/12 | 5 |
| Europa | 0,1797 | 0,1795 | 0,1783 | 0/13 | 0 |
| TR | 0,2185 | 0,2157 | 0,2187 | 12/17 | 33 |

Il Brier e l'errore quadratico sulla profondità sono peggiori della sola volatilità in tutti i panieri. Le bande simultanee comprendono lo zero. A parità di numero di allarmi, 886 dei 1.000 calendari casuali TR intercettano almeno 12 perdite e tutti i 1.000 USA almeno zero. Nessun confronto informativo in Europa per l'assenza di allarmi. Nello stesso stato iniziale un falso avviso costa in media 1,52 punti negli USA e 1,93 in TR. Nei 12 casi TR corretti la protezione migliora il saldo medio di 1,38 punti. [Previsioni](out/forecasts.csv) · [Brier, AUC, profondità e controlli](out/skill.csv) · [Allarmi](out/alerts.csv) · [Sorteggi](out/random.csv) · [Attribuzione](out/attribution.csv).

### AD04B · Il problema è la soglia?

La variante successiva alla lettura dei conteggi confronta il rischio corrente con quello dei piani precedenti dello stesso mercato, ricalcolati con la stima disponibile in quel momento. Sopra almeno il 75% dei precedenti il sistema avvisa. Con 11, 8 e 9 allarmi identifica 1, 2 e 3 perdite. La sola volatilità a soglia relativa ne individua 5, 2 e 5 con 13, 11 e 15 avvisi. Il rendimento log annuo USA scende di 5,87 punti rispetto a E14 e le bande restano sfavorevoli anche con blocchi di tre e dodici mesi. [Decisioni](out/relative.csv) · [Cambi rispetto alla volatilità](out/discordance.csv) · [Bande](out/intervals.csv) · [Soglie](out/gates.csv).

## AD04C · Una sola revisione dopo le prime cinque aperture

Approfondimento esplorativo scelto dopo gli esiti AD04. Il conto Solo viene troncato alla quinta apertura. Per i casi ancora idonei il modello usa saldo corrente, minimo già raggiunto e volatilità iniziale. Il segnale può modificare E14 soltanto dalla sesta apertura. Il controllo di volatilità viene ristimato sui casi ancora esposti al rischio. I valori iniziali e quelli condizionati rispondono a domande diverse.

| Paniere | Già avvenuti alla quinta | Alla sesta | Successivi | Avvisi | Anticipati fra i successivi | Falsi avvisi |
|---|---:|---:|---:|---:|---:|---:|
| USA | 4 | 0 | 8 | 11 | 6/8 | 5 |
| Europa | 3 | 2 | 8 | 4 | 0/8 | 4 |
| TR | 4 | 1 | 12 | 26 | 9/12 | 16 |

I 41 avvisi comprendono 15 perdite segnalate prima della possibile riduzione, una che avviene alla sesta apertura in TR e 25 falsi allarmi. Di 31 eventi residui, 16 sono classificati correttamente. **Il conteggio temporalmente utile è 15 su 28**, pari a 15 dei 42 episodi iniziali. Rilevare un episodio non dimostra che la riduzione abbia evitato la perdita. [Prospetto](out/early_overview.csv) · [Controllo piano per piano](out/early_joined.csv).

| Brier sui piani idonei | N | Modello completo | Solo saldo corrente | Sola volatilità | Frequenza | AUC completa |
|---|---:|---:|---:|---:|---:|---:|
| USA | 54 | 0,1026 | 0,1182 | 0,1327 | 0,1353 | 0,872 |
| Europa | 55 | 0,1451 | 0,1441 | 0,1520 | 0,1516 | 0,698 |
| TR | 54 | 0,1584 | 0,1743 | 0,1956 | 0,1973 | 0,773 |

Brier più basso indica minore errore. Negli USA il vantaggio assoluto sul solo saldo è 0,0157 con banda simultanea al 95% da 0,0031 a 0,0283. Il segno resta positivo togliendo i tre mesi più favorevoli e il miglioramento sul solo saldo compare in tutti e cinque gli anni, compreso il 2026 parziale. Gli otto eventi e la scelta post hoc limitano la generalizzabilità. Su TR la riduzione dell'errore è del 19,0% rispetto alla volatilità. La banda contro il solo saldo include zero. In Europa il modello ordina il rischio meglio del caso in questo campione, ma alla soglia stabilita manca tutti gli eventi residui. [Metriche](out/early_scores.csv) · [Anni](out/early_years.csv) · [Omissioni](out/early_omit.csv) · [Intervalli](out/early_intervals.csv).

### Dove si perde rendimento

Nei 16 veri avvisi il saldo finale migliora in media di 0,62 punti rispetto a E14 e il minimo migliora di 1,24 punti. Nei 25 falsi allarmi il saldo perde in media 1,61 punti e il minimo migliora di 0,16. Medie descrittive per episodio, con stato iniziale comune, senza concatenazione e senza annualizzazione. Negli USA i cinque falsi allarmi penalizzano tutti il saldo. Ad aprile 2025, con XLK favorito, il modello segnala correttamente il superamento del 5%. La riduzione attenua il minimo di 0,49 punti ma peggiora il saldo finale di 2,26 punti. [Attribuzione](out/early_attribution.csv) · [Episodi](out/early_episodes.csv).

### Conti autonomi con costi ordinari

CAGR e massimo calo dal picco alle aperture, in percentuale. 10.000 USD per USA e 10.000 EUR per ognuno degli altri conti nel 2020. Confronto dal 3 gennaio 2022 al 2 novembre 2026, 15 punti base per lato più 1 per ordine, prima delle imposte. Piani mensili e mesi civili possono avere inizio diverso.

| Strategia | USA | Europa | TR |
|---|---:|---:|---:|
| UNICA | 50,30 / −24,84 | 24,36 / −18,83 | 43,69 / −26,31 |
| E14 | 56,87 / −20,98 | 25,16 / −17,33 | 54,44 / −26,25 |
| AD04 inizio piano | 54,75 / −20,98 | 25,16 / −17,33 | 43,52 / −21,78 |
| AD04B rischio relativo | 47,92 / −18,57 | 24,78 / −17,33 | 49,97 / −22,45 |
| AD04C quinta apertura | 55,96 / −20,98 | 24,15 / −17,33 | 49,18 / −23,71 |
| Quinta apertura, solo saldo | 57,18 / −20,98 | 25,16 / −17,33 | 49,86 / −22,79 |
| Quinta apertura, saldo sotto o pari a −2,5% | 56,58 / −20,98 | 24,12 / −17,33 | 50,77 / −26,25 |

Lo scarto di CAGR AD04C contro E14 è −0,91, −1,01 e −5,27 punti. In TR il calo massimo si riduce di 2,54 punti. Le differenze di crescita log annua contro E14 includono lo zero nelle bande principali. La protezione non supera le soglie economiche. Le prove con costi doppi per lato, ritardo di un'apertura, stress congiunto con 10 pb extra sugli stop, quote intere e stop iniziale escluso sono disponibili per ogni conto. L'indicatore di riferimento resta bloccato negli stress. [Conti AD04 e AD04B](out/accounts.csv) · [Conti AD04C](out/early_accounts.csv) · [Stress](out/early_stress.csv) · [Soglie AD04C](out/early_gates.csv).

## Verifiche e ripresa

- 246 origini storiche per il calcolo dei segnali. Medie di training per una frequenza storica mancante in Europa a novembre 2021 e per due segnali mancanti in TR a maggio 2023. Nessuna volatilità di base mancante. [Segnali](out/signals.csv). Troncamenti e perturbazioni dei dati futuri sui 58 mesi, 246 conti troncati alla quinta apertura, 492 episodi confrontati con AD03. Portafogli e ordini di controllo riconciliati in sei scenari. Restano da certificare composizioni, disponibilità e rettifiche storiche. E14 ha un'apertura con dati precedenti in Europa e nove in TR.
- Intervalli bilaterali al 95% da 12.000 bootstrap circolari appaiati per mese fra mercati, blocchi di 6 mesi e controlli a 3 e 12. Massimo standardizzato assoluto entro ciascuna famiglia. Per AD04C si ricampiona l'intero calendario e si ricalcolano i denominatori idonei. Nessuna correzione per l'insieme degli esperimenti storici o per la scelta di approfondire la quinta apertura.
- Replica integrale dai tre archivi autorizzati con verifica di 63 file. Controllo con un secondo calcolo su 837 probabilità stimate e 696 valori continui. 270 conti con scenari ripetuti, 468.180 valorizzazioni, 120.888 esecuzioni simulate compresa l'inizializzazione. Verifiche interne, senza revisore esterno. [Dati e impronte](inputs.sha256) · [Ordini senza quotazioni e saldi](tables/) · [Risultati](outputs.sha256).
- [Calendario di osservazione](calendar_2027_2028.csv) predisposto per 24 piani per mercato da gennaio 2027, senza previsioni future inventate. Occorrono registrazione dei dati e della previsione prima dell'azione, esiti separati dopo maturazione e riesame unico dopo la chiusura dell'ultimo piano nel 2029. Nessuna automazione attiva. La prossima ipotesi da registrare separatamente è prevedere quanto resta da perdere o recuperare dalla sesta apertura rispetto al saldo corrente, e confrontare il beneficio netto della riduzione con E14.

## Replica locale

Da questa cartella su Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, asserzioni attive. I primi due comandi controllano i risultati salvati in Test. Il terzo richiede Perseo_ET12_ET14_Ricerca.zip, Perseo_ET20_Ricerca.zip e Perseo_Q_Ricerca_20261213.zip nella stessa directory, con impronte di ET55. L'ultimo comando è facoltativo e usa Playwright con Chromium.

~~~bash
sha256sum -c outputs.sha256
python verify.py
python replica.py /percorso/archivi
python mobile.py /tmp/Perseo_AD04_Rischio_Favorito.html
python qa_mobile.py /tmp/Perseo_AD04_Rischio_Favorito.html
~~~
