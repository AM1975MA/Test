# W12 · Riscontro delle due esecuzioni

27 dicembre 2026. La prima esecuzione riparte dai piani F7 archiviati, ricalcola i segnali di rischio e le griglie senza Q, verifica le impronte W11 e usa i bersagli datati di W10. La seconda ripristina W09 dai 39 archivi privati verificati, con il supplemento di W10 per prezzi e volumi nominali TR. Il checkpoint incrementale contiene oggetti estranei incompleti. Il sottoalbero necessario è stato estratto e verificato dal programma di W08, che ne confronta anche il rapporto U27.

Le tre griglie rigenerate dalla filiera W09 coincidono con le impronte W11. La replica W10 ricalcola anche i ranking e i bersagli, compresi gli aggiornamenti S11. Superati i controlli su tutti i 45 file di W10/esiti.sha256. I bersagli e gli altri input usati nel secondo calcolo W12 sono stati verificati anche dopo la rigenerazione completa di W10. Tutte le 48 impronte di W12/fonti.sha256 coincidono. I 31 file numerici di W12/esiti.sha256 coincidono tra le due esecuzioni. È una replica tecnica su dati comuni.

Per ripetere il controllo da zero, nella radice di lavoro collocare W09, W10, W11 e W12 e gli archivi privati nelle posizioni specificate da W09/fonti.sha256 e W10/fonti.sha256. Con Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy, Git, g++, unzip e Pandoc eseguire in ordine i seguenti comandi.

```bash
bash W09/replica.sh
bash W10/replica.sh
bash W12/replica.sh
```

Per le fonti riservate occorre accesso alla raccolta Perseo. Il pacchetto di W12 conserva le impronte, il codice specifico e i risultati, senza le serie integrali del mercato.
