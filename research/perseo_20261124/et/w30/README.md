# Perseo ETF · W30 e approfondimento W30B

28 dicembre 2026 · Chat ETF «il meccanismo del supervisore non è un vincolo obbligatorio per la strategia». Obiettivo di ricerca concordato con Alessandro, ridurre il MaxDD di BP mantenendo il CAGR con una strategia causale comune ai tre mercati. [Scheda iniziale](https://github.com/AM1975MA/Test/blob/78337db6ffba1c1e35982d0d670c7a39c9e0f728/research/perseo_20261124/et/w30/PIANO.md) e [approfondimento dopo i primi risultati sui tre cataloghi](https://github.com/AM1975MA/Test/blob/75ff828fc345c97d499c580e4890abe432eeb424/research/perseo_20261124/et/w30/PIANO_B.md). Riferimento precedente in [W29](../w29/README.md).

**Esito**. Manteniamo BP come riferimento. DIRETTA, scelta prima della prova, protegge i tre cataloghi a un costo inferiore a un punto di CAGR su TR e USA. Il costo cresce nei panieri ridotti e con ritardi. Fra le 35 alternative solo FERMO migliora strettamente entrambe le misure sui tre cataloghi, ma evita appena 0,019 e 0,013 punti di calo su TR e USA. Sette rispettano la tolleranza secondaria di un punto sui cataloghi. Nessuna supera tutti i criteri. Nessun aggiornamento operativo.

| Mercato | CAGR BP → DIRETTA | MaxDD BP → DIRETTA | Δ CAGR mediano nei 30 | Δ MaxDD mediano nei 30 | Calo minore | Entrambi migliori |
|---|---|---|---:|---:|---:|---:|
| TR | 65,34% → 64,40% | −24,81% → −22,09% | −4,45 | +1,78 | 22/30 | 7/30 |
| USA | 54,31% → 53,42% | −18,67% → −16,14% | −2,08 | +1,18 | 22/30 | 9/30 |
| EU | 30,16% → 32,70% | −11,41% → −9,70% | +2,14 | +2,20 | 28/30 | 27/30 |

Scarti appaiati in punti percentuali, positivi se favorevoli. Gli arrotondamenti seguono il calcolo. Rendimenti storici simulati netti degli attriti ipotizzati, prima delle imposte. Gennaio 2024 – ottobre 2026, saldo finale alla prima apertura del 2 novembre prima degli ordini. MaxDD sul patrimonio alle aperture e non sui minimi intragiornalieri. [Cataloghi](cataloghi.csv) · [Panieri](panieri.csv) · [Verifiche per mercato](criteri.csv) · [Esito per metodo](verdetto.csv).

## 1. Quale intervento riduce il calo e quanto costa?

BP mantiene l’universo ammissibile e propone le posizioni. Le 16 combinazioni di C, R, G e F includono BP e DIRETTA. Per ogni intervento si misura il contributo medio sui 24 ordini di inserimento. Le differenze si sommano allo scarto da BP. La scomposizione dipende dalle altre regole considerate e descrive questi percorsi.

* Su **TR** il tetto di CODA contribuisce per +2,56 punti di CAGR e +1,61 di calo evitato. RECUP ne costa 2,79 di crescita e peggiora il MaxDD di 0,16 punti. GRADI protegge per 1,27 punti. Nel 2024–25 DIRETTA migliora il CAGR dal 39,50% al 45,34%. Da gennaio a ottobre 2026 partecipa meno al rialzo, +93,54% contro +113,53% cumulato.
* Negli **USA** RECUP aggiunge 2,55 punti di crescita e riduce il calo di 1,38. CODA protegge per 1,25 punti ma ne costa 3,24 di crescita. Copiare la combinazione più favorevole di TR avrebbe quindi poco fondamento.
* In **EU** domina GRADI con +1,35 punti di crescita e +1,39 di riduzione del calo. FERMO aggiunge +0,55 e +0,33. Le 390 ripetizioni che tolgono un intervento alla volta isolano episodi specifici. Per il segnale del 2 agosto 2024, frazionare l’ingresso vale +2,20% del conto alla prima apertura successiva rispetto alla sua omissione. Ritardando l’esecuzione vale −0,69%. Gli effetti sul patrimonio successivo si sovrappongono e non vanno sommati.

[Contributi](attribuzione.csv) · [Frequenze](frequenza.csv) · [Episodi](episodi.csv) · [Omissioni](omissioni.csv) · [Riepilogo](effetto.csv) · [Omissione di un mese](esclusioni.csv).

## 2. Come funziona la decisione diretta?

La stessa regola usa le chiusure locali fino alla vigilia. FERMO conserva i pesi pieni se titoli attivi e budget restano uguali. GRADI applica metà dell’incremento se il titolo scende a cinque sedute o se meno del 40% del paniere sale. Il saldo è richiesto alla seduta successiva se l’obiettivo persiste. Nessun rinvio delle vendite. Alla prima seduta settimanale o al cambio della coppia, CODA limita il budget all’80% se la semivolatilità negativa annualizzata a 21 sedute supera il 20% e la coppia scende a cinque sedute o la partecipazione è debole. La condizione di rischio è sempre necessaria. RECUP riduce del 15% la distanza dello stop e anticipa di una seduta il rientro se la volatilità supera il 30% annuo con rendimento a 21 sedute positivo. [Regole complete](PIANO.md) e [codice](regole.py).

Il modulo [diretta.py](diretta.py) applica le regole una seduta alla volta. Inizializzare Diretta(precedente) con i pesi pieni della vigilia all’avvio della storia interna. Chiamare passo(giorno, coppia, pesi_bp, tetto_bp, log_chiusure) prima di ciascuna apertura, con 22 log-chiusure per ciascuno strumento del paniere fino a ieri. Occorre il motore BP per gli obiettivi iniziali, l’esecuzione e lo stato degli stop. Nessun collegamento al broker. [Prova su 66.650 obiettivi](passo.txt).

W30B valuta dieci modifiche, incluso il trattamento dei giorni in cui CODA e RECUP coincidono, 66 su TR, 49 su USA e 8 su EU. SOLO_C disabilita RECUP in tali casi, mantenendo le altre regole. Su TR raggiunge 67,98% con MaxDD −21,53% ma perde 1,59 punti mediani di CAGR sui 30 panieri e 4,48 sul catalogo con ritardo. È un risultato esplorativo successivo alla lettura dei cataloghi W30. La sigla C indica invece la sola CODA dinamica.

## 3. Conviene un supervisore?

I tre selettori sono facoltativi. SELETTORE valuta il rischio complessivo, PRUDENTE richiede stabilità in entrambi i percorsi interni e MODULI misura separatamente il beneficio di ciascuna protezione. MODULI su TR raggiunge il 68,66% con MaxDD −22,92%. In EU si ferma al 29,36% con MaxDD −11,38%. PRUDENTE resta su BP per 34 mesi su 34 in EU. Le valutazioni storiche mensili possono lasciare disattivata una misura utile al successivo ingresso. Nessuna scelta di ricette regionali basata sulla graduatoria esterna. [Decisioni mensili aggregate](scelte.csv).

## 4. La protezione si trasferisce? Quali contaminazioni rimangono?

* Si applica il walk-forward annidato di BP, ristimando sulle sole osservazioni ammesse e mantenendo fisse le regole di DIRETTA. Ridge espansivo con maturazione degli esiti e margine 21+5, stime S11 e stop con separazione delle due metà. Le aree della stessa metà condividono alcune stime. I tre selettori aggiungono una scelta mensile sui 16 sottoinsiemi. Conti interni continui da aprile 2022, finestre di 18 mesi, valutazione fino alla prima apertura del mese precedente, ordini di tale data esclusi, distacco minimo 18 sedute. Scelta congelata per il mese e conto esterno continuo. Nessuna scelta di DIRETTA sui risultati del mese da prevedere.
* 37 metodi inclusi BP e Ridge 0,1 + UNICA, 93 universi, cinque ipotesi di esecuzione, 17.205 percorsi esterni. Le 15 divisioni complementari per area condividono strumenti e date. In EU il CAGR mediano passa dal 15,35% al 18,37% e il decimo percentile dal 7,89% al 9,48%. DIRETTA supera UNICA per CAGR 17 volte su 30 contro 13 di BP. Togliendo un mese alla volta senza ristima, le due differenze mediane EU restano favorevoli 34 volte su 34. [Esclusioni sui panieri](esclusioni_panieri.csv).
* La simulazione principale calcola le quantità alla chiusura precedente. Un ordine può risultare troppo costoso all’apertura. 10.000 unità iniziali per mercato, EUR per TR ed EU e USD per USA. TR nominale con dividendi separati, altre serie rettificate. Quote intere, 95%, costo fisso unitario più 15 punti base per lato e 10 aggiuntivi sugli stop. Stress con ritardo, limite del 10% sui volumi precedenti e realizzati, combinazione dei due e scenario 1% ritardato con costi maggiorati. Il volume realizzato limita soltanto l’esecuzione. [Controllo volumi](volume.csv).
* Con una seduta di ritardo in EU entrambe le misure migliorano in 5 panieri su 30. Sul catalogo EU il vantaggio si inverte, con −2,60 punti di crescita e −0,44 di MaxDD contro BP ritardata. Su TR sei combinazioni titolo-seduta superano il volume riportato e in due il volume manca. Al limite del 10% la riduzione del calo su TR scende a 0,29 punti e il costo di CAGR sale a 5,02 punti. Liquidità reale e orari di disponibilità da verificare.
* [Controlli](audit.txt) su rigenerazione dei segnali, maturazione, stime con futuro oscurato, prefissi, ordini, saldi e replica delle 9.486 scelte con formula separata. Riconciliati 3.348 conti W29 con la vecchia convenzione di apertura, ricontrollate 1.798 stime dello stop. Seconda esecuzione su tre cataloghi e dodici panieri con corrispondenza dei file di simulazione. Nessuna anticipazione rilevata entro questi controlli. Restano gli universi ricostruiti a posteriori, la provenienza parzialmente verificabile dei segnali comuni U109, F7 e U76 e lo storico già esaminato in prove precedenti.
* [Intervalli simultanei descrittivi](intervalli.csv) al 95% su 432 confronti con 10.000 ricampionamenti circolari sincronizzati a blocchi di sei mesi, senza ristima. Non dimostrano la superiorità di una variante. La famiglia include W30B e non corregge la ricerca storica precedente. Nessun mese prospettico indipendente.

**Ripresa**. Confrontare BP, FERMO e DIRETTA congelate sulle prime date successive mai esaminate, registrando quotazioni effettivamente disponibili, scarti denaro-lettera, tempi e quantità negoziabili. Separare i benefici di anticipo da quelli replicabili con un ritardo. Nessuna scelta per mercato a posteriori.

## Riproduzione

Il pacchetto privato Perseo_W30.zip contiene il rapporto, W30 e la cartella privato. [Impronte del pacchetto e del rapporto](consegna.sha256) disponibili su Test. Nessuna quotazione completa o lista di ordini privati è pubblicata. Eseguire dalla directory contenente W30.

```bash
bash W30/replica.sh --verifica
bash W30/replica.sh --sintesi
```

La prima istruzione verifica 20 file di esito e 327 file privati. La seconda ricalcola le sintesi dai percorsi archiviati con Python, NumPy e pandas. Per ricostruire anche i segnali e le esecuzioni, usare una nuova radice contenente W30 e i 19 archivi storici privati separati elencati in [input.sha256](input.sha256). [Impronte delle fonti](fonti.sha256). Ambiente Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17, g++ con C++17, unzip e sha256sum.

```bash
bash W30/replica.sh /percorso/archivi
```

Aggiungere --preparato come secondo argomento solo se la radice contiene già l’ambiente W29 preparato. Per rigenerare il PDF eseguire python W30/rapporto.py con ReportLab e i font Inter Regular e Bold, adeguando se necessario il percorso dei font. Il controllo finale sulle impronte può dipendere dalle versioni delle librerie numeriche.
