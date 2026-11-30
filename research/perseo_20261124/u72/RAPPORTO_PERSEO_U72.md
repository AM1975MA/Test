# Perseo U72 · Dove arrivano i futuri vincitori?

**Il riaddestramento migliora la lista dei candidati negli USA e su Trade Republic. Scegliere i due ETF da comprare resta il passaggio debole.** Nessun metodo verificato ha superato il 70% delle singole scelte in alcuno dei tre panieri, neppure usando la definizione più ampia di vincitore.

Ho verificato due obiettivi. Il primo è letterale: quanti ETF selezionati arrivano primo o secondo nel proprio paniere il mese dopo? Il secondo è la misura storica di Perseo: quanti finiscono nel miglior 25%? Da gennaio 2020 a ottobre 2026 ci sono 82 mesi e 164 posti per paniere. Per superare il 70% servono 115 centri, per arrivare almeno all’80% ne servono 132. Ogni coppia deve comprendere due cluster diversi.

### Primi due assoluti · centri su 164 posti

| Risultato | USA | Europa | TR |
| --- | --- | --- | --- |
| Contenuti nei primi 20 del riferimento | 71 | 76 | 20 |
| Contenuti nei primi 20 dopo il riaddestramento | **95** | **84** | **49** |
| Comprati dal riferimento locale | 15 | 14 | 6 |
| Comprati dal modello addestrato sui vincitori | 14 | 19 | 12 |
| Comprati dopo il secondo riordino | **17** | **19** | **15** |

La rosa dei primi 20 è costruita prima di conoscere i rendimenti. Le prime due righe contano a posteriori quanti posti avrebbero potuto ospitare un futuro vincitore già presente nella rosa, rispettando il veto di cluster. Le ultime tre contano gli ETF effettivamente scelti dal modello nella simulazione. Su TR il riordino finale porta i centri dal 3,7% del riferimento al 9,1%. Anche dopo il riaddestramento la rosa di venti offriva soltanto 49 centri possibili su 164.

**Quanto regge il progresso nella rosa?** Il vantaggio nei primi 20 è di +14,6 punti negli USA (intervallo simultaneo al 95% da +4,5 a +24,8), +4,9 in Europa (da −6,1 a +15,9) e +17,7 su TR (da +9,8 a +25,6). Ritardando acquisto e vendita di una seduta il saldo resta positivo in tutti e tre i panieri: +22, +8 e +27 posti. L’intervallo europeo comprende anche un peggioramento.

[Copertura per anno e per ritardo](results/COPERTURA_PRIMI_DUE.csv) · [Confronti statistici](results/INTERVALLI_COPERTURA.csv) · [Scelte del secondo stadio](results/FINALE100_SINTESI.csv)

## Che cosa sarebbe servito per superare il 70%?

**Per i primi due assoluti serviva una rosa molto più ampia.** Con il nuovo ranking la rosa minima che avrebbe consentito 115 centri era di 30 nomi negli USA, 67 in Europa e 91 su TR. Con la classifica di riferimento ne servivano rispettivamente 43, 67 e 667. Sono soglie storiche calcolate scegliendo perfettamente a posteriori. Su TR perfino l’intero paniere offriva solo 132 centri compatibili con il veto, esattamente il minimo per l’80%. Un solo centro perso avrebbe fatto scendere sotto la soglia.

Ho quindi riaddestrato un secondo modello per scegliere all’interno dei primi 100, con la stessa regola nei tre mercati. Rispetto alla scelta diretta del primo modello aggiunge tre centri assoluti negli USA, zero in Europa e tre su TR. Tutti gli intervalli appaiati al 95% per questo passaggio includono zero. Per qualificare il miglior 25%, le stesse scelte danno 69, 65 e 73 centri.

### Miglior 25% · centri su 164 posti

| Scelta delle due posizioni | USA | Europa | TR |
| --- | --- | --- | --- |
| Riferimento locale U69 | 82 | 69 | 74 |
| Miglior risultato U72 sullo storico¹ | 82 | 72 | 79 |
| Modello addestrato sui singoli ETF proposti dalle sei coppie | 72 | 67 | 71 |
| Migliore delle sei coppie, conoscendo gli esiti | 116 | 106 | 122 |
| Migliore ricombinazione dei loro ETF, conoscendo gli esiti | **138** | **127** | **138** |

¹ Negli USA eguaglia il riferimento la scelta adattiva del modello. In Europa prevale lo specialista della leadership ad alta volatilità. Su TR prevale la miscela dei due specialisti basata sui periodi analoghi. È il massimo ottenuto scegliendo dopo il test un metodo diverso per paniere. In Europa quattro posti del riferimento e dei candidati principali hanno esito ignoto. I numeri riportano i centri certi. Per la ricombinazione ideale europea il limite ottimista è 131 su 164, comunque inferiore all’80%.

**Nel quartile i candidati necessari erano spesso già presenti.** Per superare il 70% cambiando la coppia del riferimento solo quando conveniva e scegliendo perfettamente tra i singoli nomi proposti, servivano almeno 26 mesi corretti negli USA, 32 in Europa e 29 su TR. Se in Europa ci si limita a scegliere una delle sei coppie intere, anche l’ipotesi più favorevole sugli esiti ignoti dà appena 110 centri. Qui conta saper giudicare ciascun ETF.

[Limiti e mesi necessari](results/LIMITI.csv) · [Ampiezza richiesta della rosa](results/AMPIEZZA_SINTESI.csv) · [Obiettivi assoluti e decile](results/TOP_ASSOLUTI.csv)

## Ranking, periodi simili e rendimento

