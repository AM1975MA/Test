# Perseo ETF · La direzione fra gli ETF a rischio di movimenti estremi

1 gennaio 2027 · X6 e X6B · Ricerca su dati storici riutilizzati fino al 2 novembre 2026

**Decisione.** Tenere X5 per misurare il rischio di un movimento ampio. Chiudere l’uso del quinto più esposto come filtro direzionale comune. Conservare il conteggio dei giorni di rialzo e ribasso come variabile candidata negli USA settimanali. La sua utilità incrementale nel portafoglio resta da provare. Nessun aggiornamento di F13 Z o del confronto I150. Nessuna decisione reale di acquisto.

## 1. Selezionare i movimenti ampi rende più facile prevedere chi farà meglio?

Il modello X5 stima la probabilità di finire nel migliore e nel peggiore quinto per rendimento. La somma seleziona il 20% di ETF a maggior rischio di un esito estremo. La quota relativa alla coda migliore produce il punteggio direzionale. Entrambi sono noti alla data della previsione. Valutiamo **tutti** gli esiti successivi del gruppo. In X5D, invece, la diagnosi sul verso era circoscritta a chi finiva effettivamente agli estremi.

Rank IC medio fra punteggio e rendimento futuro sugli stessi giorni. Gli intervalli sono simultanei al 95% entro ciascuna area sulla differenza alto meno universo. L’ultima colonna è la percentuale media di coppie correttamente ordinate nel gruppo alto, con mezzo punto per parità.

| Area e sedute | Date | ETF mediani nel gruppo | IC universo | IC alto | IC resto | Differenza | Intervallo a blocchi di 126 | Coppie |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| TR 5 | 705 | 18 | 0,0855 | −0,0017 | 0,1073 | −0,0872 | [−0,1596, −0,0148] | 50,04% |
| USA 5 | 4.697 | 9 | 0,0501 | 0,0109 | 0,0616 | −0,0392 | [−0,0739, −0,0046] | 50,39% |
| EU 5 | 2.687 | 3 | 0,0403 | 0,0122 | 0,0467 | −0,0281 | [−0,0883, 0,0321] | 50,47% |
| TR 21 | 630 | 19 | 0,0843 | 0,0178 | 0,1111 | −0,0665 | [−0,2020, 0,0689] | 50,73% |
| USA 21 | 4.620 | 9 | 0,0731 | 0,0024 | 0,0966 | −0,0707 | [−0,1461, 0,0046] | 50,20% |
| EU 21 | 2.620 | 3 | 0,0323 | 0,0851 | 0,0306 | +0,0527 | [−0,0728, 0,1783] | 53,50% |

**USA a cinque sedute.** Il gruppo alto perde 1,35 punti percentuali di concordanza rispetto all’universo. Per il verso, sottraendo dal rendimento di ciascun ETF il contributo del riferimento stimato con il beta passato, l’IC nell’alto è −0,00023. In media i titoli più esposti sono più difficili da ordinare con questo modello. Il confronto non identifica la causa economica del fenomeno. La riduzione dell’IC è significativa con entrambe le lunghezze di blocco per USA e TR settimanali. Il resto del campione è un confronto descrittivo, senza autorizzazione a eliminare titoli.

Sono stati confrontati otto punteggi per due orizzonti. **Nessuno dei 16 confronti** supera il criterio congiunto. Il termine estero ritardato negli USA a cinque sedute dà IC 0,0041 in 2.805 giorni con dati sufficienti. L’interazione fra rendimento e volume dà −0,0049 in 4.697. La copertura differisce. Mancano flussi storici con istante di pubblicazione verificato. Il volume di mercato secondario non identifica le creazioni e i riscatti del fondo.

