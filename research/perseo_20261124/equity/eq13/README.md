# EQ13 · Il vantaggio di X nasce soprattutto dalla scelta mensile

23 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/e9f785addaaef8fff03a9575d7140bd468c09b16/research/perseo_20261124/equity/eq13/PIANO.md) · [Origine EQ12](../eq12/README.md) · [Risultati](sintesi.csv) · [Differenze](confronti.csv) · [Bande](bande.csv)

**Decisione.** Priorità alla ricostruzione delle coppie iniziali U109, risalendo separatamente a graduatoria, equivalenti e sostituzioni F7. Conservare il solo rinnovo mensile come controllo. Le revisioni non superano la prova di concentrazione. UNICA resta il riferimento. Nessuna promozione o operazione.

## 1. Quanto contano i titolari?

TR dal 2 gennaio 2020 al 2 novembre 2026. A parte dai modelli ricostruiti in EQ12. C importa i mandati storici, le graduatorie esterne e le loro date. Le stime progressive di EQ12 restano congelate per ramo. I controlli mensili scelgono sempre il primo piano non vuoto, eseguibile dalla prima apertura comune. A e C coincidono nelle date iniziali in 79 mesi su 82. Nei tre mesi restanti AM rinvia A di una seduta. Nessun piano futuro anticipato.

| X sul conto P | CAGR catalogo | Calo massimo | Mediana dei 90 CAGR | Capitale finale | CAGR con ritardo | Stress congiunto |
|---|---:|---:|---:|---:|---:|---:|
| A autonoma | 4,17% | 35,49% | 4,87% | 13.222 € | −0,14% | −2,92% |
| AM autonoma allineata | 4,06% | 35,49% | 4,68% | 13.125 € | −0,24% | −3,03% |
| CM storica mensile | 18,96% | 19,57% | 13,33% | 32.754 € | 16,00% | 13,27% |
| C storica integrale | 22,05% | 17,45% | 15,63% | 39.034 € | 18,74% | 15,88% |

Sul catalogo, a pari date, 50% per ETF e senza protezioni, AM passa dall’1,88% al 14,75% di CM. La scelta vale **+12,87 punti** in questa simulazione, inclusi gli effetti di liquidità dei titoli scelti. Le diverse stime, i pesi e le protezioni di X aggiungono per differenza altri 2,03 punti al vantaggio mensile. Il passaggio completo in punti di CAGR si ricompone con −0,11 per le date, +12,87 per i nomi, +2,03 di differenza residua e +3,09 per le revisioni. L’attribuzione dipende dall’ordine dei confronti e non identifica cause indipendenti. Le mediane dei singoli effetti non sono additive.

## 2. Cosa aggiungono 23 revisioni?

A pari peso, ordinare di nuovo gli stessi ETF nelle 23 date extra (CR) porta il 14,75% al 17,00%. Accettare anche le nuove coppie porta al 18,98%. Il solo ribilanciamento può completare acquisti limitati dai volumi. Le date stesse derivano dai mandati storici. Con le regole complete il contributo di C su CM è di +1,10 punti per UNICA, +0,62 per UO e +3,09 per X. X passa da 463 a 509 ordini e da 3.055 a 3.458 euro di commissioni e impatto esplicito, già dedotti.

Si ricalcolano la protezione del profitto, lo stato della correlazione a 63 sedute e gli avvisi settimanali per i titolari effettivi. Le stime del freno, le quote DIN e la base di sviluppo O_7 restano quelle del ramo originale. CM misura l’effetto dell’esecuzione mensile, conservando la storia dei modelli di C. Non riproduce un sistema addestrato senza revisioni. Nel controllo 50/50 si ordina a ogni piano. Nei conti completi valgono le regole di variazione del bersaglio di EQ12.

[Omissioni](omissioni.csv) · Nel catalogo P, rimuovendo una sola revisione di X per volta e ripercorrendo tutto il conto, 14 delle 23 hanno aiutato e 9 hanno penalizzato. Migliore il 4 gennaio 2024 (+0,98 punti), peggiore l’11 febbraio 2025 (−0,84). Effetti non sommabili. [Mesi](contributi.csv) · Neutralizzando febbraio 2023, gennaio 2024 e giugno 2024 il margine delle revisioni diventa −0,53 punti. Rimuovere singoli rendimenti dal calcolo non equivale a rifare il conto senza una decisione.

## 3. Quanto è solido lo scarto?