**Un ranking può trovare più vincitori nella sua prima pagina e ordinare peggio tutto il resto.** Fra riferimento e modello addestrato sui primi due, la correlazione media di Spearman dell’intera graduatoria scende da 0,047 a 0,021 negli USA, da 0,039 a 0,034 in Europa e da 0,085 a 0,040 su TR. Per il momento conserverei la nuova classifica come seconda fonte di candidati.

**Periodi simili.** In ciascun paniere il modello cerca fino a 32 settimane storiche già concluse simili per ampiezza, dispersione e volatilità. Il segno della futura leadership degli ETF più volatili è previsto correttamente nel 51,2% dei mesi USA, 57,3% Europa, 50,0% TR. Anche fornendo il segno esatto ai due specialisti si ottengono solo 73, 70 e 76 centri nel quartile. Questo particolare segnale da solo lascia molto scoperto.

**Su TR il guadagno di cinque centri nel quartile dipende dal periodo.** La miscela dei regimi sale da 32 a 43 centri nel 2020–2023, poi scende da 42 a 36 nel 2024–ottobre 2026. La copertura dei primi due assoluti nella rosa dei venti migliora invece in entrambi i periodi, da 14 a 30 e da 6 a 19. Negli USA passa da 35 a 55 e da 36 a 40. In Europa da 38 a 45 e da 38 a 39.

### Conto economico separato · CAGR / MaxDD su 34 mesi

| Metodo | USA | Europa | TR |
| --- | --- | --- | --- |
| U44 con le proprie regole | 58,2% / −20,8% | 32,1% / −25,6% | 41,3% / −26,9% |
| Coppia U69 al 50/50 | 63,2% / −30,9% | 28,9% / −25,8% | 60,9% / −18,5% |
| Nuova coppia dopo il riordino al 50/50 | −5,8% / −40,5% | 18,5% / −34,9% | 14,6% / −53,3% |

Dal 2 gennaio 2024 al 2 novembre 2026. Per le coppie locali, 10.000 iniziali, pesi uguali mensili, 15 punti base sul controvalore movimentato più un’unità monetaria per ordine. Il drawdown è misurato prima delle operazioni giornaliere. U44 include pesi e protezioni propri. Su TR usa anche un catalogo diverso e prezzi di apertura, contro le chiusure del nuovo catalogo. Il confronto a parità di gestione è quello fra le due righe al 50/50.

**Decisione.** Terrei U44 per l’operatività e il riferimento locale per misurare il ranking. Il nuovo metodo merita una verifica su mesi successivi come generatore di candidati. Oggi la scelta finale è troppo debole per promuoverlo.

[Conti economici completi](results/ECONOMIA_U44.csv) · [Rendimenti e costi per mese](results/CONTO_MENSILE.csv.gz)

## Come leggere la verifica

**Addestramento locale.** Famiglie deduplicate e rappresentanti negoziabili nel rispettivo catalogo. USA ed Europa usano le aperture per misurare il rendimento, TR le chiusure. Il successo si misura rispetto al paniere locale con rendimento osservabile, comprese le famiglie ammissibili prive di punteggio. Il test copre 82 decisioni mensili, l’ultima delle quali si chiude il 2 novembre 2026. La media dei titoli con esito misurabile è 142 negli USA, 113 in Europa e 1.039 su TR.

Ogni stima usa rendimenti conclusi prima del segnale. Per i modelli basati su settimane si usano fino a 104 finestre storiche, con rendimento successivo a 21 sedute. Per quelli mensili si usano fino a 36 o 48 rotazioni, secondo il protocollo. Le 79 date distinte di stima per paniere comprendono il congelamento al 30 giugno per le quattro decisioni luglio–ottobre. I modelli mensili con minimo otto esiti maturi hanno 70 date di riaddestramento effettivo per paniere.

**Ipotesi verificate.** Ho confrontato una graduatoria addestrata direttamente sul quartile, due specialisti della volatilità, la loro combinazione usando settimane simili, il riordino delle sette graduatorie locali U71, la scelta fra modelli in base ai mesi precedenti, il voto dei modelli, la regressione sui singoli candidati e due stadi addestrati sui primi due assoluti. Nei quattro metodi primari nessun miglioramento della precisione o di Spearman supera lo zero con l’intero intervallo simultaneo al 95% sopra lo zero. L’accordo fra i modelli copre appena 26 mesi USA, 39 Europa e 4 TR, con precisione sul quartile del 44,2%, 50,0% e 37,5%.

**Incertezza.** I 10.000 ricampionamenti usano blocchi circolari di sei mesi, sincronizzati fra mercati e modelli. Per le verifiche primarie si proteggono insieme 24 confronti. Per la copertura dei primi due nelle prime 10, 20 e 50 posizioni gli intervalli sono simultanei sui nove confronti. Le nuove idee sono state formulate in successione su uno storico già studiato. Questi intervalli descrivono il campione e il gruppo di confronti specificato; una conferma richiede nuove date. I cataloghi sono ricostruiti da archivi disponibili a novembre 2026 e possono omettere ETF ritirati.

**Controlli.** Sono stati confrontati con U71 gli ETF e i risultati del riferimento, verificati i due cluster per le coppie attive e ricalcolati i limiti retrospettivi sui prezzi. In sei combinazioni di data e mercato è stato ripetuto l’addestramento di quattro stime tagliando fisicamente le serie alla data di disponibilità. Il confronto economico U69 sui 34 mesi replica i valori già pubblicati in U70.

[Protocollo iniziale](PROTOCOLLO.md) · [Ricombinazione](PROTOCOLLO_RICOMBINAZIONE.md) · [Primi due assoluti](PROTOCOLLO_PRIMI_DUE.md) · [Secondo stadio](PROTOCOLLO_FINALE100.md) · [Riscontri](results/VERIFICA.csv)
