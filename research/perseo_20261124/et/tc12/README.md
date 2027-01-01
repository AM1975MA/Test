# TC12 · Quando rientrare in Z

Perseo ETF · 1 gennaio 2027 · Esperimento retrospettivo collegato a TC11. **Mantenere Z e I150.** Fra i nove incroci confermati dall’utente nessuno aumenta insieme saldo e rendimento ordinario e preserva ogni picco in TR o USA con due sedute di ritardo. In EU il calendario principale non contiene picchi al +10%. Il risultato da verificare su nuove date è il rientro condizionato TR dopo almeno otto sedute. Il giorno esatto è fragile.

## I nove incroci

[Griglia completa](out/griglia.csv) · [Piano iniziale](PIANO.md) · [Controlli sui calendari](out/robustezza.csv). I tre ingressi sono F_PC, sostituzione con la coppia PC quando la continuità ponderata di Z è nulla o negativa, SoloP_A, solo secondo ETF in assenza di allarme completo TC10 per il +10%, e T_A, solo secondo ETF a ogni occasione. La continuità è la media dei segni giornalieri a 21 sedute sui due ETF in programma in Z, combinata con i loro pesi. PC sceglie i due candidati più continui nel quinto a maggiore probabilità di movimento estremo. A conserva il primo ETF di Z ed evita duplicati. Rosa TC11 congelata alla vigilia, almeno tre idonei, ADV21 almeno un milione. Pesi, componente indice, stop e limiti restano attivi. Se il primo piano è identico non si interviene.

Rientrare dopo cinque segnali (D05), alla prima nuova chiusura con continuità positiva (F21) o al primo vantaggio dei titoli di Z rispetto all'alternativa sui rendimenti ponderati a cinque sedute (REL5). Fine mese come scadenza. La tabella mostra lo scarto del saldo finale da Z in euro in c2.

| Area e ingresso | D05 | F21 | REL5 |
|---|---:|---:|---:|
| TR · F_PC | +1.685 | +1.063 | +1.177 |
| TR · SoloP_A | +45 | +50 | −129 |
| TR · T_A | −1.438 | −450 | −582 |
| USA · F_PC | +1.295 | +476 | +2.478 |
| USA · SoloP_A | −31 | −138 | −138 |
| USA · T_A | −1.497 | −1.968 | −1.548 |
| EU · F_PC | −325 | +415 | −376 |
| EU · SoloP_A | +15 | −7 | −140 |
| EU · T_A | −9 | +89 | +119 |

- In TR cinque incroci migliorano saldo e ordinari in c2. Nessuno preserva il composto forte. Con PC per cinque sedute si passa da −18,07% a −11,53% negli ordinari e da +162,35% a +158,32% nei picchi.
- Negli USA cambiare la coppia per cinque sedute porta a 32.871 € contro 31.576 €, ordinari +14,74% contro +10,26%, picchi +160,90% contro +160,82%. Tre picchi su sei inferiori, scarto peggiore −0,09 punti. Solo due cambi, aprile 2025 e aprile 2026. A una seduta il saldo c1 perde 2.116 € contro Z, mentre in s2 i picchi passano da +152,10% a +151,48%. Il rientro REL5 migliora maggiormente gli ordinari in c2, ma i picchi scendono a +155,19%.
- In EU F_PC con F21 supera i due saldi e migliora gli ordinari in 84/84 combinazioni di scenario ed età della rosa. In c2 chiude a 15.108 € contro 14.693 €, composto +72,62% contro +67,88%. Nei cinque mesi di Z c1 da almeno +5% il composto c2 è +40,71% contro +40,43%. In s2 +34,08% contro +34,90%. Se si definisce il picco sullo Z di ciascuno scenario, febbraio 2026 è l'unico in c2 e scende da +11,00% a +8,90%.

## TR · Che cosa accade durante il rientro

Nello scenario c2 a maggio 2026 il cambio mensile fa +12,01% contro +21,68% di Z. Il 5 maggio la versione mensile finisce con il 3,95% investito contro il 95,87% di Z. Il motore dimensiona gli acquisti sulla cassa già disponibile, prima di incassare le vendite, e limita il prezzo d'asta. Fra le aperture del 5 e del 6 maggio il conto guadagna +0,02% mentre Z guadagna +4,83%. Il giorno dopo la quota investita è ancora al 17,80%. Gli ordini di rientro e il ripristino dell’esposizione sono due momenti distinti. Nel cambio isolato di aprile il differenziale passa da −53,52 pb all'apertura prevista di rientro a −1.048,21 pb cinque aperture dopo. Questo valore comprende l'andamento relativo delle posizioni e i costi. Il conto continuo incorpora anche i cambi precedenti.

