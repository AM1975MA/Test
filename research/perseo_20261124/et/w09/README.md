# W09 · Quanto reggono i rendimenti di Perseo?

26 dicembre 2026 · Ricostruzione delle decisioni e verifica temporale · Simulazioni di ricerca

**Su TR il rendimento storico si riproduce. Il vincolo più importante è il momento di esecuzione.** Da gennaio 2024 a ottobre 2026 il rendimento annuo composto (CAGR) di E0414 è 92,93% e quello di S11 è 92,10%. Eliminando le 112 integrazioni di prezzo e ristimando i modelli interessati, i due risultati sono 93,12% e 92,28%. Nello stesso controllo, con una seduta di ritardo più 50 punti base di slittamento sugli stop, scendono al **64,50% e 67,50%**.

**Giudizio sulla contaminazione.** Nei calcoli ripetuti non emergono esiti futuri usati per addestrare i modelli prima della loro scadenza. La preparazione dei dati contiene però verifiche retrospettive. Manca una copia datata di tutto ciò che sarebbe stato disponibile a ogni apertura. Le regole sono state selezionate su uno storico già studiato. La prova misura replicabilità e sensibilità, senza certificare un rendimento futuro o realizzabile sul broker.

## 1 · Risultati sui tre panieri

CAGR e massimo calo rispetto al picco, misurati alle aperture. Il ritardo sposta obiettivi e informazioni di rischio di una seduta fin dal 2020. Gli stop restano attivi ai prezzi della seduta di esecuzione.

| Paniere | Modello | CAGR 34 mesi | Calo 34 mesi | CAGR con ritardo | Calo con ritardo |
|---|---|---:|---:|---:|---:|
| TR | E0414 | 92,93% | −27,45% | 67,31% | −28,32% |
| TR | S11 | 92,10% | −27,68% | 70,34% | −28,32% |
| USA | E0414 | 101,08% | −27,92% | 98,14% | −25,76% |
| USA | S11 | 115,12% | −30,42% | 100,72% | −31,09% |
| EU | E0414 | 31,21% | −21,63% | 26,68% | −22,26% |
| EU | S11 | 36,89% | −21,75% | 32,16% | −21,15% |

Il periodo recente eredita posizioni e patrimonio. Al 2 gennaio 2024 i due conti TR valgono già 16.052,90 e 16.603,67 euro. Il calo alle aperture può sottostimare la perdita infragiornaliera.

| Paniere | Modello | CAGR 82 mesi | Calo 82 mesi | CAGR con ritardo | Calo con ritardo |
|---|---|---:|---:|---:|---:|
| TR | E0414 | 40,74% | −27,45% | 37,57% | −28,32% |
| TR | S11 | 41,19% | −27,68% | 39,64% | −28,32% |
| USA | E0414 | 59,55% | −27,92% | 62,25% | −25,76% |
| USA | S11 | 65,13% | −30,42% | 67,29% | −31,09% |
| EU | E0414 | 23,52% | −25,91% | 22,73% | −22,26% |
| EU | S11 | 25,16% | −26,23% | 21,34% | −30,28% |

Ogni conto parte il 2 gennaio 2020 con 10.000 in valuta locale. Gestione E da gennaio 2022 e stime trimestrali S11 da gennaio 2024. Valorizzazione finale all’apertura del 2 novembre 2026, senza operazioni in quella data. Quote frazionarie, 15 punti base per lato più 1 per ordine, senza tetto ai volumi. Anni calcolati sui giorni effettivi divisi per 365,2425. I 34 mesi sono compresi negli 82. I risultati non sono due prove indipendenti.

## 2 · Il controllo decisivo sulle rettifiche

La procedura Q verifica la scala delle barre recuperate anche tramite un prezzo successivo al giorno mancante. Ciò impedisce di assumere che la stessa versione fosse già consultabile all’epoca. Ho quindi escluso tutte le 91 integrazioni TR e le 21 EU, mantenendo gli archivi di partenza. Ho ristimato ET08, ricalcolato idoneità, conferme, pesi e protezioni, riaddestrato S11 e ripetuto i conti. Due idoneità TR su 107.184 cambiano senza cambiare le coppie. I modelli apprendono da più mercati, perciò anche gli USA risentono delle variazioni negli altri due panieri.

| Paniere | Modello | Senza Q, 34 mesi | Ritardo e 50 pb | Senza Q, 82 mesi | Ritardo e 50 pb |
|---|---|---:|---:|---:|---:|
| TR | E0414 | 93,12% | 64,50% | 41,36% | 35,95% |
| TR | S11 | 92,28% | 67,50% | 41,81% | 37,93% |
| USA | E0414 | 99,85% | 94,68% | 59,14% | 59,73% |
| USA | S11 | 112,18% | 100,13% | 64,19% | 65,37% |
| EU | E0414 | 31,21% | 26,11% | 23,52% | 22,03% |
| EU | S11 | 36,89% | 31,61% | 25,16% | 20,54% |

