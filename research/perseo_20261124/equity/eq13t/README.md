# EQ13T · Tre cataloghi ETF e 82 mesi

23 dicembre 2026 · [Piano depositato](https://github.com/AM1975MA/Test/blob/054e0fba57339b12fc59cb5a465a43faa71a43b8/research/perseo_20261124/equity/eq13t/PIANO.md) · [Sintesi e stress](sintesi.csv) · [Calendari](calendario.csv) · [Risultati completi](conti.csv) · [Due periodi](fasi.csv) · [TR prudente](prudente_TR.csv)

**1. Con le coppie storiche UNICA guida negli USA e X negli altri due mercati.** Conti separati dal 2 gennaio 2020 al 2 novembre 2026. CAGR dopo gli attriti simulati e calo massimo alle aperture, per catalogo integrale. Capitale iniziale 10.000 USD negli USA e 10.000 EUR per EU e TR. Ultima apertura di valorizzazione senza liquidazione. Fisco escluso.

| Area e codici | Selezione | UNICA | UO | X | Calo X | Sharpe X |
|---|---|---:|---:|---:|---:|---:|
| USA 76 | C | 45,75% | 44,58% | 42,50% | 22,79% | 1,42 |
| EU 159 | C | 20,71% | 20,62% | 21,29% | 25,12% | 1,06 |
| TR 1.848 | C | 26,05% | 25,19% | 30,16% | 27,15% | 0,97 |
| USA 76 | A | −0,34% | 0,93% | 1,72% | 50,42% | 0,20 |
| EU 159 | A | 8,25% | 7,77% | 8,46% | 43,45% | 0,50 |
| TR 1.848 | A | 7,78% | 8,14% | 10,04% | 33,83% | 0,45 |

**2. Il contributo della selezione si osserva in tutte le aree.** C conserva graduatorie esterne, priorità U109 e date storiche. A usa la selezione ricostruita di [EQ12](../eq12/README.md), con 13 mesi iniziali a 63 sedute, 66 mesi U19 e tre mesi M5. A parità di date mensili e pesi 50/50 senza protezioni, passando da AM a CM, le coppie X portano il CAGR dall’8,08% al 35,14% negli USA, dal 9,97% al 17,53% in EU e dal 6,77% al 21,87% su TR. USA ed EU non hanno revisioni aggiuntive, CM e C coincidono ogni giorno. Su TR X passa dal 25,74% di CM al 30,16% di C con le 23 revisioni. L’effetto della selezione comprende disponibilità, calendario originario di stima e tutte le differenze nella generazione delle coppie.

**3. Limiti di trasferimento.** Quote frazionarie e prezzi rettificati senza vincoli di volume per il confronto comune. Una unità per ordine più 15 punti base per lato, altri 10 sugli stop. Sharpe mensile annualizzato a tasso zero. Raddoppiando gli attriti variabili con una seduta di ritardo, X autonoma scende a −4,55% USA, 5,34% EU e 1,29% TR. Sul conto TR P separato di [EQ13](../eq13/README.md), prezzi nominali Xetra, quote intere e vincoli di volume, X rende 4,17% in A, 4,06% in AM, 18,96% in CM e 22,05% in C. Quattro ordini di X trovano volume riportato nullo sia in A sia in C base. Disponibilità storica e prezzi eseguibili ancora da verificare. Ricerca retrospettiva. Nessuna prova di superiorità statistica, nessuna promozione. Tenere UNICA e ricostruire la prima coppia U109 separando graduatoria, equivalenti e F7.

## Replica e controlli

Usare una cartella nuova. Estrarre il file privato Perseo_EQ12.zip indicato nel piano. Aggiungere eq13t e, dalla revisione b1ada0de8e7fd8390f725b8f15fbd1ced321f407, equity/eq13/{prepara.py,segnali.py,conti.py,sintesi.csv} in eq13 e et/et182/prices.py in et182. Verificare [impronte](dipendenze.sha256). Eseguire `bash eq13t/replica.sh` con Python 3.12, pandas 2.2.3, numpy 2.3.5, scipy 1.17.0, scikit-learn 1.8.0 e g++ C++17 su Linux. Confrontare i file risultanti mantenendo separata la copia di riferimento. Input e ordini per singolo ETF restano privati.

Ricostruzione delle stime a valle di EQ12 da etichette e piani congelati, con i 210 panieri di sviluppo per area. Nessun nuovo addestramento del ranking U19. I 90 panieri di verifica non entrano nelle statistiche dei conti. Stessi modelli progressivi per ramo. Controlli interni sulle date e replica dei segnali TR, 240 conti incluse le varianti coincidenti, 4 tagli temporali per conto, riconciliazione da ordini con errore massimo inferiore a 0,000001 unità. Replicati gli 88 risultati di EQ13 sul catalogo P. Il controllo dei prefissi riguarda il motore contabile. Nessuna revisione esterna o nuova osservazione fuori campione.
