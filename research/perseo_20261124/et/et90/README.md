# ET90–92 · Quanto ci costa uscire dai vincitori?

17 dicembre 2026 · [Perseo_ET90-92.pdf](Perseo_ET90-92.pdf) · [Otto studi SciSpace](LETTERATURA.md) · [ET87–89](../et87/README.md) · [Protocollo registrato](../../../../docs/perseo/esperimenti/2026-12-17_ET90-92_v1.md)

**Decisione. Conservare UNICA.** La penalizzazione di alcuni forti vincitori è documentata e particolarmente costosa negli USA. Il tentativo di riconoscerli migliora poco le previsioni EU e TR rispetto a volatilità e momentum, peggiora quelle USA e lascia una sottostima dei rialzi su tutti i titolari. Il nuovo intervento va respinto. E14 resta candidata, V01 ferma. Nessuna modifica alle strategie attive o alle raccolte su date nuove.

[Protocollo e studi](https://github.com/AM1975MA/Test/commit/bd2b7a1727bb8ac9357e498ed57b5e3f8c8f4371) · [Previsioni e scelte prima della misura](https://github.com/AM1975MA/Test/commit/560b161816d1381bf44d1ac978b0aee8aa872629) · [Esiti, codice e verifica](https://github.com/AM1975MA/Test/commit/f1d184d717b19112b73e3d929f5dd5aaa38d1549). L'archivio era già stato esplorato. La sequenza documenta la disciplina del test, senza trasformarlo in una prova prospettica.

## ET90 · Sostituzioni e tagli sono due problemi diversi

Per ciascun mese, un **forte vincitore** supera di almeno 5 punti percentuali la mediana dei rappresentanti del proprio paniere. Un forte perdente è almeno 5 punti sotto. Il criterio è relativo. Un guadagno contenuto durante un ribasso di mercato può quindi bastare. Per capire l'effetto sul capitale guardiamo anche il rendimento assoluto e il peso.

### Cedere il titolare per lo sfidante

Ripresi i 55 cambi accettati da ET83. In 52 casi il confronto a peso fisso è valutabile. Lo scarto è il peso per la differenza di rendimento fra sfidante e titolare meno la differenza di costo preventivata, anche quando il costo differenziale è negativo. La quota è il rapporto fra il saldo dei cambi con un titolare poi forte vincitore e il saldo di tutti i cambi. Nei numeratori sono inclusi anche i cambi riusciti.

| Paniere | Cambi validi | Uscite da forti vincitori | Di cui peggiorative | Saldo di queste uscite, pp | Saldo totale, pp | Quota |
|---|---:|---:|---:|---:|---:|---:|
| USA | 25 | 5 | 5 | −25,23 | −26,70 | 94,48% |
| EU | 11 | 3 | 3 | −8,48 | −12,41 | 68,31% |
| TR | 16 | 5 | 3 | −12,56 | −37,17 | 33,80% |

Somme semplici di differenze mensili in punti di capitale, senza capitalizzazione, stop o variazioni inframensili. **Le quote non misurano il calo del conto**. Il gruppo è individuato con il senno di poi. Sui 52 cambi, gli entranti diventano forti vincitori in 12 casi e gli uscenti in 13. Il conteggio da solo nasconde la dimensione degli errori. Ad esempio il 2 luglio 2026 USA si passa da DBO (+12,56%) a XBI (−5,55%) con un costo di opportunità netto di 12,14 punti di capitale. In TR, ad agosto 2026, lasciare un vincitore da +24,04% per uno da +24,69% è invece positivo.

**Prova diagnostica con probabilità congelate.** Rinunciare al cambio quando il titolare ha probabilità di forte rialzo superiore allo sfidante blocca 26 cambi valutabili. Evita 9 degli 11 errori sui titolari forti vincitori ma respinge 10 dei 20 cambi redditizi complessivi. Restano 17, 4 e 5 cambi con saldi −12,14, −2,39 e −24,43 punti. Anche in questo caso mantenere tutti i titolari è preferibile a consuntivo. Nessun secondo conto selezionato.

[Decisioni](out/swaps.csv) · [Esiti](out/swap_outcomes.csv) · [Attribuzione](out/swaps_attribution.csv) · [Conteggi](out/swap_summary.csv)

### Dimezzare il peso in caso di allarme

| Gruppo | Forti rialzi | Forti ribassi | Fra i primi cinque contributi positivi |
|---|---:|---:|---:|
| USA, 17 allarmi | 8 (47,1%) | 6 (35,3%) | 2 |
| USA, 97 altri | 27 (27,8%) | 11 (11,3%) | 3 |
| EU, 116 senza allarmi | 27 (23,3%) | 6 (5,2%) | 5 |
| TR, 4 allarmi misurabili | 2 (50,0%) | 1 (25,0%) | 0 |
| TR, 106 altri | 34 (32,1%) | 15 (14,2%) | 5 |

Gli allarmi ET87 selezionano casi estremi di entrambi i segni. Il dimezzamento ET89, misurato come metà del peso iniziale per l'opposto del rendimento fino al piano mensile seguente, in USA sacrifica 44,81 punti di guadagni ed evita 25,33 punti di perdite. In TR sacrifica 1,42 ed evita 8,27 su quattro casi. Nella nuova regola USA sacrifica 25,20 e ne evita soltanto 1,78. Il piano effettivo può terminare prima. Il 3 gennaio 2024 in TR il peso obiettivo viene modificato per una sola seduta, senza alcun effetto sul saldo finale.

I cinque contributi positivi più grandi, ordinati per peso iniziale di UNICA moltiplicato per il rendimento, sommano 129,55, 47,61 e 98,31 punti. ET89 ne taglia due negli USA (UNG e BNO, 47,02 punti prima del dimezzamento) e nessuno altrove. ET83 ne sostituisce solo uno in TR con un vantaggio. **Non c'è evidenza di una penalizzazione generalizzata dei cinque maggiori contributi in ogni mercato.**

[Posizioni](out/results.csv) · [Primi cinque](out/best5.csv) · [Conto a pesi fissi](out/attribution.csv). Per i gruppi di controllo senza intervento le colonne delta di quest'ultimo file indicano il taglio ipotetico di metà peso, non applicato. Per ET83, cancel e kept_swap indicano il saldo delle sostituzioni originarie nel sottoinsieme.

## ET91 · Il modello distingue la direzione?

P01, un rappresentante per famiglia. Dati di prezzo D2 da Q, verifica M5 con ET79. Stime locali dal 2020, entro il trimestre solo esiti maturati prima del suo inizio. Dopo l'addestramento, 58 decisioni mensili per mercato da gennaio 2022 a ottobre 2026. Dalla prima apertura del piano al primo piano del mese dopo, USD in USA ed EUR in EU e TR. Si richiedono prezzi e volumi positivi agli estremi, almeno 20 rappresentanti e copertura dell'80%. Dei 348 titolari F7, 340 hanno esito. Manca il rinnovo ottobre 2026 USA e TR, inoltre TR è incompleto in novembre e dicembre 2023. Tre mesi EU con ripiego di archivio, una posizione EU e una TR senza storico annuale sufficiente. Nessuna di queste ultime due genera un allarme. Conto con tutte le decisioni, anche senza esito.

Prima stimiamo la probabilità di un movimento ampio con la volatilità relativa a 63 sedute. Poi stimiamo la probabilità di segno positivo dato un estremo, sugli stessi casi completi fra modelli. Un voto per mese, poi pesi uguali fra i fondi di ciascuna regressione. Alla base con volatilità e momentum normalizzato a 21 e 63 sedute aggiungiamo distanza dal massimo annuale, prevalenza dei giorni positivi e differenza normalizzata delle semivarianze. Quest'ultima è esattamente **1 − 2 × downside** sulle posizioni considerate. Aggiunge un campo alla base ristretta ma riformula un'informazione nota a ET87. Per stimare il massimo servono 200 chiusure su 252 e un prezzo nelle cinque sedute precedenti. In difetto tutte le estensioni usano la base. I soli due titolari con questa lacuna mantengono il peso.

| Paniere | Brier base − esteso × 1.000, IC 95% | Brier volatilità − esteso × 1.000, IC 95% | Verso corretto sugli estremi, base → esteso |
|---|---:|---:|---:|
| USA | −1,07 [−6,78, +4,64] | −1,44 [−6,94, +4,06] | 34 → 29 su 52 |
| EU | +1,05 [−0,51, +2,61] | +0,83 [−1,65, +3,32] | 12 → 15 su 33 |
| TR | +2,15 [−1,43, +5,74] | +2,31 [−2,55, +7,17] | 20 → 25 su 52 |

Primaria sui 55 mesi comuni. Somma dei Brier delle due code, media per mese, positivo a favore dell'estensione. Intervalli simultanei al 95% sui sei confronti con massimo standardizzato e 12.000 ricampionamenti a blocchi circolari sincronizzati, seme 20261212. Tutti includono zero con blocchi di 6, 3 e 12 mesi. Conteggio della direzione su tutti i casi estremi classificabili di ciascun paniere. La frequenza storica locale di segno, a pari probabilità di evento estremo, produce un errore aggregato più basso dell'estensione in tutti e tre i panieri sull'intero campione valido.

**Il risultato più utile per il prossimo test è la calibrazione.** Sui titolari F7 la media prevista di forte rialzo è 18,19%, 9,11%, 12,44% contro frequenze 30,70%, 23,28%, 32,73%. Il modello impara sull'universo e decide su due fondi già selezionati. È una spiegazione plausibile da verificare su date nuove. Anche un riequilibrio delle probabilità medie può lasciare invariata la qualità della graduatoria.

**Controlli.** Rispetto alla base, per i titolari dal 2024 le differenze di errore per mille sono −0,43, +1,02 e +3,09. Senza ripieghi −1,03, +1,08 e +2,14. Sui primi dieci del ranking originario per tutti i mesi locali −0,59, +0,41 e +1,73. Per coppie estreme di segno opposto nella stessa fascia di volatilità, il forte vincitore ha il punteggio direzionale maggiore nel 43,0%, 52,1% e 56,4% dei confronti fra titolari. Imponendo anche lo stesso mese restano solo 2, 1 e 2 coppie, contro 110, 68 e 73 fra i primi dieci con 57,3%, 50,0% e 38,4% di concordanza. I confronti sono dipendenti. Nessuna scelta di modello dopo l'esito.

[Stime](out/predictions.csv) · [Coefficienti](out/fits.csv) · [Calendario](out/clock.csv) · [Punteggi e varianti singole](out/scores.csv) · [Coppie](out/pairs.csv) · [Bande](out/bands.csv) · [Mesi](out/monthly.csv)

## ET92 · Gli ordini simulati

Solo su allarme ET87 si dimezza il peso se il segno positivo è stimato sotto 50% dato un estremo. Altrimenti si conserva. La parte liberata resta in cassa fino al successivo piano F7, anche inframensile. Conto 3 gennaio 2022 – 2 novembre 2026. Costi di 15 o 30 punti base per lato più 1 per ordine, possibile ritardo di un'apertura e altri 10 pb per stop nella prova congiunta.

| Paniere | F7 | UNICA | ET89 | Solo base direzionale | Esteso ET92 | Calo massimo UNICA → ET92 |
|---|---:|---:|---:|---:|---:|---:|
| USA | 46,73% | 50,30% | 45,40% | 47,67% | 44,58% | 24,84% → 24,85% |
| EU | 23,79% | 24,36% | 24,36% | 24,36% | 24,36% | 18,83% → 18,83% |
| TR | 42,33% | 43,69% | 45,37% | 45,37% | 45,37% | 26,31% → 23,70% |

Rendimenti annui composti. In USA lo scarto rispetto a UNICA è −5,72 punti nel caso base, −5,29 con maggiori costi, −4,24 con ritardo, −3,81 nello stress congiunto. In EU è zero sempre. In TR +1,69, +1,83, +1,39 e +1,58. È lo stesso risultato di ET89. Le nuove probabilità non cambiano la scelta in EU e TR.

- **USA.** Restano 6 tagli, 5 su UNG. I tagli annullati riguardano 4 forti vincitori, 5 forti perdenti e 2 esiti intermedi. Conservare il peso aiuta in 4 degli 11 ricalcoli individuali. L'esempio favorevole più importante è BNO ad agosto 2026 (+1,73 punti di CAGR). PALL a febbraio e marzo 2026 costa rispettivamente 1,57 e 1,46 punti. Il taglio confermato su UNG a febbraio 2025 costa da solo 3,58 punti. Il calo massimo peggiora dal 17,41% di ET89 al 24,85%. Omettendo tutti i tagli UNG resta −0,27 punti contro UNICA. Togliendo insieme i tre tagli più favorevoli resta −5,84. Nessuna esclusione di strumento proposta.
- **TR.** Togliendo il 2 ottobre 2026 lo scarto scende a −0,71. Togliendo entrambi i tagli senza esito +0,71. Togliendo insieme i tre migliori −1,75. La differenza fra questi casi mostra perché gli allarmi senza maturazione restano nel conto principale.
- **Validità.** Manca il vantaggio comune di 0,50 punti annui rispetto a UNICA, mancano la tenuta alle omissioni e la conferma predittiva. Nessuna operazione reale. Sviluppo retrospettivo su prezzi con verifiche incomplete di universo storico, rettifiche, distribuzioni, valute, esposizioni e orari esterni. Nessun rendimento totale certificato. Controlli interni, senza revisione indipendente.

[Conti](out/accounts.csv) · [Effetto dei 23 singoli interventi](out/individual.csv) · [Date e durata](out/alerts.csv) · [Stop e rientri](out/effects.csv) · [Controlli](out/controls.csv). Le colonne keep_vs_half misurano il vantaggio del peso intero sostituendo una sola scelta. In accounts, mode C è nativo, A senza stop, B con ripresa rinviata. full è ET89, extended ET92, base usa la direzione senza i tre campi, mature è la sensibilità con soli esiti e no_ung mantiene sempre il peso su UNG. Per redo la data in omit identifica il singolo taglio riattivato. Per extended indica le decisioni escluse. Le serie nav e orders riguardano i conti senza omissioni, inclusi i controlli, in file gzip divisi per dimensione. Gli effetti delle singole modifiche non sono additivi.

**Verifica complementare separata.** [ET93–95](https://github.com/AM1975MA/Test/blob/a1dfb952a3b133a8242bb2be05e08ee7b2afe9d4/docs/perseo/esperimenti/2026-12-17_ET93-95_v1.md) studia anche la distribuzione dei pesi fra i due titolari. [Conti](https://github.com/AM1975MA/Test/blob/a1dfb952a3b133a8242bb2be05e08ee7b2afe9d4/research/perseo_20261124/et/et93/out/accounts.csv). Uniformare sistematicamente i pesi a pari esposizione penalizza il rendimento di 7,14, 2,83 e 1,24 punti contro UNICA. Uniformarli solo quando il titolare meno pesato prevale sia in probabilità di forte rialzo sia in scarto previsto produce +0,31, −2,19 e +0,36 punti. È lo stesso archivio di sviluppo. Le due prove non costituiscono conferme indipendenti.

## Replica

Controllati i 24 conti di riferimento con 12.670 eseguiti di controllo, i 12 casi ET89 nei quattro scenari e la riconciliazione di 127 simulazioni. L'emissione delle previsioni resta identica con soli dati di addestramento maturati e modificando gli esiti contemporanei. [Ricalcolo da coefficienti](out/verification.csv) entro 1,2 × 10⁻¹⁶. Replica in cartella di lavoro pulita, 33 file identici per SHA-256.

```bash
cd research/perseo_20261124/et
bash et90/replica.sh
```

Per ricalcolare in una copia separata ripristinare nella sottocartella inputs/ETF i due originali privati Perseo_Q_Ricerca_20261213.zip e Perseo_M5_Listwise_Top2_20261211.zip secondo le [impronte ET55](../et55/inputs.sha256). Lo script verifica entrambi, estrae Q in una directory temporanea, rigenera gli output e confronta le impronte delle previsioni prima delle misure. Nessuna quotazione grezza nel deposito.

```bash
bash et90/replica.sh full
python3 et90/report.py Perseo_ET90-92.pdf
```

Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, ReportLab 4.4.10. Inter 400Regular e 700Bold in INTER_DIR. La verifica binaria dipende anche dalle versioni di compressione e librerie numeriche. [Input](inputs.sha256) · [Previsioni](locked.sha256) · [Tutti gli output](outputs.sha256) · [Stima](predict.py) · [Misura](measure.py) · [Conto](account90.py) · [Controlli](check.py) · [Replica](replica.sh) · [PDF](report.py)
