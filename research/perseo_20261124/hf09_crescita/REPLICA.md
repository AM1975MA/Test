# HF09 · Formule e replica

[Rapporto](README.md) · [Calcoli congelati](https://github.com/AM1975MA/Test/tree/bce2e9cefdf12f3ecd0f2a4a3cda5f52dae63c97/research/perseo_20261124/hf09_crescita) · [Fonti HF08](../hf08_ranking/REPLICA.md)

## Dipendenze e istruzioni

Conservare hf08_ranking, hf07_unica, hf_percorso, hf_mensile e hf_incremento accanto alla presente cartella. Per HF09 sono sufficienti le tabelle congelate di HF08 e l’archivio privato Perseo_Q_Ricerca_20261213.zip con SHA-256 `471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424`. Non occorre ricaricare gli archivi dei punteggi originali a meno di voler replicare HF08 da zero.

In Linux con Python 3.12.16, estrarre l’archivio e individuare la cartella con inputs, studio, sviluppo, strategia e prova. Usare il percorso assoluto. Da questa cartella in una copia pulita, i comandi seguenti riscrivono i risultati.

~~~bash
export PERSEO_Q=/dati/Q
python -m pip install -r "$PERSEO_Q/requirements.txt" numba==0.63.1
bash run.sh
sha256sum results/SHA256SUMS
python lettore.py
~~~

Per controllare e consultare le tabelle esistenti basta eseguire il comando seguente. Il file HTML contiene anche una dimostrazione interattiva locale.

~~~bash
(cd results && sha256sum --quiet -c SHA256SUMS)
~~~

## Indicatore

In [crescita.py](crescita.py), dati i rendimenti logaritmici r di k tratti tra chiusure, il punteggio è

$$
G=\frac{\#\{i:r_i>0\}}{k}\,
\frac{\max(0,\sum_i r_i)^2}{k\sum_i r_i^2}.
$$

È zero se tutti i rendimenti sono nulli. Il secondo fattore è il rapporto tra il quadrato della media positiva e la media dei quadrati. A crescita totale data, una maggiore dispersione fra i tratti lo riduce. La misura resta invariata se tutti i rendimenti logaritmici sono moltiplicati per una stessa costante positiva. La crescita molto piccola e regolare può ottenere un punteggio elevato. Per questo occorre verificare il contributo rispetto al rendimento passato.

Usiamo gli ultimi 64 prezzi di chiusura positivi e finiti, strettamente precedenti alla decisione. La misura principale è la media semplice dei G di 3 e 9 tratti da 7 sedute. Il controllo a 60 usa 12 tratti da 5. Il prezzo iniziale è comune al primo rendimento di ciascuna finestra. Si usano intervalli disgiunti dentro ogni orizzonte, ma le finestre a 21 e 63 si sovrappongono. Nei 580 casi per mercato dal 2022 mancano una o più chiusure nelle ultime 64 sedute in 0 casi USA, 107 EU e 136 TR. Il ricorso alle chiusure valide può allungare il tempo di calendario. La prova Completa richiede assenza di lacune per i due titoli da confrontare.

## Come leggere la verifica

1. [piani09.py](piani09.py) recupera la classifica e le alternative ammissibili da HF08. Rango medio nelle parità, poi percentile favorevole fra zero e uno. La variante Integrata media i tre percentili. Le fasce e il preventivo di transizione sono quelli di HF08. L’azione zero conserva il piano anche quando comporta ordini. Ogni conto può sostituire un solo ETF alla prima decisione attiva del mese, fino alla successiva decisione F7. Conserviamo il peso dello slot e i vincoli di famiglia, gruppo e riserva.
2. [previsioni09.py](previsioni09.py) valuta i singoli titoli su quattro aperture a distanza di 7 sedute e richiede prezzi e volumi positivi, almeno otto esiti validi e orizzonte concluso entro il 2 novembre 2026. A parte valuta le coppie consecutive su dieci esiti disponibili fino al successivo piano F7 osservato. Le date senza piano successivo possono contribuire al saldo terminale ma non al test sui sorpassi. I candidati sono congelati prima degli esiti. La verifica D2 modifica i prezzi degli esiti e delle esecuzioni tenendo fisse previsioni e preferenze.
3. Le regressioni ridge hanno penalità 0,10, campi standardizzati sul passato e intercetta libera. Confronti trimestrali a finestra crescente dal 2020 con almeno 12 mesi maturi per mercato e ultima scadenza precedente al trimestre. Uguale peso per mercato, data e titolo o coppia. Per i singoli aggiungiamo G grezzo alla posizione ORIG, ai rendimenti semplici passati a 21 e 63 e ai percentili di volatilità e percorso. Per le coppie usiamo differenze del secondo rispetto al primo, posizione, distanza e interazioni con la vicinanza. Probabilità e crescita futura stimate fra zero e uno. Nessun uso delle previsioni per ottimizzare la simulazione.
4. [confronti09.py](confronti09.py) allinea le terne per mese. Le fasce descrittive in fasce.csv hanno supporti diversi e non sono usate per sottrarre le medie. Il confronto a rendimento simile è descrittivo, senza attribuzione causale. [settimanale.py](settimanale.py) isola la variante a 5 sedute dopo aver visto i risultati. Non è un campione di conferma.
5. [conto09.py](conto09.py) ricalcola e riconcilia i percorsi C01 a partire dal 2020, capitale 10.000 USD USA e 10.000 EUR per ciascun altro conto. La prova base usa 15 punti base per lato più 1 per ordine, lo stress di costo 30, il ritardo una seduta, la prova congiunta include entrambi e aggiunge 10 punti base agli stop. La volatilità è annualizzata sui rendimenti semplici con radice di 252. Il calo massimo è misurato alle aperture. Il saldo logaritmico senza i tre migliori mesi è una verifica di concentrazione. Nelle omissioni singole l’intero conto viene invece ricalcolato senza quella decisione.
6. In ogni famiglia statistica ricampioniamo insieme i mesi dei tre conti 12.000 volte con blocchi circolari di 6 mesi, anche 3 e 12, seme 20261212 e massimo scarto assoluto standardizzato al 95%. Minimo 24 mesi. Le bande economiche si riferiscono agli scarti logaritmici mensili annualizzati, le percentuali di riduzione dell’errore sono rapporti descrittivi e gli intervalli predittivi misurano differenze di perdita. Il campione era già noto. Gli intervalli non correggono tutte le esplorazioni storiche del progetto.

## Controlli

Sette [test](test_crescita.py), 36 confronti di parità, 168 verifiche di prefisso, 120 percorsi nativi e 120 D2, 144 omissioni di singole scelte e 129 di famiglie. Sugli eseguiti nativi 61.254 righe, nessuna data ignota o fuori seduta. Restano 102 segnalazioni di volume, 102 minimi mancanti e 16 minimi superiori all’apertura. I conteggi comprendono ripetizioni fra varianti. I dati non certificano la disponibilità originaria, i cambi e i dividendi di ogni linea.

Una verifica indipendente ha ricostruito gli indicatori, le scelte, i risultati predittivi principali e i confronti a rendimento simile, con motore C01 condiviso per la replica contabile. Due esecuzioni hanno prodotto gli stessi 67 file. SHA-256 di [SHA256SUMS](results/SHA256SUMS) `f509ed707a049320793e99faddce61e508f78ef1066af9c3346eaf4982c45ea3`.
