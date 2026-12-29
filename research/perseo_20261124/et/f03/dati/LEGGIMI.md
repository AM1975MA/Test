# F03 · Come si formano le proposte storiche

29 dicembre 2026 · Domanda 3 del [piano](https://github.com/AM1975MA/Test/blob/d5f4c3bfd752a79149f291152186ea6602a93b18/research/perseo_20261124/et/f03/PIANO.md). Ricalcolo su dati storici già esaminati. I tre voti D usano le ricette 0000, 0013 e 0414 sulla stessa coppia. Il quarto voto usa NO_CLUSTER, ricetta 0344 e segnale S11. I quattro voti condividono fonti e, spesso, nomi.

**Decisione.** H si può ricostruire a partire da archivi intermedi. La sua candidatura autonoma resta sospesa. I controlli troncati mostrano stabilità rispetto alle osservazioni rimosse. Mancano ancora le versioni dei prezzi e dei cataloghi disponibili a ciascuna data, le conferme dell'orario di pubblicazione e una generazione indipendente dei dati ereditati. È invece risolta la lacuna segnalata in [W09](https://github.com/AM1975MA/Test/blob/549e217f399f6c6a105cdb850c626179d2b6f22c/research/perseo_20261124/et/w09/README.md) per il codice del controllo U47.

## Il controllo U44 con le proposte fissate da U47

Il [pacchetto del 28 novembre](https://github.com/AM1975MA/Test/blob/90621fcc563e3b99d5b8fb1524049b7f03f2ec14/research/perseo_20261124/u47/PERSEO_U47_TEST_SU_U44_20261128.zip) contiene il sorgente originale `core47.py`. Il suo SHA-256 è `cfeee87665f8b4851737ae4ab8b441e1fddbeb6e9ac835fb1799928e9255c851`. Sono stati verificati il manifesto interno e i quindici ZIP di ingresso della ricostruzione storica W08.

Il motore originale calcola la proposta U44 dopo il veto locale e prima degli ordini. `Recorder` registra i pesi e `FrozenCore` ripresenta la stessa riga nella stessa seduta. Gli stop e i rientri restano nel simulatore. W08 segue la stessa logica. L'esclusione dell'ultima data nel filtro W08 è ininfluente perché il 1° luglio 2026 serve solo alla valorizzazione finale. L'opzione che modifica l'allocazione in U47 resta disattivata in questo controllo.

- **Sei simulazioni di riferimento** sui tre panieri a 15 e 30 punti base, senza ritardo, da gennaio 2020 a giugno 2026. Per ciascuna sono stati eseguiti il calcolo dinamico e quello a proposte congelate. Coincidono l'intero registro contabile, gli ordini e gli stop. Le 9.900 valorizzazioni coincidono con U47 e W08. Superato anche il confronto con U46 alla tolleranza assoluta originale di 10⁻¹³.
- **Raccordo con W08 e U75.** Coincidono 21.510 righe giornaliere per strumento, 3.530 ordini inclusi 330 stop e 468 decisioni mensili, di cui 354 coppie e 114 assenze. Riscontro esatto anche sul tratto comune dell'archivio esteso W08. Le date e i nomi arrivano identici alla tabella di segnali U75. In ciascuno scenario di costo tutte le 357 righe di stima hanno ultima maturazione anteriore alla decisione.
- **Raccordo con W09.** A 15 punti base è stato eseguito il blocco U44 di `W09/native.py` con l'osservatore W08, sul medesimo contesto storico U47. Su 4.947 giornate di proposta coincidono le matrici complete dei pesi, il registro contabile, gli ordini e gli stop. W09 prosegue con nuovi dati, pesi e riserve. Questa verifica termina prima di quelle trasformazioni.

Le quantità sommate sui due costi contano due volte la stessa storia. [Dettaglio dei sei casi](u47.csv). Il nuovo controllo risolve l'incertezza sulla replica del ramo U44. La provenienza temporale dei dati iniziali resta da dimostrare. Le varianti U47 e i mesi successivi a giugno 2026 esulano da questo confronto.

## Riscontri

| Passaggio | Verifica svolta | Dipendenza mantenuta |
|---|---|---|
| U76 | 82 mesi per area, 177.120 righe candidate. Coincidono tutti i ranghi, inclusi i valori assenti. W19 legge 100.471 righe TR, 6.068 USA e 11.726 EU. | Ammissioni W07, date locali F29, punteggi OLC99/100 USA, componenti intermedie Return e Hybrid W07 e coda W06 per EU e TR. |
| U109 | Ricostruiti 269 piani attivi su 271, con due date iniziali senza posizione. Nomi e ordine coincidono con EQ14. Su dati troncati al 14 giugno 2024 coincidono tutti i 179 piani attivi disponibili. | Movimenti del conto donatore e valorizzazioni W09, scelte U91, elementi U94 e famiglie storiche. |
| M4, M5 e M6 | Rifatti i fit a partire dai pannelli F29 e dal calendario M5. Riconciliate 75.476 righe di valutazione M4/M5, 33.304 coppie M6 di cui 26.596 con previsione di rendimento. Il massimo scarto osservato sulla colonna D_LIST di M5 è 2,31 × 10⁻¹⁴. Per M6 è inferiore a 10⁻¹⁶ su previsioni ed esiti. | Coppie e calendario M5 controllati con U109. Le serie sono quelle dell'archivio F29. Il controllo sulle maturazioni confronta date, senza risolvere gli orari. |
| F7 | Ricalcolate le calibrazioni su 86 proposte DD0. Tutti i 271 piani coincidono con ET12. Quattro cambiamenti su TR il 2 e 9 agosto 2023, il 3 gennaio 2025 e il 2 luglio 2026. Nessuno negli USA o in EU. | Verifiche al 14 giugno 2024 con prezzi troncati e al 30 giugno 2025 e 2 febbraio 2026 con esiti successivi oscurati. |
| Sostituzioni | 8.339 formazioni attive per regola sui 93 universi. Per D e NO_CLUSTER coincidono nomi, attributi e modalità giornaliere con W19. Per ciascuna regola, 558 controlli con prezzi troncati alla vigilia della seconda seduta di gennaio dal 2021 al 2026. | Maschere W17/W19, priorità U76, famiglie, eventi ET12 e disponibilità ET119 mantenuti fissi durante i tagli. |
| S11 | Ricalcolate le etichette con il simulatore ET182, ristimato il modello congiunto sulle tre aree. Su 6.014 formazioni, 3.405 stime valide e 814 inversioni dei pesi del quarto voto. Nessuno scarto contro W23. Tutti i 372 controlli trimestrali sui 31 gruppi passano nascondendo gli esiti non maturi. | Griglia storica W16 e distanze dello stop W23-I archiviate. Le inversioni dei pesi non sono ordini. |

Il numero di tagli S11 si ripete per area nel CSV perché ciascuna regressione combina le tre aree. La ripetizione del segnale sulle 30 metà per area misura la sensibilità alla composizione. Le osservazioni si sovrappongono.

## Effetto del calendario europeo

U109 verifica la riserva con U76 originaria. W19 in EU applica la revisione F29 per 79 date e torna alla fonte originaria per le ultime tre. Le due graduatorie differiscono in **753 celle su 13.530**, concentrate nella prima seduta di gennaio del 2020, 2021, 2022, 2025 e 2026. I dati F29 delle singole sedi sono stati riscontrati con le chiusure europee archiviate alle date locali indicate.

Come diagnosi aggiuntiva, applicando la vecchia graduatoria a W19 con tutti gli altri ingressi fermi, i nomi del catalogo EU intero restano identici nelle 82 formazioni. La doppia conferma delle famiglie cambia su cinque date, la riserva sul solo 2 gennaio 2020. Nelle 30 metà cambiano i nomi in 110 delle 2.460 formazioni per ciascuna regola. La prova non sceglie una versione né stima l'impatto sul patrimonio. Per riprodurre BP e H conservare la versione specifica di ciascun passaggio.

## Riproduzione

Preparare prima le griglie della replica F03 e i piani W19 di riferimento. La cartella indicata come secondo argomento deve contenere D2 con et119, et12, et182, prova, inputs/Perseo_F29, tmp/trail.so e tmp/prices_AREA.npz, oltre a W19/privato/piani. Sul sistema di replica Python 3.12, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0, da una directory temporanea vuota eseguire `bash /percorso/ripeti.sh /archivi /radice_F03`. Il primo argomento è l'albero privato degli archivi elencati in fonti.sha256. Verificare codice e archivi prima dell'esecuzione, che usa anche oggetti pickle e librerie native storiche. Gli ZIP restano privati.

I risultati aggregati della replica sono i CSV inclusi. I file giornalieri e le matrici rigenerate in nuovi restano locali. Le differenze di piattaforma possono richiedere il confronto numerico dei CSV alle tolleranze specificate nei programmi. I riscontri sono stati eseguiti per fasi. Lo script raccoglie la procedura e confronta i risultati con le tabelle depositate.


Per il solo controllo U47 usare una seconda directory vuota e `bash /percorso/ripeti47.sh /archivi /percorso/PERSEO_U47_TEST_SU_U44_20261128.zip`. Servono anche scikit-learn 1.8.0, Git, tar e unzip. La radice degli archivi deve contenere Perseo_W08.zip, Perseo_W09.zip e i quindici ZIP elencati nelle prime quindici righe di `W08/stati/fonti.sha256`. Il programma verifica queste impronte e usa la preparazione W08 limitata agli ingressi del periodo. Il bundle incrementale U20–U27 segnala delta irrisolti fuori dal sottoalbero di ricerca. La procedura estrae l'albero richiesto e controlla il rapporto U27. La replica si interrompe al primo scarto. In `u47.csv` la colonna giorni_w09 vale zero a 30 punti base perché il blocco W09 esegue soltanto il caso a 15.
