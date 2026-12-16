# Perseo · Quanto conviene allargare la coppia?

**AD02 e AD02B · 16 dicembre 2026 · USA, Europa e Trade Republic**

**La prova lascia E14 come candidata di ricerca e UNICA come riferimento ufficiale.** Allargare la selezione in base alla stabilità dei vincitori recenti ha peggiorato il rendimento in tutti e tre i panieri. Mantenere il favorito e scegliere liberamente gli altri ETF ha migliorato il risultato europeo di 0,76 punti annui. Basta escludere febbraio 2022 per perdere quel vantaggio. Sullo stesso storico, puntare solo sul favorito ha reso di più ma ha prodotto perdite più profonde in tutti i panieri.

I risultati riguardano due modi precisi di decidere quanti ETF detenere e come pesarli. **Il numero ottimale resta aperto.** Il limite più evidente è la capacità di riconoscere in anticipo quali alternative meritino di entrare nella coppia. Nessun aggiornamento operativo, nessun ordine reale.

## Il confronto sul conto

58 mesi, da gennaio 2022 a ottobre 2026. Ogni cella indica **rendimento annuo composto / massimo calo dal picco**, in percentuale. Si usano le valorizzazioni alle aperture dal 3 gennaio 2022 al 2 novembre 2026, con costi e protezioni, prima delle imposte. I massimi cali infragiornalieri possono essere più elevati.

| Regola | USA | Europa | Trade Republic |
|:--|--:|--:|--:|
| UNICA · ufficiale | 50,30 / −24,84 | 24,36 / −18,83 | 43,69 / −26,31 |
| **E14 · coppia candidata** | **56,87 / −20,98** | **25,16 / −17,33** | **54,44 / −26,25** |
| Solo · favorito a pieno peso iniziale | 66,28 / −27,92 | 29,57 / −19,77 | 58,13 / −30,37 |
| SoloCap · favorito e liquidità | 53,27 / −21,72 | 26,92 / −17,32 | 50,03 / −26,88 |
| Equal2 · coppia al 50/50 con limite | 41,86 / −21,39 | 21,20 / −14,90 | 47,55 / −23,88 |
| **V80 · selezione e pesi per voti** | **9,36 / −41,53** | **0,16 / −34,15** | **13,78 / −36,31** |
| KOnly · numero di V80, graduatoria originale | 37,68 / −18,48 | 17,52 / −20,19 | 35,68 / −25,56 |
| C2 · massimizzare il favorito tra i due | 48,95 / −20,98 | 23,48 / −17,33 | 53,09 / −26,25 |
| **CLibera · favorito e fino ad altri nove ETF** | **45,06 / −26,19** | **25,92 / −16,48** | **49,15 / −25,12** |

![Scarto annuale da E14 per sei regole nei tre panieri](crescita.svg)

[Dati AD02](out/accounts.csv) · [Dati AD02B](out/accounts_b.csv) · [Anni AD02](out/years.csv) · [Anni AD02B](out/years_b.csv). Scarti calcolati sui dati prima dell'arrotondamento. Il 2026 comprende dieci mesi.

## 1. La stabilità recente aiuta a scegliere?

Per ogni piano ho conservato i due titolari ordinati da F7 e aggiunto fino a otto sfidanti della lista ORIG secondo [ET28](../et28/README.md). Ho ricampionato 2.000 volte le ultime 63 variazioni logaritmiche delle chiusure disponibili prima del piano, in blocchi circolari di cinque osservazioni comuni agli ETF. A ogni ripetizione vince il rendimento cumulato maggiore. I pareggi seguono l'ordine originale.

V80 prende il minor numero di ETF necessario a raccogliere l'80% dei voti. Divide il capitale in proporzione ai voti raccolti da questi ETF. Ho scelto la soglia prima del calcolo, con controlli al 70% e al 90%. Una frequenza di vittoria descrive quanto è stabile il primato passato. La sua utilità futura va verificata separatamente.

