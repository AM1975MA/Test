# ET190 · Prove e replica

21 dicembre 2026. Chat ETF «Verifica a che punto è arrivato l'ultimo test». [Scheda prima della replica](https://github.com/AM1975MA/Test/commit/2daf357d6a235d10df7133ce9d27954350aa225f) · [Motore](https://github.com/AM1975MA/Test/commit/fef010e22ac5d45fd30af22adfaed163f95791dc) · [Terne e controllo aggiuntivo](https://github.com/AM1975MA/Test/commit/59d29a2b3a7d5b27dd65849941f81c1454b6bfd3).

**Ambito.** Otto ricette ET188, inclusi i sei modelli di ET189 e due controlli di rendimento elevato. F7 è il confronto storico. Conti separati in base alla disponibilità simulata D2 con 76, 159 e 1.848 etichette di origine rispettivamente USA, Europa e TR. I panieri riusano molte osservazioni ed esposizioni. I prezzi originali e i segnali sono congelati. I 58 mesi contengono i 34 principali. Nessuna ristima, nessuna nuova data e nessuna modifica alle strategie.

**Soglie.** Per superare i filtri su ciascun conto occorre guadagnare almeno un punto annuo di CAGR rispetto a UNICA, non perdere il vantaggio nei tre stress e mantenere il calo massimo alle aperture entro un punto aggiuntivo nei quattro scenari. Occorre anche superare UNICA in termini di rendimento logaritmico cumulato dopo aver tolto i tre mesi di maggior vantaggio positivo sullo stesso conto e raggiungere almeno F7 in base. Il vincolo di miglioramento rispetto alla propria base per O_7 è già soddisfatto quando supera UNICA di un punto. Il controllo dei mesi è contabile, con operazioni congelate. Il capitale iniziale simulato è 10.000 unità, le posizioni iniziali dei periodi sono ereditate. Il caso base addebita 15 punti base per lato e una unità per ordine. Gli stress applicano 30 punti base per lato, una seduta di ritardo, o entrambi con ulteriori 10 punti base sugli stop. Annualizzazione su 365,2425 giorni. Le commissioni assolute in valute diverse e a patrimoni diversi non si confrontano direttamente.

**Audit.** In due directory di calcolo distinte abbiamo rifatto i 3 × 91 × 8 × 4 percorsi. Identità byte per byte fra le copie dei dati ricalcolati e di tutte le tabelle. Riscontro del vettore di 81 misure di ogni percorso con ET188 e di tutti gli ordini e i patrimoni delle sei basi di ET189. Controllati cassa, quantità, prezzo degli stop e disponibilità. [Audit](out/audit.csv) con 8.736 percorsi e 3.884.008 eseguiti simulati, inclusa la storia precedente. Scarto massimo sul patrimonio inferiore a 4,1 × 10⁻¹⁰ in unità di conto.

**Revisione indipendente.** Un secondo calcolo dalle matrici e dai flussi originali di ET188 ha confermato i risultati per area, i 3.884.008 eseguiti, i due superamenti congiunti E0013, i confronti E0013 con E14 e O_7 con UNICA e i tre esempi TR. Il controllo esatto dell'abbinamento entro dimensione conferma l'intervallo centrale 0–3 per E0013. L'enumerazione supplementare delle 27.000 combinazioni solo TR è un controllo interno deciso dopo aver visto i risultati degli esempi e verificato col prodotto dei conteggi. La revisione condivide i dati di mercato originari.

## Replica

Dalla radice del pacchetto estratto, con Python 3.12, numpy 2.3.5 e pandas 2.2.3, eseguire il controllo e la rigenerazione del rapporto.

```bash
bash et190/replica.sh
python -B et190/rapporto.py copia.html
cmp copia.html Perseo_ET190.html
```

Per ripetere la simulazione completa usare **bash et190/replica.sh /percorso/archivi**. Servono gli ZIP di Perseo ET173, ET181, ET182, ET184, ET185, ET186, ET187, ET188 ed ET189. Impronte in [replica.sh](replica.sh). Ambiente Linux con Bash, sha256sum, unzip, g++ con C++17 e zstandard 0.25. Pandoc serve per l'HTML. Il programma genera una nuova directory e confronta i risultati. La verifica binaria presuppone le medesime versioni delle dipendenze.

I CSV esprimono tassi e variazioni come frazioni. Moltiplicare per 100 per ottenere percentuali e punti percentuali. In conti.csv il gruppo 90 contiene i 90 panieri di ciascun mercato. I gruppi 40%, 60%, 80% ne contengono 30 ciascuno. La voce catalogo è un solo conto. Le mediane dei tassi e delle perdite si calcolano separatamente. La colonna delta è la differenza tra mediane, appaiato la mediana delle differenze. L'eccesso di calo considera prima il peggiore scostamento rispetto a UNICA nei quattro scenari per conto e poi la mediana. Le colonne dei criteri sono conteggi, i campi relativi agli ordini sono esposti solo sui 34 mesi principali. UNICA è il confronto, quindi il superamento rispetto a sé stessa è privo di significato.

Le terne internazionali rispettano l'indice di verifica comune e la dimensione. Le permutazioni tengono fissi i panieri TR e riordinano separatamente USA ed EU entro dimensione. Le due serie di indici sono comuni a tutti i modelli e periodi. La media teorica della somma degli esiti congiunti è la somma, sulle tre dimensioni, dei prodotti dei tre conteggi marginali divisi per 900. Le frequenze descrivono una griglia storica, senza trasformarla in un campione di rendimenti futuri. Le bande ET188 si riferiscono alle differenze di CAGR mediani sui panieri TR, non al singolo catalogo o alle terne. La differenza fra E0013 ed E14 resta descrittiva.

I file tmp190/conti_AREA.npz, inclusi nella sola copia privata, contengono il vettore delle misure y, i patrimoni nav, le azioni, gli identificativi e i controlli. Ordine conto, modello, scenario. Gli eseguiti sono concatenati in fills con dimensioni sizes. esiti_terne.csv collega gli esiti ai panieri originali. Nel ramo Test si trovano programma, tabelle di sintesi e impronte.
