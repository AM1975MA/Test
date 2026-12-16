# Verifiche e limiti di FI01–04

16 dicembre 2026. La [replica da zero](replica.log) in una seconda directory ha rigenerato i 32 file negli stessi byte a partire dai due archivi privati e dai tre file Git identificati per SHA-256. Compilazione g++ 14.2, C++17 senza contrazione delle operazioni in virgola mobile. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Linux x86-64, un thread. [Verifica ripetibile](verify.py). La replica controlla il calcolo sui dati disponibili. Non certifica la loro disponibilità storica.

## Revisione indipendente nel progetto

Un secondo agente in sola lettura ha ricevuto la scheda prima dei risultati e ha eseguito controlli separati in memoria. Riporto l’ambito del suo riscontro, distinto dal codice permanente della replica.

- FI01. Ordinamento con ranghi pandas dopo ordinamento dei codici, date per periodo e regressione con equazioni normali. Concordano tutte le 127.029 assegnazioni, incluse le sensibilità, e i 777 record mensili. Errore massimo su W, L e W−L inferiore a 5 × 10⁻¹³ punti. La presenza di valori uguali lungo i confini può cambiare i piccoli portafogli. Su 232 confini estremi di ID per mercato, 38 USA, 37 EU e 122 TR richiedono lo spareggio stabilito per codice.
- FI02. Ricalcolati i 33.154.355 confronti datati per modello dai prezzi su tutti e tre i mercati. Differenza massima assoluta 3,02 × 10⁻¹³ sui coefficienti, 6,83 × 10⁻¹⁵ sugli errori mensili di Brier. Stessi mesi applicando il 90% ai titoli o alle coppie. I dati dei piani precedenti entrano soltanto da m−2 o prima, con fine antecedente al mese.
- FI03 e FI04. Controllo dei modelli finali con decomposizione ai valori singolari. USA, ripetute 34.500 ristime con pesi di frequenza, coincidenza della selezione. EU e TR, controllati i secondi stadi con gli ingressi di stabilità depositati. Le ristime primarie di EU e TR sono verificate dalla replica integrale con lo stesso codice.
- Ricalcolate le 162 righe delle bande delle quattro famiglie con frequenze per mese. Scarto massimo 4,48 × 10⁻¹³. I due approfondimenti esplorativi FI01B e FI02B sono stati replicati internamente, senza una seconda implementazione completa.

## Copertura e rischi residui

Nel ranking FI02 la finestra EU di luglio 2020 in addestramento e quelle EU e TR di gennaio 2024 hanno meno di 30 ETF. Le ultime due hanno 17 e 27 strumenti per via delle chiusure richieste. A novembre e dicembre 2023 gli estremi osservabili in TR riguardano rispettivamente 23 ETF su 902 e 24 su 890. Nessuna sostituzione. Fra le scelte diverse TR di giugno 2025 manca l’esito di una testa e in EU a maggio 2024 manca su entrambe. Il confronto dei rendimenti delle prime due linee ha 58, 56, 54 piani completi per BASE contro REL. La differenza contro i titolari è riportata anche imponendo la loro presenza nella rosa. Gli ETF usati come controllo in ET35 sono congelati, senza ricostruire qui il processo che li ha selezionati.

I cataloghi sono statici e i dati sono rettificati a posteriori. Mancano una ricostruzione indipendente di cessazioni, dividendi, storici delle revisioni, orari dei sottostanti e disponibilità del broker per ciascuna data. Alcuni fondi simili possono essere presenti sotto famiglie differenti. Il raggruppamento USA tratta KIE e XSD come codici autonomi. EU e TR condividono esposizioni. Il dato orario è quello delle sedute locali. Queste prove misurano il comportamento sul campione ricostruito e non attestano un rendimento realizzabile.
