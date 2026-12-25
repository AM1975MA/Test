# Riprodurre W04

Estrarre Perseo_W04.zip in una directory vuota. Eseguire i comandi dalla radice che contiene W04. Prima di apportare cambiamenti, controllare il contenuto con `sha256sum --quiet -c CONTENUTI_W04.sha256`. Ambiente Linux con Python 3.12, numpy 2.3.5, pandas 2.2.3, scipy 1.17, unzip, bash e g++ con C++17.

Per un ricalcolo completo, inserire in input/ETF i sei archivi privati Perseo_W02.zip, Perseo_W03.zip, Perseo_ET207.zip, Perseo_EQ12.zip, Perseo_EQ13T.zip e Perseo_EQ17_dati.zip. Eseguire `bash W04/replica.sh`. Le firme degli input sono in W04/fonti.sha256. I controlli delle fonti di W03 vengono ripetuti. Su una copia già preparata con gli stessi dati usare `PRONTO=1 bash W04/replica.sh`. I file motore.py e libero.cpp vengono rigenerati. Il file famiglie.csv proviene da research/perseo_20261124/u69/FAMIGLIE.csv nel repository Test al commit 7ba642542c4cdb6eab390b251c3b632f1a150f64.

Per i soli aggregati eseguire `python W04/stat.py` sui CSV privati. Il file verifica.wl così generato consente di ripetere il controllo aritmetico TR in Wolfram Language. Confrontare con wolfram_output.txt tenendo conto degli arrotondamenti. Il comando `python W04/rapporto.py` converte il testo del README in Perseo_W04.html. Il testo contiene i risultati della prova archiviata e non cambia automaticamente con nuovi dati.

In riserva.csv, nomi indica la coppia e riserva il calendario di dimezzamento. R identifica il riferimento, C il filtro a 63 sedute, no indica che il dimezzamento è disattivato. Base, insieme e stress sono rispettivamente il caso ordinario, costi maggiorati più ritardo e tetto di volume. L'archivio privato include scelte, conti, ordini e controlli mensili per area. Le quotazioni complete restano negli archivi di origine.