**Perché un controllo parziale dava circa l’88%.** Sul titolo BLCH.DE del paniere TR, tre sedute recuperate dal 4 al 6 dicembre 2023 incidono sullo stop del 2 gennaio 2024. Il punteggio è la probabilità di ribasso meno quella di rialzo. La soglia è 0,10. Ho ricalcolato il punteggio con sole chiusure fino al 29 dicembre e verificato che oscurare il futuro lo lascia identico.

| Dati e coefficienti | Punteggio | Stop | E0414, 34 mesi | S11, 34 mesi |
|---|---:|---:|---:|---:|
| Archivio D2 e coefficienti D2 | 0,1290 | 5,5% | 92,93% | 92,10% |
| Senza Q, coefficienti e obiettivi D2 | 0,0946 | 12,0% | 88,30% | 87,49% |
| Senza Q, coefficienti e obiettivi ricalcolati | 0,1107 | 5,5% | 93,12% | 92,28% |

Cambiare quel solo stop al 12% abbassa il CAGR all’88,12% e all’87,31%. Se si misura il rendimento dal 1° febbraio 2024, lo scarto tra base e modifica di quel solo stop si riduce a 0,03 e 0,02 punti. Sono diagnosi successive alla prova principale. Il controllo senza Q conserva gli ingressi U109 e F7 verificati, gli universi, le famiglie, le date di prima attività e i calendari di origine. Non ricostruisce le versioni storiche dei fornitori.

## 3 · Che cosa è stato ricostruito

| Passaggio | Verifica | Esito |
|---|---|---|
| U75 e U87 | 498 righe U75 e 25 campi, 366 stime del percorso nativo, 5.212 giornate U87 e 15.870 chiavi titolo-giorno | Nessuna differenza rilevante su stati, prezzi, pesi, stop e calendari. Scarto massimo sul patrimonio inferiore a 0,000001. |
| MOMENTUM_2020 | Preferenza su 63 sedute anteriori, almeno 50 osservazioni comuni. Pesi assegnati prima del riequilibrio con la regola U89 | Coincidono 659 movimenti TR, 706 USA e 535 EU. Risolti gli ordini in eccesso della precedente approssimazione sui rientri. Anche i 1.887 movimenti U75 coincidono. |
| U109 | Confronto di data, priorità e identità dei due ETF con l’ingresso di M5 | 105 coppie TR, 82 USA e 82 EU identiche e nello stesso ordine. Identiche le 179 coppie fino al 14 giugno 2024 nel calcolo troncato. |
| F7 | Ristima M4, M5 e M6. Controllo di 272 righe, incluse due iniziali vuote e una di sola valorizzazione | Delle 86 proposte DD0 si applicano quattro sostituzioni TR, il 2 e 9 agosto 2023, 3 gennaio 2025 e 2 luglio 2026. Nessuna in USA o EU. |
| Protezioni | Sei variabili giornaliere di rischio per 5.202 sedute, soglie ET08, riserva, trailing, blocchi di rientro, shock e limiti di esposizione | Su dati D2 coincidono tutte le serie di rischio confrontate. Anche i 120.814 indicatori di idoneità ET119 coincidono. Le previsioni ET119 inutilizzate sono oscurate. |
| Conti | Due modelli per tre aree, esecuzione base e ritardata | Identici a W08 tutti i 4.268 ordini, inclusi 398 stop, e i 20.808 valori giornalieri. Scarto sui rendimenti e sui cali pari a zero rispetto alla tolleranza di 0,01 punti. |

**Due particolarità del calendario.** Il nastro TR esteso include 703 righe per strumenti presenti altrove nella coda. Usando soltanto i prezzi necessari alle posizioni e al riferimento del giorno si ottengono le stesse coppie. In EU otto date di conoscenza di U109 differiscono dalla seduta locale precedente. M5 le esclude dalla valutazione e F7 conserva la coppia. Tutte le date informative precedono l’ordine. Il dettaglio è in `calendario.csv`.

**Controlli temporali.** Verificati 454 termini di addestramento U75, 246 date di formazione W07, 6.084 stime M4, 64 stime M5 con 75.476 righe di valutazione e 100 stime M6 su 33.304 coppie, di cui 26.596 con previsione di rendimento. Il codice controlla la maturazione degli esiti prima del mese della stima. Le etichette del freno ET08 maturano dopo cinque sedute. Dei 59 aggiornamenti mensili, l’ultimo serve solo per il giorno finale. In 12 trimestri S11, oscurare gli esiti non ancora maturi e i trimestri successivi lascia invariate le previsioni correnti.