| Esito di V80 sui 58 primi piani | USA | Europa | TR |
|:--|--:|--:|--:|
| ETF medi e intervallo | 3,03 (1–6) | 3,22 (1–6) | 3,02 (1–5) |
| Mesi con 1 / 2 / almeno 3 ETF | 3 / 16 / 39 | 4 / 13 / 41 | 4 / 12 / 42 |
| Peso medio fuori dalla coppia | 82,2% | 67,2% | 73,9% |
| Mesi senza nessuno dei due titolari | 31 | 16 | 27 |
| Numero equivalente tenendo conto delle correlazioni | 1,79 | 1,53 | 1,51 |

V80 cambia quasi sempre i nomi del portafoglio. Per capire cosa costa questa scelta ho separato tre effetti.

- **Nomi.** Assegnando gli stessi pesi in ordine decrescente ai primi ruoli originali (RoleWeights), il CAGR risale a 41,75%, 20,16% e 40,28%. Il divario con V80 è particolarmente netto in Europa e TR.
- **Pesi.** Mantenendo i nomi di V80 a pesi uguali (EqualNames), si arriva a 9,60%, −0,78% e 18,48%. Tutte le bande a sei mesi del confronto con V80 includono zero. Anche togliere il limite di rischio (V80Raw) lascia il rendimento molto sotto E14.
- **Numero.** KOnly mantiene i primi K ruoli di ET28. Ai primi due assegna insieme 2/K ripartito secondo il loro peso storico, a ogni altro 1/K. Con K uguale a uno resta il favorito. I divari di CAGR da E14 sono −19,19, −7,64 e −18,76 punti. Le alternative V70 e V90 perdono in tutti i mercati contro entrambi i riferimenti.

Le regole possono cambiare anche riserva, stop e operazioni successive. Questi confronti individuano dove nasce la differenza economica senza isolare una causa unica. Spostando circolarmente il calendario di K, quello originale batte 41 delle 57 rotazioni negli USA, 22 in Europa e 5 su TR. Le rotazioni sono dipendenti e servono solo da controllo storico. In questa diagnosi K resta fisso nelle revisioni dello stesso mese, perciò su TR si parte dal 34,77% anziché dal 35,68% di KOnly.

[Lista e voti](out/votes.csv) · [Piani](out/plans.csv) · [Composizione](out/allocations.csv) · [Soglie](out/thresholds.csv) · [Rotazioni](out/rotations.csv) · [Sintesi del calendario](out/timing.csv)

## 2. Il segnale prevede il mese successivo?

Ho confrontato i voti con la graduatoria dei rendimenti **lordi** fra l'apertura del piano principale e quella del piano seguente. I 54 mesi comuni escludono quattro esiti mancanti su TR, a luglio 2022, luglio 2024, aprile e maggio 2025, sempre su un candidato escluso da V80. Il conto conserva i 58 mesi. Nessuna sostituzione per esito mancante.

| Misura sui 54 mesi | USA | Europa | TR |
|:--|--:|--:|--:|
| Correlazione media dei ranghi, Spearman | −0,025 | −0,004 | −0,007 |
| Intervallo simultaneo al 95% | [−0,166, +0,117] | [−0,169, +0,160] | [−0,129, +0,115] |
| Il primo per voti è il migliore del piano | 6/54 | 9/54 | 6/54 |
| V80 meno media della rosa, punti per piano | +0,43 | −0,02 | −1,39 |
| Coppia originale 50/50 meno media della rosa | +2,21 | +1,43 | +1,54 |
| **V80 meno coppia 50/50** | **−1,78** | **−1,45** | **−2,93** |

I voti non mostrano capacità di ordinare i rendimenti successivi. Su TR la perdita contro la coppia resta distinta da zero alle tre lunghezze di blocco. A sei mesi la banda va da −5,61 a −0,25 punti per piano. L'analisi [ET63](https://github.com/AM1975MA/Test/blob/def5d648a453bb1c57a233fcaf6b4a527edb3070/research/perseo_20261124/et/et63/README.md), arrivata durante questa prova, confronta la coppia con il caso su 51 mesi comuni e lascia incerto l'ordine tra i due. I campioni si sovrappongono e hanno filtri diversi. Le due analisi non costituiscono repliche indipendenti.

[Esiti mensili](out/outcomes.csv) · [Medie, periodi e primi posti](out/predictive.csv) · [Bande delle 12 misure predittive](out/predictive_bands.csv)

