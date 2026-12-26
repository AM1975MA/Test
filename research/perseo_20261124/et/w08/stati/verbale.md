# W08 · Stato prima degli ordini

**Esito tecnico favorevole sui tre cataloghi.** Gli stati di portafoglio U44 sono rigenerati giorno per giorno dai dati del checkpoint U20–U27. I pesi dopo gli stop servono solo al confronto. Rimangono condizionanti le matrici iniziali, i punteggi e le versioni delle fonti.

| Gennaio 2020–giugno 2026 | Stati con alternative | Rami | Stime con esiti maturi | Veti a 15 pb | Ordini a 15 pb | Stop inclusi |
|---|---:|---:|---:|---:|---:|---:|
| TR | 64 | 521 | 117 | 18 | 609 | 50 |
| USA | 73 | 625 | 136 | 16 | 667 | 87 |
| EU | 61 | 538 | 104 | 11 | 489 | 28 |

1. U44. Da U30, U38 e U42 si ricalcolano rientri, segnali, stati e proposte prima degli ordini. Ogni ramo di controllo torna al percorso originario. Tutti i 1.684 rami coincidono con U45 entro 10⁻¹². Le 357 righe di stima hanno ultima maturazione anteriore alla decisione. Contate una volta per area, possono riguardare obiettivi diversi nella stessa data.
2. U47. Ricostruito il controllo a proposte congelate dal protocollo con U46 e il motore nativo U44. Il file originale core47.py non era disponibile. Il replay con le proposte fissate dà esattamente lo stesso patrimonio e gli stessi ordini del replay dinamico. Verificate tutte le 9.900 valorizzazioni U46 a 15 e 30 pb e 468 decisioni mensili U60 con nomi, pesi e assenze. Non si verifica qui la ricerca di varianti U47.
3. Luglio–ottobre 2026. Ampliando i dati con i raccordi USA, U55 e U59, il prefisso fino al 1º luglio rimane invariato. Altri 29 ordini TR, 29 USA e 41 EU, di cui 1, 5 e 3 stop. Sulle 265 aperture da luglio al 2 novembre incluso, errore massimo inferiore a 5 × 10⁻¹⁰ in valuta rispetto al conto nativo U87. Su tutti gli 82 mesi, 1.864 ordini a 15 pb, di cui 174 stop. Nessun primo scarto per data, tipo, ETF, importo e costo entro 10⁻⁷. Il 2 novembre è solo la valorizzazione finale. I record successivi dei file tecnici sono esclusi.
4. Confine. Le proposte U44 a tre linee non sono sempre traducibili in un piano a due ETF con la convenzione U60. Da luglio a ottobre in EU il benchmark SXR8.DE riceve il 50% e i due ETF ricevono 25% ciascuno. U75 legge i due titoli dal ranking esteso. Tenere distinti U44, il conto U75 e il donatore U90.

## Replica

Da W08/stati eseguire replica.sh in un ambiente nuovo. Usare Python 3.12, pandas 2.2.3, NumPy 2.3.5 e scikit-learn 1.8.0. Posizionare gli input privati secondo fonti.sha256. Scompattare prima il progetto F7 in orig/Perseo_F29/frozen e predisporre W06/ingressi e i dati di u75. Per ref usare il commit 9306d9bbfdd1d68ec49eec23cc27c2075a713bdc del ramo di ricerca sotto research/perseo_20261124, cartelle u87_esecuzione per ORDINI_U44 e u59/results per ORDINI.csv.

Il bundle incrementale U20–U27 richiede una base esterna per ricreare l'intero repository. In sua assenza il recupero dei singoli oggetti segnala delta irrisolti. Si estrae solo il sottoalbero completo di ricerca 76d61ad772483935661b7729c5f24f611e5ddcb8 e si controlla l'identità del rapporto U27 allegato. Nessun recupero dell'intero repository è implicato. Per la coda si utilizzano le funzioni originarie di raccordo dai file F7. La riesecuzione degli script richiede dati privati. Il salvataggio pubblico è limitato a codice di replica, impronte, verbale ed esiti aggregati.