Il 14 giugno 2024 ho troncato gli ingressi delle stime M4–M6. Ho ripetuto la calibrazione F7, le serie di rischio e la verifica ET08 anche con termine al 30 giugno 2025 e al 2 febbraio 2026. Non sono emerse divergenze sui periodi comuni. Restano fissi i segnali a monte dove sono disponibili solo archivi intermedi. Si tratta di una replica con regole congelate e addestramenti progressivi, senza nuova ottimizzazione annidata della scelta delle strategie.

## 4 · Il costo dell’esecuzione su TR

| Ipotesi su D2, 34 mesi | E0414 | S11 |
|---|---:|---:|
| Base | 92,93% | 92,10% |
| 50 pb sulle uscite dopo acquisto già sotto stop | 92,58% | 91,78% |
| 50 pb su tutte le uscite per stop | 90,12% | 89,38% |
| Uscite per stop al minore fra minimo e prezzo simulato | 80,88% | 79,88% |
| Una seduta di ritardo | 67,31% | 70,34% |
| Una seduta e 50 pb su tutti gli stop | 64,35% | 67,35% |

La verifica contabile ricostruisce cassa e quantità dagli eseguiti simulati. Su 398 stop dei dodici conti, 80 aprono già sotto soglia e 88 avvengono dopo un acquisto o incremento in giornata. In 35 casi l’acquisto e lo stop avvengono alla stessa apertura già sotto soglia. Tra questi ci sono due casi TR E0414 e uno TR S11 nel percorso base. Il simulatore valorizza lo stop al minore fra apertura e barriera. I minimi verificano il tocco, senza provare la disponibilità di controparti. Lo stress al minimo giornaliero cambia solo l’incasso a posteriori.

In EU tre esecuzioni E0414 su due date del settembre 2022 mancano di conferma da volumi e intervallo di prezzo. Escludendo le sedute prive di volume, il CAGR base EU di 82 mesi passa da 23,52% a 23,57%. È una diagnosi retrospettiva. Su TR l’apertura del 3 luglio 2025 di IE0002L5QB31 è circa 50 pb sotto il minimo e interessa i soli conti ritardati. Uniformando la scala delle 13 aperture segnalate dal controllo N1, i CAGR TR ritardati diventano 66,93% e 69,96%. Quelli base restano invariati.

## 5 · Decisione e replica

**Conservare E0414 e S11 in ricerca.** S11 perde meno con il ritardo TR. Il campione già esaminato non basta a stabilire superiorità statistica. Resta separato il riferimento Ridge 0,1 + UNICA. Prima di un impiego operativo servono cataloghi storici comprensivi di strumenti cessati, orari di disponibilità e versioni delle quotazioni, dati di sede e confronto con eseguiti TR, poi un periodo nuovo a regole bloccate.

Il codice originale U47 resta incompleto. La ricostruzione eredita il protocollo U46/W08, archivi U19 e U20–U27, graduatorie e famiglie U76/F29, calendario U91, pannello dei candidati e prima attività UNICA. I moduli usano in alcuni passaggi copie verificate di dati intermedi, per esempio le coppie all’ingresso M5. Non è una ricostruzione indipendente di ogni fonte a partire dalle sole quotazioni.

Per replicare, predisporre in una cartella nuova `W09/` e i 39 archivi privati secondo `W09/fonti.sha256`. Eseguire `bash W09/replica.sh` da quella cartella. Ambiente Linux con Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, zstandard, Git, unzip, tar, pandoc e g++ C++17. Il bundle incrementale U20–U27 segnala delta irrisolti fuori dal sottoalbero estratto. La procedura controlla il sottoalbero e il rapporto U27 prima dell’uso. I dati privati restano fuori dal repository pubblico.

In `conti.csv` e `storico_conti.csv` il calo DD è espresso come perdita positiva. `prima_Q` mantiene gli obiettivi e i coefficienti di D2. `storico_conti.csv` contiene le ristime senza Q. `f7.csv` confronta il rischio prima dell’allineamento dei prezzi, `risk.csv` dopo. `stop.csv`, `esecuzione.csv`, `soglia.csv`, `attribuzione.csv` e `prudente.csv` documentano gli stress. Le serie dettagliate dei conti, i piani e i controlli sui titoli sono nel pacchetto privato.

[Piano iniziale](https://github.com/AM1975MA/Test/blob/21c77417afd2a5b88f9089b1a2cf0c2b32e65ed8/research/perseo_20261124/et/w09/PIANO.md) · [Rettifiche](https://github.com/AM1975MA/Test/blob/95a5c46438864f3ba4ac12f6acdb033fe8de795a/research/perseo_20261124/et/w09/DIAGNOSI.md) · [Esecuzione](https://github.com/AM1975MA/Test/blob/811dd18317c7138b0028b10a7c9f5dc061a16fe0/research/perseo_20261124/et/w09/ESECUZIONE.md) · [Ristima senza Q](https://github.com/AM1975MA/Test/blob/fa8c92c561058a3101f7b52695adec1b3bf3485a/research/perseo_20261124/et/w09/SENZA_Q.md)
