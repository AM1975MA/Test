# ETF-RD-G4 · Che cosa apporta valore in W

**31 dicembre 2026 · Esito di ricerca.** Mantenere F13 Z come riferimento. Conservare il rapporto tra importo e capienza come indicatore di rischio di esecuzione. W resta in simulazione. La sostituzione integrale fallisce la verifica di stabilità e non risolve la stagnazione TR nello scenario principale.

## Quanto serve la liquidità relativa

Sulle 152 proposte TR con esito osservabile, una esclusa perché troppo recente, un ordine superiore all'1% del volume mediano precedente valorizzato all'ultima apertura nota segnala 46 delle 47 difficoltà a un mese. Dei 68 casi senza allarme uno solo lascia un residuo. Delle 84 segnalazioni, 38 sono falsi allarmi. La stessa soglia applicata a una futura vendita meno vincolata, al 10%, segnala tutti i 6 casi difficili ma produce 78 falsi allarmi. La taglia che si pensa di dover smobilizzare e il volume a cui si può accedere cambiano l'utilità economica dell'avviso.

Il segnale continuo usa il controvalore richiesto diviso per la capienza. L'importo del piano è il 95% del capitale ombra Z c1 alla vigilia × peso × quota attiva. Si usa la mediana delle 20 sedute precedenti. L'esito a un mese è almeno una quota rimasta dopo cinque tentativi da +22 a +26 sedute, limitati ogni giorno all'1% del minore fra volume disponibile a consuntivo e mediana precedente, in quote intere. La prima finestra futura non condivide volumi con la mediana iniziale. Il segnale è calcolato prima della proposta, l'esito è ricostruito a posteriori.

| Prova TR | Difficili riconosciute | Falsi allarmi | Mancate | AUC |
|---|---:|---:|---:|---:|
| Tutte, regola W | 46/47 | 38 | 1 | 0,943 |
| Cinque volte la mediana giornaliera | 29/47 | 3 | 18 | 0,943 |
| Capacità aggregata delle ultime cinque sedute | 33/47 | 3 | 14 | 0,953 |
| W nei 22 ordinari | 12/13 | 15 | 1 | 0,918 |
| W nel 2022–24 | 20/21 | 20 | 1 | 0,929 |

L'AUC valuta la capacità di ordinare casi facili e difficili. La sola capienza arriva a 0,868 e il solo importo a 0,644. Il rapporto resta a 0,941 sulle prime proposte di 93 ETF e a 0,973 imponendo sempre lo stesso importo di 10.000. Il 97,5º percentile delle 4.999 riassegnazioni di capacità futura entro anno è 0,708. Il controllo mitiga il dubbio che la sola presenza della taglia in entrambi i calcoli spieghi il risultato. Non costituisce un test indipendente. Nelle 30 metà TR l'AUC mediana è 0,966 e il rapporto supera i due ingredienti separati in tutte e 30. In EU 24 difficili su 114, tutte segnalate, 24 falsi allarmi. In USA nessun caso difficile su 122, AUC non stimabile.

[Previsione](previsione.csv) · [Controlli](verifica_rischio.csv) · [Permutazioni](permutazioni.csv) · [Panieri](anticipazione_meta.csv)

## Perché una buona segnalazione non basta a scegliere l'ETF

TR ha 31 coppie con alternativa ammissibile, solo 3 nella medesima famiglia secondo l'archivio W17. Il profilo storico richiede correlazione ≥0,90 sui 63 rendimenti precedenti, radice dell'errore quadratico medio entro metà della volatilità originaria, capienza sufficiente e almeno doppia. W sostituisce all'ingresso. La scelta rimane quella di G3. Tutte le prove mantengono le proposte fissate, senza riaddestramento.

- Alla data standardizzata a un mese e a pari controvalore, 16 residui su 31 scompaiono. Solo 7 di quei 16 cambi migliorano il saldo c1, 10 in c2, 13 in s1 e 9 in s2. Sulle 31 coppie la correlazione di rango tra rischio stimato e residuo dell'originale vale 0,682. Tra lo stesso rischio e vantaggio marginale c1 vale −0,062. In EU i residui passano da 12 su 21 a zero. Solo due proposte in USA.
- Alle date di rotazione del piano restano 30 casi TR confrontabili. Una coppia rimane coinvolta nel piano. Al limite dell'1% con controvalore iniziale uguale le difficoltà passano da 15 a zero in entrambi gli stress. Con le quantità realmente presenti nei conti simulati scendono da 9 a zero in s1, da 10 a zero in s2 e da 1 a zero in entrambe le basi al 10%. In s2 all'avvio erano presenti 29 originali e 28 sostituti. La presenza di zero quote non prova che si sia potuto liquidare un acquisto. L'indicatore sulle cinque sedute precedenti segnala 10 delle 15 difficoltà a pari controvalore negli stress, un falso allarme.
- Sul portafoglio intero la liquidazione indipendente nelle ultime cinque aperture di ciascuno degli 82 cicli, sempre al limite comune dell'1%, riduce il residuo medio in tutte le 30 metà TR per ognuno dei quattro scenari. Restano uscite incomplete. Lo scarto tra fondi invenduti è una misura di rischio di esecuzione, non di perdita patrimoniale.

