# Perseo ET25 · La traiettoria tridimensionale anticipa il prezzo?

**14 dicembre 2026. Nessun vantaggio predittivo robusto a 21 sedute.** Aggiungendo la geometria a un modello che conosce già le coordinate degli stessi tre punti, l'errore medio cresce sia sulla probabilità di rialzo sia sul rendimento nei tre panieri. I sei intervalli simultanei del confronto principale includono zero. Il risultato non dimostra che la geometria sia sempre dannosa. Non ci sono elementi per integrarla in UNICA. [phase1](../../../../docs/perseo/phase1.md) resta sospesa.

[Indice dei 2.083 strumenti](risultati/indice21.csv) · [Confronti e bande](risultati/bande.csv) · [Tutti gli orizzonti](risultati/sintesi.csv) · [Criteri](risultati/criteri.csv) · [Annuali](risultati/annuali.csv) · [Velocità 7→8](risultati/velocita.csv) · [Controllo di scala](risultati/B_sensibilita.csv) · [Modulo](risultati/B_modulo.csv)

## Quale informazione stiamo misurando

ET24 includeva già i valori continui normalizzati di pendenza V, squilibrio dei residui R e accelerazione A alla chiusura precedente e tre barre prima. Il controllo L aggiunge le coordinate a sei barre. Così un modello lineare può già formare differenze prime e seconde. Per valutare la geometria abbiamo aggiunto la parte che rimane dopo una proiezione lineare sul controllo, stimata soltanto nel passato. Nessuna selezione sui piani o sulla graduatoria di UNICA.

- **D** misura le distanze dai tre piani e la minore delle tre.
- **V** considera velocità totale, variazioni delle distanze e velocità normale con segno sugli assi che cambiano segno in tre barre. La sigla V del blocco è distinta dalla pendenza dell'asse V.
- **A** aggiunge modulo e componenti tangenziale e normale dell'accelerazione del percorso. L'asse A è già una misura di accelerazione della pendenza.
- **K** aggiunge angolo di svolta, orientamento della rotazione e curvatura di Menger. **G** usa insieme le 19 variabili dei quattro blocchi.
- **B** è la base a due punti di ET24, **T** aggiunge a B gli ottanti, i passaggi e la permanenza. **H** usa la media storica dei bersagli. **Z** prevede rendimento zero e probabilità 50%. **U** è la ridge ordinaria con tutte le colonne.

