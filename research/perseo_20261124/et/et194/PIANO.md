# ET194 · Tre finaliste per TR

21 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». Mandato accettato dopo [ET193](https://github.com/AM1975MA/Test/commit/ac2149b86536b8ca4c77a0e4939ffa260fb1f94b). Verifica esplorativa su dati già visti, versione 1 prima dei nuovi calcoli. Nessuna variante o ottimizzazione. [Origine](ORIGINE.txt) da Perseo_ET192.zip (8d7f48fd1654e4026df86123038a99da12ea0ec7dd3023b182cb8d13ba4186d8) e Perseo_ET193.zip (d01cea37d95871aaac4a12e695c225b5632259c5e11ecf84bcc30435653bdffe).

## 1. Chi vince il confronto diretto?

UNICA riferimento U, UNICA + O_7 (UO), X di ET193, E0013 originale (E). Tutte le sei coppie. Stessi eseguiti D2, posizioni ereditate, costi prima delle imposte, 15 pb per lato più una unità, 30 pb, un’apertura di ritardo e stress congiunto con 10 pb aggiuntivi sugli stop. 2 gennaio 2024 – 2 novembre 2026, 34 mesi. USA 76 ETF in USD, EU 159 e TR 1.848 in EUR, 90 panieri di verifica per area (30 per taglia 40/60/80%) più catalogo distinto. Riprodurre CAGR, calo alle aperture, Sharpe e Sortino ET193, confronti appaiati per conto e mediana di gruppo. Solo TR destinazione futura. Restano i filtri ET193 e la precedenza a chi passa sul catalogo poi su più panieri. Nessun nuovo filtro ricavato dallo storico.

## 2. Quanto è stabile?

Finestre mobili mensili sovrapposte di 6, 12 (principale) e 24 mesi. Confrontare capitale finale relativo, quota di vittorie, parità, perdita relativa peggiore e calo massimo interno. Mediana sui 90 calcolata per finestra e risultati individuali. Distinguere le frequenze da osservazioni indipendenti. Controllare anche il periodo sovrapposto di 58 mesi dal 3 gennaio 2022 con azioni aggiunte solo dal 2024.

## 3. Dipende da un ETF o da pochi mesi?

In base sui 34 mesi ricostruire dai registri il risultato giornaliero per ETF inclusi costi e stop, verificare patrimonio e disponibilità simulata. Sommare contributi logaritmici esatti per ETF, ripartendo il log giornaliero in proporzione al P&L su patrimonio iniziale del giorno. Per ogni coppia togliere il miglior contributo ETF relativo e i migliori tre, ripetere per mesi positivi. Ulteriore controllo neutralizzando il rendimento giornaliero netto di un ETF alla volta in entrambi i conti a pesi osservati, senza redistribuire. Si misura attribuzione, senza rifare la selezione o ipotizzare un sostituto. Identificativi e percorsi in privato.

## 4. Qual è il rischio osservato?

Riportare peggior mese, media dei due peggiori, calo massimo. Bootstrap descrittivo di 10.000 percorsi annuali sintetici, blocchi circolari sincronizzati di 6 mesi, sensibilità 3 e 12, seme 20261221 + lunghezza. Scenario base e combinato. Misurare frequenze di perdita assoluta, sottoperformance stretta, parità e coda inferiore 5% dei rendimenti e del capitale relativo (quantile e media dei 500 peggiori), 95° percentile del drawdown alle aperture ricostruito nei blocchi. Sui 90 usare la mediana per replica, senza moltiplicare il campione. Nessuna previsione garantita o pretesa di significatività.

## 5. Che cosa occorre per una conferma?

Definire proposta separata su nuove date TR. Dimensionare a 36 e 60 mesi la potenza indicativa per un punto log annuo di vantaggio a livello unilaterale 5% corretto Bonferroni su tre confronti contro UNICA e obiettivo 80%, usando la dispersione delle somme di blocco a 3/6/12 mesi sul catalogo. Separare soglia economica e statistica. Congelare dati, calendario, esecuzione, costi, criteri di riesame e di arresto prima di partire. Verifica indipendente richiesta. Nessuna apertura di V01, modifica dei riferimenti o negoziazione. Aggiornare Test, Space e Markdown unico.
