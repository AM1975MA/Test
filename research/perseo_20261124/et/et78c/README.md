# ET78C · I tre filtri a confronto

16 dicembre 2026 · [Rapporto di due pagine](https://chatgpt.com/library?file_id=libfile_fde3_f-f8c201461c008191978f4eabc033cd4d_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Scheda ET76–78](../../../docs/perseo/esperimenti/2026-12-16_ET76-78_v1.md) · [Scheda ET78C](https://github.com/AM1975MA/Test/commit/1e6cc7d960bed9100fda4b975216fa1b84916f1b) · [Risultati completi dei sorteggi](https://github.com/AM1975MA/Test/commit/4093ae8ebf857e3ca150855ae49807688aa1e59e)

**Decisione.** Sospendere per ora le prove con selezioni casuali. Conservare UNICA ed E14 nei rispettivi ruoli. In USA e TR il margine stimato individua mesi storicamente più favorevoli del riferimento casuale, con forte dipendenza da alcuni episodi. In EU la selezione peggiora il conto. La prova sulla rimozione del vincolo di stabilità resta inconclusiva sul piano predittivo e non supera le condizioni economiche comuni.

## Che cosa è stato confrontato

In ciascun paniere le due posizioni sono quelle preesistenti. Si misura quando portare al 75% il peso teorico del secondo ETF prima delle difese, fino al primo cambio di coppia, ruolo o piano. Altrimenti si usa E14. MARGINE richiede una stima positiva del beneficio netto. DOPPIO aggiunge una probabilità sopra il 50%. DUE richiede anche il superamento congiunto in almeno 375 repliche su 500. Il primo confronto distribuisce a caso lo stesso numero di interventi tra 58 mesi. Ogni confronto successivo sorteggia tra i mesi ammessi allo stadio precedente. I denominatori cambiano.

| Paniere | Regola | Azioni / possibili | CAGR | Mediana casuale | CAGR almeno pari su 1.000 | Anche calo massimo non peggiore |
|---|---|---:|---:|---:|---:|---:|
| USA | MARGINE | 27 / 58 | 61,49% | 46,89% | 32 | 27 |
| USA | DOPPIO | 15 / 27 | 61,14% | 59,20% | 374 | 360 |
| USA | DUE | 0 / 15 | 56,87% | — | — | — |
| EU | MARGINE | 24 / 58 | 19,73% | 21,95% | 837 | 574 |
| EU | DOPPIO | 2 / 24 | 24,06% | 24,68% | 727 | 717 |
| EU | DUE | 0 / 2 | 25,16% | — | — | — |
| TR | MARGINE | 33 / 58 | 61,15% | 52,35% | 37 | 17 |
| TR | DOPPIO | 30 / 33 | 59,90% | 60,52% | 617 | 500 |
| TR | DUE | 12 / 30 | 54,98% | 56,47% | 659 | 656 |

Con zero azioni esiste un solo portafoglio possibile a numero fissato. Le 1.000 estrazioni DOPPIO coprono 268 combinazioni diverse su 276 in EU e 908 su 5.456 in TR. Nel test precedente ET75, 367 su 1.000 eguagliavano o superavano DUE scegliendo 12 mesi tra 58 in TR. Qui 659 su 1.000 lo fanno scegliendo tra i 30 già filtrati. Questa differenza aiuta a distinguere la qualità della selezione iniziale dal valore incrementale della stabilità.

## Che cosa rimane rispetto a E14

Nel primo stadio solo 98 conti casuali USA, 76 EU e 342 TR raggiungono E14. In USA il divario di MARGINE sulla mediana casuale è di 14,59 punti annui, di cui 9,98 separano già E14 dalla mediana. Un confronto favorevole col caso può quindi sovrastimare il guadagno pratico. L'azione cambia **i pesi**. Questa prova non misura la qualità del ranking dell'intero universo ETF.

| MARGINE meno E14, punti annui di CAGR | Base | Costi doppi | Ritardo | Stress congiunto | Dal 2024 | Senza il migliore | Senza i tre migliori |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | +4,62 | +4,50 | +2,38 | +2,22 | +4,22 | −1,25 | −8,15 |
| EU | −5,43 | −5,28 | −5,67 | −5,60 | −5,37 | −6,09 | −7,31 |
| TR | +6,70 | +6,51 | +6,49 | +6,31 | −1,40 | +3,81 | −0,74 |

Gli interventi omessi sono ordinati per calo di capitale finale alla singola rimozione. Il conto viene ricalcolato dall'inizio con i pesi E14 nei mesi esclusi. La rimozione congiunta è diversa dalla cancellazione dei migliori rendimenti mensili. Gli arrotondamenti sono applicati solo a fine calcolo.

- **USA.** Gennaio 2022 è l'unico dei 27 interventi la cui rimozione porta il risultato sotto E14. Solo 13 interventi su 27 hanno beneficio isolato positivo. La mediana è −0,12 punti, ma il beneficio medio è +0,76 punti. Le tre date più influenti sono gennaio 2022, maggio 2024 e luglio 2022.
- **EU.** Otto interventi favorevoli su 24. Anche la migliore singola rimozione lascia −3,91 punti annui rispetto a E14. Il secondo filtro limita i danni perché riduce le operazioni, ma i due piani mantenuti perdono entrambi. Nel confronto a parità di numero di interventi il filtro non seleziona bene.
- **TR.** Diciannove interventi favorevoli su 33. Nei piani scelti il beneficio isolato medio è −0,38 punti nelle prime cinque sedute e +1,00 nel residuo. I tre interventi più influenti sono gennaio 2022, novembre 2023 e settembre 2026. Anche il calo massimo migliora da −26,25% a −23,80% con MARGINE sul periodo intero. DUE conserva 5 piani favorevoli su 12 e ne lascia fuori 12 su 18 rispetto a DOPPIO. La sottoperformance dal 2024 limita la trasferibilità del risultato. La finestra è già osservata.

## Previsione e incertezza

Sui 58 piani per conto, il segno del margine è corretto 34, 28 e 33 volte in USA, EU e TR contro 35, 36 e 28 prevedendo sempre che l'intervento non convenga. Le correlazioni di Spearman tra stima e beneficio sono +0,074, −0,208 e +0,142. Le variazioni dell'errore quadratico medio contro zero sono −1,48%, +5,43% e −0,82%. Il Brier della probabilità è 0,2486, 0,2465 e 0,2612 contro 0,25 assegnando sempre 50%. Il miglior segnale di segno è su TR e la sua probabilità è peggiore del riferimento neutrale.

Per DOPPIO meno DUE le bande simultanee al 95% del beneficio isolato medio includono zero in tutti e tre i panieri, come quelle della crescita logaritmica annualizzata. In EU i due interventi ulteriori sono meno dei cinque richiesti. La [diagnosi sugli otto disaccordi TR](../et76/out/attribution.csv) riguarda DOPPIO contro N_DOPPIO, un confronto diverso. A parità di probabilità 7,74 dei 10,56 punti annui di scarto sono associati alle perdite evitate e 2,82 agli interventi aggiunti, mediando i due ordini di calcolo. Risultato esplorativo su date già viste.

## Riproduzione e controlli

[Selezioni e distribuzioni](out/comparisons.csv) · [Verifiche](out/verification.csv) · [Qualità delle stime](out/forecast.csv) · [Benefici per gruppo](out/stages.csv) · [Conti e stress](out/account_effect.csv) · [Omissioni](out/omissions.csv) · [Impronte](results.sha256)

- Da `research/perseo_20261124/et`, eseguire `bash et78c/replica.sh` per ricostruire gli indici dai file salvati e controllare i risultati. Il comando verifica le scelte con i semi originali, ricava CAGR e calo massimo dai NAV giornalieri e riscontra la numerosità degli ordini e le commissioni. Conservare i file binari di Git senza trasformazioni di fine riga.
- Per la replica integrale a partire dalle scelte congelate, lavorare su una copia di ricerca. Ripristinare gli archivi privati ET12/14, ET20 e Q in `inputs/ETF` con le [impronte originali](../et76/inputs.sha256), poi eseguire `bash et78c/replica.sh full`. Il comando rigenera anche i sorteggi storici con gli stessi semi. Nessun aggiornamento automatico. Ambiente Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. PDF riproducibile con `python3 et78c/report.py`, ReportLab 4.4.10 e INTER_DIR con i due file Inter TTF Regular e Bold.
- La replica dei 108 percorsi principali e dei 60 riscontri ET75 ha riprodotto esattamente le 19 tabelle rigenerate da ledger, measure e attribution. Le tre tabelle dei sorteggi TR coincidono byte per byte con il deposito precedente. L'ulteriore verifica dei sette confronti include 7.000 estrazioni, 6.176 percorsi distinti contando separatamente le prove, 241 archivi NPZ e 90 conti di sensibilità su MARGINE. Controlli interni, senza una nuova revisione esterna.

Sviluppo retrospettivo da gennaio 2022 a ottobre 2026, chiusura 2 novembre. Conti separati iniziati nel 2020 con 10.000 USD per USA e 10.000 EUR per EU e TR. Base a 15 punti base per lato più 1 per ordine, prima delle imposte. Stress congiunto a 30 punti base per lato, ritardo di una seduta e 10 punti base aggiuntivi sugli stop. Restano i limiti dei dati storici e delle rettifiche originali. I sorteggi condividono la stessa storia e le frequenze non sono probabilità di successo futuro. Nessun ordine reale.