## 3. E se si conservasse il favorito?

Ho formulato AD02B **dopo aver visto AD02**. L'obiettivo scelto è dare al favorito F7 il massimo peso compatibile con la varianza stimata della coppia E14. C2 usa soltanto i due titolari. CLibera può usare tutti gli ETF ammessi, con pesi positivi che sommano a uno, senza leva. La soluzione esamina i sottoinsiemi possibili, azzera i pesi inferiori a un milionesimo e ricontrolla rischio e pesi. Nessun ripiego in 388 piani. Questo criterio presume che valga la pena privilegiare il primo.

![Numero di ETF per ogni piano di V80 e CLibera](numero.svg)

| CLibera sui primi piani | USA | Europa | TR |
|:--|--:|--:|--:|
| ETF medi / massimo | 2,93 / 7 | 2,60 / 6 | 2,53 / 7 |
| Mesi con 1 / 2 / almeno 3 ETF | 11 / 12 / 35 | 9 / 23 / 26 | 10 / 23 / 25 |
| Quota media al favorito | 85,6% | 87,2% | 86,3% |
| Quota del favorito in E14 | 72,0% | 71,0% | 72,0% |
| Numero effettivo per peso, CLibera | 1,38 | 1,33 | 1,35 |
| Numero effettivo per peso, E14 | 1,67 | 1,70 | 1,67 |

**Più ETF in portafoglio possono accompagnarsi a maggiore concentrazione.** Il numero effettivo per peso è la media di 1/Σw² sui piani prima delle difese. Vale due per due metà uguali. La misura con correlazioni nella prima prova usa 1/(wᵀRw), con R matrice di correlazione stimata. È una misura approssimativa di diversificazione.

**Il caso europeo.** Il 1° febbraio 2022 E14 proponeva EXV6.DE ed EXV5.DE al 66,7% e 33,3%. CLibera proponeva EXV6.DE e IBCL.DE all'89,7% e 10,3%. Stesso numero di ETF. Il conto mensile ha reso +6,06% contro +2,32%. Togliendo quel solo contributo il vantaggio cumulato di CLibera passa da +2,94 a −0,65 punti logaritmici. Senza i tre mesi più favorevoli scende a −7,01. Con ritardo e maggiori attriti insieme, il vantaggio di CAGR diventa −0,35 punti. La rimozione è una diagnosi contabile sui differenziali, senza rieseguire la strategia.

**Il controllo più semplice.** Il favorito da solo aumenta il CAGR di 9,41, 4,41 e 3,68 punti. Il calo massimo peggiora di 6,94, 2,44 e 4,13 punti. Con liquidità sufficiente a limitare il rischio stimato, il vantaggio si inverte negli USA e su TR. In Europa SoloCap resta a +1,76 punti di CAGR, almeno +0,99 negli stress dopo arrotondamento, ma perde 3,25 punti logaritmici senza i tre contributi maggiori. Sono controlli descrittivi. Una regola locale selezionata oggi sfrutterebbe ancora lo stesso storico.

[Piani di AD02B](out/plans_b.csv) · [Concentrazione](out/allocations_b.csv) · [Mesi di AD02](out/months.csv) · [Mesi di AD02B](out/months_b.csv)

## 4. Robustezza, incertezza e soglia decisionale

Servivano, su ciascun paniere contro E14 e UNICA, almeno +0,50 punti di CAGR, nessuna perdita relativa negli stress, peggioramento del calo massimo entro un punto in ogni scenario, vantaggio positivo senza i tre mesi migliori e bande favorevoli. Per V80 era richiesto anche il segno positivo alle due soglie vicine. V80 fallisce già sul CAGR in tutti i panieri. CLibera fallisce negli USA e su TR già sul CAGR, in Europa sullo stress congiunto e sulla concentrazione. C2 resta sotto E14 ovunque.

