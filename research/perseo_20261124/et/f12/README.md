# F12 · Cosa impedisce di uscire dallo stallo?

29 dicembre 2026 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/e5cef94c7a991b07c5d46113d7deb1a694189b04/research/perseo_20261124/et/f12/PIANO.md) · [Sensibilità aggiunta dopo la graduatoria](https://github.com/AM1975MA/Test/blob/d1a6924215c9e37e3f625eadc1dcba465ff7ac35/research/perseo_20261124/et/f12/SENSIBILITA.md) · [Replica](REPLICA.md) · [Controllo precedente](../f11/README.md)

**Decisione.** Tenere T e Q di F11 per la verifica su date nuove, con EJ come riferimento storico. F12 principale (F) conserva quasi tutta la crescita dei mesi eccezionali. Su TR guadagna 0,22 punti di CAGR rispetto a T, senza accorciare il recupero. Negli USA perde 6,80 punti di CAGR. Nessuna delle 24 varianti soddisfa tutte le condizioni su TR c1. Nessuna promozione operativa.

## Dove si ferma la crescita

Su TR, 10.000 € simulati dal 2 gennaio 2020 all'apertura del 2 novembre 2026. Scenario c1 con ritardo di una seduta, costi e vincoli simulati, imposte escluse. Ogni mese va dalla prima apertura alla prima apertura del successivo. Il 1° dicembre 2023 misura il capitale di fine novembre. La colonna dei 23 mesi è il rendimento cumulato da gennaio 2022 a novembre 2023. Lo stallo conta le sedute con almeno 63 sedute consecutive sotto massimo fino alla chiusura del 2023. CAGR e calo massimo riguardano tutti gli 82 mesi.

| Piano | 1 dic 2023 | 23 mesi | Fine 2023 | Stallo | CAGR | Calo max | Finale |
|---|---:|---:|---:|---:|---:|---:|---:|
| I · S&P 500 | 14.509 € | +1,83% | 14.995 € | 437 | 13,43% | −30,84% | 23.655 € |
| H · EJ | 11.739 € | +2,12% | 16.984 € | 603 | 32,55% | −25,13% | 68.600 € |
| Z · F09 | 14.528 € | +6,44% | 21.072 € | 419 | 34,46% | −24,12% | 75.649 € |
| T · F11 | 15.337 € | +4,96% | 22.330 € | 341 | 38,78% | −23,76% | 93.899 € |
| Q · F11 | 15.409 € | +5,13% | 22.435 € | 341 | 38,79% | −23,63% | 93.949 € |
| F · principale | 15.503 € | +4,99% | 22.572 € | 342 | 39,00% | −23,64% | 94.923 € |
| N · sola crescita | 15.503 € | +4,99% | 22.572 € | 342 | 37,88% | −23,71% | 89.831 € |
| Y · più indice | 15.633 € | +4,59% | 22.765 € | 405 | 38,00% | −23,74% | 90.341 € |

**Il problema è la concentrazione nel tempo.** Nei primi 47 mesi F guadagna il 55,03%. Giugno e novembre 2020 e luglio 2022, i tre mesi con EJ almeno a +10%, compongono da soli +50,15%. Gli altri 44 compongono +3,25% contro +20,13% dell'indice sulle stesse date. Nei 23 mesi critici il solo luglio 2022 vale +10,80% per F. Gli altri 22 insieme perdono il 5,24%. Gli effetti si moltiplicano. Il grafico azzera i tre rendimenti dopo la simulazione, per attribuire il risultato senza supporre di conoscere i mesi in anticipo.

F perde meno di T nel 2022 (−5,87% contro −7,56%), poi guadagna meno da gennaio a novembre 2023 (+11,53% contro +13,55%). A luglio 2023 F fa +4,05% contro +5,77% di T. Il primo ritorno di F sopra il livello del 21 aprile 2022 dura una sola seduta, il 31 agosto 2023. Per trovarne 21 consecutive bisogna attendere il 4 dicembre 2023, 592 giorni di calendario, come T e Q. Sul totale F supera 8 condizioni su 13. Manca il confronto con Z nei 23 mesi, mancano i due miglioramenti di durata e le due soglie sui mesi forti.

[Periodi](risultati/periodi.csv) · [Annuali](risultati/anni.csv) · [Recuperi](risultati/recuperi.csv) · [Condizioni](risultati/criteri_c1.csv) · [Conti TR](risultati/catalogo_TR.csv)

## Cinque risposte

1. **Apprendimento sulla testa della graduatoria.** A parità di date il modello K produce in media +1,21% lordo per la coppia a 21 sedute contro +3,50% di R (63 osservazioni TR). Sulle sue date valutabili K seleziona il 21,88% di esiti almeno a +10%, ma anche il 17,97% al massimo a −10%. Per Ridge sono il 18,94% e il 5,30%. La capacità di intercettare movimenti ampi arriva con molti ribassi. K sostituito direttamente nei due ruoli raggiunge l'8,62% di CAGR contro il 19,80% di R. Questi conti applicano il cambio dei nomi mantenendo pesi e regole di T. R così inserito è distinto dalla strategia storica EJ.
2. **Apprendimento degli estremi.** Il differenziale X tra i modelli di rialzo e ribasso rende +0,52% contro +3,13% di R sulle 65 sezioni TR comuni. Sul conto X scende al −4,97% annuo con calo massimo −51,62%. La graduatoria degli estremi produce punteggi relativi e non fornisce probabilità calibrate.
3. **Primo e secondo ETF.** A primo identico, la coppia C con secondo prudente rende +0,54% contro +1,28% di CC su 67 date. Il secondo rende +0,55% contro +2,03%. Sostituire il solo primo di T con la prima scelta di C porta il CAGR al 7,73% (P). Sostituire il solo secondo lo porta al 34,00% (S) e limita il calo massimo al −21,01%, ma conserva solo il 75,81% del fattore composto di H nei mesi forti. Conviene proteggere il primo ruolo in eventuali altre prove.
4. **Variabili scelte sul rendimento netto passato.** D, il blocco ribasso, aggiunge 0,78 punti alla media della coppia C sulle 66 date comuni TR. Nessun vantaggio positivo sul rendimento della coppia supera gli intervalli simultanei. Il selettore M fra i sei insiemi, con 6–12 mesi interni maturi, rende il 3,47% annuo contro il 2,38% di C e il 9,52% di D. M perde il 31,75% nei 23 mesi critici. La scelta adattiva dei blocchi non recupera il vantaggio di T.
5. **Apprendimento durante lo stallo.** Su TR, F sceglie T in 63 mesi e Y in 19. Non sceglie mai la sostituzione del secondo (U) o di entrambi (O). Dopo i filtri le istruzioni sono diverse da T in soli 5 mesi, per 84 sedute, tutte prima del 2024. Dal 2024 il CAGR è 66,009% contro 66,006% di T per differenze di capitale, arrotondamenti e saldo pregresso. Ripartendo entrambi da 10.000 € a gennaio 2024 ottengono lo stesso 66,24%. Rispetto a N cambia il piano effettivo solo a settembre 2024, quando F resta su T e guadagna il 16,82% contro il 12,40% di N.

[Confronti appaiati](risultati/appaiati.csv) · [Graduatorie](risultati/graduatorie.csv) · [Intervalli](risultati/bande_coppie.csv) · [Scelte](risultati/selettore.csv) · [Interventi](risultati/modifiche.csv) · [Attribuzione](risultati/attribuzione.csv)

## Tenuta dei risultati

Nei 13 mesi in cui H guadagna almeno il 10% su TR, F supera il 10% tutte e 13 le volte. Il rapporto tra i fattori di crescita composti, 9,0252 per F e 9,1065 per H, è 99,11%. T raggiunge 99,23%, Q 98,65%. Negli altri 69 mesi F guadagna in totale il 5,17%. L'esclusione di febbraio 2022, miglior mese relativo di F contro T, porta il differenziale annuo a −0,02 punti. Si tratta di una ricomposizione dei restanti 81 rendimenti mensili senza rieseguire gli ordini. La differenza di crescita logaritmica annualizzata F meno T su TR è +0,16 punti, con intervallo simultaneo a sei mesi da −1,23 a +1,55. Anche a tre e dodici mesi include lo zero.

| Catalogo c1 | CAGR T | CAGR F | Calo max T | Calo max F | Metà con CAGR migliore | Metà con meno stallo iniziale |
|---|---:|---:|---:|---:|---:|---:|
| TR | 38,78% | 39,00% | −23,76% | −23,64% | 10/30 | 8/30 |
| USA | 42,18% | 35,38% | −27,88% | −37,65% | 9/30 | 4/30 |
| EU | 16,11% | 16,19% | −19,88% | −19,88% | 6/30 | 6/30 |

Negli USA F passa a O con il blocco beta e residui da ottobre a dicembre 2022. Perde il 26,82% nel trimestre contro il 4,78% di T. Sulle 90 metà F migliora il CAGR in 25, pareggia in una e riduce lo stallo iniziale in 18. Solo 11 conservano il fattore composto dei mesi forti di T. Le metà sono sovrapposte e non rappresentano 90 esperimenti indipendenti.

Con due sedute di ritardo F su TR scende al 33,93% contro il 34,07% di Q. In stress con capienza 1% passa al 26,37% con una seduta e al 21,20% con due. Q raggiunge il 26,40% e il 21,37%. Le simulazioni assumono quantità intere, budget 95%, cassa prima delle vendite, costo fisso unitario, 15 punti base più 10 sugli stop e capienza 10% nel caso base, 30 più 50 in stress. Il catalogo TR e le serie storiche rettificate non certificano la disponibilità passata sul broker o prezzi di esecuzione reali.

[Mesi forti](risultati/mesi_forti.csv) · [Dipendenza](risultati/dipendenza.csv) · [Intervalli](risultati/bande_c1_82.csv) · [90 panieri](risultati/confronti_c1.csv) · [USA](risultati/catalogo_USA.csv) · [EU](risultati/catalogo_EU.csv)

## Sensibilità, verifiche e punto di ripresa

La prova separata usa lo stallo di T invece di H. Su TR il selettore FT scende al 37,59% con 410 sedute in stallo e 602 giorni al recupero stabile. Proteggendo il primo e consentendo al secondo di usare Ridge, FR arriva al 38,55% con 341 sedute e 592 giorni. Il solo RT migliora il CAGR in 50 metà e riduce lo stallo in 42. Su TR completo arriva al 37,77% e peggiora il calo massimo al −24,36%. Nessuna conferma congiunta. [Conti](sensibilita/catalogo_TR.csv) · [Metà](sensibilita/confronti_c1.csv) · [Criteri](sensibilita/criteri_c1.csv)

I modelli di graduatoria emettono la prima stima a febbraio 2021 su TR e USA e a marzo in EU. Il confronto Y basato sul solo indice può attivarsi prima. La scelta interna usa solo esiti conclusi da almeno cinque sedute. Ogni conto esterno esegue le proprie istruzioni senza trasferire patrimonio dagli interni. I tagli a 36, 48 e 72 mesi verificano prefissi di graduatoria sui cataloghi, selettori su tutte le composizioni e ordini e saldi c1 sui cataloghi. R coincide con il controllo e T è stato riprodotto nelle 93 composizioni in c1.

La controprova indipendente ritrova tutte le 63.860 coppie su 6.386 revisioni, con margine osservato di almeno 17 sedute per le etichette del modello. Per 1.800 coppie manca almeno un estremo di prezzo, per 930 l'orizzonte supera la finestra, restano 61.130 esiti valutabili. Le parità al primo posto di C riguardano 843 revisioni e vengono risolte in ordine di catalogo. Su 6.912 conti principali e 2.304 supplementari la riconciliazione per eventi verifica 15.687.840 saldi e 10.838.309 movimenti con scarto massimo inferiore a 0,000000001 unità monetarie. Il controllo contabile non dimostra l'eseguibilità degli ordini sul mercato reale.

[Revisione graduatorie](revisione/README.md) · [Controllo conti](verifica_conto/README.md) · [Totali](risultati/contabilita.csv) · [Impronte private](privati.sha256)

**Riesame.** Lo storico è già stato utilizzato per progettare più generazioni di regole. I confronti simultanei coprono le rispettive famiglie F12, non tutta la ricerca passata. Su nuove date verificare prima se si può riconoscere quando l'indice sta cedendo il vantaggio alla selezione di T, con un intervento graduale e reversibile sulla sola quota passiva. Misurare il contributo sui mesi ordinari preservando il primo ETF e rieseguire anche i mesi di forte rialzo. La distinzione fra ordinari ed eccezionali serve soltanto per misurare gli esiti a consuntivo.