[Pari importo](pari_importo.csv) · [Rischio e beneficio](rischio_beneficio.csv) · [Rotazioni](rotazioni.csv) · [Uscite](uscite.csv) · [Controllo X1](controllo_X1.csv)

## Risultato economico TR

2 gennaio 2020 – 2 novembre 2026. Capitale 10.000 € in TR ed EU e 10.000 USD in USA, prima delle imposte. Costo fisso 1 per ordine, 15 punti base per lato, limite 10%, penalità stop 10 punti base in c1/c2. Stress s1/s2 con fisso 1, 30 punti base per lato, limite 1% e penalità 50. Il numero indica il ritardo in sedute. I saldi comprendono titoli residui.

| Caso | Saldo Z | Saldo W | W/Z − 1 | Senza tetto | Senza i tre cambi migliori | Invenduto medio Z → W all'1% | Incomplete Z → W |
|---|---:|---:|---:|---:|---:|---:|---:|
| c1 | 96.850 | 95.140 | −1,77% | −2,39% | −4,40% | 14,55 → 11,33% | 35 → 27 |
| c2 | 76.884 | 79.691 | +3,65% | −0,05% | −0,36% | 13,99 → 11,03% | 33 → 28 |
| s1 | 50.808 | 54.948 | +8,15% | −1,69% | −1,37% | 7,49 → 5,82% | 33 → 25 |
| s2 | 38.226 | 43.177 | +12,95% | −0,59% | +1,88% | 6,92 → 5,48% | 32 → 25 |

Senza tetto si annulla solo il limite quantitativo sui volumi positivi. Si conservano oneri, cassa, ritardi, stop, volumi nulli e aperture assenti. Il vantaggio sugli stress resiste alla cancellazione di un singolo cambio per volta, minimo +2,51% e +5,91%. L'esclusione simultanea dei tre maggiori contributi marginali favorevoli per scenario fa fallire s1. I contributi individuali interagiscono ed è necessario ricalcolare il conto. Le esclusioni sono diagnostiche ex post. Con 5.000 e 20.000 a parità di nominativi il vantaggio s1 è +6,73% e +14,39%, in s2 +8,96% e +21,00%. In c1 resta negativo in entrambi i casi.

**Stagnazione.** In c1 TR, fino a fine 2023 +131,97% Z e +130,64% W. Nel 2022–24 +145,90% e +139,69%, con 319 e 416 sedute di stallo contate dal 63º giorno consecutivo sotto il massimo. Nei 22 ordinari, da gennaio 2022 a novembre 2023 escluso luglio 2022, −5,25% e −5,26%. In c2 +0,04% e +2,24%, in s1 −11,02% e −8,69%, in s2 −8,67% e −4,99%. Nei 13 mesi del riferimento storico TR H c1 con rendimento almeno del 10%, c1 Z +803,19% e W +800,69%. Negli altri 69 mesi +7,23% e +5,63%. I gruppi sono fissati a posteriori per la diagnosi. Non sono ingressi della regola.

[Conti](conti.csv) · [Concentrazione](concentrazione.csv) · [Gruppi rimossi](gruppi.csv) · [Diffusione](panieri.csv)

## Che cosa cambia il saldo

Due letture complementari dello stesso differenziale, in punti di logaritmo naturale moltiplicati per 100. Non sommare le due letture.

1. Senza limiti sui due lati, poi con il solo acquisto limitato, la sola vendita limitata e infine entrambi. Dividendo a metà l'interazione fra acquisto e vendita, i 9,54 punti di effetto del tetto in s1 sono 2,90 in acquisto e 6,64 in vendita. In s2 sono 1,47 e 11,30 su 12,77. La vendita prevale in 21 e 20 metà TR. L'interazione è ampia, rispettivamente −11,15 e −14,72. La ripartizione è una convenzione simmetrica. Nei 22 mesi ordinari le vendite apportano +3,71 e +3,88 punti, gli acquisti −1,47 e −0,60. In EU sotto stress prevalgono invece gli acquisti, anche in 21 metà su 30 in entrambi i casi.
2. Ricostruendo i lotti in ordine di acquisto, la differenza di rendimento del sostituto rispetto all'originale sulla quota esposta vale −2,47, −1,70, −3,00 e −2,85 punti in c1/c2/s1/s2. Il resto è spiegato da tempi e quantità, differenze di prezzo di esecuzione rispetto all'apertura e oneri. Le coppie di famiglia diversa spiegano quasi tutto l'effetto nello stress. Non si può equiparare un ETF correlato a una diversa linea dello stesso indice.

