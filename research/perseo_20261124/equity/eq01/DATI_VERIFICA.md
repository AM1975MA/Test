# EQ01 · Verifica indipendente dei dati azionari

22 dicembre 2026 · Esito conforme. Il controllo ricostruisce la selezione direttamente dai file locali e confronta le cinque matrici senza importare il codice di produzione. [Dettaglio per settore](out/check_dati.csv) · [Fonti](DATI.md).

- L’incrocio tra la fotografia IWV del 18 dicembre 2026 e il catalogo della revisione fissata riproduce esattamente i 1.460 file iniziali. ANT inizia oltre la finestra. Scartando le serie prive di copertura valida delle 1.006 sedute 2020–2023 rimangono 1.148 candidati. L’esclusione di CHRD e di 9 classi con lo stesso nome normalizzato lascia 1.138 titoli.
- La selezione a rotazione per settore, con precedenza per controvalore mediano 2023 e spareggio alfabetico, riproduce il manifesto. Coincidono le 1.000 impronte SHA-256, l’ordine dei ticker e gli 11 settori. Da 59 a 102 titoli per settore. Nessuna denominazione normalizzata duplicata o coppia di serie di chiusura rettificata identiche.
- Il calendario coincide con quello USA di Perseo, con 1.718 sedute dal 2 gennaio 2020 al 2 novembre 2026. Nessuna data doppia o fuori calendario nella finestra. Per i mille titoli ogni seduta ha una riga di fonte. Le barre valide sono 1.717.998, di cui 1.149.331 con fattore di rettifica diverso da uno. HTO l’8 novembre 2024 e CAPR il 29 luglio 2026 riportano volume nullo. Le due barre risultano mancanti in tutte le matrici.
- Confronto esatto di 8.590.000 celle, incluse le maschere dei dati assenti. Verificati la positività, gli estremi delle barre, il fattore applicato ad apertura, massimo e minimo, la chiusura rettificata e il volume di fonte. Nessuna differenza.

La verifica misura la coerenza con la copia locale. Restano i limiti di sopravvivenza e classificazione retrospettiva. I nomi normalizzati e le serie identiche consentono di rilevare alcuni doppioni, ma manca una riconciliazione storica per identificativo societario. Le rettifiche della fonte non sono state validate contro un secondo fornitore.

## Ripetibilità

Da lab, con il bacino privato originario, eseguire `PYTHONDONTWRITEBYTECODE=1 python stock/audit_dati.py`. Con i soli mille Parquet ripristinati e le matrici eseguire `PYTHONDONTWRITEBYTECODE=1 python stock/audit_dati.py --matrici`. Questa seconda modalità verifica impronte, calendario, assi e valori rispetto al manifesto. Salta la ricostruzione dell’universo e la riconciliazione con IWV. Entrambe le modalità sono state provate.
