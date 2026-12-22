# EQ02 · Riproduzione e controlli

[Fonti e piano](PIANO.md) · [Controllo originale EQ01](https://github.com/AM1975MA/Test/tree/2331c77327be740b2ac1b9b56fddbff63bd0e795/research/perseo_20261124/equity/eq01) · [Revisione del calcolo](https://github.com/AM1975MA/Test/commit/400ae01a0693bf96a2c7e02fd3ae205c9aee88fb) · [Impronte](input.sha256)

## Come ripetere il calcolo

Per consultare il risultato aprire Perseo_EQ02.html nella cartella eq02. Per un'esecuzione completa, estrarre in una cartella vuota Perseo_EQ02.zip dalla Library privata. Usare Linux, Python 3.12 e g++. Dalla cartella di estrazione, senza pubblicare i dati, eseguire i comandi seguenti.

```bash
python -m pip install -r stock/requirements.txt
sha256sum --quiet -c SHA256SUMS.txt
bash eq02/replica.sh
```

La copia privata comprende le sorgenti, gli input numerici necessari, la matrice di 1.000 azioni già verificata, le dipendenze congelate e i risultati. La cartella pubblica non contiene prezzi né quantità individuali. I file grezzi restano nell'archivio privato originale di EQ01. Il riferimento A viene rieseguito dai piani, pesi e segnali depositati in EQ01, con confronto esatto di tutte le matrici dei conti. B ricalcola la graduatoria e riproduce gli stessi piani. Il codice A usato per il controllo si può riprodurre separatamente con la procedura di EQ01.

## Metodo

1. **Universo e date.** Stessa matrice di prezzi dal 2020, calendario e maschere del controllo. Piani mensili dal 2022 per inizializzare le stime. Solo il catalogo azionario intero alimenta le nuove stime sulle coppie di DIN e O_7. Le maschere di valutazione da 800 sono congelate, senza riduzione dinamica. Il ricalcolo competitivo F7 su una maschera mantiene la logica di EQ01.
2. **Selettore.** B verifica che coppie e modalità coincidano con il controllo dal 2024. C usa 75 ETF USA come esempi autonomi e SPY come riferimento. Le variabili vengono ordinate entro dominio. U94 media le matrici dei momenti dei due domini nella ridge condivisa, poi media il risultato con la ridge specifica. M4 e M5 sviluppano una stima comune con sei mesi maturi di ciascun dominio e una specifica. M6 media analogamente i momenti su coppie entro ogni dominio. I parametri comuni e specifici sono combinati in parti uguali. La calibrazione F7 usa la storia delle proposte azionarie. SPY non entra nelle coppie. I modelli di Freno e ampiezza mista conservano i 76 ETF, incluso SPY, nelle osservazioni del dominio ETF.
3. **Riesame O_7.** Usa il calendario storico, le ultime chiusure disponibili, variazioni a 5, 21 e 63 giorni, volatilità e distanza dal massimo, differenze dalla media della coppia e benchmark. L'obiettivo a cinque aperture è un rendimento positivo che supera il compagno di oltre tre punti. Prima di ogni mese sono ammessi solo esiti conclusi prima della prima seduta. B usa i titolari del catalogo pieno. C aggiunge le 210 repliche di sviluppo ETF USA, con metà del peso al dominio ETF nel modello comune e pari peso alle date di ogni gruppo. Media in parti uguali stima condivisa e azionaria. La soglia è il 90° percentile delle massime di coppia dello sviluppo azionario maturato. Restano le condizioni di ET186 per data, azione e durata.
4. **Gestione.** [DIN](din.md), [Freno](freno.md) e [rischio sistemico](rischio.md). Le stime trimestrali iniziano con 23 mesi maturi nel gennaio 2024. Per il Freno si ammettono gli eventi osservabili di tutto il catalogo B o C. La differenza con A include anche la regola di ingresso negli esempi e la numerosità. Il mercato misto attribuisce metà peso ai segnali di ciascun dominio.
5. **Verifica.** [Conti](out/verifiche.csv), errori di patrimonio inferiori a 0,000001 USD. I saldi sono riconciliati da quantità, costi e prezzi. Le simulazioni non assicurano l'eseguibilità degli stop intraday. Verifiche temporali separate per U94 e M4–M6/F7, DIN, O_7, Freno e rischio. Il test di C tronca al 2 luglio 2025, perturba le ultime barre e verifica 43 piani per 21 universi. [Confronti appaiati](out/intervalli.csv) e [contributi dei moduli](out/componenti.csv) usano i medesimi calendari. Il modulo dei segnali di mercato comprende congiuntamente ampiezza, tetto e rientro. Il controllo fattoriale sui quattro moduli è successivo alla prova principale.

Ogni sottocartella in out/A, out/B e out/C conserva i conti, la quadratura, l'attribuzione per azione e gli ordini monetari di base. Le unità e i prezzi sono confinati nella copia privata. In ciascun conti.npz, nav è ordinato per paniere, strategia, scenario e seduta. lunghezze delimita gli ordini concatenati in eseguiti nello stesso ordine. Il CAGR usa 365,2425 giorni per anno, Sharpe la deviazione standard campionaria e Sortino la radice della media delle parti negative al quadrato, con zeri. Il riferimento privo di rischio è zero.
