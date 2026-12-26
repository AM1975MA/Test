# W07 · Quanto resta dei rendimenti di U109?

Perseo ETF · 26 dicembre 2026 · Simulazioni dal 2 gennaio 2020 all’apertura del 2 novembre 2026.

**La replica storica conserva i rendimenti ET190 sui tre cataloghi.** Su TR il CAGR di E0414 è 92,93% negli ultimi 34 mesi e 40,74% sugli 82 mesi. Cambiando insieme spareggio e calendario si ottengono 92,46% e 40,60%. Una seduta di ritardo incide molto di più. La ricostruzione delle decisioni resta parziale.

## 1 · Da gennaio 2024 a ottobre 2026

CAGR e massimo calo alle aperture. Ogni conto eredita capitale e posizioni dalla simulazione iniziata nel 2020 con 10.000 euro su TR ed EU e 10.000 dollari negli USA. Le regole E entrano nel 2022. Nel 2024 E0414 su TR parte da 16.052,90 € e chiude a 103.354,47 €.

| Strategia | TR | USA | EU |
| --- | ---: | ---: | ---: |
| UNICA | 65,43% / −26,31% | 67,57% / −24,84% | 28,08% / −18,83% |
| E0013 | 89,81% / −27,15% | 84,46% / −22,04% | 31,10% / −18,66% |
| E0414 | 92,93% / −27,45% | 101,08% / −27,92% | 31,21% / −21,63% |
| S11 | 92,10% / −27,68% | 115,12% / −30,42% | 36,89% / −21,75% |

Sono stati simulati 288 conti, compresi i controlli, con 23.616 osservazioni mensili. Nel confronto con l’archivio, la ricostruzione alla precisione dei CSV rispetta la soglia di 0,01 punti su CAGR e calo in tutte le 144 misure per finestra, modello, area e scenario. Differenza massima giornaliera di patrimonio inferiore a un milionesimo nelle valute dei conti.

## 2 · Due decisioni da fissare prima delle prossime date

**Spareggio.** Sui 105 piani TR, compresi 23 aggiornamenti inframensili, gli ordini rigenerati a 14 cifre significative conservano tutte le coppie. Il 6 agosto 2024 si inverte il loro ordine. A precisione piena coincidono 95 ordinamenti e 104 coppie. Ordinando per codice a parità di peso arrotondato a 12 decimali coincidono 93 ordinamenti e 104 coppie. La composizione cambia l’11 febbraio 2025. Per USA ed EU tornano 82 coppie per area anche in ordine. Il ricalcolo troncato al 14 giugno 2024 conferma 179 piani per ciascuna delle versioni CSV e a spareggio fisso, a monte dei quali restano dati archiviati.

**Calendario.** A gennaio 2023, settembre 2024 e settembre 2025 la prima seduta della graduatoria locale precede di un giorno quella comune in TR ed EU. U87 cerca una corrispondenza esatta. Il 2 settembre 2025 TR rimangono due candidati regionali anziché 948. Collegando l’ultima graduatoria disponibile del mese cambiano tre coppie regionali TR e due EU. Solo una modifica arriva a U109, il 3 settembre 2025 su TR. Questo controllo è esplorativo e non dimostra l’uso di prezzi futuri.

| Variante TR | 34 mesi | 58 mesi | 82 mesi | 34 mesi in stress |
| --- | ---: | ---: | ---: | ---: |
| Precisione CSV | 92,93% | 61,32% | 40,74% | 59,43% |
| Precisione piena | 93,11% | 61,41% | 40,80% | 59,69% |
| Spareggio fisso | 93,11% | 61,41% | 40,80% | 59,69% |
| Gruppi per mese | 92,29% | 61,01% | 40,55% | 59,14% |
| Spareggio e gruppi per mese | 92,46% | 61,09% | 40,60% | 59,40% |

Si mantiene il conto ET190 con la stessa gestione della volatilità. I periodi di 58 e 82 mesi iniziano rispettivamente a gennaio 2022 e gennaio 2020. A parità di variante, l’effetto sulle altre aree è nullo per i quattro modelli nel periodo di 34 mesi. La versione con entrambe le modifiche resta un controllo di sensibilità. Lo scarto di −0,47 punti su TR supera la tolleranza di replica.

