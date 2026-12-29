# F05 · Dove si recupera rendimento e quanto è robusto

29 dicembre 2026 · ETF Perseo · [Piano iniziale](PIANO.md) · [Precisazioni](NOTA.md) · [Replica e fonti](REPLICA.md) · [Controllo dei conti](verifica/README.md)

**Decisione di ricerca.** Conservare W11 come riferimento storico ad alto rendimento. Su TR approfondire H con gestione combinata degli acquisti (C) e mantenere il confronto con H iniziale e BP. Conservare separatamente PM, più parsimoniosa, emersa dopo le prime prove. La robustezza fuori campione resta da dimostrare. Le prove sono simulazioni retrospettive sui dati di F04, senza nuovi mesi W21-N o eseguiti del broker.

## 1. Recupero sulle stesse scelte W11

Da gennaio 2024 a ottobre 2026, chiusura del confronto all'apertura del 2 novembre. Con 10.000 € iniziali la semplificata TR arriva a 52.559 € nel conto originale, con calo massimo del 27,70%. La versione graduale conserva il 79,25% annuo. La tabella mostra il CAGR della semplificata, mantenendo fisse le sue decisioni. Ogni modifica cambia anche le posizioni successive.

| Esecuzione | TR | USA | EU |
|---|---:|---:|---:|
| Storica W11 | 79,60% | 100,77% | 22,00% |
| Con una seduta in più | 57,76% | 100,24% | 19,63% |
| Quantità alla vigilia, vincoli di volume e coda, ricavi subito disponibili | 58,85% | 99,37% | 18,55% |
| B, cassa impegnata prima delle vendite e limite sul prezzo | 25,16% | 100,66% | 6,00% |
| C, stessi vincoli e acquisti combinati | **48,77%** | **100,87%** | **13,51%** |

**TR recupera 23,61 punti annui rispetto a B.** Con C arriva a 30.822 €, calo massimo del 25,47%, ancora 30,83 punti di CAGR sotto l'origine. Nel conto originale 43 delle 57 sedute di acquisto richiedono incassi contestuali. Tre acquisti aggregati superano il volume giornaliero osservato. Tre dei 43 ETF spiegano l'82,66% dell'utile. L'effetto causale della rimozione di quei titoli resta ignoto. [Raccordo completo](risultati/raccordo.csv) · [Archivio W10–17, altre strategie e contributi](storico/README.md)

## 2. Cosa migliora a parità di segnali

Periodo lungo di 82 mesi da gennaio 2020 a ottobre 2026. H combina quattro proposte storiche dopo l'avvio comune. BP include anche nove proposte Ridge. B riproduce F04. P ripartisce la cassa disponibile fra richieste concorrenti in quote intere. R riesamina gli acquisti incompleti ancora richiesti. M evita aggiustamenti inferiori all'1% del saldo per posizioni che restano aperte. Le uscite totali e gli stop rimangono attivi. C riunisce P, R e M.

| Conto TR | CAGR | Calo massimo | Saldo finale | Movimenti | Costi espliciti e proporzionali |
|---|---:|---:|---:|---:|---:|
| H iniziale B | 20,92% | −27,56% | 36.633 € | 511 | 4.591 € |
| H con P | 29,90% | −23,18% | 59.745 € | 714 | 5.537 € |
| H con R | 26,30% | −26,57% | 49.312 € | 738 | 5.693 € |
| H con M | 21,00% | −27,52% | 36.790 € | 462 | 4.544 € |
| **H con C** | **28,01%** | **−24,95%** | **54.074 €** | **929** | **6.171 €** |
| BP iniziale B | 16,65% | −29,30% | 28.654 € | 579 | 4.547 € |
| BP con C | 22,64% | −23,29% | 40.345 € | 1.084 | 5.856 € |

Con H l'esposizione media passa dal 71,55% all'82,39%. C richiede 418 movimenti e 1.581 € di costi in più. Il Calmar passa da 0,76 a 1,12 e il Sortino da 1,49 a 1,73. In 28 delle 30 metà TR migliora il CAGR, in 15 di queste migliora anche il calo. Lo scarto mediano è +4,52 punti. BP con C migliora il CAGR solo in 13 metà e ha mediana −0,33 punti. Per H su USA il catalogo scende da 47,64% a 47,34% con 27 vittorie su 30 metà. In EU sale da 12,30% a 14,23% con 19 vittorie. Le 30 metà per area sono 15 divisioni in coppie. Condividono date e strumenti e dipendono dalla composizione retrospettiva. [TR](risultati/cataloghi_TR.csv) · [USA](risultati/cataloghi_USA.csv) · [EU](risultati/cataloghi_EU.csv) · [Metà TR](risultati/meta_TR.csv)

## 3. Trasferire la selezione di W11

