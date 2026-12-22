# EQ08 · Correzione tecnica degli input ETF

Il controllo degli archivi dopo la prima elaborazione ha rilevato che observed identifica le aperture. La prima estrazione applicava tale condizione anche a C, che può riportare la chiusura precedente in caso di lacune. Sulle sedute da maggio 2023 del calendario TR risultano 826 aperture con chiusura mancante e 106 chiusure con apertura mancante. Sull’EU 2.618 e 0. Su USA entrambe zero. Si invalida la prima elaborazione TR ed EU e si conservano le impronte e la sintesi separata per tracciabilità.

Prima del ricalcolo si stabilisce di usare close allineato al calendario di dates, filtrare i rendimenti con due chiusure vere, riempire solo in avanti per le lacune interne del calcolo, usare l’ultima chiusura disponibile per valorizzare aperture mancanti e observed solo per gli ordini. Nessun cambiamento alle regole, alle soglie o al criterio. Verificare che gli ETF USA restino identici. Le azioni erano già separate.