## 3 · Perché il rendimento può cambiare molto

| Conto TR | CAGR | Calo massimo |
| --- | ---: | ---: |
| Base | 92,93% | −27,45% |
| Costi variabili doppi | 84,30% | −27,63% |
| Una seduta di ritardo | 67,31% | −28,32% |
| Stress congiunto | 59,43% | −28,68% |

La base ET190 usa quote frazionarie, 15 punti base per lato più 1 per ordine e nessun tetto dell’1% sui volumi. Lo stress congiunto applica 30 punti base, ritardo di una seduta e 10 punti base supplementari sul prezzo degli stop. Le differenze interagiscono. Non ci sono eseguiti Trade Republic verificati.

Nei 34 mesi recenti E0414 su TR ha 23 mesi positivi. Il migliore vale +28,13% e il peggiore −20,77%. Azzerando a posteriori i tre mesi migliori e mantenendo la durata, il CAGR scende al 50,01%. È una misura di concentrazione. Da gennaio 2020 a dicembre 2023 il percorso rende il 12,56% annuo con le regole E attive solo dal 2022.

## 4 · Quanto è stata ricostruita la catena

**Punteggi e ammissioni.** Applicati 594 predittori annuali U19 alle caratteristiche archiviate e verificati 44 insiemi di addestramento e 982.032 rendimenti obiettivo. Ristimata la calibrazione contestuale. Le ultime tre formazioni TR ed EU dipendono da componenti salvate. Negli USA la ricostruzione parte dalle predizioni di base, con sei ristime contestuali annuali. Ricalcolando insieme punteggi e ammissioni, 177.120 righe candidate, 127.936 ammesse, zero differenze di rango o fra i primi dieci. Le 246 decisioni regionali U91 coincidono con i piani U75 come input. Le dichiarazioni di disponibilità e i controlli di maturazione valgono per i passaggi verificati.

**Portafoglio che alimenta U109.** Coincidono 659 movimenti TR di U90, inclusi gli stop. Il segnale di preferenza a 63 sedute coincide anche in USA ed EU per 82 mesi per area. Sui movimenti U90 il simulatore derivato da TR genera 711 ordini contro 706 negli USA e 541 contro 535 in EU. Alcuni rientri dopo uno stop dipendono dai pesi precedenti. Il primo scarto USA risale al 16 giugno 2020. La migliore diagnosi EU lascia 8 scarti su 535. In USA le differenze intermedie non cambiano le coppie finali. In EU il ramo usato da U109 parte dalle rotazioni e dagli omologhi archiviati.

**Conto e limiti.** I piani prima di F7 sono stati rigenerati. Il controllo economico conserva le quattro sostituzioni F7 sui piani originari corrispondenti, gli input di protezione e il calendario ET190. I pesi, le riserve, la gestione delle posizioni e il segnale di inversione S11 sono ricalcolati. Lo storico è già stato studiato. La prova verifica la replica, senza una nuova selezione delle strategie su dati indipendenti.

## 5 · Decisione

Conservare separatamente il percorso ET190 e il controllo Ridge 0,1 con UNICA. Nessuna modifica operativa. La priorità successiva è ricostruire gli stati e le proposte U44/U47 prima degli stop, i segnali U75 e le versioni storiche dei dati. Registrare su date nuove scelte, orario e prezzi per le quantità effettive prima di giudicare la ripetibilità.

## Riproduzione

Nel pacchetto privato, leggere W07/replica.sh e i manifesti delle fonti. Le cartelle usa, adm e scores contengono i controlli dei singoli passaggi. Risultati nelle tabelle risultati.csv e cal_risultati.csv. I file nav e ordini in formato NPZ conservano i percorsi giornalieri e le operazioni simulate. Le prove aggiuntive sul calendario hanno prefisso cal_. Le serie di prezzo e i modelli originari richiedono gli archivi privati indicati nei manifesti.
