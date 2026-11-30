# Perseo U65 · Come addestrare TR sui suoi ETF

**30 novembre 2026** · Il modello base locale resta il riferimento per Trade Republic. Ogni mese ciascuna famiglia di prodotti dà un solo esempio di addestramento. Gli ETF acquistabili su TR che seguono un indice americano partecipano con i propri dati in euro, al pari delle altre famiglie.

### Quanto pesa togliere i cloni

Il catalogo U64 contiene 1.944 famiglie ammesse. Nel pannello storico 125.567 osservazioni mensili per ISIN corrispondono a 87.868 candidature distinte per famiglia. Di queste, 87.503 hanno un rendimento successivo misurabile. Il numero di osservazioni ricorrenti nel tempo è distinto dal numero di strumenti. Il controllo verifica zero doppioni nello stesso mese e zero coppie formate dalla stessa famiglia.

Per isolare l'effetto sul fit ho confrontato la base con un controllo che aumenta il peso della famiglia in proporzione al numero dei suoi ISIN eleggibili. Il rappresentante, i suoi prezzi, il suo esito e tutti i candidati alla scelta restano identici. In ottobre, per esempio, la famiglia dell'S&P 500 classico senza copertura aveva 27 ISIN eleggibili e riceveva un solo voto nella base.

| Addestramento | Scelte nel quarto migliore | Scelte nel quarto peggiore | Percentile medio realizzato |
| --- | --- | --- | --- |
| Un voto per famiglia | 53 su 114 | 48 su 114 | 50,1 |
| Controllo con peso dei cloni | 52 su 114 | 47 su 114 | 50,3 |
| Obiettivo «entrare nel quarto migliore» | 54 su 114 | 49 su 114 | 51,2 |
| Solo i due ETF più volatili, controllo descrittivo | 51 su 114 | 52 su 114 | 48,4 |

Le 114 scelte sono i due posti di ciascuno dei 57 mesi da ottobre 2021 a giugno 2026. Un percentile 50 indica metà classifica. Rispetto al controllo con peso dei cloni, la base ha centrato una volta in più il quarto migliore. Il vantaggio è di 0,9 punti percentuali con intervallo descrittivo al 95% da −1,8 a +3,5. I due modelli hanno scelto la stessa coppia in 44 dei 57 mesi storici e in tutti e quattro i mesi da luglio a ottobre 2026.

### Cosa impara davvero il modello

Gli ETF scelti dalla base erano in media al percentile 98,3 di volatilità già prima dell'acquisto. Nei quattro mesi recenti, quattro scelte su otto sono finite nel quarto migliore e le altre quattro nel peggiore. Orientare direttamente l'addestramento al quarto migliore ha dato ancora quattro successi e quattro esiti nel peggiore. Nello storico ha aggiunto un successo e un esito nel peggiore. La concentrazione su strumenti molto volatili spiega perché la frequenza dei soli successi può dare un quadro incompleto. Il controllo sui due ETF più volatili è descrittivo e successivo all'esame dei risultati.

[Decisioni mensili](results/MESI.csv) · [Esiti nelle due code](results/CODE_SINTESI.csv) · [Confronti appaiati](results/CONFRONTI.csv)

## Imparare fra ETF con rischio simile

Ho provato ad addestrare il modello a riconoscere, all'interno di cinque fasce di volatilità, quali famiglie avrebbero superato le altre il mese seguente. Alla data di scelta ogni famiglia riceve un punteggio e i primi due posti rimangono aperti all'intero catalogo. Il risultato finale viene misurato contro tutti i candidati del mese. Questa prova nasce dalla diagnosi precedente ed è esplorativa.

| Periodo e convenzione | Mesi appaiati | Base locale | Per fasce di volatilità | Differenza |
| --- | --- | --- | --- | --- |
| Storico, chiusura prevista | 56 | 49,2 | 58,1 | +9,0 |
| Storico, una seduta dopo | 55 | 45,7 | 55,1 | +9,3 |
| Luglio-ottobre 2026, chiusura prevista | 4 | 48,2 | 46,2 | −2,0 |
| Luglio-ottobre 2026, una seduta dopo | 4 | 48,9 | 42,9 | −6,0 |

La tabella misura il percentile futuro medio dei due scelti e riporta lievi arrotondamenti. A dicembre 2022 manca un esito della variante, quindi il confronto storico principale usa 56 mesi completi per entrambi. L'intervallo descrittivo al 95% del vantaggio storico è da +1,6 a +15,9 punti di percentile. Il vantaggio storico è ancora +4,2 punti togliendo i tre mesi più favorevoli. Nei primi sei mesi del 2026 il differenziale è già −10,7 punti. Nei quattro mesi successivi resta negativo, con due selezioni eccellenti in agosto e settembre e due vicine al fondo in luglio e ottobre.

**Decisione.** Per le prossime valutazioni mantengo un voto per famiglia e il modello base locale come riferimento. Il confronto fra ETF con volatilità simile merita una verifica su mesi nuovi. Il peggioramento nel 2026 e la natura esplorativa della prova rendono prematura una promozione.

### Come leggere il test

I coefficienti vengono stimati soltanto su rendimenti mensili conclusi prima del segnale. La stima usata a luglio resta fissa fino a ottobre. Il catalogo è quello osservato il 30 novembre 2026 e la copertura storica è ricostruita a posteriori. I quattro mesi finali erano già stati analizzati nel progetto. Per l'incertezza sono stati ricampionati i mesi in blocchi di sei. Le decisioni si basano sul rango successivo degli ETF. Le tabelle economiche impiegano valutazioni di chiusura in EUR, prima di commissioni, spread e protezioni.

[Scelte per fascia](results/MESI_FASCE.csv) · [Differenze per anno](results/CONFRONTO_FASCE_ANNI.csv) · [Intervalli e controllo di ritardo](results/CONFRONTO_FASCE.csv) · [Catalogo ufficiale italiano](https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf)