A parte il raccordo a scelte fisse, ho ricalcolato la scelta mensile fra i 13 percorsi di F04 per ciascuna delle 93 composizioni e per ciascuna esecuzione B e C. Il periodo interno inizia ad aprile 2022 e termina all'apertura del mese precedente, prima degli ordini. La scelta centrale viene mantenuta negli stress. La separazione temporale riguarda questo livello di selezione. Gli ingressi storici e le decisioni di ricerca precedenti restano condizionanti.

Ripartendo con 10.000 € nel gennaio 2024, su TR con C, H rende il 55,83% annuo, E0414 il 53,44%, BP il 43,77%. Entrambi i selettori trasferiti arrivano al 49,11%. Quello sul solo capitale (L) supera H in 5 metà, quello graduale (A) in 6. Il controllo passivo ampio arriva al 16,97%. Conservare H come confronto diretto. [Selettori](risultati/selettore.csv) · [Verifiche per data](risultati/tagli.csv)

## 4. Quali rischi rimangono

Centrale a una seduta (c1), commissione unitaria e 15 punti base per lato, altri 10 sugli stop già nel prezzo. Quote intere, limite di prezzo al 102% della chiusura precedente, partecipazione massima del 10% sia sulla mediana delle 20 sedute passate sia sul volume finale, osservabile solo a consuntivo. In stress la partecipazione scende all'1% e i costi proporzionali salgono a 30 e 50 punti base. Il suffisso 2 porta il ritardo a due sedute. I risultati sono in euro su TR ed EU e dollari su USA, prima delle imposte. Le posizioni finali sono valorizzate all'apertura senza vendita forzata.

| TR, H | B | C | PM esplorativa |
|---|---:|---:|---:|
| c1 | 20,92% | 28,01% | 29,96% |
| c2 | 24,86% | 26,64% | 26,46% |
| s1 | 14,04% | 18,84% | 15,56% |
| s2 | 10,02% | 17,07% | 11,71% |

In s2 il MaxDD di C è −27,20% contro −31,32% di B. Nelle metà TR il calo peggiora invece di 6,90 punti in mediana. Con C in c1 raddoppiare la commissione fissa porta il CAGR a 26,76%, portare il solo costo per lato a 30 punti base al 23,06%, spostare gli stop all'apertura successiva disponibile al 29,39%. Il dato giornaliero lascia indimostrati prezzo, sequenza ed esecuzione reale degli stop. [Sensibilità aggiuntive](SENSIBILITA.md) · [Esiti](risultati/sensibilita.csv)

Fino a dicembre 2025 C cresce al 24,91% contro il 21,04% di B. Nei dieci mesi del 2026 i rendimenti cumulati sono +42,33% e +16,45%. Su 38,94 punti logaritmici di vantaggio cumulato, 20,07 vengono dal 2026. Togliendo a posteriori i tre mesi più favorevoli allo scarto restano 1,80 punti logaritmici, a posizioni invariate. [Scarti](risultati/differenze.csv) · [Anni](risultati/anni_TR.csv)

## 5. Quanto è solida la prova

In c1 per H su TR il vantaggio di 7,09 punti di CAGR equivale a 5,70 punti di crescita logaritmica media annua. La banda simultanea al 95% su quest'ultima misura va da −10,11 a +21,50 e include zero. Ricampionamento circolare di mesi appaiati, 10.000 estrazioni, blocchi di 6 mesi e controlli a 3 e 12. Per ciascuno scenario sul lungo la famiglia comprende 60 scarti fra cataloghi e medie delle metà. Le mediane descrittive sono separate. La correzione non assorbe la ricerca pregressa.

[Verifica distinta](verifica/README.md) su 10.215 conti, comprese ripetizioni, 13.575.317 saldi e 5.864.726 movimenti. Coincidono 744 percorsi B di F04 e 12.648 scelte di L e A. Il riscontro misura la coerenza dei dati conservati. Il catalogo TR è successivo al periodo simulato e gli effettivi orari di disponibilità dei dati e la liquidità del broker rimangono da documentare.

### F05B · Risparmio di ordini

[Estensione esplorativa](PIANO_B.md) dopo l'anteprima. Completate le otto combinazioni delle tre modifiche su H e BP. Su H in TR, PM arriva a 59.932 € con 675 movimenti e calo massimo del 23,16%. Rispetto a P risparmia 39 movimenti e aggiunge appena 0,06 punti di CAGR. Riduce i movimenti in 30 metà e migliora il CAGR in 25. Anche qui la banda simultanea include zero, da −0,074 a +0,166 punti logaritmici annui su 144 contrasti in c1. In s2 PM ha calo massimo del 30,89% e perde 5,36 punti annui rispetto a C. [Tutte le combinazioni](risultati/tutte_TR.csv) · [Effetti marginali](risultati/effetti_TR.csv)

**Prossima verifica.** Registrare prima delle aperture universo ammissibile, dati effettivamente disponibili, ordini, cassa, quantità e prezzi denaro/lettera. Confrontare in parallelo H iniziale, H con C, PM e BP su date nuove, senza cambiare regole per inseguire i massimi storici. Nessuna modifica operativa.