**F8M, esplorativa.** Dopo il segnale F_PC alla vigilia del mese, lasciare la coppia per almeno otto segnali. Dall’ottava chiusura mensile, controllare ogni giorno la continuità degli ETF correnti di Z. Se è positiva, ordinare il ritorno. Riservare in ogni caso a Z gli ultimi due segnali del ciclo mensile. Non attendere di osservare il rialzo futuro. Con due sedute di ritardo, il segnale del 14 aprile 2026 corrisponde all’apertura del 16. Il rendimento di maggio è +21,54%. Nei sette interventi le durate sono 13, 19, 8, 18, 8, 8 e 20 segnali, media 13,43.

| Scenario | Saldo Z / F8M | Ordinari Z / F8M | Picchi Z / F8M | Sotto Z | Peggiore scarto | Calo Z / F8M |
|---|---:|---:|---:|---:|---:|---:|
| c1 | 35.029 / 45.906 € | −14,78 / +0,78% | +213,92 / +247,86% | 1/7 | −0,14 pp | −23,60 / −15,97% |
| c2 | 26.654 / 31.779 € | −18,07 / −2,49% | +162,35 / +162,83% | 3/7 | −0,14 pp | −26,02 / −17,26% |
| s1 | 28.876 / 35.272 € | −24,74 / −13,84% | +209,88 / +230,63% | 3/7 | −0,34 pp | −25,42 / −17,66% |
| s2 | 22.310 / 25.961 € | −21,84 / −9,64% | +147,92 / +149,54% | 2/7 | −0,19 pp | −27,54 / −19,16% |

In c2 dodici ordinari su quindici sono migliori. Nel 2025 il composto ordinario passa da +9,84% a +26,18%, da gennaio a ottobre 2026 da −25,41% a −22,72%. I tre scarti negativi sui picchi sono febbraio 2026 −0,00012, maggio −0,13839 e agosto −0,05817 punti. Agosto è sotto +10% anche per Z c2. Limitando il conteggio ai sei picchi propri di Z c2 il composto passa da +138,75% a +139,32%, con due peggioramenti. Lo stallo massimo passa da 186 a 108 sedute.

**Limite decisivo.** La [verifica a 7, 8 e 9](out/vicini.csv) dà +161,69%, +162,83% e +159,90% di picchi in c2, contro +162,35%. Rientrando il 15, 16 o 17 aprile lo scarto del mese da Z è −0,34, +0,33 o −0,98 punti. Il contributo al saldo del singolo cambio di aprile è appena 41 € in c2, ma pesa sul confronto dei picchi. Togliendo i tre interventi più favorevoli rimangono 27.894 € contro 26.654 € di Z e 27.156 € di I150. In c1 senza i tre migliori il saldo resta sopra Z ma sotto I150. Sono simulazioni ricalcolate, non contributi sommabili.

F8M supera i due saldi e migliora gli ordinari in [84 combinazioni su 84](out/estensione/robustezza.csv). Preserva il composto dei picchi in 21/21 c1, 15/21 s1, 13/21 c2 e 14/21 s2. Preserva ogni picco in 0/84. Le età spostano la rosa di 0–20 sedute, mantenendo le date di scelta. In c2 il vantaggio medio giornaliero logaritmico è 3,77 pb, con bande simultanee dell’estensione da −2,41 a +9,95 e da −2,55 a +10,10 pb per blocchi di 42 e 126 sedute. Nessun vantaggio statistico conclusivo. Le durate fisse 6, 8 e 15 mantengono il composto in tutti gli scenari principali, ma non ogni singolo evento. Anticipare sempre di due segnali la fine del mese (M2) arriva a 49.335 € e tutela ogni picco in c1, poi perde 11,17 punti composti sui picchi in c2.

## Valore economico, durata e rientro stimati

[Ipotesi recuperate dalla risposta finale TC11](IPOTESI.md) · [Addestramento](out/addestramento.csv) · [Conti](out/modelli.csv) · [Diagnosi](out/diagnosi.csv). Queste previsioni integrano le nove regole confermate. La regressione ridge ha penalità 100, con standardizzazione sul passato, valori limitati a quattro deviazioni standard ed interazioni. Si usano soltanto etichette completate da almeno cinque sedute prima della prima stima del mese. Da 64 a 316 origini area-data raggruppate e correlate, ogni cinque sedute, da 366 a 1.845 esempi per stima. Confronti dalla stessa storia di Z. Il valore medio fra c1 e c2 è la differenza netta a 26 sedute più una penalità pari all’eventuale differenza negativa a 21 se il riferimento Z c1 guadagna almeno il 10% a 21. Si penalizza quindi due volte una perdita persistente su un picco. I risultati di calendario sono aggiornati sul conto effettivo.