**Un cambio che inverte il segno.** La proposta TR di maggiore impatto favorevole in s1 riduce il saldo finale di 2.374 € in c1 e lo aumenta di 2.866 € in s1 rispetto allo stesso percorso senza quel cambio. Ha un rendimento specifico inferiore in entrambi. La diversa quantità eseguibile spiega l'inversione. L'effetto comprende gli ordini successivi. Nomi e profili nella copia privata.

[Basi di calcolo](attribuzione.csv) · [Lati](lati.csv) · [Lati nei panieri](lati_meta.csv) · [Famiglie](famiglie.csv) · [Caso anonimo](caso.csv)

## Decisione e riproducibilità

L'esito fallisce il criterio stabilito prima del test in [G4](https://github.com/AM1975MA/Test/blob/50de67493a4008f22645b6c6ad0c920e8766fd1c/research/perseo_20261124/et/etf_rd_gruppi/g4/PIANO.md). W batte Z nel saldo finale in 19, 18, 17 e 22 metà TR su 30. In EU, eliminando fino ai tre migliori cambi, il vantaggio diventa negativo in tutti gli scenari. In USA due coppie sono troppo poche. Le [bande simultanee](bande.csv) al 95% sullo scarto medio mensile dei rendimenti logaritmici TR includono zero in tutti e quattro gli scenari a blocchi di sei mesi. Per la riduzione del residuo medio le bande c1 e c2 sono [0,20, 6,25] e [0,03, 5,88] punti percentuali con blocchi di sei mesi e comprendono zero a tre mesi. Si usano 4.999 ricampionamenti circolari appaiati per 20 confronti per mercato, senza correggere per tutte le ricerche precedenti. I 90 panieri condividono lo storico. Il volume giornaliero realizzato non certifica la liquidità disponibile alla prima asta. Restano i rischi di selezione e disponibilità del catalogo. Simulazioni interne, nessun nuovo periodo indipendente, nessuna modifica operativa.

**Prossima prova utile.** Prima di ogni nuovo ingresso registrare importo, disponibilità eseguibile e costi dei due strumenti alla stessa ora, verificando il sottostante. Confrontare in ombra mantenimento, quota parziale e sostituzione integrale. Separare esplicitamente la decisione di scegliere il tema dalla quantità eseguibile. Ricontrollare il residuo e il costo di rinuncia ai mesi forti a parità di rischio. Richiedere dati nuovi per promuovere una regola.

Piani successivi, ciascuno registrato dopo il risultato precedente e prima del proprio test. [G4B](https://github.com/AM1975MA/Test/blob/a18e1164ae6530974eb4b5d5435284282a753d0e/research/perseo_20261124/et/etf_rd_gruppi/g4/LATI.md) · [G4C](https://github.com/AM1975MA/Test/blob/aeb933acbf0d2ba0dee9c3994c83201279d9d8c7/research/perseo_20261124/et/etf_rd_gruppi/g4/ANTICIPO.md) · [G4D](https://github.com/AM1975MA/Test/blob/39dafe631e51d58bdd08848c5801637add9c2c71/research/perseo_20261124/et/etf_rd_gruppi/g4/VERIFICA.md) · [G4E](https://github.com/AM1975MA/Test/blob/c9db456d3769e232850dbcaa0c5e01dd51b6417d/research/perseo_20261124/et/etf_rd_gruppi/g4/ROTAZIONE.md).

Usare una cartella pulita contenente g4 e i nove archivi privati elencati in [ingressi.sha256](ingressi.sha256) in una cartella separata. Eseguire `bash g4/run.sh /percorso/archivi` con Python 3.12, NumPy, pandas, SciPy, matplotlib, g++ con C++17, unzip e sha256sum. La tabella di controllo X1 è un ingresso. G4 comprende 1.828 conti, 3.171.800 saldi e 1.733.302 scritture, compresi 744 riferimenti Z/W. G4B comprende 3.000 percorsi con 1.488 controlli ripetuti. Il caso G4E comprende otto percorsi di controllo. Errore massimo di riconciliazione G4 e G4B inferiore a un miliardesimo. Ripetendo da cartella pulita coincidono le 32 tabelle, i 187 archivi numerici, le quattro tabelle di dettaglio, il grafico e il rapporto. [Audit](audit.csv) · [Audit dei limiti](audit_lati.csv) · [Impronte delle tabelle](risultati.sha256).

Nella cartella privata ETF sono disponibili Perseo_G4.html con scenari interattivi, Perseo_G4_caso.png e Perseo_G4_archivio.zip con risultati, script e dettagli delle simulazioni. Su GitHub restano il metodo, gli aggregati e le impronte di controllo. I file grezzi privati di ingresso rimangono separati.
