# Perseo · ET19 · Fase relativa e direzione del moto

Il rapporto Perseo_ET19_Fase.pdf presenta i risultati e le ipotesi. La prova principale e le estensioni si leggono separatamente. La prima verifica non supera i criteri di concordanza fra panieri. L'utilità della fase per la conferma sui due titolari rimane inconclusiva. La rotazione non anticipa in modo coerente una frenata senza inversione. Nessuna modifica a UNICA, E14 o V01.

## Replica

Archivio privato di ricerca. Estrarre lo ZIP in una nuova directory. Dalla cartella et19 eseguire in Linux con Python 3.12.16, g++ con C++17 e OpenMP, sha256sum e le dipendenze indicate. La replica riscrive risultati e PDF nella copia di lavoro. I testi del rapporto si riferiscono a questi dati.

~~~sh
sha256sum --quiet -c SHA256SUMS
python3 -m pip install -r requirements.txt
sh replica.sh
~~~

Con dipendenze installate l'analisi non usa la rete. PDF=0 sh replica.sh salta solo il PDF. Per rigenerarlo separatamente usare python3 -B codice/rapporto.py. Sono usati Inter, se disponibile nel percorso indicato nel codice, o DejaVu Sans. Può cambiare l'impaginazione. Le ultime cifre numeriche possono dipendere dalla libreria di algebra lineare. La copia di verifica separata ha riprodotto le tabelle byte per byte.

## Dati e perimetro

Gli input sono le tre matrici di prezzi e volumi, le rose con esiti e la sequenza di mesi di ET18, controllate da INPUT.sha256. I file NPZ contengono le barre F29 con rettifiche D2 degli strumenti comparsi nelle rose, dal 2019 o dalla prima data disponibile fino all'apertura del 2 novembre 2026. La selezione è quella di ogni singola data già archiviata. I primi dieci ORIG e i due titolari T00 sono gruppi distinti che possono sovrapporsi. ET19 non allena alcun modello e non ricostruisce la selezione storica. I dati non certificano la disponibilità in tempo reale, i cambiamenti di composizione o le rettifiche. Le ultime quattro rose europee usano un recupero d'archivio in T00. Conti separati in USD per USA e in EUR per EU e TR. I mesi sono comuni alle tre aree e ai quattro orizzonti per ciascun gruppo. Non tutte le origini sono contigue.

La verifica temporale riguarda i nuovi calcoli con le rose archiviate fisse. I rendimenti sono ricontrollati sulle aperture con volume positivo, prima di costi, imposte e difese. Nessun ordine o backtest di conto. I valori sono frazioni salvo indicazione diversa. M indica l'apertura del successivo piano mensile disponibile secondo T00. Le altre scadenze sono espresse in sedute. Per i dieci ORIG i tassi aggregati pesano ugualmente i mesi e poi gli strumenti del mese. Nella verifica del ritardo in ritardo_G.csv si usano invece i conteggi diretti per osservazione sui due sottocampioni. Per i titolari completi due per mese le due definizioni coincidono.

## Percorso delle prove

Protocollo.md e le estensioni, a partire da Estensione.md per B, descrivono l'ordine della ricerca. I file BLOCCO contengono le impronte locali. Non costituiscono una preregistrazione esterna. Il criterio principale riguarda il gruppo ORIG sulla misura di prosecuzione. I risultati più promettenti sui due titolari derivano da analisi successive sugli stessi dati. Gli intervalli simultanei si riferiscono alla singola famiglia dichiarata e non coprono nello stesso tempo le estensioni esplorative.

| File in risultati | Lettura |
|---|---|
| geometria, polinomi, fase_nota, guadagni | Ortogonalità, condizionamento, derivate all'estremo, errore su fasi note, risposta dei filtri. Fasi in radianti eccetto i campi in gradi. |
| rumore, controllo_sfera, controllo_ritardi, controllo_walsh, controllo_esatta | Simulazioni sintetiche. mod è il modulo del prodotto incrociato medio normalizzato, cos e sin le medie dei fasori unitari. |
| segnali, proiezione, walsh, esatta, finestra, esponenziale | Misure storiche. B è la proiezione sferica, C il sottogruppo di Walsh, D l'intero cubo dei segni. Il prefisso exp7_D indica la media a emivita di 7 sedute con proiezione esatta. |
| tassi, bande, anni, casi e suffissi D, E, F dove presenti | Risultati per strumento, orizzonte, popolazione e sintesi. Il campo model identifica una formula deterministica. La variabile netta usa l'ampiezza relativa al rumore, pura solo l'angolo. delta è pplus meno pminus. Gli intervalli usano lo e hi. |
| copertura, prefissi, verifica_F, prova_cubo, prova_walsh | Controlli di disponibilità, alterazione dei prezzi futuri, enumerazione diretta e ortogonalità. |
| conteggi, stesso_mese, segmenti_D, ampiezze, effetto_D | Accuratezza, falsi segnali, confronto fra titolari nello stesso mese, sensibilità, impatto della proiezione sul residuo. |
| bande_G, assi_G, regioni_G, ritardo_G | Analisi descrittiva aggiuntiva. Per G il segnale neg equivale a meno D, quindi la frenata è calcolata come frequenza con D negativo meno quella con D positivo. I segni nelle regioni seguono l'ordine q0, D, q1, q2. I settori vuoti non hanno riga. |

cont indica prosecuzione stretta, inv inversione, slow ritmo orientato inferiore al ritmo iniziale incluse le inversioni, decel o frenata rallentamento che conserva il verso. Il calcolo strict_hit assegna il verso iniziale al segnale positivo e il verso contrario al negativo. È una prova più forte rispetto alla sola frenata. I file .csv.gz sono tabelle CSV compresse con gzip.
