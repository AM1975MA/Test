# ET192 · Disegno, controlli e riproduzione

21 dicembre 2026. [Piano prima del calcolo](https://github.com/AM1975MA/Test/blob/94cf78df1480e26998ab78f61cfc2ccee0326ddc/research/perseo_20261124/et/et192/PIANO.md) · [Input e motore](https://github.com/AM1975MA/Test/commit/deac299425429cb39918bfa620d0d3f9b78e8d46) · [Conti](https://github.com/AM1975MA/Test/commit/2626592d6a98a79ea9f6c4ec3c5ca57a92299221) · [Confronti verificati](https://github.com/AM1975MA/Test/commit/32a89f26623cfa195ea0d202f55e39a5ec681af9).

## Dati e controllo contabile

Piani storici D2, 76 / 159 / 1.848 etichette di origine. Per ogni area, 90 panieri di verifica, 30 per taglia obiettivo del 40, 60 e 80%, e un catalogo. Simulazioni dal 2020 con patrimonio iniziale di 10.000 unità, stato ereditato. Dati individuali privati. Piani e maschere dei tre mercati fissati prima dell’analisi. La stima e la selezione a monte di ET185–188 rimangono invariate.

9.828 percorsi, incluse quattro varianti, cinque controlli e quattro scenari. Riconciliati 4.523.120 eseguiti simulati con quote, disponibilità, commissioni, stop e patrimonio all'apertura successiva. Scarto massimo inferiore a 4 × 10⁻¹⁰ in valuta del conto. [Verifiche per mercato](out/audit.csv). I patrimoni e gli ordini dei sei modelli in comune con ET190 coincidono per impronta. Identità delle 81 misure per percorso con ET188 anche per B. Stesso stato del genitore fino alla prima apertura del 2024, anche sotto ritardo. Verificata equivalenza dei pesi di D prima e dopo TRAIL.

Un revisore ha ricostruito C e D separatamente con il motore ET182 e i piani originali. Tutti i 2.184 percorsi coincidono a ogni apertura. Ordini e stop coincidono, costi entro 2 × 10⁻¹². Una seconda esecuzione del codice principale in cartella separata ha prodotto matrici di conto identiche. Il confronto con il revisore copre 270 righe di esiti, 270 di differenze e 378 di bande. Scarto massimo tra tabelle sotto 5 × 10⁻¹². Si tratta di verifiche tecniche sullo stesso storico.

## Soglie e misure

1. CAGR oltre UNICA di almeno un punto e almeno pari a F7. Le due condizioni sono separate.
2. Calo massimo, come perdita alle aperture, entro un punto aggiuntivo nei quattro scenari.
3. Nessuno svantaggio di CAGR rispetto a UNICA nei tre stress. Base 15 punti base per lato più un’unità per ordine. Stress di costo 30 punti base, di ritardo un'apertura e combinazione con ulteriori 10 punti base sugli stop.
4. Vantaggio logaritmico cumulato positivo dopo aver eliminato al massimo i tre migliori contributi mensili positivi rispetto a UNICA in ogni singolo conto. Per B si richiede in aggiunta un CAGR superiore ad A. UO è il controllo UNICA + O_7.

In esiti.csv, filtri conta le cinque condizioni comuni soddisfatte insieme, passa include anche il controllo su O_7. Valori economici in frazioni, costi in valuta locale. Calo positivo. In differenze.csv delta è differenza di mediane e app è mediana delle differenze. In mesi.csv e concentrazione.csv si misura il rendimento cumulato relativo come rapporto tra montanti meno uno, non annualizzato. Le omissioni non rigenerano la contabilità. La diagnosi mensile è successiva al risultato e non cambia i criteri. In azioni.csv le letture sono le occasioni aggiuntive, prima dei vincoli di O_7. Gli avvisi non obbligano a cambiare peso. I conteggi per taglia sommano conti sovrapposti.

Sharpe come media dei rendimenti semplici mensili divisa per lo scarto tipo campionario e Sortino con radice della media dei quadrati delle parti negative sull'intero campione. Soglia e tasso zero, fattore √12. CAGR da durata effettiva in anni da 365,2425 giorni. Costi inclusi, imposte escluse. [Metodo ET191](../et191/README.md).

## Incertezza

4.000 calendari comuni di blocchi circolari per ogni lunghezza, con seme 20261221 più lunghezza. Si ricalcolano CAGR, Sharpe e Sortino e gli scarti per i sette confronti prefissati, tre aree e due popolazioni. I 90 panieri restano appaiati. I campioni senza almeno una perdita su uno dei conti necessari sono esclusi per l’intera famiglia. Validi 3.994 a sei mesi, 3.990 a tre e 3.991 a dodici. Quantile superiore empirico al 95% del massimo scarto assoluto standardizzato rispettivamente 5,249, 5,503 e 5,132. In bande.csv lo e hi sono i limiti simultanei, p025 e p975 sono percentili marginali. Conteggi di vittorie descrittivi e storia già esplorata. Nessuna correzione per tutti i tentativi precedenti del progetto.

## Replica

Estrarre Perseo_ET192.zip su Linux con Python 3.12, NumPy 2.3.5, pandas 2.2.3 e g++ 14.2. Dalla radice del pacchetto eseguire i seguenti comandi. Il primo verifica le impronte, il secondo rifà analisi, bande e rapporto, il terzo rigenera anche i portafogli e gli ordini dai piani congelati.

~~~sh
sha256sum --quiet -c et192/SHA256SUMS
bash et192/replica.sh
bash et192/replica.sh --ordini
~~~

Con il solo codice Test occorre ripristinare dal pacchetto privato i file tmp e tmp192. Il pacchetto include i prezzi di lavoro e le maschere per la sola replica privata, oltre alle matrici dei piani, degli avvisi, dei patrimoni e delle esecuzioni. Non caricare questi file nel repository.

Per rigenerare anche i piani dai genitori occorre il laboratorio completo di [ET190](../et190/REVISIONE.md) dopo la replica dei suoi input. Entrare nella radice di quel laboratorio, copiare la directory et192 e utilizzare i seguenti comandi, che includono il percorso del revisore. I programmi in revisione richiedono le dipendenze di ET190. I tre CSV aggregati di verifica sono già inclusi nell'archivio ET192.

~~~sh
sha256sum --quiet -c et192/ORIGINE.txt
python -B et192/prepara.py
bash et192/replica.sh --ordini
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/broker.cpp -o et192/revisione/d2.so
for f in conti score bande verifica; do python -B et192/revisione/$f.py; done
python -B et192/verifica.py
~~~

Il rapporto offline include 120 viste. Controllati via codice i dati e i comandi dei selettori. Aspetto grafico non verificato nel browser. Nessun aggiornamento della produzione.