| Ipotesi in c2 | TR | USA | EU |
|---|---:|---:|---:|
| Z | 26.654 € | 31.576 € | 14.693 € |
| I150 | 27.156 € | 29.763 € | 14.610 € |
| V · valore positivo, A o PC fino a 21 segnali | 23.969 € | 26.852 € | 13.919 € |
| D · scelta anche fra 5, 10 e 21 | 25.630 € | 29.852 € | 13.407 € |
| ZV · ingresso V e rientro previsto | 24.790 € | 30.952 € | 13.796 € |
| ZD · ingresso D e uscita anticipata | 25.420 € | 30.878 € | 13.407 € |

La terza previsione rivaluta alle chiusure 5, 10 e 15 se convenga tenere altri cinque segnali. Usa il differenziale maturato all'apertura e cassa e posizioni aggiornate a chiusura, rispetto a Z. Si esce al primo valore non positivo o alla scadenza. In USA ZV recupera 4.100 € rispetto a V, ma perde 625 € rispetto a Z. La previsione di attesa in TR, USA e EU ha errore assoluto medio di 294, 310 e 134 pb, contro 254, 313 e 104 per valore nullo. Confronti isolati su 123, 117 e 108 opzioni, escluse le code finali incomplete di ottobre 2026. I dati residui di conto non migliorano sistematicamente l’errore rispetto alla stima senza stato. La stessa uscita prevista sull'ingresso F_PC di TR porta a 27.606 € in c2 e riduce i forti a +158,12%.

Nei controlli il suffisso 0 toglie la penalità. Dmin usa il peggiore fra c1 e c2. Zgiorno valuta più spesso la stima di attesa addestrata ai tre passi. Zsenza omette cassa, distanze e differenziali maturati. Il codice Z_ seguito dall'ingresso TC11 attiva solo la previsione del rientro. Per distinguere 21 segnali dal mese intero, il controllo dei mesi lunghi usa un percorso separato. Per esempio a gennaio 2025 in TR A rende 80,17 pb più di Z col limite e 91,19 pb in più sui 22 segnali. L'uguaglianza inizialmente richiesta tra durate diverse ha fermato la prima esecuzione prima delle stime. Ripetuta la verifica a durata uguale su tutte le origini.

## Perimetro e replica

Conti in euro da 10.000 € il 2 aprile 2024 al 2 novembre 2026. Il saldo e il calo includono il periodo iniziale. Le alternative seguono Z fino a gennaio 2025. I150 è autonomo dall’inizio. I composti misurano i 22 mesi attivi, fino a ottobre 2026, da apertura ad apertura. Il calendario principale dei picchi è fissato ex post su Z c1 in euro, con soglia +10%. Ogni scenario confronta le alternative con il proprio Z negli stessi mesi. Colonne proprio_ per soglia ricalcolata nello scenario, cinque_ per +5% di Z c1. Ordinari significa tutti gli altri mesi, perdite incluse. Aggregato richiede saldo e ordinari superiori e composto dei picchi almeno pari. Pieno aggiunge ogni singolo rialzo. Soglia numerica di 10⁻¹⁰ log, nessuna tolleranza economica. Se mancano eventi l'esito resta vuoto.

Motore TC09, quote intere e valuta storica di riferimento USA. c1 e c2 a una e due sedute, fisso 1 locale e 15 pb per lato, limite ai volumi 10%, scarto sugli stop 10 pb. s1 e s2, 30 pb, 1%, 50 pb. Prezzi di apertura e volumi giornalieri simulati, senza imposte, costi di conversione o liquidazione finale. Cataloghi retrospettivi, TR ed EU correlati. I 21 calendari e i 4 scenari non sono campioni indipendenti. Le bande usano 4.999 ricampionamenti circolari simultanei per area entro ogni famiglia, non coprono l’intero processo di ricerca. I risultati non autorizzano modifiche operative.

[Verifiche](out/controlli.csv) · [TradingCalc](out/tradingcalc.csv) · [Ulteriori controlli](out/tradingcalc2.csv) · [Replica](replica.txt). Stesso motore e sette archivi di TC11. In cartella privata vuota estrarre il pacchetto e usare dalla sua radice `bash t12/replica.sh /percorso/archivi`. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, SciPy 1.17.0, pyarrow 25.0.1, Linux con fork. Le risposte TradingCalc 2.17.0 sono incluse nel pacchetto. Per ricreare l'interfaccia usare `python t12/rapporto.py Perseo_TC12.html`. I nomi, i piani e i movimenti simulati sono solo nell'archivio privato. Il rapporto interattivo include tutte le nove combinazioni per area e scenario, i controlli e i mesi. I file CSV di dettaglio sono nella cartella out del pacchetto.

**Ripresa.** Registrare prima delle aperture il valore di F e le date di scadenza. Tenere F8M su TR come confronto sperimentale, con inizio a 7 e 9 come controlli immutati. Conservare F_PC con F21 su EU per verificare i prossimi mesi forti. In USA la coppia per 5 sedute richiede nuove occasioni oltre i due aprili. Riaprire la scelta solo su nuove date con esecuzioni realistiche e tutela dei picchi individuali.