[Protocollo X6](https://github.com/AM1975MA/Test/blob/3e6a8e9d6504523d70d4c92b89ab66e4cfa8f1bf/research/perseo_20261124/et/rd_x6/PIANO.md) · [48 confronti, ICIR e quota di IC positivi](esiti6/segnali.csv) · [Intervalli](esiti6/bande.csv) · [Criteri](esiti6/criteri.csv) · [Anni](esiti6/anni.csv) · [Fasi](esiti6/fasi.csv) · [Finestra comune e ISIN](esiti6/sensibilita.csv)

## 2. La continuità del percorso contiene informazione diversa dal rendimento?

In X6 il saldo fra giorni positivi e negativi, diviso per le sedute valide, ha IC USA 0,0517 a cinque e 0,0846 a 21 sedute nel quinto alto. In entrambe le celle le bande simultanee escludono lo zero. La continuità usa dati aggiornati giornalmente e il momentum originale viene aggiornato mensilmente. Questo può favorire la prima.

X6B è una diagnosi formulata dopo la lettura di X6. Congela il confronto sulle stesse 231 variazioni giornaliere fra t−252 e t−21, finestra completa e almeno tre titoli. Le colonne del confronto diretto usano esattamente gli stessi ETF e giorni. L’IC parziale è calcolato sul sottoinsieme con almeno otto ETF e regressori di rango pieno. Si sottrae a entrambi i ranghi, del punteggio e dell’esito, la proiezione sui ranghi di rendimento aggiornato, volatilità e beta, più intercetta. La correlazione dei residui può essere positiva anche se lo scarto fra gli IC dei due punteggi non è significativo.

| Area e sedute | Date comuni | IC continuità | IC momentum aggiornato | Differenza | IC parziale | Date IC parziale |
|---|---:|---:|---:|---:|---:|---:|
| TR 5 | 705 | 0,0658 | 0,0414 | +0,0244 | 0,0518 | 705 |
| USA 5 | 4.697 | 0,0518 | 0,0424 | +0,0094 | 0,0362 | 3.565 |
| EU 5 | 1.234 | 0,0325 | 0,0366 | −0,0042 | — | 0 |
| TR 21 | 630 | 0,0824 | −0,0086 | +0,0910 | 0,0921 | 630 |
| USA 21 | 4.620 | 0,0841 | 0,0638 | +0,0203 | 0,0372 | 3.551 |
| EU 21 | 1.237 | 0,0932 | 0,0137 | +0,0794 | — | 0 |

- Il vantaggio diretto rispetto al momentum aggiornato è incerto in tutte le sei combinazioni. In USA a cinque sedute il suo intervallo a 126 sedute è [−0,0157, 0,0345]. L’aggiornamento giornaliero del solo momentum spiega 0,00589 dei circa 0,01529 punti di IC che separano i due segnali sul campione comune.
- L’IC parziale USA settimanale è positivo con entrambi i ricampionamenti. Le bande al 95% sono [0,00077, 0,07157] a 42 e [0,00418, 0,06816] a 126. Il margine inferiore è piccolo. Il risultato è positivo in 5 fasi su 5, fra 0,0252 e 0,0487, e in 12 anni su 17 con dati, incluse frazioni di anno. Dopo +0,093 nel 2025 si osserva −0,073 in 190 giornate del 2026. Le fasi usano la stessa storia.
- Su TR le bande a 42 includono zero. In EU non c’è una sola data valida per l’IC parziale. Il confronto diretto perde 1.446 e 1.371 date. Una stima EU mancante non equivale a zero. Il criterio di trasferibilità fallisce.

[Protocollo X6B](https://github.com/AM1975MA/Test/blob/9a74cd1776602e1420cdbcdf82c487eadab535dc/research/perseo_20261124/et/rd_x6/CONTINUITA.md) · [Stime](esiti6/continuita.csv) · [Bande](esiti6/bande_b.csv) · [Anni](esiti6/anni_b.csv) · [Fasi](esiti6/fasi_b.csv) · [Criteri](esiti6/criteri_b.csv)

## 3. Qualità e limiti

- Dati [X5](https://github.com/AM1975MA/Test/blob/c82d7beb2760346a3a771ee09774e4ad4e2855e6/research/perseo_20261124/et/rd_x5/README.md). USA e EU su prezzi rettificati, TR su prezzi nominali e incassi maturati dopo l’apertura. Chiusura locale t, aperture t+1 e t+1+H. La componente estera usa i differenziali della data locale precedente senza riempire giorni assenti. ADV21 ≥ 1 milione, famiglia W17 e ulteriore deduplica 63 sedute sopra 0,98 per maggiore liquidità. Non si dimostra la completezza storica dei cataloghi, dei delisting o dell’accessibilità su TR.
- Inizio della misura a 5 e 21 sedute rispettivamente gennaio e marzo 2024 su TR, febbraio e maggio 2008 negli USA, settembre e novembre 2014 in EU. Calendari locali. Il triennio iniziale e il periodo di stima sono necessari. Intervallo massimo degli esiti al 2 novembre 2026.
- Prima della misura reale di ciascuna prova, 128 repliche sintetiche con selezione stimata e nessun superamento dopo Holm. La separazione minima dell’ultimo esito di stima è 21 sedute. Ricontrollate su prefissi 626.873 coppie di probabilità. Riscontro distinto dei ranghi, concordanza su 222 date e controlli degli IC parziali con minimi quadrati. Sono autocontrolli. La prima aggregazione si è interrotta per l’allineamento di una maschera pandas, poi è stata ripetuta dall’inizio. Nessun criterio modificato.
- Si perdono 153 osservazioni area-data-orizzonte su 16.112 per 543 esiti mancanti. L’esclusione dell’intera data evita di scegliere un altro ETF dopo aver visto l’assenza del prezzo. Può comunque lasciare distorsioni. L’analisi non simula liquidazioni. Nella verifica TR senza ISIN comuni a EU il gruppo viene ridefinito senza riaddestrare X5. Non è un campione indipendente.
- 4.999 ricampionamenti circolari con blocchi di 42 e 126 osservazioni. Intervalli simultanei per famiglia entro area e prova, senza correzione per tutte le ricerche storiche del progetto. Le date sovrapposte non sono repliche indipendenti. X6B nasce dopo aver osservato X6. Nessuno Sharpe di strategia, nessun rendimento netto, nessuna promozione.

[Rumore X6](esiti6/rumore.csv) · [Rumore X6B](esiti6/rumore_b.csv) · [Dati e assenze](esiti6/igiene.csv) · [Controlli](esiti6/riscontro.csv)

## 4. Origine delle ipotesi e prosecuzione

SciSpace ha permesso di individuare tre lavori che motivano confronti distinti. [Da e coautori, 2014](https://scispace.com/papers/frog-in-the-pan-continuous-information-and-momentum-2hctcmpti1?utm_source=chatgpt&utm_medium=tool) studiano l’arrivo graduale delle informazioni. [Chiang e coautori, 2021](https://scispace.com/papers/short-term-reversals-short-term-momentum-and-news-driven-iboe36yhsu?utm_source=chatgpt&utm_medium=tool) considerano attività di scambio e inversioni. [Rapach e coautori, 2015](https://scispace.com/papers/industry-interdependencies-and-cross-industry-return-2z08zta8y3?utm_source=chatgpt&utm_medium=tool) esaminano la prevedibilità fra settori. Le nostre variabili sono approssimazioni predefinite, con orizzonti e strumenti propri del progetto. [ICI](https://www.ici.org/viewpoints/view_14_etf_paper_01) distingue il mercato primario dai volumi scambiati in borsa.

La prossima prova utile è un confronto prospettico fra la previsione senza e con il saldo dei segni, mantenendo identici dati disponibili, rischio e data di aggiornamento. Conservare la previsione prima che maturi il rendimento. Il campione USA settimanale costituisce la priorità per la direzione, I150 quella per il confronto sui conti TR. Evitare di selezionare una fase di calendario e di usare X5 per eliminare automaticamente gli ETF.

## 5. Replica e archiviazione

Copiare la directory x6 in una cartella vuota con questo nome. Usare Python 3.12 e le [versioni](requirements.txt) fissate. Disporre separatamente dei sette archivi elencati con SHA-256 in [fonti.sha256](fonti.sha256). X5 fornisce codice, pannello e previsioni congelate. Le quotazioni e i record individuali rimangono privati. Dalla cartella che contiene x6 eseguire `bash x6/run.sh /percorso/archivi`. Le 15 tabelle sono state rigenerate in una directory distinta e verificate tramite [impronte X6](attesi.sha256) e [X6B](attesi_b.sha256). I file giornalieri e le caratteristiche individuali si trovano in privati6 nell’archivio Perseo_X6.zip, con chiave j nell’ordine F29. Il pacchetto contiene una copia delle tabelle accanto al rapporto per i collegamenti relativi.

[Smart Wiki ETF](https://chatgpt.com/space/page_6b1e61953e948191969383f7fd01e41d) · [Registro delle prove](https://chatgpt.com/space/page_15bf2392bf7c8191813f92d0c43c376f)