Il [protocollo ET25](https://github.com/AM1975MA/Test/blob/1cbaa6ab88ba5978230ada46ef64e680f3430fd3/docs/perseo/esperimenti/ET25_20261214_v1.md) fissa formule, penalità e regole. Ogni ETF viene stimato separatamente ogni trimestre con almeno 252 origini già concluse prima del trimestre. Ridge di L con penalità 1, correzione sui residui con penalità pari alla dimensione del blocco. Nessuna ottimizzazione. Archivio D2 di ET20, gennaio 2022–ottobre 2026, ultima apertura 2 novembre. Rendimenti lordi semplici fra due aperture locali. Le variabili usano la storia osservata fino alla vigilia, con almeno 105 barre valide nelle ultime 126 sedute. Nessuna interpolazione. Per M si usa la previsione a 21 tra le prime aperture di mesi consecutivi. I piani T00 sono esclusi.

## Risultato per mercato e per ETF

**Nelle tabelle qui sotto il segno positivo indica un aumento dell'errore.** Nei CSV, per coerenza con ET24, gain_pct e i vantaggi riportano invece la riduzione, positiva quando il modello migliora. Le percentuali misurano cambiamenti relativi d'errore, non rendimenti. Il Brier misura l'errore quadratico sulla probabilità di un rendimento strettamente positivo, il MSE quello sul rendimento. Ogni mese ha lo stesso peso. Dentro il mese ogni serie pesa allo stesso modo e le sue osservazioni vengono mediate.

| Paniere | Serie valutate / totali | Esiti a 21 | Δ Brier G contro L | Δ MSE G contro L | Δ Brier G contro B | Δ MSE G contro B |
|---|---:|---:|---:|---:|---:|---:|
| USA | 76 / 76 | 90.592 | +0,024% | +0,036% | +0,057% | +0,021% |
| Europa | 155 / 159 | 160.094 | +0,042% | +0,160% | +0,167% | +0,323% |
| Trade Republic | 1.428 / 1.848 | 1.152.836 | +0,028% | +1,158% | +0,280% | +1,572% |

Nessuno dei quattro blocchi separati migliora lo stesso obiettivo in tutti e tre i panieri. La velocità da sola riduce il Brier europeo dello 0,005%, ma peggiora il MSE europeo dello 0,099%. Rispetto a T, G migliora il Brier solo su TR e il MSE solo negli USA. Rispetto a B, G peggiora entrambe le misure anche a 1, 5, 10 e M sui tre mercati. Rispetto a L a M il Brier peggiora dello 0,014%, 0,039% e 0,086%, mentre il MSE varia di −0,006%, +0,124% e +0,211%. La [scomposizione delle correzioni](risultati/correzioni.csv) mostra che quando G cambia il giudizio secco di L indovina in 243/484, 862/1.723 e 7.702/15.528 casi. Le cifre grezze sono descrittive.

| Serie con almeno 36 mesi | Valutabili | G migliora Brier su L | G migliora MSE su L | Migliora entrambi | Ammesse |
|---|---:|---:|---:|---:|---:|
| USA | 76 | 25 | 18 | 10 | 0 |
| Europa | 135 | 38 | 32 | 17 | 0 |
| Trade Republic | 923 | 422 | 266 | 187 | 0 |
| Totale | 1.134 | 485 | 316 | 214 | 0 |

Altre 525 serie hanno da 1 a 35 mesi e 424 nessun esito individuale a 21. Su 1.403.522 esiti sovrapposti contano 58 mesi. Bootstrap circolare sincronizzato su mesi interi con blocchi di 6 mesi, 12.000 campioni, seme 20261214, massimo assoluto standardizzato e pesi di disponibilità fissi. Su 42 [confronti di mercato](risultati/bande.csv) nessun limite inferiore simultaneo al 95% è favorevole, anche a blocchi di 3 e 12 mesi. Quattro intervalli sono sfavorevoli a blocchi di 6. La famiglia [individuale](risultati/strumenti21.csv.gz) comprende 15.876 confronti. Un solo limite inferiore favorevole e tre intervalli interamente sfavorevoli.

**Il caso IE00BMH5Y871** su TR mostra perché conta il controllo. Sul rendimento il MSE di G scende da 0,008057 di L a 0,008005, con vantaggio assoluto di 0,0000524 e banda simultanea [0,0000030, 0,0001018]. I 37 mesi utili comprendono soltanto tre mesi nel 2022–23, contro i dodici richiesti. Inoltre T ottiene 0,007980, H 0,007681 e Z 0,007716. L'eccezione non supera le condizioni fissate.

## Il passaggio 7→8

Con V negativa e R positivo, A passa da negativo a positivo fra due istanti distanti tre barre. Le barre intermedie sono libere. Per ciascuna serie con almeno 20 casi si calcola la correlazione di Pearson tra variazione di A per barra e rendimento. Poi si mediano le correlazioni fra strumenti. L'ultima colonna sottrae al rendimento futuro la previsione di L prima del calcolo. Confronti descrittivi, senza selezione di una velocità ottimale.

| Paniere | Episodi totali | Serie con almeno 20 | Tre barre precedenti | 21 sedute future | Residuo futuro | Residuo 8→8 sulle stesse serie |
|---|---:|---:|---:|---:|---:|---:|
| USA | 2.748 | 74 | +0,170 | −0,163 | −0,162 | −0,025 |
| Europa | 5.120 | 133 | +0,237 | +0,054 | +0,022 | +0,097 |
| TR | 35.283 | 888 | +0,219 | −0,034 | −0,054 | −0,005 |

La velocità è associata alla salita già avvenuta nei tre mercati. Manca una relazione futura dello stesso segno. Per 8→8 si misura la stessa variazione di A, senza obbligo di cambio di segno. [Dati per serie](risultati/velocita_etf.csv.gz).

## ET25B · Stime estreme e volatilità

[Controllo esplorativo successivo](https://github.com/AM1975MA/Test/commit/9a5517007d5d0c50cfc30bd0c210fd1f7b486135). Alcuni strumenti hanno avuto pendenza dello stesso segno per tutta la storia utile. Distanza dal piano e valore con segno diventano quasi duplicati dopo la proiezione. Un primo cambio di segno può generare una correzione enorme, anche con una stima numericamente precisa. Il modello lineare vincola la probabilità ma non rendimento e modulo. [Cinque origini di IE00B3BPCH51 nel dicembre 2025](risultati/B_estremi.csv) pesano per 0,866 punti dell'aumento relativo di 1,158% nel MSE di TR. Il 10 dicembre G stimava −278,21%, economicamente impossibile, contro +0,30% osservato. È un difetto dello stimatore. Nessun caso è stato scartato.

Limitando a ±5 deviazioni di training i residui delle nuove variabili solo in previsione, il MSE del rendimento peggiora ancora dello 0,036%, 0,160% e 0,148%. Il Brier peggiora dello 0,024%, 0,042% e 0,020%. Il MSE sul modulo migliora invece dello 0,037%, 0,251% e 0,276%. La base più severa W include anche i moduli dei sei rendimenti passati normalizzati e le volatilità a 5, 10 e 21 barre. Contro W la geometria completa con limite varia il MSE sul modulo di +0,016%, −0,006% e −0,067%. Con coefficienti comuni al paniere le variazioni sono −0,004%, −0,022% e −0,080%. Tutti i 24 intervalli simultanei [sul modulo](risultati/B_modulo.csv) comprendono zero. Il modulo non indica la direzione o il rischio specifico di perdita.

## Riproduzione

- La [nota numerica](https://github.com/AM1975MA/Test/commit/5bb99360931566e033134225d1c48d07edaefbc4) documenta la divergenza fra due calcoli su cinque fit TR nel primo controllo. Conservate [impronte originali](../../../../docs/perseo/esperimenti/ET25_preB.sha256), [scarti](risultati/scarti.csv) e prima stima nell'archivio privato a 10. Per varianze residue inferiori a 1e−8 il calcolo usa dati centrati espliciti in precisione estesa. 115 fit trimestrali sui quattro orizzonti, di cui 28 a 21. Nessuna variazione al protocollo statistico. Il precedente aumento di 1,155% nel MSE di TR a 21 passa a 1,158%.
- 19 archivi intermedi e 29 file di risultati identici fra due esecuzioni. 320 controlli su prefissi, altri 60 nei trimestri di previsione e 320 sulle volatilità di ET25B. [Seconda soluzione diretta](risultati/verifiche.csv) su 5.040 valori, errore massimo inferiore a 3×10⁻⁸. [Riscontro a 48 cifre](risultati/riscontro48.csv) su 105 valori dei cinque casi critici, massimo scarto inferiore a 1,5×10⁻⁷ dopo il salvataggio float32. Verifiche automatiche senza revisore esterno.
- [Previsioni di inizio mese](risultati/previsioni) per semestre. Colonne p, r e abs per probabilità, rendimento e modulo. Previsioni giornaliere estese in quattro archivi privati. Il pacchetto a 21 include ET25B e gli episodi. Quello a 10 include la traccia iniziale. Il grafico di ogni serie mostra l'ultimo 7→8 valutabile o, in mancanza, l'ultima origine valutabile a 21. Nessuna selezione sul risultato.
- Ambiente Linux x86-64, Python 3.12.16 e [versioni](requirements.txt) con long double esteso. Lasciare in posto le cartelle sorelle et21 e [et24](../et24/README.md). RADICE contiene gli input privati et20/dati. PRIV24 contiene i 18 archivi intermedi rigenerati secondo ET24. PRIV25 è una directory nuova. Per riprodurre lo ZIP storico a 10 estrarre anche la cartella iniziale dal relativo ZIP privato dentro et25. Il file storico scarti.csv si rigenera con codice/scarti.py dando come quarto argomento la prima esecuzione. Il rapporto HTML è specifico della finestra storica.
- Il campione è stato esaminato in prove precedenti. Composizione storica, prezzi e rettifiche non certificati. Inferenza condizionata alle stime, dipendenza temporale e potenza limitata. Nessun aggiornamento operativo, nessuna promozione o automazione.

~~~sh
sh replica.sh "$RADICE" "$PRIV24" "$PRIV25"
sha256sum --quiet -c CALCOLI.sha256
MANIFESTO=$(realpath PRIVATI.sha256)
(cd "$PRIV25" && sha256sum --quiet -c "$MANIFESTO")
STEPS="rapporto archivio" sh replica.sh "$RADICE" "$PRIV24" "$PRIV25"
node codice/controllo.js "$(dirname "$PRIV25")/Perseo_ET25_Traiettorie.html"
~~~
