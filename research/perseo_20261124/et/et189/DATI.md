# ET189 · Replica, serie e definizioni

## Uso

Estrarre l'archivio privato e partire dalla sua radice. Il primo comando verifica il manifesto, la struttura degli eseguiti, i ricavi netti e i conteggi. Il secondo permette di rigenerare il rapporto con Pandoc.

```bash
bash et189/replica.sh
python -B et189/rapporto.py copia.html
cmp copia.html Perseo_ET189.html
```

Per ripetere il calcolo dai dati e dai segnali congelati eseguire **bash et189/replica.sh /percorso/archivi**. Servono gli otto file privati Perseo_ET173.zip, Perseo_ET181.zip, Perseo_ET182.zip, Perseo_ET184.zip, Perseo_ET185.zip, Perseo_ET186.zip, Perseo_ET187.zip e Perseo_ET188.zip. Impronte in [replica.sh](replica.sh). Si ricostruisce ET182 fino al controllo di parità e si caricano gli input storici e i segnali dei cicli successivi. La procedura utilizza una directory separata. Occorrono Linux, Bash, sha256sum, unzip, g++ con C++17, Python 3.12, numpy 2.3.5, pandas 2.2.3, zstandard 0.25. Il confronto binario presuppone versioni identiche degli strumenti. In Test sono pubblicati i risultati aggregati. Le serie per conto e gli eseguiti sono riservati alla copia privata. Nomi degli indici e universo derivano dalle matrici storiche usate in ET182. I titoli di ogni piano, gli avvisi di origine e la loro formazione sono documentati in [ET188](../et188/DATI.md).

## Criteri e unità

- Tabelle CSV con valori decimali. Per ottenere percentuali o punti moltiplicare per 100. Il gruppo panieri è la mediana delle performance individuali, il catalogo è un singolo conto. Il divario primario è la differenza di mediane. Appaiato è la mediana delle differenze. Un confronto positivo richiede uno scarto maggiore di 10⁻¹².
- Aperture locali, capitale iniziale storico di 10.000 unità, stato ereditato a ogni inizio di misurazione. CAGR con 365,2425 giorni annui. Costi e rotazione in unità di conto e multipli annui del capitale secondo il broker. I costi in valore assoluto dipendono anche dal patrimonio raggiunto. Scenario base, cost per il raddoppio del costo variabile, lag per una seduta di ritardo, joint per il combinato.
- Ogni esclusione è applicata agli obiettivi dalla prima apertura del 2 gennaio 2024, prima dell'eventuale ritardo. Una posizione ereditata può essere venduta al primo ribilanciamento eseguibile. Un ordine richiede prezzi osservati. Rimangono attivi la cassa, i blocchi e i rientri. Gli ETF esclusi possono ancora influenzare i segnali congelati. I titoli mai pesati lasciano il percorso originale invariato. Si usano tutti gli ETF con peso positivo in almeno una strategia e si aggregano le famiglie con gli identificativi ET182. Per la famiglia con un solo titolo attivo per conto e strategia si riutilizza l'esclusione del titolo.
- Per un piano si sostituiscono gli obiettivi giornalieri sino al successivo piano, includendo il tratto di piano ereditato che apre il periodo. Si conservano le protezioni della candidata. Per O_7 si elimina un avviso attivato e si permette ai successivi di intervenire. Per il mese si sottrae il rendimento logaritmico e si ricalcola la durata, senza cambiare i restanti segnali.
- Attribuzione per strumento alla variazione giornaliera del patrimonio. Valore delle quote dopo le operazioni ai prezzi dell'apertura successiva, meno valore iniziale e controvalore firmato degli eseguiti comprensivo di costi. Dividere per patrimonio iniziale e moltiplicare per log(1+r)/r, con fattore 1 se il rendimento giornaliero r è zero. La somma riproduce il logaritmo del rendimento netto. È distinta dalla nuova simulazione delle esclusioni.

## Dove leggere i risultati

Per ciascuna area in **out** si trovano selezione, rischio, sensibilita, tempo, attribuzione, dettagli e audit. In selezione i filtri sono sempre su UNICA, anche nella riga E0013 rispetto a E14. Le verifiche di segno successive usano invece il confronto indicato. Il conteggio resistono è l'intersezione. In sensibilita il minimo è la differenza fra mediane più sfavorevole togliendo lo stesso elemento. Il conteggio Pos verifica la peggiore omissione per ogni conto separatamente. Se nessuna decisione è diversa, N è zero e il divario resta quello originario. F7 non prevede la sostituzione del piano. Le prove sul singolo mese sono in base, i cataloghi hanno quattro scenari per ordini ed esclusioni. Prezzi minimi infragiornalieri non inclusi nei cali.

Le colonne id di dettagli usano T per i titoli ed F per le famiglie. Nei confronti di tempo si indicano le prime aperture locali dei mesi e i rendimenti di periodo del 2024, del 2025 e dei primi dieci mesi del 2026. La tabella temi_TR è un'aggiunta esplorativa e riporta il risultato rispetto al riferimento di riga. Il limite di rischio di un punto resta quello su UNICA nel prospetto di selezione. Incertezza_TR conserva la famiglia ET188 per i confronti originali. Le celle vuote del confronto aggiunto indicano l'assenza di una banda simultanea.

## Matrici riservate in tmp189

- percorsi_AREA.npz contiene patrimonio, 81 misure di ET188, avvisi eseguiti, contributi netti, eseguiti, dimensioni dei blocchi, identificativi, date, mesi e intervalli. Ordine conto, strategia, scenario. I primi 90 indici sono panieri, l'ultimo è il catalogo. L'array r contiene gli ID originali. Lo schema degli eseguiti è in [verifica.py](verifica.py).
- esclusioni_AREA.csv.gz contiene una riga per ricalcolo effettivo. j è l'indice del conto, b la strategia, c l'eventuale riferimento sostitutivo, sc lo scenario e tag l'indice del giorno o dello strumento o l'ID famiglia. ordini_AREA.zst contiene in sequenza i blocchi corrispondenti. Ogni blocco decompresso è preceduto da una lunghezza in byte su 4 byte little endian. Leggere con flussi.read. I file intermedi eseguiti_AREA.zst sono copie con compressione separata per singolo blocco e non vengono duplicati nell'archivio.
- code_AREA e soglie_AREA contengono cali, recuperi ed esiti individuali. pesi_TR.csv, temi_TR.npz, audit_temi.csv e azioni_temi.zst conservano obiettivi, gruppi e ricalcoli supplementari. Per i temi ogni blocco è compresso singolarmente e preceduto dalla lunghezza compressa su 4 byte little endian.
