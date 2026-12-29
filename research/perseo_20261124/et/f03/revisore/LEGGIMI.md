# F03 · Controprova indipendente del conto TR e delle bande

29 dicembre 2026 · La ricostruzione dai movimenti e il nuovo calcolo statistico confermano i risultati depositati. Il vantaggio di H sul catalogo TR resta incerto. Le verifiche non dimostrano che le fonti storiche fossero disponibili allora o che un intermediario avrebbe eseguito gli ordini simulati.

## Contabilità

Ho ricostruito ciascun conto TR dagli ordini, dalle barre nominali e dalle soglie W31, senza importare il simulatore. Ho verificato la chiusura precedente, la mediana delle 20 sedute antecedenti, le commissioni, il prezzo limite sugli acquisti, la soglia degli stop eseguiti immediatamente e il prezzo delle vendite differite. Il portafoglio si valorizza all’apertura prima degli ordini. I dividendi maturati si accumulano separatamente. La copertura finanziaria si calcola per le quantità effettivamente eseguite al prezzo limite maggiorato dei costi, con la sola cassa prima delle vendite del giorno. Il controllo non ricostruisce le richieste scartate.

Su **624 percorsi TR, 346.372 eseguiti simulati e 1.087.008 saldi**, lo scarto massimo assoluto sui saldi è inferiore a 8 × 10⁻¹² euro. Nessuna violazione sui fondi necessari per gli eseguiti. Per tutte le esecuzioni la chiusura precedente è riscontrabile con le barre disponibili alla tolleranza relativa di 10⁻⁷. Sull’ETF ampio TR ho verificato che il primo acquisto registrato coincide per giorno e quantità con la ricerca cronologica del primo eseguito ammesso, a partire dalla seconda seduta.

| Limite di esecuzione | Percorsi | Eseguiti | Titolo-sedute sopra il volume giornaliero | Eseguiti su barre prive di almeno un requisito W10 |
|---|---:|---:|---:|---:|
| Mediana storica e volume giornaliero | 312 | 171.974 | 0 | 0 |
| Sola mediana storica | 312 | 174.398 | 3.366 | 1.649 |

Le unità si ripetono fra scenari e sottopanieri. Le ultime due colonne possono sovrapporsi. Sul catalogo TR completo, nello scenario centrale a sola mediana, BP supera l’intero volume in 18 titolo-sedute e H in 10. Questa variante è utile per la sensibilità. Il limite combinato evita tali eccessi, ma impiega il volume finale per simulare gli eseguiti in apertura. Mancano quotazioni, profondità e orari di esecuzione del broker.

Per H e BP sul catalogo TR completo, nello scenario centrale con doppio limite, riconcilio rispettivamente 35.962,82 e 29.083,42 euro, compresi 319,69 e 220,25 euro di dividendi. Entrambi presentano due uscite eseguite in seguito con slittamento e senza indicatore di stop immediato. Il conteggio degli stop sul file degli ordini misura gli eseguiti marcati.

## Inferenza

Ho ricostruito i differenziali dai rapporti dei patrimoni alle prime aperture mensili, con ricampionamento diretto degli indici temporali. Le 540 righe coincidono entro 5 × 10⁻⁸ nelle colonne statistiche verificate. Le bande al 95% coprono contemporaneamente i 60 contrasti per singolo periodo e lunghezza del blocco. La correzione non comprende l'intera storia della ricerca.

Il confronto centrale TR tra H e BP su 82 mesi ha una differenza annualizzata di **+3,11 punti logaritmici**. La banda a sei mesi va da −13,92 a +20,14. Anche a tre e dodici mesi include zero. Lo scarto fra i CAGR è +3,69 punti percentuali ed è una misura differente. Omettere un mese nella somma dei rendimenti logaritmici conserva la traiettoria osservata negli altri mesi. Una simulazione con ordini diversi da quel mese in poi richiederebbe un ulteriore riesame.

## Riproduzione

Eseguire dopo F03, con NumPy e pandas e le asserzioni di Python abilitate. Il primo argomento è la radice della replica contenente esiti, conto_TR e W31. Il secondo è una cartella per i risultati.

```bash
python3 verifica.py "$RADICE_F03" "$USCITA"
python3 bande.py "$RADICE_F03" "$USCITA"
```

La tabella di riconciliazione contiene i risultati dei singoli percorsi e indica i problemi di capienza per titolo e seduta. Nelle bande verificate l'errore massimo riassume gli scarti assoluti delle colonne stima, errore standard, valore critico, estremi e probabilità corretta rispetto al CSV F03.
