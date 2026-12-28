# W29 · Ridurre il massimo calo di BP e rafforzare EU

28 dicembre 2026 · Chat ETF «ridurre il drawdown di BP senza sacrificare il CAGR e migliorarne la robustezza su EU». [Piano anteriore ai nuovi risultati](https://github.com/AM1975MA/Test/blob/f0bad210a34fc5adba321230879a2164a05aa221/research/perseo_20261124/et/w29/PIANO.md) · [Ampliamento esplorativo W29B](https://github.com/AM1975MA/Test/blob/763cd2887007c8b222f1e7fd46b1cb12cecc7e69/research/perseo_20261124/et/w29/PIANO_B.md) · [Verdetto completo](https://github.com/AM1975MA/Test/blob/2c6029624b4ffe125cade964b14caf0f007c4a44/research/perseo_20261124/et/w29/verdetto.csv) · [Cataloghi](https://github.com/AM1975MA/Test/blob/a933e50fbdc9843261f2c4f2afa1d08bee708ce6/research/perseo_20261124/et/w29/cataloghi.csv) · [Panieri](https://github.com/AM1975MA/Test/blob/a933e50fbdc9843261f2c4f2afa1d08bee708ce6/research/perseo_20261124/et/w29/panieri.csv).

**Decisione.** Tenere BP come riferimento di ricerca. Delle 35 alternative, 27 iniziali e 8 aggiuntive, soltanto FERMO soddisfa sui tre cataloghi il vincolo stretto di CAGR almeno pari e perdita massima inferiore. Allentare la soglia del CAGR a −1 punto per mercato non aggiunge candidati. Nessuna supera anche le verifiche sulle mediane dei panieri, sulla robustezza EU e sugli scenari avversi. Nessun aggiornamento operativo. Le date del confronto sono già state studiate in W28.

## 1. Quali perdite spiegano il MaxDD?

[Contabilità degli episodi](episodi.csv) in punti di patrimonio al picco. Ogni giorno si valorizzano le posizioni iniziali fino all’apertura successiva, poi si sommano gli effetti delle quantità scambiate a prezzo di esecuzione rispetto a tale apertura, distinti per ordini ordinari e stop. Infine si sommano dividendi e si sottraggono costi. Perciò il contributo di uno stop è locale e non misura il risultato di una strategia senza stop.

| BP | Picco → minimo → recupero | MaxDD | Detenuto | Ordinari | Stop | Costi | Dividendi | Tre giorni peggiori |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| TR | 02/12/24 → 22/04/25 → 25/07/25 | −24,97 | −22,57 | +1,59 | −2,10 | −2,13 | +0,23 | −9,36 |
| USA | 29/01/26 → 24/03/26 → 06/05/26 | −18,51 | −16,95 | −4,88 | +4,20 | −0,89 | 0 | −15,85 |
| EU | 13/03/24 → 05/08/24 → 27/09/24 | −11,46 | −8,97 | −0,58 | 0 | −1,91 | 0 | −9,05 |

Differenze di arrotondamento possibili. TR scende per 94 sedute dal picco al minimo, con cinque stop e costi elevati. USA concentra 9,54 punti in una seduta, con sei stop nel calo. EU scende per 100 sedute senza stop. Il peggior titolo contribuisce per −4,79, −6,16 e −4,18 punti. Nomi e ordini rimangono nel pacchetto privato.

## 2. Quale componente ha funzionato?

CAGR e MaxDD percentuali, in quest’ordine. Le tre varianti diagnostiche sono mostrate in tutte le aree per rendere visibili i costi della scelta retrospettiva. Ogni regola è applicata invariata, senza deroghe locali.

| Strategia | TR | USA | EU |
|---|---:|---:|---:|
| BP | 65,93 / −24,97 | 55,39 / −18,51 | 30,20 / −11,46 |
| N primaria | 61,74 / −25,02 | 59,53 / −19,61 | 27,32 / −10,79 |
| NC | 56,45 / −24,90 | 58,53 / −19,62 | 27,70 / −9,45 |
| NB, W29B | 60,78 / −24,83 | 50,84 / −18,44 | 30,20 / −11,46 |
| FERMO, W29B | 66,04 / −24,97 | 55,71 / −18,51 | 30,79 / −10,84 |
| CODA | 65,57 / −22,57 | 51,91 / −16,46 | 28,68 / −11,46 |
| RECUP | 65,15 / −24,71 | 62,73 / −17,08 | 27,66 / −11,53 |
| GRADI | 61,72 / −23,84 | 52,77 / −18,62 | 30,86 / −9,42 |

- **FERMO** conserva i pesi obiettivo a parità di posizioni attive e budget. Complessivamente 637 ordini contro 665. In TR e USA il miglioramento del calo è appena 0,008 e 0,007 punti. In EU vale 0,61. In TR la mediana appaiata del calo peggiora di 0,013 punti, il CAGR nel catalogo perde 1,74 punti nello stress all’1%. La modifica era fra le sette aggiunte dopo i primi risultati. Risparmio di ordini osservato, protezione generalizzabile non dimostrata.
- **CODA** abbassa al massimo all’80% il budget settimanale in presenza di semivolatilità negativa annualizzata oltre 20% su 21 sedute. In TR il CAGR perde 0,36 punti, il calo migliora di 2,40, lo Sharpe passa da 1,83 a 2,01, la media del peggior 5% delle sedute da −4,14% a −3,53%. Restano 160 sedute consecutive sotto il picco. Su 10.000 euro il saldo passa da 41.993 a 41.736. Fino a dicembre 2025 il CAGR era 41,86% contro 39,63%. I costi di crescita su USA ed EU impediscono di usarla come regola generale.
- **RECUP** combina distanza di stop moltiplicata per 0,85 e una seduta in meno per il rientro. In USA lo stop da solo vale +6,27 punti annui e +0,73 sul calo. Il rientro rapido da solo vale +0,16 e +0,24. Insieme +7,33 e +1,44. Il guadagno di crescita sul catalogo si riduce a +0,04 punti con un giorno di ritardo. Nei panieri USA la mediana appaiata passa da +1,16 a −2,70.
- **GRADI** dimezza l’incremento di ogni peso nel giorno di aumento, completandolo se l’obiettivo persiste. In EU riduce il calo di 2,03 punti e le sedute consecutive sotto il massimo da 138 a 118, con 71 ordini aggiuntivi. Il massimo calo si sposta al 2–23 marzo 2026. CAGR fino al 2025 del 28,78% contro 26,07% BP. Perde oltre due punti annui in entrambi gli altri mercati.
- **Diversificazione**. TERZO riduce i cali di 4,77, 2,09 e 0,37 punti, a costo di 8,44, 6,25 e 1,70 punti di CAGR. RIDGE, 20% di R e 80% BP, attenua il calo ovunque ma costa da 2,15 a 8,18 punti. Gli incroci DIFESA, DIVERS, MISTO e SCUDO non risolvono il compromesso. [Tutte le alternative](risultati.txt).

## 3. La scelta mensile si trasferisce?

[Motore](calcolo29.py) · [Estensione](individuale.py) · [Verifiche](controllo.txt). Per ogni area e paniere i conti interni continui da aprile 2022 simulano quantità determinate con prezzi di vigilia, in orario e ritardate. Le nuove scelte per ciascuno dei 34 mesi esterni usano 18 mesi interni con termine alla prima apertura del mese precedente, ordini esclusi e almeno 18 sedute di distacco. I criteri N e NC fissati nel piano considerano crescita log, profondità massima, media quadratica delle perdite dal massimo e tre blocchi semestrali. NB ripete N sulla seconda griglia. Il conto esterno parte con cassa indipendente e prosegue senza azzeramenti. N nel catalogo privilegia PROFIT per 15 mesi in TR, RIENTRO per 21 in USA e GRADI per 19 in EU. Il maggior rendimento USA si accompagna a un calo peggiore. I selettori non realizzano il beneficio congiunto richiesto.

Le regole fisse ereditano il percorso BP con Ridge espansiva e target a 21 sedute più almeno cinque di attesa, stima mensile dello stop ET12 sugli esiti maturi della metà interessata e S11 trimestrale dal 2024. Precedentemente valgono i percorsi storici di W28. I parametri fissi non sono scelti sul mese esterno. Le classifiche locali successive alla simulazione restano esplorative. W29B è dichiaratamente successiva alla lettura dei risultati di W29. Il riesame dei costi e degli ordini non modifica N.

## 4. Robustezza, ritardo e contaminazioni

[Panieri](panieri.csv) · [Esclusioni nei cataloghi](esclusioni.csv) · [Esclusioni nei panieri](esclusioni_panieri.csv) · [Controlli di esecuzione](esecuzione.csv). Mediane delle differenze appaiate in punti. Il segno positivo sul MaxDD equivale a contenimento. Ogni riga è una diagnosi distinta, scelta osservando il campione.

| Verifica | Δ CAGR | Δ MaxDD | Calo migliore | Entrambi migliori | Entrambi con ritardo |
|---|---:|---:|---:|---:|---:|
| TR con CODA | −0,88 | +3,07 | 30/30 | 11/30 | 16/30 |
| USA con RECUP | +1,16 | +0,49 | 19/30 | 13/30 | 4/30 |
| EU con GRADI | +1,30 | +1,10 | 27/30 | 26/30 | 4/30 |

- **EU**. GRADI vince sul CAGR di BP in 29 casi. Mediana 16,51% contro 15,30% BP e 15,99% R, decimo percentile 8,66% contro 8,03% BP. Perdita al novantesimo percentile delle profondità 17,65% contro 18,99% BP. Contro Ridge 0,1 + UNICA si passa da 13 a 15 vittorie, sotto la soglia di 16. Con ritardo la mediana appaiata di CAGR diventa −0,87 punti. Escludendo un mese alla volta, senza ristima, le due differenze mediane contro BP restano favorevoli 34 volte su 34. Togliendo agosto 2024 il catalogo perde il vantaggio di crescita, passando a −0,74 punti.
- **TR**. CODA riduce il calo in 30/30 panieri con ritardo, 28/30 al 10% e 27/30 nello stress all’1%. Al 10% il CAGR del catalogo perde 5,18 punti mentre la mediana degli scarti sui panieri guadagna 0,98. Nel conto con quantità di vigilia senza vincoli perde 0,46 punti annui e riduce il calo di 2,09. La sola base applicata a CODA supera il volume giornaliero in sei casi titolo-seduta e incontra un volume mancante. GRADI in EU supera il volume in tre casi. Questi dati escludono un’interpretazione come risultati effettivamente ottenibili.
- **Incertezza**. [Intervalli](intervalli.csv) da 10.000 repliche di blocchi circolari di sei mesi, sincronizzati su mercati e panieri, senza ristima. Ricostruzione delle perdite da rendimenti giornalieri, massimo assoluto standardizzato su 432 contrasti, incluse W29B e R. I limiti simultanei al 95% del vantaggio sul calo mediano vanno da −7,30 a +13,44 punti per CODA su TR e da −4,10 a +6,29 per GRADI in EU. Le 15 divisioni complementari per area condividono titoli e date. Il numero di vittorie misura la sensibilità alla composizione.
- **Tempi e identità**. Riprodotti esattamente i 1.488 controlli BP e R di W28 con 312.635 registrazioni. Ricontrollati distanze temporali Ridge, 1.798 stime mensili di stop archiviate, maschere complementari, righe S11 oscurate e soluzione alternativa, prefissi troncati e stabilità delle scelte a perturbazioni successive. Secondo calcolo di tutte le 9.486 decisioni. Nessuna anticipazione rilevata nei controlli eseguiti. Errori di riconciliazione dei saldi inferiori a 0,000001. Replica in una seconda directory dei cataloghi e delle partizioni 01 e 15, lati A e B. Tutte le 60 impronte del sottoinsieme coincidono.
- **Limiti**. Cataloghi retrospettivi, storia già esplorata, segnali condivisi inclusi U109, F7 e U76 con origine solo parzialmente verificata, stime S11 e stop comuni fra aree entro metà, negoziabilità sul broker e orari non certificati. La base dimensiona ed esegue alla medesima apertura. Nei controlli con limiti il volume del giorno influenza solo il riempimento simulato. MaxDD alle aperture, ante imposte. Non sono stati verificati ribassi intragiornalieri del patrimonio, dati realmente disponibili a ogni data o prezzi di esecuzione sul broker. Nessun nuovo periodo indipendente.
- **Ripresa**. Congelare per il confronto futuro BP, FERMO, CODA, RECUP e GRADI su tutte e tre le aree, con quantità di vigilia, ritardo e limiti. Registrare gli ordini prima degli esiti e riconciliare il tratto mancante dopo il 2 novembre. Il prossimo esame deve distinguere il contributo della prima seduta per GRADI e la sensibilità alla capienza per CODA. Non assemblare i vincitori locali sul passato.

## Replica e lettura

Gennaio 2024–ottobre 2026, saldo prima degli ordini del 2 novembre. Quote intere sul 95% di 10.000 EUR per TR ed EU e USD per USA, ticket di un’unità, 15 pb per lato, 10 aggiuntivi sugli stop. TR nominale con dividendi separati, altre serie rettificate. Il calendario e i limiti sono specificati nel piano. La variazione di budget impone un tetto alla quota e conserva i freni più severi. Il controllo LIQ usa prezzo di apertura per volume di sedute già concluse e mediana degli importi positivi. Nelle matrici B la variazione di stop individuale agisce sui soli nomi segnalati. L’uscita forzata e il nuovo ingresso prevalgono sulla soglia di SPESE.

- 37 regole compresi BP e R per 93 universi in quattro scenari, 13.764 percorsi esterni distinti per configurazione. Il riscontro BP ripetuto in W29B non viene contato due volte. Un controllo diagnostico aggiuntivo su sette regole ha prodotto 1.953 percorsi separati. Base, ritardo di una seduta, vigilia con capienza al 10% e stress all’1% con ritardo, 30 pb per lato e 50 extra sugli stop. Le percentuali di volume sono ipotesi di stress. Il controllo supplementare separa vigilia senza vincoli, stessa ipotesi ritardata e ritardo con limite al 10%.
- In [cataloghi.csv](cataloghi.csv) e [panieri.csv](panieri.csv) CAGR, anno24, anno25, anno26 parziale, vol, coda5 e maxDD sono percentuali. Le colonne con prefisso d esprimono differenze rispetto a BP. Il calo ha segno negativo. Sottopicco misura il massimo numero di sedute consecutive senza recupero. In [episodi.csv](episodi.csv) la durata comprende la seduta di recupero se presente. Sharpe e Sortino usano 252 sedute e rendimento soglia zero.
- Dopo l’estrazione del pacchetto privato, verificare con `sha256sum -c W29/esiti.sha256 W29/privati.sha256`. In `privato/` gli archivi seg, run, b ed ex contengono segnali, saldi, scelte e ordini. I CSV comprendono dettaglio dei conti, scelte mensili, episodi, contributi per titolo e giorno, esclusioni e controlli. I codici numerici delle scelte seguono l’ordine dei piani partendo da zero per BP.
- Per ricostruire i calcoli servono separatamente i 18 archivi privati in [input.sha256](input.sha256). Dalla directory che contiene W29 eseguire `bash W29/replica.sh /percorso/archivi`. Solo con ambiente W28 già preparato aggiungere `--preparato`. Linux, Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17, g++ C++17, unzip. JOBS controlla il parallelismo. Per il rapporto eseguire `python W29/rapporto.py` con ReportLab e Inter installato. Nessuna connessione al broker.
