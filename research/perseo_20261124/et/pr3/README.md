# Perseo ETF · G6B e i 22 mesi difficili

**G6B è la base di sviluppo scelta nella chat ETF del 2 gennaio 2027.** La variante G6B + RQ + K, abbreviata RQK, centra i tre obiettivi sul catalogo TR completo a entrambe le aperture con volume al 10%. La prova dipende molto da un singolo rinvio e fallisce con volume all’1%. Tenere RQK in osservazione accanto a G6B. F13 Z resta il controllo storico. Produzione e RD-01 invariate.

## I tre obiettivi su TR

Simulazione con 10.000 € dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Rendimenti composti netti degli attriti simulati, prima delle imposte. Saldo a mercato comprensivo delle quote ancora detenute. La prima e la seconda apertura sono due conti alternativi, eseguiti con una o due sedute di ritardo.

| Apertura e regola | 22 difficili | Altri 47 | 13 forti | Saldo | Calo massimo |
|---|---:|---:|---:|---:|---:|
| Prima · G6B | −4,54% | +30,66% | +818,22% | 114.529 € | −23,19% |
| Prima · RQK | **+1,85%** | **+31,32%** | +819,55% | **122.980 €** | −23,22% |
| Seconda · G6B | +1,09% | +31,91% | +591,53% | 92.211 € | −26,70% |
| Seconda · RQK | **+4,13%** | **+32,30%** | +586,52% | **94.575 €** | −26,56% |

**1. I 22 diventano positivi nel complesso.** Il vantaggio è di 6,38 e 3,04 punti percentuali. In entrambe le simulazioni rimangono 11 mesi positivi su 22, come per G6B. Rispetto alla base migliorano 13 mesi su 22 alla prima apertura e 12 alla seconda.

**2. Il vantaggio sui 47 è più modesto.** Si guadagnano 0,66 e 0,39 punti. Dal 2024 in avanti il margine su questi mesi si inverte a −0,30 e −0,16 punti. Su tutti i 47 RQK batte G6B 27 volte alla prima apertura e 23 alla seconda.

**3. La rinuncia sui 13 è compensata nel caso base.** Alla prima apertura il fattore di crescita dei 13 aumenta dello 0,15%. Alla seconda cala dello 0,72%. Il rendimento passa da +591,53% a +586,52%, circa 5,01 punti in meno, equivalenti a 6,9153 contro 6,8652 euro finali per ogni euro iniziale. Nei 69 restanti il rendimento sale da +33,34% a +37,76%. Il guadagno logaritmico di 3,259 punti copre **4,48 volte** la perdita logaritmica di 0,727 punti. Il saldo aumenta di 8.450 € e 2.364 € rispettivamente, calcolati prima dell’arrotondamento.