| Differenziale contro E14 | Media log annualizzata | Banda simultanea 95% | p corretto | ΔCAGR nello stress peggiore |
|:--|--:|--:|--:|--:|
| V80 USA | −36,05 | [−73,26, +1,15] | 0,0654 | −47,66 |
| V80 Europa | −22,27 | [−36,65, −7,88] | 0,00025 | −26,69 |
| V80 TR | −30,53 | [−53,25, −7,81] | 0,0032 | −40,70 |
| CLibera USA | −7,82 | [−20,53, +4,89] | 0,5630 | −11,88 |
| CLibera Europa | +0,61 | [−5,35, +6,57] | 1,0000 | −0,35 |
| CLibera TR | −3,48 | [−10,33, +3,36] | 0,7959 | −5,54 |

La media annualizzata è 12 volte la media mensile delle differenze di log rendimento, moltiplicata per 100. Lo scarto tra CAGR è espresso in punti percentuali. Ho ricampionato 12.000 volte blocchi circolari di sei mesi, con sensibilità a tre e dodici, usando gli stessi mesi per tutti i mercati e preservando i buchi del calendario. Ho corretto per il massimo assoluto standardizzato in tre famiglie separate di 18 confronti AD02, 12 predittivi e 21 per AD02B. Seme 20261216. A sei mesi dieci confronti su 18 di AD02 sono negativi con intervallo sotto zero, nessuno è positivo con intervallo sopra zero. Per V80 contro E14 negli USA soltanto la banda a sei mesi include zero.

Lo storico è stato usato più volte nella ricerca. Le correzioni coprono i confronti dichiarati dentro ciascuna famiglia. Non coprono tutte le idee provate nel progetto. Tre panieri correlati, 58 mesi e numerose simulazioni della stessa storia non forniscono una conferma prospettica. Un intervallo che attraversa zero lascia incerto anche il segno. Per la prossima verifica manterrei fermi i titolari e registrerei in anticipo sui mesi nuovi il vantaggio netto atteso di cambiare il peso del secondo rispetto a E14 e 50/50.

[Confronti e rimozione degli estremi](out/comparisons.csv) · [Bande AD02](out/bands.csv) · [Confronti AD02B](out/comparisons_b.csv) · [Bande AD02B](out/bands_b.csv)

## 5. Dati ed esecuzione

- 10.000 iniziali per conto, USD in USA ed EUR in Europa e TR. Storia di avvio dal 2020. Calendario D2, 174 piani mensili e altre 20 revisioni TR con titolari aggiornati e sfidanti dell'ultima rosa. I piani di confronto usano lo stesso motore [ET28](../et28/core.py), con Freno, riserva, protezioni, rientri e limite al superstite se il piano comprendeva più ETF. Il conto UNICA conserva le sue regole originali.
- La selezione richiede almeno 50 variazioni comuni valide. Gli sfidanti vengono ammessi in ordine. Scartate 0, 11 e 19 candidature, senza ripiego della coppia per dati insufficienti. Le lacune comprimono i blocchi di cinque osservazioni. La covarianza Ledoit–Wolf del motore usa gli ultimi 63 rendimenti e sostituisce i mancanti con zero per il calcolo del rischio. Il limite riduce proporzionalmente l'investimento se necessario e lascia il residuo in liquidità infruttifera. Limita la stima iniziale, senza garantire il calo o la volatilità effettiva.
- Costo di 15 punti base per lato più 1 per ordine, quote frazionarie. Cinque stress separati prevedono 30 punti base, ritardo di una seduta, entrambi con altri 10 punti base sugli stop, quantità intere oppure stop rinviato sui nuovi acquisti. Le serie temporali delle decisioni precedono gli esiti. La data riportata dagli archivi non certifica l'orario preciso di pubblicazione.
- [Copertura](out/coverage.csv) e limiti del motore. In Europa si usa la lista alternativa d'archivio da agosto a ottobre 2026. La deduplicazione per famiglia dipende dalla mappa disponibile, con attribuzione non risolta per XSD e IE00B77D4428. Su TR nel caso base E14 ha nove giornate valorizzate con dati precedenti, V80 quattro e CLibera nove. KOnly e RoleWeights su TR hanno anche un blocco di ribilanciamento ciascuno. I campioni storici, la disponibilità presso il broker e i prezzi effettivamente ottenibili restano da certificare.
- Per l'esposizione usare **opening_invested** in [checks.csv](out/checks.csv). Ho ricostruito la cassa dai controvalori firmati e dalle commissioni prima degli ordini di ogni apertura. Il campo storico exposure del motore può includere cassa sintetica. In ordine USA, EU, TR l'investito medio effettivo vale 90,62%, 90,21%, 95,20% per E14, 78,52%, 82,43%, 85,09% per SoloCap e 76,65%, 84,60%, 79,59% per V80.

