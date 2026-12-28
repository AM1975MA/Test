# Perseo ETF · W40 · Qualità del nuovo ingresso

28 dicembre 2026 · [Piano registrato prima delle prove](https://github.com/AM1975MA/Test/blob/11d458aad75015f08daceb47a0a4093308a00857/research/perseo_20261124/et/w40/PIANO.md) · [W39](../w39/README.md) · [Verdetto](verdetto.csv)

**BP resta il riferimento comune.** QUALITA, la regola primaria, non supera nessuno dei sette criteri di promozione. RELATIVA è il piano che riceve la modifica. SOLO_E è la sola sostituzione del nuovo ingresso di W39. L’obiettivo è migliorare insieme Calmar e Sortino, senza imporre un limite del 20% al drawdown.

## Risultati sui cataloghi completi

Simulazione con costi dal 2 gennaio 2020 a ottobre 2026, avvio incluso. Saldo finale all’apertura del 2 novembre prima degli ordini. Ogni cella riporta CAGR, MaxDD alle aperture e Calmar.

| Area | BP | RELATIVA | SOLO_E di W39 | QUALITA di W40 |
|---|---|---|---|---|
| TR | 23,34% / −27,49% / 0,849 | 25,91% / −23,79% / 1,089 | 27,41% / −23,63% / 1,160 | 25,96% / −23,82% / 1,090 |
| USA | 39,16% / −24,26% / 1,614 | 37,69% / −22,23% / 1,695 | 37,38% / −22,23% / 1,681 | 35,39% / −22,23% / 1,592 |
| EU | 11,57% / −23,81% / 0,486 | 11,27% / −23,68% / 0,476 | 11,58% / −23,67% / 0,489 | 11,58% / −23,67% / 0,489 |

[Conti e costi](cataloghi.csv) · [Risultati dopo l’avvio](panieri_dopo25.csv) · [Finestre mobili](mobili.csv) · [Stress](stress.csv) · [Intervalli simultanei](intervalli.csv)

## Una domanda per layer

1. **Quanto è credibile il vantaggio stimato?** La correzione riduce l’errore quadratico medio dell’alternativa rispetto alla stima grezza in 47 metà su 90. Batte la previsione di vantaggio nullo in 17 e su nessun catalogo completo nelle date con calibrazione attiva. Negli USA 21 dei 22 interventi nascono da un valore grezzo nullo. [Errori](affidabilita.csv) · [Fasce](fasce.csv) · [Origine dei segnali](origine.csv)
2. **Quale margine richiedere?** La soglia pari al maggiore fra 5 punti base e il 10% dell’errore storico di E migliora entrambi i rapporti in 64 metà contro 5 punti base e in 46 contro 20. Dopo selezioni separate i conteggi sono 54 e 43. [Confronti](panieri_intero.csv)
3. **Quando attendere in liquidità?** Nella primaria la cassa deve battere entrambi gli acquisti del margine richiesto. Nessun rinvio sui tre cataloghi. Se basta che nessuno dei due acquisti superi la cassa del margine richiesto, su TR il MaxDD migliora a −20,00% e il CAGR scende al 22,28%. Su 156 rinvii 85 sono favorevoli, ma l’effetto netto medio a otto sedute è −9,73 punti base del conto. Le finestre si sovrappongono e gli effetti non sono sommabili. [Omissioni](omissioni.csv) · [Sensibilità](sensibilita.csv)
4. **Quanto pesa la scelta disponibile su TR?** Il vantaggio di Calmar di SOLO_E su RELATIVA passa da +0,0704 a −0,0024 in media quando si limita la sola disponibilità delle alternative alle 30 metà. Scende a −0,0356 rigenerando il candidato e la stima e a −0,0545 usando anche il resto del piano locale. Solo 27 abbinamenti su 720 coincidono per data, titolo originario e alternativa. [Scomposizione](decomposizione.csv) · [Abbinamenti](abbinamenti.csv)
5. **Che cosa resta dopo la rivalutazione?** Confrontando QUALITA con RELATIVA, Calmar e Sortino salgono insieme in 22 metà, scendono in 60, restano uguali in 5 e hanno esito misto in 3. Dopo selezioni separate del piano con e senza intervento i conteggi diventano 26, 60, 0 e 4. Contro BP la primaria migliora entrambi in 35 metà e li peggiora in 47. [Scelte](scelte.csv) · [Configurazioni](configurazioni.csv)

## Approfondimenti esplorativi

- [Protocollo W40B](https://github.com/AM1975MA/Test/blob/255106a12fa983a880cf6da6b783bf74b089db43/research/perseo_20261124/et/w40/PIANO_B.md) · [Conti](cataloghiB.csv) · [Metà](panieriB.csv). Lasciare a zero la stima nulla evita che il termine costante generi una scelta. Il CAGR USA torna al 37,38% e TR sale al 26,42%. Dopo la rivalutazione il ramo supera QUALITA in 64 metà, ma RELATIVA in 30. La soglia intermedia per la liquidità porta il CAGR TR al 24,49%.
- [Protocollo W40C](https://github.com/AM1975MA/Test/blob/cc903b0e55f8899cc6aa1a0253a01aacae2831cb/research/perseo_20261124/et/w40/PIANO_C.md) · [Conti](cataloghiC.csv) · [Rientro](rientro.csv). Il giorno extra dopo lo stop, da solo su RELATIVA, migliora entrambi i rapporti in 21 metà TR, 7 USA e 20 EU. Con limite di volume invariato al 10%, eseguire a t anziché a t+1 porta la mediana dello scarto di Calmar su TR da +0,020 a −0,007 e su EU da +0,018 a −0,009. A parità di rientro, il contributo di QUALITA è favorevole per entrambi i rapporti in 12 metà TR, 11 USA e 4 EU. Nessuna eccezione per mercato.

Entrambe le verifiche nascono da osservazioni sui risultati. La primaria e la decisione restano quelle del protocollo iniziale.

## Walk forward annidato e controlli

- 93 universi separati. TR comprende 1.848 strumenti con prezzi nominali in euro e distribuzioni separate. USA comprende 76 strumenti con prezzi rettificati in dollari ed EU 159 con prezzi rettificati in euro. Per area 15 divisioni in due metà. Le 90 metà sono dipendenti. Il capitale iniziale è 10.000 unità, il 95% investibile. Quote intere, 1 per ordine, 15 punti base per lato più 10 sugli stop, limite centrale al 10% e riempimenti parziali. Cassa infruttifera e valori prima delle imposte.
- Informazioni e posizioni disponibili a t−1, decisione a t, ordine centrale a t+1. Solo nuovi ingressi ammissibili. Le stime usano gli otto percorsi di base che incrociano esposizione, stop e rientro. Il singolo conto conserva le proprie posizioni. Le etichette a otto sedute devono essere concluse da almeno cinque sedute. Avvio con 26 date mature. Confronto di Ridge, media e zero e calibrazione su 13–52 date già previste con pari peso per data.
- 393 configurazioni per universo, incluso il controllo NUOVI escluso dalla selezione libera. Quattordici domande operative, ciascuna con prova fissa, trasferimento dal controllo e selezione separata. Dopo 25 mesi iniziali, selezione mensile su 24–36 mesi precedenti escludendo l’ultimo. Calmar più metà Sortino, ciascuno limitato a ±5. Capitale e inventario continui. Quattro stress a istruzioni congelate.
- [Stime](stima.csv) · [Controlli](controlli.csv) · [Provenienza](provenienza.csv). Riprodotti 558.248 casi sui percorsi di base. Coincidono 1.335.762 valori grezzi confrontabili e 1.860 impronte dei conti di W39. Verifiche su storico troncato a 48 mesi. Eliminando i valori di inizializzazione antecedenti alle quotazioni, dati attivi e candidati invariati. Nessun prezzo di inizializzazione nei 3.273.491 ordini centrali controllati, conteggiati anche su varianti sovrapposte.
- Prima prova di ampiezza scartata. Il caricamento della metà cambiava anche le distanze degli stop. Ripetuta la diagnosi usando solo l’appartenenza alla metà e gli stop completi. Coincidono tutti i 68.010 confronti sugli esiti comuni. Nessun segnale delle diagnosi è stato usato dai conti locali.
- Intervalli simultanei al 95% per 36 confronti, 10.000 ricampionamenti appaiati per blocchi circolari di 6 mesi, sensibilità 3 e 12, senza ristima. Gli intervalli di Calmar contro RELATIVA includono zero sui tre cataloghi. Storico già usato per la ricerca, cataloghi ricostruiti, provenienza di U109/F7/U76 verificabile in parte. Senza book ed eseguiti del broker, l’esecuzione TR è simulata.

## Replica privata

Estrarre Perseo_W40.zip in una directory nuova. Dalla radice che contiene W40 eseguire una delle prime tre istruzioni secondo la verifica desiderata. Il rapporto si genera con la quarta.

```bash
bash W40/replica.sh --verifica
bash W40/replica.sh --statistica
bash W40/replica.sh /percorso/archivi
python W40/rapporto.py
```

La prima controlla le impronte e rigenera le analisi dai conti inclusi, la seconda rigenera anche gli intervalli. La terza ricostruisce le simulazioni e richiede i 30 archivi precedenti elencati in [input.sha256](input.sha256). Questi archivi, i dettagli dei conti e le quotazioni restano privati. Il PDF richiede Inter 400 e 700 nel percorso indicato in rapporto.py. Ambiente di calcolo Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, ReportLab 4.4.10. La riproduzione integrale usa anche le dipendenze dei motori precedenti.
