# Perseo ETF · W33 e W33B · Beneficio per unità di rischio

28 dicembre 2026 · Chat ETF «il rapporto beneficio rischio è quello più importante». [W32](../w32/README.md) · [Piano antecedente alle stime](https://github.com/AM1975MA/Test/blob/373ae9d9f176ab2417e08c8b43c25f0a24733f54/research/perseo_20261124/et/w33/PIANO.md) · [Specifiche dopo le prime frequenze previste e prima dei conti](https://github.com/AM1975MA/Test/blob/ee78c2c848eda0bdfc06913e993fd210eb767e7c/research/perseo_20261124/et/w33/SPECIFICHE.md) · [Piano B dopo la lettura dei cataloghi W33](https://github.com/AM1975MA/Test/blob/938144e4245aa55da73733622648bd0206357067/research/perseo_20261124/et/w33/PIANO_B.md).

**Decisione**. Nessun tetto obbligatorio al 20% di MaxDD. Il Calmar misura il CAGR diviso per il valore assoluto della perdita massima nello stesso intervallo. Il Sortino verifica il rendimento medio rispetto ai ribassi, con obiettivo zero. Conservare BP come riferimento. La prova principale SCUDO anticipa diverse perdite, ma in TR sacrifica i rimbalzi e in EU scatta raramente. Le letture migliori sui singoli cataloghi sono descrittive. Nessuna delle 37 alternative migliora il Calmar rispetto a BP sia sui tre cataloghi sia nelle tre mediane appaiate. Nessuna modifica operativa.

## Lettura dei conti

Rapporti Calmar / Sortino sulle 82 mensilità dal 2 gennaio 2020 a ottobre 2026, saldo finale all'apertura del 2 novembre prima degli ordini. Ogni confronto di paniere usa la stessa metà W17. I conteggi riportano quanti dei 30 panieri per area migliorano **entrambi i rapporti** rispetto a BP. Il conteggio W32 considerava crescita e perdita massima.

| Metodo | TR | USA | EU | TR / USA / EU migliori |
|---|---|---|---|---|
| BP | 1,224 / 1,730 | 1,801 / 2,186 | 0,624 / 1,301 | riferimento |
| TEMPI | 1,222 / 1,772 | 2,162 / 2,240 | 0,643 / 1,343 | 17 / 13 / 25 |
| SCUDO | 1,121 / 1,715 | 2,146 / 2,252 | 0,630 / 1,320 | 9 / 11 / 24 |
| E50 | 1,266 / 1,804 | 2,152 / 2,243 | 0,728 / 1,398 | 22 / 12 / 27 |
| ME_SINGOLA | 1,360 / 1,907 | 2,106 / 2,218 | 0,698 / 1,364 | 22 / 9 / 26 |
| ST_MERCATO | 1,292 / 1,828 | 2,041 / 2,252 | 0,945 / 1,617 | 15 / 11 / 29 |
| V_ME, B | 1,404 / 1,904 | 1,950 / 2,181 | 0,888 / 1,543 | 13 / 5 / 28 |
| A_MERCATO, B | 1,242 / 1,815 | 2,286 / 2,377 | 0,741 / 1,428 | 12 / 13 / 25 |

[Cataloghi](cataloghi.csv) · [Scarti appaiati per area](panieri.csv) · [Percorsi](percorsi.csv) · [Picchi, minimi e recuperi](episodi.csv) · [Anni TR](anni_TR.csv) · [USA](anni_USA.csv) · [EU](anni_EU.csv). Le colonne d indicano gli scarti contro BP, t_ contro TEMPI, tutti calcolati prima delle mediane. Un dmaxDD positivo segnala perdita minore. Le righe di calendario annuale sono rendimenti di periodo, con il 2026 parziale. Le ripartenze base22 e base24 impiegano 10.000 e includono lo storico informativo già maturato. Le altre finestre mantengono il conto continuo.

## Sei domande

1. **Probabilità di perdita**. Evento di almeno −4% dall'apertura iniziale in una delle successive cinque. Brier inferiore alla previsione media storica in 85 metà su 90. Sul catalogo TR il rischio osservato passa dal 9,28% quando la previsione è sotto il 10% al 35,59% quando raggiunge il 25%. In USA dal 4,81% al 40,98%. In EU solo sette osservazioni nella fascia alta. [Fasce e incidenze](eventi.csv). Ogni caso è un posto attivo della coppia obiettivo alla revisione, non necessariamente un eseguito. Servono prezzi disponibili sull'orizzonte futuro solo per la valutazione.
2. **Entità**. Previsione della peggiore perdita dall'ingresso entro dieci aperture. L'errore quadratico medio in radice passa da 4,60 a 4,26 punti su TR e da 4,20 a 3,97 in USA, peggiora da 2,84 a 2,88 in EU. Errore minore in 30, 30 e 5 metà. [Errori per obiettivo](qualita.csv).
3. **Recupero**. Previsione condizionata al primo calo del 4%, ritorno all'apertura iniziale entro cinque sedute dall'evento. Durata censurata a sei. In TR, tra i 34 casi di riduzione di SCUDO, 13 calano e 7 di questi recuperano. In USA 13 calano su 46 e 5 recuperano. La previsione di probabilità di recupero batte la media in 14, 22 e 16 metà. Le stime condizionate iniziano più tardi del modello di perdita.
4. **Rendimento residuo**. Media dei modelli W32 e W33 a dieci aperture. Errore sotto la media storica in 24, 4 e 6 metà. In TR, 19 delle 34 indicazioni di riduzione precedono rendimenti positivi a dieci sedute, negli USA 31 su 46. Dopo aver distanziato le osservazioni dello stesso ETF in una stessa fascia di almeno dieci sedute, rimangono 15 rialzi su 25 e 17 su 29. [Controllo aggiuntivo delle sovrapposizioni](distanziati.csv). I dati sottostanti sono movimenti di ETF prima dei costi della strategia.
5. **Azioni**. Su TR il CAGR passa da 31,52% di TEMPI a 30,71% con il solo stop previsto, 29,29% col solo peso e 28,86% con SCUDO. Azzerare tutta la quota segnalata porta a 25,55%. Limitarsi ai casi con alternativa ammissibile porta a 30,47% tenendo la quota in cassa e 29,90% ruotando. Solo uno dei 14 candidati supera sia +35 punti base sia il vecchio ETF di oltre 35 a dieci sedute. In USA zero confronti, in EU uno. [Rotazioni](rotazioni.csv) · [Effetti sul percorso](effetti.csv). Beneficio nei cali e costo sui rialzi sono differenze logaritmiche cumulate in punti contro TEMPI, inclusi gli effetti successivi alla variazione. I giorni di intervento confrontano i piani di peso, stop e rotazione con TEMPI.
6. **Peso individuale**. SCUDO riduce del 15% la distanza dello stop quando la probabilità di perdita è almeno 25%, l'entità prevista almeno 4%, la probabilità di recupero sotto 50% e la durata attesa almeno quattro sedute. Taglia di un quarto il peso se il rendimento atteso è sotto +0,35% e lo dimezza se negativo. RELATIVA usa soglie dell'80° percentile sulle posizioni precedenti. Il suo Calmar migliora sui cataloghi ma scende di 0,022 nella mediana TR. Il selettore EQUILIBRIO, facoltativo, usa Calmar e Sortino dei conti passati a esecuzione normale e ritardata. Su TR arriva a 1,078 e 1,622, contro 1,111 e 1,615 con selezione per sola crescita. [Scelte](scelte.csv) · [Calendario](decisioni.csv).

## W33B e robustezza

* In TR il Calmar più alto, 1,404, è di V_ME. Applica lo stop selettivo di W32 alla riduzione sulla singola posizione di ME_SINGOLA. CAGR 30,67%, MaxDD −21,84% e massimo 189 sedute sotto il picco contro 30,55%, −24,96% e 251 di BP. Lo scarto mediano di Calmar è −0,002 sulle metà TR, +0,007 sul catalogo fino al 2025 e −0,143 con ritardo. ME_SINGOLA su TR ha Calmar 1,360, un vantaggio mediano di 0,059, 22 metà in miglioramento congiunto, 19 col ritardo. Sul catalogo perde 0,141 di Calmar in ritardo rispetto a BP.
* In USA A_MERCATO aggiunge al filtro di liquidità W32 lo stop con entità prevista almeno 4%. CAGR 42,90% e MaxDD −18,77%, ma vantaggio mediano di Calmar di appena +0,006 sulle metà. In EU ST_MERCATO, già in W32, combina lo stop per semivolatilità negativa elevata con la cassa selettiva. CAGR 19,88%, MaxDD −21,05%. Batte BP nei due rapporti in 29 metà e in 46 finestre di 36 mesi su 47. Il vantaggio di Calmar in ritardo diventa −0,026.
* In W32 un ETF è debole se la mediana delle stime a 2, 5, 10 e 21 sedute è negativa e due o più sono sotto −0,35%. E50 conserva metà del peso quando ogni posizione attiva è debole. Migliora insieme Calmar e Sortino in 61 metà su 90, con mediana USA negativa su entrambi e solo 18 finestre TR favorevoli su 47. [Finestre](finestre.csv) · [Frequenze mobili](mobili.csv). Panieri e finestre condividono osservazioni. Nessuna selezione geografica retroattiva utilizzata nei conti.
* [Verdetto](verdetto.csv) · [Intervalli](intervalli.csv) · [Famiglie](statistica.txt). 10.000 ricampionamenti circolari sincronizzati a blocchi di sei mesi senza ristima su 96 confronti × 3 aree × 2 misure × 2 aggregazioni. Intervalli simultanei al 95%. Ripetizione per SCUDO a blocchi di tre e dodici mesi. In EU l'intervallo individuale sullo scarto di Calmar di ST_MERCATO sul catalogo va da +0,029 a +0,702, quello simultaneo da −0,875 a +1,517. Il vantaggio rimane da verificare su nuove date.

## Protocollo e replica

[Stime](fit.csv) mensili per universo, addestramento settimanale con pari peso per data, etichette completate da almeno cinque sedute prima dell'inizio del mese. 34.319 stime, 31.941 selezioni interne sugli errori delle ultime 52 settimane mature al massimo. Almeno 26 settimane disponibili e penalità Ridge 1 fino a 13 errori maturi. Stesso avvio BP di W32, voti Ridge dal 2021, stop W23 dal 2022, S11 dal 2024. Capitale 10.000, 95% in quote intere alla vigilia, 1 per ordine, 15 punti base per lato e 10 aggiuntivi sugli stop, cassa a zero, prima delle imposte. TR nominale con dividendi separati in EUR, EU e USA rettificati in EUR e USD. Ritardo di una seduta, limite al 10% dei volumi, entrambi, stress all'1% ritardato con 30 e 50 punti base. Il volume realizzato limita solo l'eseguito.

[W33](conti.csv) · [W33B](contiB.csv) · [Verifiche](audit.csv). 24.738 simulazioni su 38 metodi, 7 scenari e 93 universi, 12.104.865 eseguiti simulati contando i percorsi replicati. Riprodotti 5.208 percorsi e liste di eseguiti W32. Controlli di troncamento e seconda formula per le stime, 1.557 confronti di prefissi di saldi e ordini, 10.602 scelte verificate con seconda formula. Seconda esecuzione separata dei tre cataloghi e delle metà 01A e 01B nelle tre aree con file di stime e conti identici. Nessuna anticipazione rilevata nei controlli svolti. Restano storico riutilizzato, universi ricostruiti a posteriori, origini U109, F7 e U76 parzialmente verificabili e volumi simulati, senza riscontro del broker. Prossimo controllo utile su date intatte con regole congelate e misure dei tempi di esecuzione.

Perseo_W33.zip contiene il rapporto e la cartella W33. La parte privata comprende le previsioni sulle posizioni, le tracce di stima, gli obiettivi e i percorsi con ordini per tutte le configurazioni, oltre a universi.csv.gz. Le matrici run_ e b_ seguono gli elenchi primari ed extra in confronto.py. Per lo scenario j, v è il saldo, r punta alla lista di eseguiti compresa fra due limiti bounds in f. [Impronte private](privati.sha256) · [Esiti](esiti.sha256) · [Sorgenti storiche](fonti.sha256). Nessun archivio di quotazioni o ordini sul repository pubblico.

Dalla radice che contiene W33 i primi due comandi richiedono il solo pacchetto con Python, NumPy e pandas. Il terzo richiede i [22 archivi precedenti](input.sha256) e una radice nuova con W33. Ambiente Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17, g++ C++17, unzip e sha256sum. Per il rapporto occorrono ReportLab e Inter. Le impronte possono variare con l'ambiente numerico.

```bash
bash W33/replica.sh --verifica
bash W33/replica.sh --statistica
bash W33/replica.sh /percorso/archivi
python W33/rapporto.py
```