## 6. Traccia verificabile e replica

La domanda segue la [revisione AD01](https://github.com/AM1975MA/Test/blob/e381b699b85ab17b4fc062970c536bdd3464102f/research/perseo_20261124/et/audit_data_20261216/README.md). La base di calcolo è [69a1f5c](https://github.com/AM1975MA/Test/commit/69a1f5c37b81af8d8a96cbe1879e9ab87248bf28). Ho registrato le ipotesi prima di ciascuna prova e depositato i piani prima di simularne i conti.

| Prova | Protocollo | Piani congelati | Conti |
|:--|:--|:--|:--|
| AD02 | [Scheda e chiarimenti](https://github.com/AM1975MA/Test/blob/d66df2c52f3801954795dd639a7419ea9ab88393/docs/perseo/esperimenti/2026-12-16_AD02_v1.md) | [2.328](https://github.com/AM1975MA/Test/commit/fa1126c082ef4254ec03b956ccedac39c200857a) | [216](https://github.com/AM1975MA/Test/commit/414c3a4306dc0da3d4c6215ac95ae1b6481a8fae) |
| AD02B | [Estensione esplorativa](https://github.com/AM1975MA/Test/blob/8ff025a15708b75a4d487561db73399bbfc5bb58/docs/perseo/esperimenti/2026-12-16_AD02B_v1.md) | [388](https://github.com/AM1975MA/Test/commit/6733123fa7ef64432c73b60babdea510950f2932) | [36](https://github.com/AM1975MA/Test/commit/039d898fa2fd147e7fc2d1efd0bfa79332bddc4f) |

I controlli separati sui dati, sui conti e sulle statistiche hanno riguardato AD02. Per AD02B ho svolto verifiche interne. E14 e UNICA sono riconciliate con ET55 nei sei scenari e, per il caso base, anche su curve e ordini. La replica completa ha riprodotto esattamente [110 file](outputs.sha256). Su 252 curve sono state verificate 436.968 valorizzazioni, 139.740 esecuzioni simulate dall'avvio, di cui 103.214 nel periodo valutato e 6.712 stop. I conteggi sommano varianti e scenari, con eventi ripetuti. Errore massimo su CAGR, calo massimo e log rendimenti mensili inferiore a 1,1 × 10⁻¹³.

**Controlli pubblici** dalla radice di Test su Linux, con Python, NumPy e pandas. Le [tabelle compresse](tables/) contengono le curve e gli ordini privi di prezzi unitari e quantità. Consentono di verificare le spese, la cassa e le metriche dei conti.

~~~bash
cd research/perseo_20261124/et/ad02
python validate.py
sha256sum -c outputs.sha256
~~~

**Replica integrale** in una copia di lavoro dalla radice di Test. Richiede gli archivi privati autorizzati Perseo_ET12_ET14_Ricerca.zip, Perseo_ET20_Ricerca.zip e Perseo_Q_Ricerca_20261213.zip nella stessa directory. Il programma controlla [le impronte degli archivi](../et55/inputs.sha256) e [i file del motore e dei riferimenti](inputs.sha256), estrae solo i file necessari in una directory temporanea e rigenera i risultati. Nessuna quotazione privata è stata aggiunta al repository.

~~~bash
python research/perseo_20261124/et/ad02/replica.py /percorso/archivi
~~~

Ambiente usato per la replica esatta su Linux con fork e asserzioni attive. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, Matplotlib 3.10.8. Versioni diverse possono modificare gli ultimi decimali o la serializzazione. [Log](replica.log) · [Codice e risultati verificati](https://github.com/AM1975MA/Test/tree/42a8cc9533b571fd01aa15c31ff20760b22f9e32/research/perseo_20261124/et/ad02/).