| Confronto P | Δ catalogo e banda 95% | Mediana appaiata e banda | Vittorie | Vittorie senza tre mesi |
|---|---:|---:|---:|---:|
| Coppie X a pari peso, CM su AM | +12,87 [−4,84 / +30,58] | +7,27 [−7,95 / +22,49] | 81/90 | 47/90 |
| Revisioni X, C su CM | +3,09 [−3,55 / +9,74] | +2,40 [−1,83 / +6,63] | 83/90 | 25/90 |
| Totale X, C su A | +17,88 [+2,07 / +33,69] | +10,65 [−2,55 / +23,85] | 87/90 | 66/90 |

Scarti in punti annui. Per ogni paniere si annullano i tre rendimenti mensili relativi più favorevoli mantenendo la durata. Il vantaggio complessivo sul catalogo resta di 10,51 punti, quello dei nomi di 5,47 punti. Bootstrap sincronizzato con 12.000 campioni, blocchi circolari di 6 mesi, massimo degli scarti assoluti standardizzati sulle sei misure. A 3 e 12 mesi resta positivo solo il limite inferiore del totale sul catalogo. Nessun contrasto soddisfa tutti i criteri. Gli intervalli non correggono la ricerca già condotta sullo stesso storico. I 90 panieri condividono date e titoli.

[Verifica descrittiva successiva](periodi.csv) · Al 2 gennaio 2026, prima degli ultimi dieci mesi, a pari peso lo scarto fra coppie era +9,11 punti sul catalogo, +2,73 di mediana, 62/90 positivi. Il vantaggio complessivo di X era già di 15,98 punti. L’ultimo anno aumenta la diffusione del risultato.

## Esecuzione e riproducibilità

P limita gli acquisti all’1% del volume mediano delle 20 sedute precedenti, L al 5%. Su L X passa dal 9,94% circa al 28,32% circa. Condizioni di EQ12, capitale 10.000 euro, quote intere e distribuzioni lorde non reinvestite. Costo per lato di un euro per ordine più 15 punti base, oppure 30 sotto stress. Stop con slittamento aggiuntivo di 10 punti base, 20 nello stress congiunto. P aggiunge 50 punti base sulle vendite oltre il 5% dei volumi. Il ritardo sposta il flusso di segnali di un’apertura. Imposte e liquidazione finale escluse. DD massimo alle aperture e indici mensili annualizzati a soglia zero.

Le aperture Xetra sono approssimazioni. Quattro eseguiti a volume nullo nel catalogo X per ramo. Sospendendo le aperture del 4–6 dicembre 2023 su 819 simulazioni supplementari, X registra A 4,30%, AM 4,15%, CM 19,75% e C 22,91%. In C restano due ordini maggiori dei volumi giornalieri riportati. Lo storico riutilizza universi ricostruiti. Per valutare una candidatura servono composizioni dell’epoca, prezzi eseguibili, date nuove e revisione indipendente.

[Controlli](audit.csv) · 16.016 conti principali, 6.465.972 eseguiti, 704 verifiche a calendario troncato e 4.368 conti replicati rispetto a EQ12 con tutti gli ordini. Secondo calcolo dai movimenti esportati, errori sui saldi inferiori a 0,000001 euro e cali riconciliati. [Saldi](saldi.csv). Autocontrolli tecnici sullo stesso storico.

Per replicare, estrarre in una cartella pulita Perseo_EQ12.zip con impronta nel piano. Copiare eq13 e [et182/prices.py](https://github.com/AM1975MA/Test/blob/b05594d40a8afbacc5fc7797872994935291e2ba/research/perseo_20261124/et/et182/prices.py) dalla revisione indicata, quindi eseguire `bash eq13/replica.sh` dalla radice con ambiente EQ12. Non servono gli archivi integrali U19 e OLC108 per questo confronto. Il pacchetto privato EQ13 comprende i segnali rigenerati in tmp12, le curve e gli eseguiti principali con impronte in privati.sha256. I file variante_conto.npz seguono l’ordine dei CSV conti_A o conti_C filtrati per variante e conto. sizes separa le transazioni, nav contiene 83 valorizzazioni. Per gli stress sulle anomalie sono incluse le transazioni di catalogo e i riepiloghi di tutti i panieri. I file delle omissioni usano gli identificativi in calendario.csv. Per ripetere da zero conservare a parte la cartella tmp12 allegata.
