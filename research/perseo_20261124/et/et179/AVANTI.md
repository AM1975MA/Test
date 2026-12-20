# L03 · Acquisizione di piani P01 autentici

**20 dicembre 2026. Nessun piano futuro accettato.** Ultimo mese dell’archivio P01 di sviluppo, ottobre 2026. Le aperture passate non si possono trasformare in previsioni prospettiche. La quotazione del 2 novembre e l’ultima riga F7 europea non attestano una previsione dell’intero universo depositata prima dell’apertura. Mancano previsioni e ricevute idonee per novembre e dicembre. Nessuna raccolta automatica, nessuna modifica dei pesi e nessun ordine.

## Prima di avviare lo studio

La durata e il criterio finale sono da concordare. Proposta, 36 mesi comuni e valutazione una sola volta alla scadenza. Meno di 24 mesi comuni consente soltanto descrizione secondo il protocollo corrente. Separare le tre aree e preservarne la dipendenza nel ricampionamento. Confrontare le differenze appaiate di Brier di A2 contro A0 e A1, prima sull’universo e separatamente sui due titolari. Per ciascun confronto richiedere riduzione in ogni area, almeno un limite inferiore simultaneo positivo e nessun danno significativo. Il superamento predittivo consente una nuova verifica sui pesi. Non autorizza da solo un aggiornamento della strategia.

Prima della prima osservazione fissare nel registro dati, calendario per area, orari, durata, criterio, fonti e trattamento delle occasioni mancanti. Conservare il motivo di ogni esclusione. Una previsione mancante non può essere inserita retroattivamente. La seguente procedura è predisposta per i controlli formali di un piano, non sostituisce la produzione dei dati P01 originali.

## Prima dell’apertura

Una cartella nuova per area e data. CSV UTF-8 separati da virgola, decimali con punto, date AAAA-MM-GG, orari in UTC con offset zero. I primi due file rispettano lo [schema ET174](https://github.com/AM1975MA/Test/blob/711f05f81d40523776e4bbd5a5224cf2a9d30286/research/perseo_20261124/et/et174/AVANTI.md). I due file successivi servono al confronto con il calendario e l’elenco indipendente delle linee idonee, senza ricavarli dalla previsione.

- `piano.csv` con `market,date,ticker,f7,p,down,sign,asof_utc,open_utc`. Includere tutti gli idonei una sola volta e due titolari. p e down sono probabilità non condizionate. sign è la quota positiva fra gli estremi. Vale p = (p + down) × sign.
- `stato.csv` con `market,cut,last,weight,n,asof_utc,d0,d1,d2,d3,d4,d5,d6,d7,d8,d9`. Una riga. cut è l’inizio del trimestre, last l’ultima maturazione precedente ammessa, weight il peso 0, 0.5 o 1 selezionato con ET130. n conta le righe del piano. Le correzioni d0–d9 utilizzano sei mesi neutri.
- `universo.csv` con `market,date,ticker,f7`. Riferimento P01 con titolari F7 verificati.
- `calendario.csv` con `market,date,open_utc,end_utc,source`. Una riga. Specificare la fonte del calendario delle due aperture, di entrata e successiva di piano. Per una sospensione o variazione imprevista registrare la difformità senza riscrivere il piano.

Eseguire `python et179/acquisizione.py registra CARTELLA`. Il programma scrive una sola volta previsione.csv e manifesto.sha256. Conservare in un deposito verificabile prima dell’apertura i quattro input, la previsione e il manifesto. Verificare su una fonte esterna l’orario di deposito, l’impronta del manifesto, i dati di chiusura, l’ammissibilità dei titoli e l’autenticità dei parametri. L’orologio del computer e un’impronta locale non dimostrano l’esistenza della previsione a una certa data.

## Alla maturazione

Conservare la ricevuta originale del deposito separata dai dati e la sua trascrizione JSON con tre campi, `manifest_sha256`, `deposited_utc`, `witness`. Il terzo è un riferimento controllabile alla prova esterna. Il codice non autentica autonomamente la fonte di questa trascrizione.

Creare `esiti.csv` con `market,date,ticker,end_utc,valid,relative`. Stesse chiavi e righe, compresi gli invalidi. relative è il rendimento aritmetico meno la mediana dei rappresentanti fra le aperture P01, in frazioni. Evento se il valore assoluto è almeno 0,05.

Eseguire `python et179/acquisizione.py misura CARTELLA RICEVUTA.json`. Il programma ricontrolla i dati, le impronte, i tempi, la previsione e l’insieme delle chiavi. In misura.csv conserva conteggi, denominatori, Brier A0, A1, A2 e impronte. Nessun punteggio se il gruppo è privo di esiti validi. L’idoneità prospettica richiede comunque la verifica indipendente della ricevuta e della provenienza. La funzione predictive in metrics.py accetta le osservazioni aggregate per gruppo e mese dopo i controlli di completezza.

## Collaudo

`python et179/test_input.py` verifica 28 casi sintetici in una directory temporanea. Nessuna delle date simulate entra nella ricerca. [Riepilogo dei test](technical.csv).
