# ET196 · UO e X contro UNICA su Trade Republic

22 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Piano](https://github.com/AM1975MA/Test/blob/f1f1fefcde83e3cc98fdf342f65f69e7aec29617/research/perseo_20261124/et/et196/PIANO.md) · [Estensione](https://github.com/AM1975MA/Test/blob/e597ec7f18f0fe461b2593717eebca568ebc35d5/research/perseo_20261124/et/et196/INTEGRAZIONE.md) · [Revisione](REVISIONE.md) · [Archivio privato](ARCHIVIO.md). Operatività futura solo TR.

**Decisione di ricerca.** Mantenere UNICA come riferimento. UO prima variante per un confronto prospettico simulato. X resta in parallelo per rendimento, calo e minore attività. Nessun passaggio al conto reale. La sola UO supera i filtri sul catalogo nei primi due esperimenti, ma il margine residuo è esiguo e si inverte limitando gli acquisti. X dipende da febbraio 2026. Nessuno storico del conto è stato acquisito.

## 1. Quali condizioni si possono riprodurre?

[Fonti TR](FONTI.md). Ticket 1 euro per eseguito, quote intere per poter simulare gli stop, vendite prima degli acquisti, margine temporaneo del 5% per acquisto. Attrito ipotetico di 15 pb per lato, più 10 pb sugli stop. Stress con 30 pb, ritardo di una seduta, combinazione con 20 pb addizionali sugli stop. Nessun rendimento di cassa o tributo. La sede Xetra è un riferimento. Mancano quotazioni denaro/lettera sincronizzate, instradamento, accettazione, esecuzioni parziali, profondità e storico del catalogo TR alla singola data. I volumi di una sola sede non vincolano tutte le sedi né garantiscono l’eseguibilità.

## 2. Cosa accade partendo da 10.000 euro liquidi?

Dal 2 gennaio 2024 al 2 novembre 2026. Piani ET192–193 congelati. Nessun blocco ereditato. CAGR dopo gli attriti simulati. Perdita massima positiva alle aperture. [Metriche](out/metriche.csv) · [Confronti appaiati](out/confronti.csv) · [Filtri](out/filtri.csv).

| Caso | UNICA | UO | X | Catalogo ammesso | Panieri UO e X ammessi su 90 |
|---|---:|---:|---:|---|---|
| D2 rettificato, primario | 63,36% | 67,51% | 73,54% | UO | 21 e 19 |
| Prezzi grezzi, distribuzioni lorde separate | 62,22% | 66,26% | 72,77% | UO | 19 e 24 |
| Prezzi grezzi e limite di acquisto | 64,52% | 68,00% | 72,99% | Nessuno | 9 e 9 |

D2 conta unità su prezzi rettificati. La seconda prova arrotonda le quantità a prezzi grezzi e mantiene le distribuzioni lorde come credito non reinvestito dalla data ex. Controlli sulle chiusure in euro dopo uno stop. L’ultima limita ciascun acquisto al 5% del volume mediano delle precedenti 20 sedute. I titoli restano gli stessi, cambia il capitale esposto. Lo stress è asimmetrico perché lascia vendite e stop interamente eseguibili.

## 3. Quanto contano le condizioni di esecuzione?

Su prezzi grezzi UNICA, UO e X impiegano 233, 246 e 216 ordini, con 28, 28 e 17 stop. Il costo modellato fra ticket e attrito proporzionale è 3.321, 3.591 e 2.866 euro. Lo slittamento addizionale degli stop è già nel prezzo. Con ritardo il margine X su UO passa da 6,51 a 0,51 punti annui. Con ritardo e limite di acquisto diventa −0,43 punti. Per i [volumi](out/volume.csv), 2, 3 e 4 combinazioni titolo-giorno superano lo scambiato dell’intera seduta Xetra nel caso grezzo. Il massimo di UO raggiunge 4,66 volte. Rimane una combinazione per ciascuno nel caso limitato.

I [controlli di sensibilità](out/sensibilita.csv) distinguono capitale già investito, frazioni ipotetiche e costo di due euro a parità di quotazioni. Una commissione più elevata da sola non inverte l’ordine dei CAGR. Il filtro del catalogo D2 è superato solo da UO anche partendo con 2.500 e 50.000 euro e sui 58 mesi sovrapposti.

## 4. Quale variante merita priorità?

UO aggiunge O_7 a UNICA. X unisce DIN senza vincolo di correlazione, O_7, tetto di crisi e filtro shock. F7 e C, la versione di X senza O_7, sono controlli tecnici. Sul catalogo D2 tre interventi per UO e cinque per X. [Omissioni](out/omissioni.csv) con simulazione del percorso successivo, compresi eventuali avvisi sostitutivi. Senza i tre migliori mesi relativi, margine cumulato di UO +0,20% su D2, +0,12% sui prezzi grezzi, −0,41% con limite. Per X −10,92%, −10,24%, −13,34%. Sui prezzi grezzi basta togliere febbraio 2026 per portare X a −3,89% contro UNICA.

Sui 90, X batte UNICA in 86 casi sui prezzi grezzi, UO in 70. Il margine di X su UNICA nei CAGR mediani è 13,49 punti. Il calo è inferiore in 63 panieri, che scendono a 37 con limite. I 90 condividono titoli e calendario. [Bande simultanee](out/bande.csv) D2 a sei mesi sul catalogo, in punti di CAGR rispetto a UNICA, da −7,19 a +15,50 UO, da −40,49 a +60,84 X. Tutti i 24 intervalli includono zero anche a blocchi di 3 e 12 mesi. Nessuna conferma su date nuove, nessuna attivazione di V01 o autorizzazione operativa.

## 5. Paniere dinamico

[Prototipo e proposta di verifica](PANIERE.md) · [Copertura](out/paniere.csv). Ha senso verificare qualità del dato, liquidità e unicità delle esposizioni prima di calcolare i segnali. Il rapporto segnale/rumore e l’effetto netto sul portafoglio restano da misurare con controlli della stessa dimensione. Il filtro non ha modificato gli esiti ET196.
