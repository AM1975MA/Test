# Perseo ETF · W37 e W37B

28 dicembre 2026 · [Piano W37 prima dei calcoli](https://github.com/AM1975MA/Test/blob/aebdff0b0f34a3ccd0d7808f8fc039ed06fb638a/research/perseo_20261124/et/w37/PIANO.md) · [Piano W37B dopo i primi risultati](https://github.com/AM1975MA/Test/blob/7ba39fd8fd42baf074f49b9eb4b2222076cd8f84/research/perseo_20261124/et/w37/PIANO_B.md) · [W36C](../w36/PIANO_C.md)

**Decisione.** Mantenere BP come riferimento. DIRETTA fallisce i [criteri registrati](verdetto.csv). Le prove spiegano perché conviene mantenere per ora separate la scelta di ridurre il rischio e la gestione degli ordini. Su TR il rinvio merita una verifica con eseguiti indipendenti. Il modello di dimezzamento non migliora questa soluzione.

## Intero periodo

2 gennaio 2020 – ottobre 2026, saldo finale all'apertura del 2 novembre prima dei nuovi ordini. [Conti](cataloghi.csv) con capienza del 10% e una seduta di ritardo. Nelle celle CAGR e MaxDD percentuali, poi Calmar. Capitale 10.000, 95% investibile in quote intere calcolate alla vigilia, 1 per ordine, 15 punti base per lato, 10 extra sugli stop. Cassa infruttifera e valori prima delle imposte. TR usa 1.848 ETF in euro nominali con dividendi separati, USA ed EU 76 e 159 ETF su serie rettificate in dollari ed euro.

| Area | BP | RELATIVA | DIRETTA | RELATIVA con rinvio |
|---|---|---|---|---|
| TR | 23,34 / −27,49 / 0,849 | 25,91 / −23,79 / 1,089 | 25,91 / −23,79 / 1,089 | 26,50 / −23,71 / 1,118 |
| USA | 39,16 / −24,26 / 1,614 | 37,69 / −22,23 / 1,695 | 37,61 / −22,23 / 1,692 | 37,70 / −22,23 / 1,696 |
| EU | 11,57 / −23,81 / 0,486 | 11,27 / −23,68 / 0,476 | 10,86 / −23,68 / 0,459 | 10,59 / −24,95 / 0,424 |

**Attribuzione.** DIRETTA migliora insieme Calmar e Sortino rispetto a BP in 48/90 metà, rispetto a RELATIVA in 19/90. Rispetto a RELATIVA si osservano 40 peggioramenti congiunti, 26 parità e 5 esiti misti. Delle 19 metà favorevoli, 9 rimangono superiori dopo ogni [omissione di una revisione](sensibilita.csv). Nelle 47 [finestre mobili](mobili.csv) di 36 mesi dei cataloghi DIRETTA prevale su RELATIVA in 0 casi TR, 0 USA e 2 EU. Storico ampiamente riutilizzato, metà sovrapposte e finestre dipendenti.

## Un layer, una domanda

1. **Previsione.** Ogni revisione confronta due copie dello stesso conto di base conservando cassa, ordini pendenti, stop, tempi di rientro e dividendi. Si misura l'effetto sul saldo otto sedute dopo il segnale. La scelta vale fino alla revisione successiva, al massimo cinque sedute. Ogni effetto è locale, con possibili posizioni residue. Non si può sommare la serie delle opportunità. Le previsioni dirette migliorano l'errore della stima teorica in [9/90 metà](accuratezza.csv). La stima teorica approssima una durata di cinque sedute su una quota di 4.750. Viene valutata sullo stesso bersaglio a otto. Il modello diretto utilizza rendimento, profondità e probabilità di recupero previste, intervallo quantile, disaccordo dei modelli, flessione, correlazione, peso e liquidità di vigilia.
2. **Convenienza.** La soglia dinamica richiede cinque punti base più il 10% dell'errore assoluto medio maturato della stima. [937 proposte valutabili](diagnosi.csv) nelle 90 metà, di cui 376 favorevoli, 552 sfavorevoli, 9 neutre. Impatto medio −15,52 punti base di patrimonio. Le spese esplicite aggiuntive valgono 6,46 punti. Riaggiungerle a movimenti invariati lascia −9,07 punti. La scomposizione è descrittiva. Comprende gli stessi episodi ripetuti in più metà. Cataloghi completi esclusi dal conteggio. Le [attivazioni](attivazioni.csv) sui cataloghi sono 0/1/13 in TR/USA/EU, con 0/0/4 vantaggi.
3. **Dimensione.** A decisione invariata, il taglio del 25% supera il dimezzamento in 42 metà sui due rapporti e perde in 20. Rispetto a mantenere RELATIVA, vantaggi in 18 e svantaggi in 39. Dopo il riesame simmetrico dei layer il quarto supera la metà in 47, ma abilitare l'intervento diretto contro disabilitarlo migliora 32 e peggiora 45.
4. **Esecuzione.** RINVIO usa gli stessi segnali di DIRETTA e rimanda gli acquisti oltre il 10% del volume mediano delle 20 sedute precedenti fino a due ulteriori sedute, accettando parziali alla scadenza. RISTIMA_RINVIO ristima gli effetti nel nuovo contesto. Su TR, prima del riesame mensile, il CAGR passa dal 25,91% al 26,50% con gli stessi segnali, poi al 26,26% dopo la ristima. [Stress](stress.csv) su volume positivo, ritardo, limite, limite con ritardo, 1% con ritardo e costi 30 + 50 sugli stop. Il volume consuntivo entra nel riempimento simulato. Mancano book della sede ed eseguiti del broker.

## W37B · Protezione del minimo

[Conti](cataloghiB.csv) · [Proposte](proposteB.csv) · [Omissioni successive alla lettura](omissioniB.csv). N è il beneficio sul saldo finale. P confronta i minimi delle due copie durante l'episodio. U assegna a P un peso esplorativo di 0,5 e lo somma a N. Selezione per errore quadratico o per beneficio delle sole decisioni sul passato, con astensioni a zero. La riserva dinamica B è comune ai candidati di ciascun bersaglio e basata sugli errori della Ridge 100.

U_MSE_D porta il CAGR USA al 38,70%, Calmar 1,741. Senza la modifica del 18 maggio 2026, mantenendo tutte le date, il CAGR scende al 37,45% e il Calmar a 1,685 contro 1,695 di RELATIVA. Solo 11 delle 25 metà favorevoli su 90 mantengono entrambi i vantaggi dopo ogni [omissione di revisione](sensibilitaB.csv). Questo esito non costituisce conferma indipendente.

## Verifiche e lettura dei dati

- Stime W36 prodotte progressivamente. Ranking e calendario BP fissi. Dodici contesti distinti, da BP, TEMPI o RELATIVA, stop ordinario o ridotto, parziali o rinvio. Ogni mese solo esiti a t+8 maturati da almeno altre cinque sedute, standardizzazione interna e pari peso alle date. Minimo 26 date, poi 13–52 per selezionare fra Ridge 10, 100, 1000, media ed effetto nullo. La previsione degli effetti parte dal conto senza il nuovo intervento. Le scelte successive di portafoglio generano un conto continuo che può divergere da quello di addestramento.
- [Confronti interi](panieri_intero.csv) e [dal febbraio 2022](panieri_dopo25.csv). Fisso isola la modifica. Trasferito eredita le altre scelte dal controllo. Riesame rivaluta i due rami nei dati interni, solo_riesame misura la differenza dal trasferimento. Ogni mese dopo 25 iniziali, scelta su 24–36 mesi con ultimo mese escluso, Calmar più metà Sortino limitati singolarmente a ±5. In caso di parità vale l'ordine della griglia. [444 combinazioni W37](configurazioni.csv) e [300 W37B](configurazioniB.csv) includono percorsi coincidenti.
- [Controlli W37](controlli.csv) e [W37B](controlliB.csv). 2.512.116 riduzioni locali nelle 12 configurazioni, 3.348 ripetizioni dall'origine e 49.776 ripristini invariati. In una prima verifica sulle metà l'indice dell'elenco ordini saltava TEMPI. Corretta l'esportazione e rieseguita l'intera serie. Solo i risultati verificati sono inclusi. Riconciliate 1.116 impronte con W36 e ricalcolate le metriche di 8.928 conti. Troncamento dopo 48 mesi. Nessuna anticipazione rilevata nei controlli, restano composizioni ricostruite e fonti U109/F7/U76 verificabili solo in parte.
- [Intervalli simultanei](intervalli.csv) sui confronti primari contro BP e RELATIVA. 10.000 ricampionamenti sincronizzati su blocchi circolari di 6 mesi, sensibilità 3 e 12, senza ristima. Su TR DIRETTA e RELATIVA coincidono. Negli altri confronti il limite inferiore del Calmar sui cataloghi non è positivo.

## Replica

Dalla radice estratta dello ZIP privato, usare `bash W37/replica.sh --verifica` oppure `bash W37/replica.sh --statistica` per rigenerare anche diagnostica e intervalli. `python W37/rapporto.py` ricostruisce il rapporto con ReportLab e Inter. Linux, Python 3.12, NumPy e pandas. Per la replica integrale servono anche SciPy, g++17, unzip, sha256sum e i [27 archivi privati](input.sha256) identificati per impronta. Dalla radice nuova con la cartella W37 eseguire `bash W37/replica.sh /percorso/archivi`. I dati dei predecessori sono congelati e controllati, non scaricati.

Negli archivi NPZ privati, effetti contiene confronti locali e controlli, prev stime e soglie, run saldi e scelte W37 e prot quelli di W37B. Gli indici partono da zero. Gli eseguiti dettagliati sono inclusi per il caso principale dei cataloghi e i principali controlli delle metà. I CSV universi e universiB riepilogano i conti. Nessun ordine o prezzo puntuale nel repository pubblico.
