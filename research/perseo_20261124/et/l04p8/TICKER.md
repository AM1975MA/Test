# L04P8 · Che cosa vede la rete per ciascun ETF?

24 dicembre 2026 · Chiarimento «Ma lo hai fatto per ogni singolo tickers?». Controllo descrittivo del [test congelato](https://github.com/AM1975MA/Test/blob/9bde6e82cc0b2c56d6ae0d71e5e17e96f92b4caf/research/perseo_20261124/et/l04p8/README.md). Nessun nuovo addestramento.

Una previsione per ETF e data, con pesi condivisi fra gli ETF della medesima area. Per ogni famiglia si mediano due inizializzazioni. Il numero di righe di training è il totale dei casi ETF-data ammessi al rinnovo. Cresce nel tempo e non va sommato tra i rinnovi.

| Area | Identificativi | Con almeno un esito valido | Previsioni | Valutabili | Training iniziale → finale |
|---|---:|---:|---:|---:|---:|
| TR | 1.740 | 1.632 | 47.450 | 37.456 | 16.171 → 52.297 |
| USA | 76 | 76 | 2.584 | 2.584 | 1.596 → 4.104 |
| EU | 157 | 155 | 5.054 | 4.660 | 2.341 → 6.872 |

A ogni rinnovo sono presenti solo gli ETF dell'universo di quella data. G misura le relazioni con tutti gli altri ETF utilizzabili nella stessa area. Con 120 sedute e almeno 80 osservazioni comuni costruisce le matrici a ritardi 0, 1 e 5. Il modello riceve 12 sintesi per ritardo. R conserva 192 coefficienti diretti verso 64 ETF iniziali. D usa rendimenti e volatilità propri. GD incorpora anche medie ponderate degli andamenti altrui. Nessuna variante riceve le traiettorie distinte di ogni coppia. Le 120 sedute sono una finestra di input, non 120 etichette supervisionate. Le origini esterne sono 34.

Su TR 1.166 righe esterne non hanno legami contemporanei validi e 2.306 non hanno esempi propri già chiusi in training. In questi ultimi casi il modello trasferisce quanto appreso sugli altri ETF. La mediana sui 1.740 ISIN è di 27 esiti, sette estremi e un solo ribasso estremo. Solo 259 hanno almeno cinque estremi per ciascun segno. È una misura descrittiva della copertura, senza valore di soglia per l'affidabilità.

**Obiettivo chiarito.** Per ciascun ETF destinatario preservare le traiettorie dei singoli ETF di confronto finché il modello abbia appreso quali sono informativi, in quale direzione e con quali ritardi. Condividere i parametri e usare più date storiche. Verificare su intere date future senza considerare coppie o finestre sovrapposte come esiti indipendenti. Test integrale ancora aperto.

[Copertura](copertura.csv) · [Codice](ticker8.py) · [Impronta del CSV privato](ticker.sha256). Dalla radice del pacchetto L04P8 copiare ticker8.py in p8 ed eseguire `python -B p8/ticker8.py`. Il CSV contiene una riga per area e identificativo. Per ogni modello i conteggi sono grezzi. Un allarme falso indica un movimento centrale classificato estremo. Un errore di segno indica un estremo classificato come estremo opposto. Un estremo non segnalato è classificato centrale. Le colonne degli esempi propri indicano la storia disponibile al primo e all'ultimo rinnovo esterno di quella linea.