Ho fissato queste soglie per la prova prima del calcolo. Rendimento dei 22 positivo, 47 sopra G6B, perdita relativa sul fattore dei 13 al massimo 2%, recupero logaritmico triplo quando c’è perdita e saldo complessivo superiore. Stesso esito con soglie dell’1%, 3% o 5%. Nei singoli rialzi RQK resta sotto G6B 7 e 10 volte su 13. I peggiori scarti sono −0,08 punti a novembre 2020 e −0,45 a giugno 2020. [Piano iniziale](https://github.com/AM1975MA/Test/blob/3dcd4c08ebcb8b85aff7751e4d12bd1a0ac105f7/research/perseo_20261124/et/pr3/PIANO.md) · [Tutti i conti TR](out/TR.csv)

## Quale modifica fa la differenza

**G6B** mantiene i nomi e i pesi relativi degli ETF attivi di Z. Trasforma le quote indice dello 0%, 25%, 50%, 75% in 0%, 0%, 75%, 100%, entro l’esposizione disponibile. La tabella mostra cosa succede aggiungendo ciascuna regola a G6B.

| Regola | 22 prima | 47 prima | 22 seconda | 47 seconda |
|---|---:|---:|---:|---:|
| G6B | −4,54% | +30,66% | +1,09% | +31,91% |
| RQ o F | +1,57% | +30,24% | +3,74% | +31,66% |
| K | −3,92% | +31,77% | +1,81% | +32,92% |
| G9 diretto | +2,06% | +21,87% | +3,09% | +23,89% |
| RQK o FK | **+1,85%** | **+31,32%** | **+4,13%** | **+32,30%** |

**RQ recupera soprattutto i 22.** Quando si propone un cambio di ETF, conserva quello uscente già posseduto senza incrementarlo per al massimo cinque sedute. Richiede che il nuovo sia più debole su 5, 21 e 63 intervalli e che quattro stime G8 concordino sul vantaggio dell’attesa. Restano attive uscite protette e regole di cassa. F esige anche la conferma di G9, che attribuisce maggiore peso al rischio di perdere un rialzo. I segnali sono quelli archiviati, stimati su Z usando solo esiti già maturati. L’accordo sui tre orizzonti era stato introdotto in G8 dopo l’esame di episodi del 2022.

**K migliora soprattutto i 47.** Oltre alla fascia ordinaria dell’1% del patrimonio, evita di aumentare una posizione già aperta se l’incremento previsto al prezzo precedente è inferiore a 1 / 0,0015, circa 667 unità di valuta locale. Sotto tale importo il costo fisso supera quello proporzionale di base. Nuovi ingressi e vendite restano liberi da questo filtro. La soglia è identica anche sotto stress. L’effetto di K cambia al variare del capitale.

RQ e F richiedono 11 e 9 attese sul catalogo TR completo. Nelle due simulazioni base intervengono su 7 e 6 cambi rispettivamente per ritardo. RQ e F generano gli stessi eseguiti, così come RQK e FK. È un unico risultato economico. Per questo privilegiamo RQK, che evita il modello G9 aggiuntivo. G9 diretto sacrifica troppo dei 47. Spostando il segnale di una sostituzione, il controllo con K dà −1,80% e +1,45% sui 22. Solo alla seconda apertura quel controllo passa i criteri. [Controlli temporali](out/placebo.csv)

## Il peso di un solo cambio

| TR con RQK | 22 prima | 22 seconda | Margine finale prima | Margine finale seconda |
|---|---:|---:|---:|---:|
| Tutti i rinvii | +1,85% | +4,13% | +7,38% | +2,56% |
| Senza il 4 aprile 2022 | −2,45% | +1,38% | +2,50% | +0,38% |

Il 4 aprile è la data del piano. Disattivando soltanto quel rinvio e ricalcolando tutti gli ordini successivi, il saldo scende di 5.583 € alla prima apertura e di 2.018 € alla seconda. Rappresentano circa il 66% e l’85% del margine finale. Questo confronto include anche le conseguenze successive sul capitale. I singoli effetti non sono sommabili. Alla seconda apertura il recupero residuo sui 69 scende sotto il triplo del sacrificio sui 13.

Escludendo da entrambe le serie i tre mesi di maggior vantaggio di RQK in ciascun gruppo ordinario, il margine sul gruppo dei 22 è −0,01 e −0,22 punti, quello sul gruppo dei 47 −0,12 e −1,52 punti. Questo è un controllo aritmetico sulla concentrazione. Nelle 160 prove di omissione si ricalcola invece il portafoglio. [Piano della diagnosi](DIAGNOSI.md) · [Omissioni](out/omissioni.csv)

## Volumi, costi e rischio

| Vincolo TR | 22 RQK | 47 RQK | 13 RQK | Saldo vs G6B |
|---|---:|---:|---:|---:|
| 10% · prima | +1,85% | +31,32% | +819,55% | +7,38% |
| 10% · seconda | +4,13% | +32,30% | +586,52% | +2,56% |
| 1% · prima | −1,82% | +4,73% | +515,00% | +0,76% |
| 1% · seconda | −5,64% | +7,66% | +360,05% | −3,72% |
| 1% e costi alti · prima | −6,89% | −6,69% | +511,01% | +0,20% |
| 1% e costi alti · seconda | −8,97% | −5,94% | +360,52% | −3,14% |

La capienza giornaliera è il limite percentuale sul minore tra la mediana delle 20 sedute precedenti e il volume finale del giorno. Quest’ultimo serve a simulare il riempimento, senza alimentare le previsioni. Costi di base di 1 unità per eseguito più 15 punti base e scarto protettivo di 10 punti base. Nella prova più onerosa le due componenti variabili salgono a 30 e 50 punti base.

**Il risultato cambia con la quantità eseguibile.** Il 61,95% e il 58,40% del controvalore RQK al limite del 10% superano la soglia diagnostica dell’1% aggregando gli eseguiti per strumento e seduta. Già il 57,97% e il 55,98% superano l’1% della mediana nota. Sono quote da verificare. Mancano dati contemporanei TR sugli eseguiti reali. Con il limite all’1%, il contributo del 4 aprile scende a +451 € e −12 €. Il rinvio del 9 agosto 2023 costa 1.206 € alla seconda apertura in questa prova.

Passando da G6B a RQK gli eseguiti scendono da 852 a 834 e da 823 a 801. La somma dei costi in rapporto al patrimonio giornaliero diminuisce di 61 e 38 punti base, mentre le spese monetarie salgono da 8.626 a 9.074 € e da 7.775 a 7.895 €. Cambiano anche dimensione delle posizioni e traiettoria del saldo. Nel 2022–24 le sedute dal 63° giorno sotto il massimo passano da 298 a 277 e restano 355 alla seconda apertura. [Controvalori e costi](out/volumi.csv)

## Stabilità e prossima prova

Sulle 30 metà sovrapposte del catalogo TR il saldo migliora 11 volte alla prima apertura, 8 alla seconda e 7 a entrambe. In nessuna metà RQK rispetta tutti i criteri. I 22 di G6B erano già positivi solo in 3 e 5 casi, con RQK lo sono in 3 e 4 casi. In USA la variazione del saldo è +1,23% e −1,37%, in Europa +0,23% e −3,66%. La regola è identica su tutte le aree. [Sottoinsiemi](out/meta.csv) · [Livelli](out/livelli.csv) · [USA ed Europa](out/estero.csv)

Gli intervalli simultanei esplorativi al 95% per il vantaggio di saldo sono da −4,95% a +21,31% e da −5,25% a +11,02%. Comprendono lo zero. Si confrontano sei varianti e due ritardi, con otto serie distinte su dodici. Sono stati ricampionati gli stessi blocchi circolari di sei mesi su tutte le serie, 4.999 volte, con il massimo scarto standardizzato sull’intera famiglia. La verifica riguarda queste alternative, senza correggere per tutte le scelte storiche del progetto. [Ricampionamenti](out/blocchi.csv)

**Priorità di sviluppo.** Mantenere G6B e osservare RQK in parallelo. Misurare a ogni cambio la quantità uscente, la quota eseguibile con informazioni già note, il costo del ritardo e il capitale rimasto inutilizzato. Confrontare prima a ritardo di due aperture e volume all’1%, conservando il caso base. Valutare il beneficio sui 47 dal 2024 e poi su date nuove, senza usare aprile 2022 o agosto 2023 come eccezioni operative. Non aumentare la tolleranza sui 13 per far passare i test.

## Fonti e replica

I 13 forti sono i mesi in cui H su TR alla prima apertura ha reso almeno il 10%. I 22 difficili vanno da gennaio 2022 a novembre 2023 escluso luglio 2022. I restanti 47 completano gli 82 mesi. Etichette retrospettive solo per misurare, mai per decidere. I rendimenti dei tre gruppi si compongono moltiplicando i fattori di crescita. Il periodo era già stato studiato. Per un inquadramento metodologico si veda [CFA Institute, Backtesting & Simulation](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/backtesting-and-simulation).

I 90 controlli storici coincidono su 104.801 eseguiti simulati. La prova principale copre 162 percorsi completi e 4.860 su metà catalogo. Confronto C++ e Python sui cataloghi completi, verifica contabile anche sui sottoinsiemi. TradingCalc 2.17.0 ha ricevuto soltanto serie numeriche anonime. Su 14 richieste di 1.741 rendimenti giornalieri a 252 sedute annue la massima differenza assoluta sulle cinque misure è inferiore a 2,45 × 10⁻¹⁵. [Controlli storici](out/controlli.csv) · [Controllo dei rischi](out/tc.csv) · [Replica e limiti](REPLICA.md)
