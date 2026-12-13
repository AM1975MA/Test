# HF08 · Replica e verifiche

[Rapporto](README.md) · [Calcoli congelati](https://github.com/AM1975MA/Test/tree/f2a9a43d99776e4770879a849de43558c4534faa/research/perseo_20261124/hf08_ranking) · [Protocollo](https://github.com/AM1975MA/Test/blob/a65077ba587dbec855fe408ac69bb6d080eb45df/docs/perseo/esperimenti/HF08_20261213.md) · [Verifica successiva](https://github.com/AM1975MA/Test/blob/0966021a50114a736c811f8c66d513f7782b11db/docs/perseo/esperimenti/HF08B_20261213.md)

## Input

Conservare le cartelle adiacenti hf_mensile, hf_incremento, hf_percorso, hf07_unica, u55 e u59. Il repository contiene risultati derivati con identificativi anonimi. Per rieseguire la ricerca da zero servono le copie private dei cinque archivi seguenti.

| Archivio | SHA-256 |
|---|---|
| Perseo_Q_Ricerca_20261213.zip | 471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424 |
| Perseo_ETF_test_20261212.zip | a6846e5cf170bd6ec3f5075ea1a22f250fa882f7fa54dbd101680558afef18b2 |
| PERSEO_U40_PREVISIONI_EU_TRADE_20261127.zip | 2de2ad286f30f4d8e0cba67c082944a0304fd1f668e6c95becd1d151ae89d987 |
| OLC99_Economic_Top10_Allocazione_20261112_VERIFICATO.zip | 0659c1d91c233851b2380f54f442a376704308e07a5d026cf1f3b38d8c768672 |
| OLC100_FORWARD_TOP2_20261112_VERIFICATO.zip | c7dbf293880ffcb1b7fdd1fd332a3ed3292dbd7a7625f34bc03aae7dd07b1be5 |

Linux, Python 3.12.16 con le dipendenze di Q. Estrarre i primi due archivi in Q e arc. Conservare gli altri tre compressi sotto punteggi. Dalla presente directory, in una copia pulita, usare percorsi assoluti. Il comando run.sh riscrive le tabelle.

~~~bash
export PERSEO_Q=/dati/Q PERSEO_ARC=/dati/arc HF08_ARCHIVES=/dati/punteggi
python -m pip install -r "$PERSEO_Q/requirements.txt" numba==0.63.1
bash run.sh
sha256sum results/SHA256SUMS
python lettore.py
~~~

Per esaminare le tabelle già congelate basta eseguire il controllo seguente. Il lettore HTML funziona anche offline.

~~~bash
(cd results && sha256sum --quiet -c SHA256SUMS)
~~~

## Cronologia e controlli

- [sorgenti.py](sorgenti.py) verifica le impronte delle tre fonti di punteggi, le due estensioni locali e il ripristino delle sedute europee in P01. Nel raccordo usiamo data, famiglia e posizione di origine. Ricostruiti 2.460 ranghi, inclusi 149 casi in cui il ticker di origine differisce dalla linea comprabile e 50 recuperi europei. Le caratteristiche derivano dalla linea scelta. I file storici non certificano la disponibilità originaria di ogni revisione.
- [scelta.py](scelta.py) usa 64 chiusure valide strettamente precedenti al piano. Fra le 580 righe per mercato dal 2022, mancano una o più chiusure nelle ultime 64 sedute per 0 righe USA, 107 EU e 136 TR. Il calcolo arretra fino alle 64 osservazioni valide. Ordinamento e vincoli precedono gli esiti. La preferenza massima di 25 punti base sulla linea moltiplica il peso per metà di uno più il vantaggio fra percentili. Questo budget serve a confrontare i preventivi. A vantaggio nullo o negativo l’alternativa è esclusa.
- [verifica.py](verifica.py) ricava il rendimento semplice tra le aperture di due piani F7 consecutivi e richiede volumi positivi agli estremi. La Top 10 offre 57, 58 e 51 mesi validi nei rispettivi mercati, 51 comuni. Mancando la successiva decisione F7 in USA e TR a fine storico, la prova terminale include a parte la valorizzazione del 2 novembre, con 52 mesi comuni. Con le rettifiche D2 a previsioni fisse rimangono 53 mesi comuni. Il rischio della coppia richiede tutte le aperture intermedie dei dieci ETF. La regressione di probabilità usa finestre crescenti con ultimo esito precedente all’inizio del trimestre. Nessun aggiornamento dal futuro.
- [conti.py](conti.py) e [conto08.py](conto08.py) riusano il motore C01 e gli stessi titolari iniziali UNICA. I portafogli da 10.000 USD per USA e 10.000 EUR per EU e TR partono nel 2020. Ogni mese la prima decisione attiva ammette una sostituzione. Al piano F7 successivo, anche inframensile, si ripristinano i nomi previsti, conservando lo stato del conto. Volatilità annualizzata dei rendimenti semplici con radice di 252. Base 15 punti base per lato, prove con 30, ritardo di una seduta, congiunta con altri 10 punti base sugli stop. Sempre 1 per ordine. Distinguere le tabelle decisioni_comuni sugli stati di riferimento dal registro del percorso effettivo.
- [avvisi.py](avvisi.py) analizza separatamente i sorpassi. Le 12 statistiche HF08B sono state scelte dopo il primo risultato. In ciascuna estrazione si ricalcolano i rapporti tra conteggi. Per ogni famiglia si impiegano 12.000 estrazioni appaiate sul calendario con blocchi circolari di 6 mesi, anche 3 e 12, seme 20261212 e massimo scarto standardizzato simultaneo al 95%. Le bande sul conto riguardano scarti logaritmici mensili annualizzati. Gli scarti del CAGR sono descrittivi.

[Sette test](test_ranking.py), 36 controlli di parità, 108 conti nativi, 108 D2 e 12 della verifica successiva. Nella prova principale 230 omissioni singole e 182 per famiglia. Nessuna data ignota o fuori seduta fra le 54.862 righe di esecuzione dei conti nativi. Restano 82 segnalazioni di volume, 82 minimi assenti e 10 minimi superiori all’apertura, con ripetizioni fra simulazioni. Dividendi, disponibilità storica e cambi restano limiti della ricostruzione.

La revisione indipendente ha ricostruito punteggi, classifiche, previsioni e intervalli, rieseguendo i conti col motore C01 condiviso. Due esecuzioni hanno prodotto 61 file identici. SHA-256 del [manifesto](results/SHA256SUMS) 5a87bbe77a3319ee273224084dd6f809f03a5cf4fb8e9c7411671ba9c322d4da.
