# HF07 · Come riprodurre il confronto

[Rapporto](README.md) · [Protocollo registrato](https://github.com/AM1975MA/Test/blob/4d66b9f445db93dfe10291cfc8d619ddc251c224/docs/perseo/esperimenti/HF07_20261213.md) · [Verifica successiva](https://github.com/AM1975MA/Test/blob/60b48507fce006955d1e4416832be415a42e0285/docs/perseo/esperimenti/HF07B_20261213.md) · [Versione dei calcoli](https://github.com/AM1975MA/Test/tree/f5f9783272f5cd9db5293d620ee837e3906d0247/research/perseo_20261124/hf07_unica)

## Materiale

È sufficiente il repository per consultare i risultati o rigenerare [il lettore](Perseo_HF07.html) con NumPy e pandas. Per replicare i conti serve inoltre l’archivio privato Perseo_Q_Ricerca_20261213.zip con SHA-256 `471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424`. L’archivio contiene dati, codice delle strategie e controlli congelati. I file dei prezzi e la corrispondenza dei codici numerici con i ticker rimangono fuori dal repository.

Usare una copia di lavoro pulita, conservando [hf_mensile](../hf_mensile) nella directory adiacente. Ambiente di calcolo Linux, Python 3.12.16 con le dipendenze di Q, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, exchange-calendars 4.13.1 e joblib 1.5.3. Numba 0.63.1 era disponibile. Eseguire i comandi da questa directory dopo aver estratto Q, impostando il percorso assoluto che contiene inputs, studio, sviluppo, strategia e prova. Il comando di replica riscrive le tabelle locali.

~~~bash
export PERSEO_Q=/dati/Q
python -m pip install -r "$PERSEO_Q/requirements.txt" numba==0.63.1
bash run.sh
sha256sum results/SHA256SUMS
python lettore.py
~~~

Per la sola ispezione dei risultati basta eseguire i due comandi seguenti.

~~~bash
(cd results && sha256sum --quiet -c SHA256SUMS)
python lettore.py
~~~

L’impronta SHA-256 di [SHA256SUMS](results/SHA256SUMS) è `d3d7b8fa3374a290d633aa44be8833cd81a5624a9a4c60b258c317a01a5dace0`. Due esecuzioni hanno prodotto gli stessi 50 file byte per byte. L’impronta di [piani.csv](results/piani.csv) è `91439c09bbb4dc5f953ac87941850e8022cc9a6700202b3e7429d7112d4f1a68`.

## Regola e confronti

1. [unica.py](unica.py) espone `integrate(plan_a, plan_b, closes_a, closes_b)`. Riceve le due frazioni di capitale dopo la riserva e le serie cronologiche di chiusure rigorosamente precedenti all’apertura. Restituisce i due pesi obiettivo. La funzione `decision` usa il peso relativo del primo nella coppia e restituisce anche i controlli separati. Per le misure di stabilità usiamo log-prezzi relativi al primo valore. La scala di normalizzazione è la deviazione standard campionaria delle variazioni logaritmiche per la radice della durata, con minimo 1e-8. La tolleranza dei confronti è 1e-12.
2. [piani.py](piani.py) genera i pesi dai piani F7 di UNICA con le ultime 64 chiusure positive e finite per ogni titolo. In 0, 12 e 21 dei piani a due posizioni di USA, Europa e TR mancano una o più chiusure nelle ultime 64 sedute. La variante Complete mantiene UNICA in questi casi. Neutro usa, solo in caso di accordo, la media dei pesi ottenibili preferendo l’uno o l’altro titolo dopo i limiti. Insieme5 dimezza lo spostamento. [Prova di cronologia](results/cronologia.csv).
3. [finestre.py](finestre.py) legge gli esiti solo dopo la generazione dei piani. Richiede aperture complete e positive per entrambi i titoli e volumi positivi ai due estremi. Restano 57, 56 e 67 periodi nativi. Le 20 decisioni aggiuntive TR sono incluse nel disegno. Le medie mensili danno lo stesso peso ai mesi con uno o più piani. Gli esiti fra piani hanno un campione proprio, mentre il conto comprende tutte le decisioni.
4. [simula.py](simula.py) riproduce i conti dal 2020 con 10.000 USD negli USA e 10.000 EUR per Europa e TR. I nuovi pesi entrano dal gennaio 2022. L’ultima apertura del 2 novembre 2026 serve alla valorizzazione. L’esposizione obiettivo della coppia è preservata ogni giorno in cui entrambe le posizioni sono previste. I pesi decisi prima degli stress restano fissi. Gli scenari C01 sono base a 15 punti base per lato, costo a 30, ritardo di una seduta, e costo a 30 con il ritardo e altri 10 punti base sugli stop. Si aggiunge 1 per ordine. La replica D2 rettifica i prezzi usati per simulare le esecuzioni lasciando fermi i segnali.
5. [direzione.py](direzione.py) e [verifica_effetti.py](verifica_effetti.py) isolano riduzioni e aumenti del sovrappeso, analisi esplorativa successiva. Le 266 [omissioni](results/omissioni.csv) riguardano le tre varianti Vol, Stabilita e Insieme. In ogni replica si ripristinano i pesi originari di un solo piano e si ricalcola l’intero conto. I contributi non sono additivi. L’esclusione dei tre mesi migliori sottrae invece i tre massimi differenziali logaritmici mensili dal loro totale, senza alterare il percorso.
6. [valuta.py](valuta.py) confronta 24 differenze di rendimento e calo fra piani e, separatamente, 33 differenze economiche. Per il conto la statistica è 12 volte la media degli scarti logaritmici mensili. Gli intervalli si riferiscono a questa misura, distinta dallo scarto del CAGR. Usati 12.000 ricampionamenti appaiati per calendario con blocchi circolari di 6 mesi, sensibilità 3 e 12, seme 20261212, massimo standardizzato simultaneo al 95% per famiglia. Il minimo è 24 mesi. [Criteri sulle finestre](results/criteri_finestre.csv) e [sul conto](results/criteri_conto.csv).

## Verifiche e limiti

Sei [test unitari](test_unica.py), 36 [controlli di parità](results/parita.csv), [verifiche su prefissi](results/prefissi.csv), 96 [conti nativi](results/riconciliazione.csv), 96 [rettificati](results/D2_riconciliazione.csv) e 24 [per direzione](results/B_riconciliazione.csv). Scarti massimi di riconciliazione sotto 1e-7 prima dell’arrotondamento degli export. Un controllo separato ha ricostruito i segnali, gli esiti, i conti con il motore C01 condiviso e gli intervalli, comprese le 198 righe economiche e le 288 righe delle finestre.

Fra le 49.058 righe di [esecuzioni native](results/sedute.csv) aggregate su scenari e varianti, nessuna data è ignota o fuori seduta. Restano 96 segnalazioni di volume, 96 minimi assenti e 16 minimi superiori all’apertura. I conteggi includono ripetizioni fra simulazioni. D2 è una sensibilità alle rettifiche documentate e non certifica la totalità dei prezzi. Restano limiti sulla disponibilità storica, sui dividendi e sulla conversione valutaria. Risultati ante imposte su uno storico già esaminato, senza ordini reali.
