# F22S · Quale informazione manca per decidere una rotazione?

30 dicembre 2026. Chat Perseo «Che informazioni matematiche potrebbero aggiungere segnale predittivo e aumentare il rapporto segnale rumore». Diagnosi esplorativa su episodi già esaminati. [F22](https://github.com/AM1975MA/Test/blob/773c533cb80cbcf59b53730edfe32f26f03ea51a/research/perseo_20261124/et/f22/README.md) e [ipotesi iniziale](https://github.com/AM1975MA/Test/blob/e3bfcf061ef8b9fc77617cd9a667f649c203d140/docs/perseo/REGISTRO.md#lettura-del-registro). Nessuna attivazione di F23 o della [proposta Alfy](https://github.com/AM1975MA/Test/blob/b1939f1bfefba65c9b284c7fc47c4d51a148b68d/research/perseo_20261124/et/alfy/DIREZIONE_DOPO_01K.md). Nessun cambiamento del portafoglio.

## Confronto prima del calcolo

Stimare il vantaggio netto del cambio intero contro l'attesa fino a cinque aste, misurato alla decima apertura successiva in punti base del conto di vigilia. Anche il confronto tra metà e cambio intero. Usare solo i rami comuni di g già simulati in F22. Ripetere esattamente il modello di F22, inclusa la selezione mensile fra media e Ridge per bersaglio. Controllare le previsioni originali e la media storica degli esiti maturi. Aggiungere separatamente ciascuna coppia di variabili e tutte insieme, senza tarature ulteriori.

Fino all'apertura h−1 compresa, d è la differenza tra i rendimenti logaritmici giornalieri del candidato e del detenuto da aperture di F22. Per uniformità con gli indicatori originari usare i prezzi, mantenendo i proventi del conto negli esiti. Usare blocchi completi validi. In assenza di dati applicare zero alle colonne interessate. Limitare gli indicatori a ±3.

1. **Scala**. Somma di d divisa per la radice della somma dei quadrati nelle ultime 5 e 21 sedute.
2. **Residuo**. Stesse misure dopo aver tolto a d il contributo dovuto alla sua esposizione al benchmark. Pendenza stimata nelle 63 sedute precedenti le ultime 21, senza sovrapposizione.
3. **Continuità**. Nelle ultime 21 sedute usare la somma di d divisa per la somma dei valori assoluti e la quota del movimento assoluto attribuibile alla seduta più ampia.
4. **Rischio relativo**. Volatilità giornaliera di d su 21 sedute in unità di 1% e logaritmo del rapporto fra volatilità a 5 e a 21 sedute.

## Valutazione

TR completo c1 sul periodo intero come misura principale. Anche c2, USA, EU e 30 metà per area. Date uguali fra modelli. Walk-forward annidato, 12 episodi maturi minimi, esito a 10 più 5 sedute di separazione, selezione interna sugli ultimi 48 errori già maturi, come F22. Intero storico gennaio 2020 – ottobre 2026, 2022–24, 22 mesi ordinari TR e resto dello storico. Maschera degli ordinari da H locale a consuntivo. Riportare la copertura dopo l'avvio. Isolare la calma di F22 e controllare anche eventi non sovrapposti.

Misurare la riduzione percentuale dell'errore quadratico medio rispetto a F22 e alla media storica, l'errore assoluto, l'effetto sulle scelte P a eventi comuni in punti base e la frequenza di miglioramento nelle metà correlate. Mostrare l'incertezza su TR c1 per i cinque confronti principali con bande simultanee al 95% da 12.000 blocchi circolari appaiati per mese, lunghezze 3, 6 e 12, seme 20261212. Richiedere segno favorevole sul catalogo TR a entrambi i ritardi contro entrambi i riferimenti, bande favorevoli a c1 e beneficio sulle decisioni prima di sostenere un miglioramento. Eventuali altre letture sono descrittive. I rami misurano effetti locali, senza concatenarli come rendimenti di strategia. La verifica su date successive resta indispensabile.
