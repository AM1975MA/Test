# ET122–125 · Il segno a parità di rischio

17 dicembre 2026 · [Perseo_ET122-125.pdf](https://chatgpt.com/library?file_id=libfile_fde3_f-637e0028c4108191bd5c55bf6b447341_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Perseo_ET122-125_coppie.csv](https://chatgpt.com/library?file_id=libfile_fde3_f-be357659f100819191139f62e9f246ff_549d1bce98388191a0aeb13709c4eff9&account_id=personal)

[Scheda](https://github.com/AM1975MA/Test/blob/70e1fd3625007edf2840b51cc993d4cd518e6472/docs/perseo/esperimenti/2026-12-17_ET122-125_v1.md) · [Previsioni e decisioni](https://github.com/AM1975MA/Test/commit/84bcc71764340ed231d7a0124a318a6eea6a8e86) · [Risultati](https://github.com/AM1975MA/Test/commit/ec53844ec6883402d65a032cd8aabcc8e386aac5) · [Rapporto](Perseo_ET122-125.pdf) · [Componenti](../../../docs/perseo/LAYER.md).

**Risposta.** In EU il nuovo segno N migliora l’ordinamento rispetto a ET90 (O). Rispetto al caso, a ORIG e nella qualità delle probabilità resta incertezza. Conservare l’ipotesi di persistenza e accelerazione. Su USA e TR manca un progresso coerente. **Scelta.** Su EU con la regola del segno N sacrifica un rialzo evitando sette ribassi. **Conto.** Nessun abbinamento idoneo per i tre panieri. Restano invariati UNICA, E14 e V01. Controlli interni retrospettivi, nessun mese futuro acquisito.

## ET122 · Campione e segno

Tutte le linee D2 di [ET119](../et119/README.md), 76 USA in USD, 159 EU e 1.848 TR in EUR. Date gennaio 2022 – ottobre 2026, dal primo piano del mese all’apertura del piano mensile seguente. Validità e mediana P01 di ET119. Prezzi e volumi positivi ai due estremi. USA e TR senza rinnovo in ottobre 2026, TR sotto copertura minima novembre e dicembre 2023. Tre mesi EU con ripiego sulla graduatoria archiviata. Elenco storico, ammissioni, cessazioni, classificazione statica e investibilità non certificati punto per punto. [Disponibilità](out/universe.csv) e [percorso storico](out/pipeline.csv). 78.540 stime valutabili su 87.460 esiti validi. Mancano stime per 0, 29 e 429 rialzi. I rappresentanti coprono 460/481, 314/343 e 3.334/3.586 famiglie-mese con rialzi stimabili. Scostamento dal sottostante non misurato.

L’ampiezza ET90 dipende dal log della deviazione standard giornaliera dei rendimenti log relativi alla mediana, 63 sedute precedenti. Si confrontano famiglie diverse a parità approssimata, rapporto di volatilità ≤1,05, distanza fra probabilità di estremo ≤1 punto. [Impronte per le tre tolleranze](out/pairs.csv). Tra tutte le coppie si valutano quelle con un estremo positivo e uno negativo, ±5 punti attorno alla mediana. Confronto di probabilità condizionate, parità a metà. Stesso peso per coppia nel mese e per mese informativo. Esito noto solo per definire la misura, nessun impiego di questo filtro nelle decisioni.

| Paniere | Coppie / mesi | Vincitori / perdenti abbinati¹ | Solo vol. | O | N | N meno O in punti, IC simultaneo 95% |
|---|---:|---:|---:|---:|---:|---:|
| USA | 199 / 43 | 141 / 122 | 48,14% | 50,39% | 50,84% | +0,44 [−8,57, +9,45] |
| EU | 228 / 32 | 127 / 111 | 54,80% | 45,61% | 61,85% | +16,24 [+1,86, +30,62] |
| TR | 15.606 / 55 | 3.258 / 2.493 | 51,19% | 52,66% | 50,37% | −2,29 [−7,15, +2,57] |

¹ Linee-mese distinte. [Appaiamenti](out/paired.csv) · [Intervalli](out/intervals.csv) · [Numero di ticker](out/usage.csv). A ET90 si aggiungono sei variabili in cinque gruppi. A misura la media dei segni dei rendimenti relativi su tre blocchi di 21 e la differenza normalizzata tra ultimo e primo. B misura lo sbilanciamento fra semivarianze a 21. C è R² della retta sul cumulato relativo a 63. D è il momentum a 21 normalizzato meno la media dei rappresentanti di altre famiglie del medesimo gruppo U91. E è lo spostamento della retta diviso per la deviazione standard dei residui. A neutro con meno di 14 dati in un blocco. D neutro in 3.078, 871 e 64.779 casi per assenza di confronto. Altre lacune giornaliere azzerate nel cumulato dopo il minimo ET87. I gruppi C ed E hanno un legame matematico, le rimozioni singole non identificano effetti causali.

[Stime](lock.py) con storia matura dal 2020, pesi temporali e regressione logistica ET90, previsione trimestrale per paniere. Stesse righe di addestramento mature per il segno con o senza massimo annuale. [Parametri delle distribuzioni](out/parameters.csv) · [Coefficienti](out/models.json.gz). Unire i file pred*.npy in ordine lessicografico alle sole righe ok di forecast_ ET119 nello stesso ordine. Colonne log volatilità, blocco insufficiente, gruppo mancante, N e cinque versioni senza A/B/C/D/E. 

[Inferenza](infer.py) su 58 mesi con lacune conservate, 12.000 ricampionamenti circolari di blocchi di 6 mesi, anche 3 e 12, seme 20261212. Massimo scarto assoluto standardizzato con deviazione bootstrap per famiglia. Tre panieri insieme, 15 contrasti sul segno, 9 sulle scelte e 9 sul conto. Sotto 24 mesi solo descrizione. N contro il caso include zero sempre. Il vantaggio EU su O include zero con blocchi di tre mesi. Il Brier condizionato su tutti gli estremi EU scende di 0,00285 contro O e di 0,00093 contro la sola volatilità, entrambi incerti. Senza A l’ordinamento EU scende al 49,93%. Dal 2024 N arriva al 63,0% in appena 17 mesi EU, con errore Brier superiore a O.

Controlli aggiuntivi successivi alla misura, fuori dalla famiglia primaria. [Esclusione di una famiglia per volta](out/familycheck.csv), EU 58,9–65,7%, e controllo di freschezza. [ORIG sui rappresentanti](out/orig.csv) usa posizione minore come punteggio migliore. N contro ORIG su USA, EU, TR vale 55,54 contro 59,10%, 62,25 contro 61,68%, 49,98 contro 54,45%. Nessun divario conclusivo. Sul CSV mensile celle vuote in assenza di coppie. Percentuali espresse su scala 0–100.

## ET123 · Previsioni locali

[Misure mensili](out/local.csv). Brier dell’estremo migliore della frequenza storica matura del 14,9%, 8,4%, 11,8%. La volatilità è già l’unico ingresso di questo modello. Nessun vantaggio incrementale su sé stesso. Errori per scenario rispetto a media storica semplice della classe. Stima scalata con volatilità relativa per radice di 21 applicata allo scarto oltre soglia nelle code e al rendimento relativo al centro con limite ±5 punti. Migliora nelle code USA e TR e peggiora in EU. Le fasce storiche 10–90 scalate migliorano il punteggio d’intervallo del 12,7%, 8,5%, 11,5%, copertura circa 81–82%. Risultati descrittivi.

[Sostituzione](out/swaps.csv). A parità di magnitudini scalate, differenza tra le medie dei tre scenari pesati con le rispettive probabilità. Su 676, 872 e 817 cambi ET79 valutabili, l’MSE di N supera quello di zero del 2,03%, 0,53%, 0,94% e quello di O dello 0,95%, 0,11%, 0,73%. [Dipendenza e concentrazione](out/risk.csv). Covarianza storica delle ultime 63 sedute contro quella fra le aperture giornaliere future, minimo 66% osservabile. MSE inferiore allo zero dell’11,2%, 40,1%, 41,9%. HHI delle quote relative UNICA medio 0,607, 0,598, 0,607 contro 0,5 a parti uguali. Nessun budget esterno per valutare l’aderenza al rischio obiettivo.

## ET124 · Graduatoria e rosa

[AUC](out/local.csv) su tutte le linee stimabili. [Rose e selezioni](out/top.csv) sui rappresentanti, senza rimpiazzi. T per i dieci, P per i due a probabilità congiunta più alta, S per i due a segno più alto. Prefisso V per la rosa comune per volatilità. Sui 57, 58 e 49 mesi completi per le tre rose N cattura 166/460, 94/307 e 171/2.981 rialzi. Fra i due posti P o S, i confronti [comuni](out/common.csv) usano 57, 58 e 51 mesi. A rosa di volatilità fissa con S, N contro O raccoglie 34 contro 32 rialzi USA, 22 contro 21 EU, 36 contro 39 TR. [Posti cambiati](out/changes.csv). Interazione sul saldo delle frequenze di rialzo e ribasso, (NS−OS)−(NP−OP), −0,88, +1,72 e −7,84 punti. Tutti gli intervalli includono zero.

## ET125 · Operazioni e conti

[Decisioni](out/plans.csv) sul primo piano mensile. 167 su 174 autorizzate da ET102, 165 misurabili fino al primo rinnovo F7 anche inframensile. O e N cambiano rispettivamente 2, 8, 4 scelte con P e 6, 15, 6 con S. Le identità dei titolari restano F7. Il 10% della quota congiunta viene trasferito dalla seconda alla prima linea se la decisione vale +1 e viceversa per −1. [Netti isolati](out/isolated.csv) con preventivo iniziale contro commissioni differenziali effettive dell’intera finestra. [Esecuzione](out/delivery.csv) su posizioni a fine seduta valorizzate all’apertura, rispetto al conto UNICA, metà del differenziale dei due pesi firmato. Le differenze includono vincoli e stop. Le operazioni ordinarie usano le aperture del simulatore, senza misura indipendente della liquidità o del ritardo reale.

[Stop e riacquisti](out/episodes.csv). Per gli stop UNICA base, confronto della quantità ceduta contro detenzione fino al primo acquisto successivo prima del rinnovo o fino al rinnovo. Detratte la vendita e, in caso di rientro, la commissione ipotetica sulla quantità originaria. Al rientro si usa la quantità acquistata contro cassa fino a prima vendita o rinnovo, incluso uno stop nella stessa seduta. Alla vendita si liquida convenzionalmente l’intero lotto al prezzo osservato con relativo costo, al rinnovo si usa il prezzo di apertura. Saldi in punti base sul patrimonio di inizio episodio. Cinque stop senza rinnovo successivo esclusi. Effetti locali non sommabili.

[Conti](out/accounts.csv) · [Stress](out/stress.csv) · [Annualità](out/annual.csv) · [Controlli](out/controls.csv). 58 mesi fino al 2 novembre 2026. D2 ante imposte, costo 1 per ordine e 15 pb per lato, stress 30 pb, ritardo una seduta, congiunto con 10 pb sugli stop. Rischio attivo da log mensili annualizzati. Omissione a posteriori dei tre migliori mesi relativi alla simulazione di UNICA senza ricalcolo del percorso. NP contro UNICA vale +3,56, −2,33, +0,61 punti CAGR. Peggioramento del calo massimo 2,48, 1,09, 0,83 punti. Il vantaggio TR senza i tre mesi scende a −1,14 punti log annui. Interazione annua log +1,80 punti EU [−0,93, +4,53]. Nessuna interazione conclusiva. I 26.332 eseguiti nel periodo dei 72 conti includono le ripetizioni dei controlli. Identità e prezzi non sostituiti con quelli delle rose sperimentali.

## Replica

Da research/perseo_20261124/et, ambiente e archivi privati come [ET119](../et119/README.md), [impronte ET55](../et55/inputs.sha256), rettifiche D2 incluse. Con le uscite originali ET119, ET102 e ET96 presenti, eseguire in una copia di lavoro. Controllo interno con secondo calcolo delle coppie, quadratura dei 72 conti e confronto dei 24 riferimenti con ET102. Replica separata completa con impronte identiche per 27 voci di congelamento e 36 di risultato. Nessuna validazione esterna.

```bash
bash et122/replica.sh full
python3 et122/detail.py
python3 et122/report.py et122/Perseo_ET122-125.pdf
```