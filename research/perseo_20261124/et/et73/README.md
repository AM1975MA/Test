# Perseo · ET73–75 e diagnosi ET75B

16 dicembre 2026 · [Rapporto PDF](Perseo_ET73-75B.pdf) · [Scheda precedente ai calcoli](https://github.com/AM1975MA/Test/commit/453474fe5346c827bf9479ee3d25c55b4288ed5f) · [Revisione indipendente](review.md) · [Osservazione futura](future/README.md)

**Previsione inconclusiva. Regola di peso respinta.** Nei 58 piani da gennaio 2022 a ottobre 2026 per mercato, separare i primi cinque giorni dal periodo residuo cambia soltanto due scelte su Trade Republic. Manca il minimo di cinque per ciascun conto. Nessuna modifica di UNICA, E14 resta candidata, V01 ferma e phase1 sospesa.

## ET73 · Che cosa si misura

[246 piani](out/segments.csv) · [Percorsi](https://github.com/AM1975MA/Test/commit/1f457cd1c0a18f05ae6507a356fd1b54fc681420) · [Ordini simulati](tables/paired_orders.csv.gz)

Da gennaio 2020 ricostruiamo due conti con la stessa storia E14 fino all'apertura. In uno dei due il secondo ETF pesa il 75% prima delle difese fino al primo cambio di coppia o ruolo, al più fino al piano seguente. Il nuovo metodo non modifica la frequenza mensile. Misuriamo il vantaggio al primo cambio e lo separiamo al termine di cinque sedute. Se il cambio avviene prima o esattamente dopo cinque sedute, il residuo vale zero. La somma restituisce il beneficio già pubblicato in ET67. Gli effetti successivi al cambio, compresi i costi per riallinearsi, entrano nel conto continuo.

## ET74 · Il segnale e la decisione

[Stime congelate](https://github.com/AM1975MA/Test/commit/9c6bd7f3a01fd367fd01b1a1a2abf31e9358bb54) · [Errori](out/accuracy.csv) · [Contributi individuali](out/prediction_omissions.csv) · [Bande](out/intervals.csv)

A ogni data si ristima il modello sui soli piani maturi, escluso il mese precedente. Il primo tratto usa il campione comune di NETTO. Per il secondo si stima il beneficio condizionato alla prosecuzione e lo si moltiplica per la frequenza corretta di superare le cinque sedute negli ultimi 12 piani maturi del mercato. Si usa il modello REL con le scale e gli otto segnali ET64. La somma delle due stime è nota all'origine. La probabilità di segno positivo di NETTO rimane invariata. DUE richiede margine positivo, probabilità superiore al 50% e almeno 375 conferme congiunte su 500 ristime a blocchi.

| Mercato | RMSE con zero | RMSE NETTO | RMSE DUE | Riduzione MSE contro NETTO e banda simultanea al 95% | Segni corretti del margine DUE |
|---|---:|---:|---:|---:|---:|
| USA | 7,151 | 7,083 | 7,098 | −0,211 [−0,834 a +0,412] | 34/58 |
| EU | 2,593 | 2,669 | 2,662 | +0,037 [−0,069 a +0,144] | 28/58 |
| TR | 4,310 | 4,333 | 4,293 | +0,347 [−0,057 a +0,751] | 33/58 |

RMSE in punti percentuali, MSE in punti al quadrato. In tutti i mercati il RMSE del primo tratto è peggiore che prevedere zero. Nessuno dei 12 intervalli previsionali o dei 5 economici non degeneri esclude zero, anche con blocchi di tre e dodici mesi. Intervalli indicativi su campione già esplorato.

**Lettura descrittiva aggiunta dopo la prova.** Su TR il segno del margine cambia in nove mesi, otto nella direzione corretta. Il numero di segni corretti passa da 26 a 33 su 58. Il segno ricavato dalla probabilità, una stima distinta, resta corretto 28 volte. DUE stima un vantaggio in 33 mesi, positivo a consuntivo in 19. Il vincolo sulla probabilità lascia 30 mesi, 17 positivi. Il requisito di stabilità ne lascia 12, 5 positivi. Questi [conteggi](out/decision_steps.csv) descrivono sottogruppi sovrapposti. Non giustificano un nuovo limite di stabilità. Non è stato scelto un altro modello in base agli esiti.

## ET75 · Quanto vale la scelta

[Conti](https://github.com/AM1975MA/Test/commit/02d1223fcfbb4f193eccb13314162188ebf011b1) · [Criteri](out/checks.csv) · [Scenari](out/contrasts.csv) · [Confronti casuali](https://github.com/AM1975MA/Test/commit/46bc547ec6b671cf44659bfca3df3839b282db13) · [Liste di mesi](out/random_accounts.csv)

| Mercato | DUE attivo / piani | Diversi da NETTO | Ordini DUE | CAGR UNICA | 50/50 | E14 | NETTO | DUE | Calo massimo DUE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 0/58 | 0 | 323 | 50,30% | 46,61% | 56,87% | 56,87% | 56,87% | 20,98% |
| EU | 0/58 | 0 | 257 | 24,36% | 21,74% | 25,16% | 25,16% | 25,16% | 17,33% |
| TR | 12/58 | 2 | 350 | 43,69% | 52,87% | 54,44% | 55,34% | 54,98% | 26,25% |

Rendimenti annui composti simulati dal primo giorno di borsa del 2022 al 2 novembre 2026, prima delle imposte. Conto da 10.000 unità avviato a gennaio 2020. I costi base sono 15 punti base per lato più 1 per ordine. Su TR DUE perde 0,36 punti annui rispetto a NETTO, 0,30 a costi maggiorati, 0,47 con un giorno di ritardo, 0,40 nello scenario congiunto. Con 30 punti base per lato il calo massimo peggiora di 3,17 punti rispetto a E14. Su 1.000 simulazioni di 12 interventi casuali nei 58 mesi, 367 raggiungono o superano il CAGR di DUE. Mediana 53,69%. Conti sulla stessa storia, senza indipendenza. In USA ed EU scegliere zero interventi non genera alternative. Il confronto ET69B utilizzava un insieme diverso di mesi disponibili.

## ET75B · Il costo di una scelta alla volta

[Scheda aggiunta dopo gli esiti](https://github.com/AM1975MA/Test/blob/c6b35a64b62eb9fa142a445da40faa6bf7cb519d/docs/perseo/esperimenti/2026-12-16_ET75B_v1.md) · [16 conti](out/leave_TR.csv) · [Interventi isolati](out/active.csv) · [Omissioni per calendario](out/omissions.csv)

- Gennaio 2024. DUE evita un sovrappeso che avrebbe perso 1,07 punti fino al cambio dopo una seduta. Luglio 2026. Accetta un sovrappeso con 378 conferme su 500 che perde 2,35 punti. Gli 11 interventi comuni valgono un CAGR del 55,71% nel conto ricalcolato. Con il solo gennaio in più si ottiene NETTO, con il solo luglio DUE e con entrambi il 54,60%. Il confronto dei quattro percorsi è retrospettivo.
- Nei 12 interventi DUE, a parità di saldo iniziale rispetto a E14, il primo tratto vale in media −1,08 punti e il residuo +1,46. Senza novembre 2023 il residuo scende a +0,54 e il vantaggio totale medio passa da +0,37 a −0,49 punti. Queste medie non si compongono in un CAGR.
- Ripetendo il conto continuo senza ciascuno dei 12 interventi, quattro rinunce cancellano singolarmente il vantaggio su E14. Il CAGR scende al 54,39% senza marzo 2022, al 53,12% senza novembre 2022, al 52,35% senza novembre 2023 e al 53,90% senza aprile 2025. Questo esercizio ricalcola saldi e costi successivi. La neutralizzazione aritmetica di un mese di calendario in ET75 ha effetti diversi perché i piani oltrepassano il fine mese.

## Replica e ripresa

Usare Linux con fork, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. In research/perseo_20261124/et ripristinare in inputs/ETF gli archivi privati Perseo_ET12_ET14_Ricerca.zip, Perseo_ET20_Ricerca.zip e Perseo_Q_Ricerca_20261213.zip. [Impronte](../et55/inputs.sha256) · [Dipendenze](inputs.sha256). Eseguire `bash et73/replica.sh`. Le 94 tabelle aperte e compresse sono state riprodotte con le stesse impronte. Verifica senza dati privati con `(cd et73 && sha256sum -c SHA256SUMS)`. Rapporto con `python et73/report.py`, ReportLab 4.4.10, Inter e Lora in FONT_ROOT. I registri futuri sono esclusi dalla rigenerazione.

La replica usa gli stessi input e il motore contabile del progetto. Non certifica la negoziabilità storica di ciascun ETF, le revisioni dei dati o la disponibilità in tempo reale dei vecchi segnali. Il giorno cinque è stato individuato su questo campione. Mantenere separata la [scheda di osservazione](future/README.md) per i nuovi mesi, registrando anche i disaccordi sul segno prima dei vincoli. Nessun aggiornamento automatico, ordine reale o modifica al filone FI01–04.
