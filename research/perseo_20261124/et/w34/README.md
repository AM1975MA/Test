# Perseo ETF · W34 · Quando conviene lasciare una quota in liquidità?

28 dicembre 2026 · Chat ETF «W34 su tutti e 6 i punti per massimizzare il rapporto beneficio/rischio». [W33](../w33/README.md) · [Piano antecedente alle stime](https://github.com/AM1975MA/Test/blob/0ce77ad10aa28e5b3f7cad241410109ed3f31101/research/perseo_20261124/et/w34/PIANO.md) · [Specifiche dopo le frequenze previste e prima dei conti](https://github.com/AM1975MA/Test/blob/ada40b3506c3f14c2260d8325ac31de3020cf6bf/research/perseo_20261124/et/w34/SPECIFICHE.md) · [Controllo supplementare dopo i primi risultati](https://github.com/AM1975MA/Test/blob/9f3b595c4d7c5b2c7e16d50fd73106dbb8444274/research/perseo_20261124/et/w34/ESECUZIONE.md).

**BP resta il riferimento.** Nessun tetto al 20% di MaxDD. Il Calmar misura il CAGR diviso per la massima perdita in valore assoluto, sui saldi alle aperture nello stesso intervallo. Il Sortino usa obiettivo zero e annualizzazione con radice di 252. Nessuna delle 30 proposte W34 passa tutte le verifiche di stabilità. RELATIVA merita un confronto congelato con TEMPI e BP su date intatte. Nessun aggiornamento operativo.

## Risultati sui cataloghi completi

Dal 2 gennaio 2020 a ottobre 2026. Ultima valorizzazione all’apertura del 2 novembre prima degli ordini. 10.000 unità, investimento obiettivo al 95% con quote intere e prezzo della vigilia per la quantità. Cassa a zero, commissione 1, 15 punti base per lato, 10 extra sugli stop. TR in EUR con prezzi nominali e dividendi separati, EU in EUR e USA in USD con serie rettificate. Oneri simulati prima delle imposte. Questi conti replicano le ipotesi storiche, comprese le aperture con prezzi ma senza volume riscontrato. La prova correttiva è separata.

| Regola | TR Calmar / Sortino | USA | EU | Entrambi migliori di BP nelle 90 metà |
|---|---:|---:|---:|---:|
| BP | 1,224 / 1,730 | 1,801 / 2,186 | 0,624 / 1,301 | — |
| TEMPI | 1,222 / 1,772 | 2,162 / 2,240 | 0,643 / 1,343 | 55 |
| DURATA | 1,240 / 1,798 | 1,885 / 2,119 | 0,623 / 1,317 | 46 |
| RELATIVA | 1,250 / 1,838 | 2,040 / 2,240 | 0,643 / 1,343 | 62 |
| ME_D | 1,382 / 1,938 | 1,918 / 2,122 | 0,677 / 1,340 | 56 |

[Cataloghi](cataloghi.csv) · [Panieri](panieri.csv) · [Percorsi](percorsi.csv) · [Episodi](episodi.csv) · [Finestre](finestre.csv) · [Sintesi mobili](mobili.csv) · [Anni TR](anni_TR.csv) · [USA](anni_USA.csv) · [EU](anni_EU.csv). Le colonne d sono scarti contro BP e t_ contro TEMPI, differenze calcolate prima delle mediane. Un dmaxDD positivo segnala una perdita minore. L’anno 2026 è parziale. Le ripartenze base22 e base24 impiegano 10.000 e il solo storico informativo già maturato. Gli altri intervalli usano il conto continuo. Su TR il Calmar di RELATIVA contro BP è 0,599 contro 0,453 nel 2020–23 e 2,509 contro 2,620 nel 2024–26. In 28 delle 47 finestre sovrapposte di 36 mesi migliora entrambi i rapporti su TR, in 46 negli USA e 32 in EU.

## Sei domande

1. **Quanto è prevedibile una perdita temporanea?** Primo calo di almeno il 4% entro cinque aperture dall’apertura iniziale, seguito da recupero del livello iniziale entro cinque ulteriori aperture dal calo. La previsione diretta batte la media storica con errore Brier inferiore in 84 delle 90 metà. [Qualità](qualita.csv) · [Fasce ed esiti](eventi.csv).
2. **Il calo persisterà?** Senza recupero entro il termine la perdita è persistente. Stima diretta e prodotto delle stime W33 battono il proprio riferimento in 84 metà ciascuno. Tra i soli cali osservati, la probabilità diretta di persistenza divisa per la somma delle due probabilità batte la media in 17 metà, 19 distanziando le osservazioni. La probabilità condizionata W33 ci riesce in 52 e 41. Sulle revisioni comuni con previsioni disponibili le AUC del rapporto sono 0,515, 0,553 e 0,354 su 126, 146 e 64 casi. A 21 sedute, tra i casi classificati persistenti a posteriori e con prezzo disponibile, resta sotto il livello iniziale il 79,12% su TR, 76% negli USA e 62,50% in EU. Queste diagnosi impiegano sottocampioni diversi per maturità e disponibilità. [Confronti condizionati](condizionata.csv).
3. **Quanto profonda e lunga?** Entità massima entro dieci sedute migliore della media in 65 metà. Tempo di recupero migliore in 54, con sei sedute assegnate se irrisolto dopo cinque. Giorni complessivi sotto il livello iniziale migliori solo in 10.
4. **Il rimbalzo permette di evitare la vendita?** Rendimento semplice dal primo attraversamento a cinque aperture dopo. Previsione migliore della media in 32 metà e in nessun catalogo completo. Togliendo il filtro dell’1% a DURATA, il Calmar TR scende a 1,113. Annullando il taglio W32 sopra l’1%, ME_SINGOLA passa da 1,360 a 1,282 su TR. Le conseguenze dipendono dalla regola su cui si interviene.
5. **Quanto costa attendere?** [Segnali](segnali.csv) · [Attesa](attesa.csv) · [Differenze nei percorsi](effetti.csv). Su 4.750 unità esposte, il vantaggio medio netto di vendere e ricomprare dopo 2, 5 e 10 sedute rispetto al mantenimento è +1,10 / +0,39 / −1,41 punti TR, −1,15 / −3,58 / −4,74 USA, −3,22 / −4,42 / −5,71 EU. Sei casi su sette confrontabili su TR, 25 su 25 USA e 15 su 15 EU. Il dato misura la singola quota teorica. I conti applicano i pesi reali della simulazione e tutti gli altri vincoli.
6. **Quanto mantenere?** DURATA conserva il 50% per cinque sedute con probabilità persistente ≥15% e superiore alla temporanea, calo previsto ≥3%, recupero atteso ≥4 giorni e rimbalzo ≤1%. RELATIVA sostituisce l’1% con la mediana delle revisioni passate. Rispetto a TEMPI aggiunge 0,028 di Calmar TR, perde 0,122 USA e lascia identico il saldo EU. In EU cambia un solo giorno di peso. La chiusura totale ZERO5 peggiora gli USA da 2,162 a 1,618 e EU da 0,643 a 0,590. PESO, ORIZZONTE e CRESCITA confrontano selezione interna di pesi, durata e solo CAGR. Nessuna domina. [Scelte](scelte.csv) · [Decisioni](decisioni.csv) · [Regole e alternative](SPECIFICHE.md).

## Robustezza e controlli

[Verdetto](verdetto.csv) · [Intervalli](intervalli.csv) · [Replica statistica](statistica.txt). DURATA, confronto primario contro BP, perde 0,014 di Calmar mediano USA e 0,000295 sul catalogo EU. RELATIVA, TRE_QUARTI e CONFERMA migliorano Calmar nei tre cataloghi e nelle tre mediane. CONFERMA fallisce sul Sortino mediano. Le altre due falliscono con una seduta di ritardo, scarto mediano sui tre cataloghi −0,008 e −0,004. Il ritardo porta ME_D da +0,158 a −0,142 su TR. Volumi limitati al 10%, ritardo combinato e stress all’1% con oneri maggiorati sono separati. 10.000 ricampionamenti circolari sincronizzati a blocchi di sei mesi senza ristima, 1.104 scarti simultanei al 95%, controllo a 3 e 12 mesi per DURATA. Nessuna alternativa ha tutti i limiti inferiori Calmar richiesti sopra zero.

[Controllo sul volume](volumi.csv) · [Esclusione di un intervento alla volta](esclusioni.csv). Su TR il 7 settembre 2020 il prezzo nominale consente nel conto standard una vendita con volume zero. Apertura mancante nella serie di ricerca, nessuna imputazione nella diagnosi di attesa. Nel conto standard, 2.948 eseguiti TR e 6.002 EU con volume nullo o assente su 1.908.876 complessivi, inclusi percorsi ripetuti. Su 3.534 conti aggiuntivi con coda e volume positivo obbligatorio per l’eseguito, il Calmar BP è 1,200 / 1,801 / 0,746, quello di DURATA 1,230 / 1,885 / 0,738 e RELATIVA 1,237 / 2,040 / 0,758. Il volume giornaliero entra solo nell’esecuzione simulata e non prova la disponibilità all’apertura.

[Stime](fit.csv) · [Conti](conti.csv) · [Verifiche](audit.csv). 93 universi, 38 regole, 7 scenari, 24.738 simulazioni e 11.934.523 eseguiti contando percorsi ripetuti. Nove stime separate per mese e universo, informazioni fino alla vigilia, 26 settimane mature minime, esiti a dieci aperture più distacco ≥5. Ridge 1 iniziale e scelta tra tre penalità e media con 13–52 errori interni maturi. 61.941 stime e 57.816 selezioni. Pesi scelti su 24–36 mesi già simulati con almeno 18 sedute di distacco, 15.903 scelte verificate separatamente. 72.107 revisioni con esito valido, talvolta sovrapposte. 5.208 percorsi con eseguiti W33 replicati, 747 controlli di prefissi di saldi e ordini. Ricalcolo separato identico per stime e conti sui tre cataloghi e le metà 01A e 01B. Nessuna anticipazione rilevata nei controlli W34. Rischi residui da storico riutilizzato, cataloghi retrospettivi, origini U109, F7 e U76 parzialmente verificabili e simulazione senza riscontro del broker. Le metà condividono titoli, le finestre condividono date.

## Replica

Perseo_W34.zip comprende il rapporto e la cartella W34. La parte privata contiene stime, piani e saldi per ogni metodo nell’ordine nomi di regole34.py e universi.csv.gz. In run_ il saldo standard è v0, gli altri sono vJ[rJ]. Per gli eseguiti usare rJ come indice nei limiti boundsJ di fJ. Eseguiti completi per lo standard nei 93 universi e per gli altri scenari nei cataloghi completi, con impronte negli altri casi. [File privati](privati.sha256) · [Esiti](esiti.sha256) · [Sorgenti storiche](fonti.sha256). Nessuna serie di quotazioni completa o registro di ordini nel repository pubblico.

Dalla radice che contiene W34, i primi due comandi richiedono il solo pacchetto con Python, NumPy e pandas. Il terzo richiede i [23 archivi storici](input.sha256) in una cartella separata e una radice nuova con W34. Linux, Python 3.12, NumPy, pandas, SciPy, g++ C++17, unzip e sha256sum. Per il rapporto occorrono ReportLab e Inter. Le impronte possono variare con l’ambiente numerico.

```bash
bash W34/replica.sh --verifica
bash W34/replica.sh --statistica
bash W34/replica.sh /percorso/archivi
python W34/rapporto.py
```
