# Revisione di ET185

21 dicembre 2026. [Piano antecedente ai calcoli](https://github.com/AM1975MA/Test/commit/063fdcf5c5e8947c502c4ec6a2ccdfe412cd0514) · [Scelte prima della verifica](https://github.com/AM1975MA/Test/commit/54ba400ec048ce54c5f8a8cab819fe02f7112f02) · [Dettagli della ripresa](https://github.com/AM1975MA/Test/commit/72045ff0888fd183c8d77fa38e6084a7fad2f768) · [Risultati riesaminati](https://github.com/AM1975MA/Test/commit/ea797a17d2a05a9bbbbab9e038196bdbe9eac37e).

## Controlli di replica

- Le quattro impronte degli input e le sette del file di scelta coincidono. La ricostruzione delle 630 simulazioni per regola ha riprodotto i cinque file di selezione e controllo depositati prima della verifica. Le previsioni dello sviluppo restano uguali entro 10⁻¹³ aggiungendo i 270 conti e i tre cataloghi alla sola fase di previsione.
- La replica indipendente dall'ambiente iniziale, in una cartella pulita, ha riprodotto i 31 file di risultato (sui CSV compressi si confronta il contenuto decompresso) e tutti gli array dei 74 file privati. Il [confronto con ET184](out/parita_ET184.csv) non rileva differenze sulle sette regole storiche nelle 903 posizioni per quattro scenari, 67 valori per percorso, e sul CAGR completo senza le integrazioni D2.
- I controlli di cassa, quote, prezzo, commissioni e patrimonio all'apertura coprono 16.254 percorsi base e 5.733 sotto stress per le sette regole selezionate sui 270 e i tre cataloghi. Errore massimo sul patrimonio inferiore a 4,1 × 10⁻¹⁰ in valuta locale. I 6.690.524 eseguiti simulati di base includono la storia dal 2020. I 58 mesi contengono 4.432.300 eseguiti. [Sviluppo](out/audit_train.csv) · [Verifica e cataloghi](out/audit_valid.csv).

## Controprova indipendente del revisore Perseo

Il revisore ha letto il protocollo prima di ricevere i risultati. Ha ricostruito la sequenza delle 194 date di piano complessive e controllato l'ordine tra previsione, disponibilità e piano. Nei 48 aggiornamenti per area e trimestre l'ultimo esito ammesso precede il limite di almeno 18 giorni. Questo verifica la cronologia interna. Origine, revisioni e disponibilità storica effettiva delle serie richiedono un controllo distinto.

Ha ricalcolato i contrasti dai risultati di verifica, le omissioni e i limiti. I 52 confronti economici a varianza positiva includono zero in tutti e tre i ricampionamenti. Scarto massimo riscontrato sulle bande inferiore a 5 × 10⁻¹³. Nei 44 confronti previsionali, nessuna esclusione dello zero a tre o sei mesi. Una a dodici mesi sugli scarti di V del modello comune rispetto all'origine su tutte le aree, senza replica sul solo TR.

Con 336.753 eseguiti ha ricostruito da cassa, quantità e aperture gli otto modelli R3, G1, DIN, DIRETTO, S11, E14, UNICA e CH su 90 panieri TR e sul catalogo, per 728 conti base. Nessuna differenza nel numero di ordini. Errori assoluti massimi inferiori a 2 × 10⁻¹⁵ su CAGR e perdita massima, 3,3 × 10⁻¹⁵ sui rendimenti logaritmici mensili e 1,9 × 10⁻¹² sui costi.

## Criteri e decisione su DIN nei 90 TR

| Criterio | Misura | Esito |
|---|---|---|
| Almeno un punto di CAGR mediano su R3 | +1,425 punti | Superato nella stima storica |
| Banda al 95% interamente positiva | Da −4,78 a +7,63 punti | Inconclusivo |
| Al massimo un punto di perdita aggiuntiva contro UNICA per ogni scenario | 58 conti su 90, 42 su 90 nei 58 mesi | 32 conti fuori limite nel periodo principale |
| Controllo del rischio contro R3 | 80 conti su 90 | 10 conti fuori limite |
| Controllo del catalogo TR contro UNICA | Fino a +3,08 punti di perdita | Fuori limite |
| Conferma temporale | 34 mesi di mercato già esaminati | Aperta |

Il confronto sulle regole storiche usa traiettorie autonome. L'effetto specifico del peso si legge rispetto a R3, con coppie e difese comuni. La soglia pratica puntuale non risolve l'incertezza statistica. Resta esclusa una promozione.
