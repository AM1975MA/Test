# F23 · Revisione indipendente

Dalla radice della replica, dopo aver generato gli archivi privati e le tabelle principali del [piano](../PIANO.md), eseguire i due controlli.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B f23/revisione/maturazione.py
python3 -B f23/revisione/stallo.py --confronto
```

Per verificare una sola area senza scrivere le tabelle aggiungere TR, USA o EU al comando. Entrambi gli script richiedono le asserzioni di Python attive. Leggono gli archivi e calcolano separatamente i risultati, senza importare il simulatore o gli stimatori dell'esperimento.

## Esiti, stime e scelte interne

[maturazione.py](maturazione.py) controlla i due ritardi di base in tre aree, cataloghi e 30 metà per area. L'opzione `--catalogo` limita il test ai tre universi completi. Con `--rami` è possibile eseguire il primo passo prima della stima. Entrambe le opzioni escludono la scrittura.

1. Le proposte devono coincidere con F22. Il saldo al 100% coincide con g per tutta la parte osservata delle 64 aperture. I rami 100%, 0% e 50% devono coincidere con quelli di F22 fino alla decima apertura successiva inclusa quando disponibile. Si ricavano i differenziali rispetto allo 0% in punti base del capitale di vigilia. Le durate mancanti a fine campione restano escluse.
2. Il mese di stima deriva dalla data del piano. Su ciascuna durata l'esito diventa disponibile il primo mese che inizia almeno cinque sedute dopo la fine del ramo. I conteggi per mese sono confrontati con quelli dell'esperimento. In assenza di 12 eventi maturi a 21 sedute la previsione deve mancare e la quota deve essere il 100%.
3. Si confrontano i 26 ingressi iniziali e lo stato con F22. A partire dagli ingressi archiviati, le regressioni Ridge sono ricalcolate su matrici centrate tramite scomposizione ai valori singolari. Le distanze per la somiglianza sono ottenute da prodotti scalari. I candidati competono sulle quattro quote positive delle ultime 48 previsioni con esito maturo. Prima di otto errori si usa la media, oppure una combinazione a metà per D. Si verificano le scelte mensili, le stime sui cinque orizzonti, le probabilità, i guadagni e le perdite ponderati e le soglie cumulative dei quantili di C.
4. Si ricava il margine di E dai differenziali storici maturi rispetto al 100%. Si controllano le decisioni di H, A, B, C, C isolata, D ed E sullo stesso stato di g, comprese le regole di precedenza in caso di parità. I [conti autonomi](../audit/) sono oggetto di un controllo distinto.

[maturazione.csv](maturazione.csv) riporta i totali per area, scenario e popolazione. Le colonne margine5, margine10, margine21, margine42 e margine63 riportano la minima distanza in sedute dal più recente esito utilizzabile per ciascun orizzonte nei mesi con almeno 12 eventi maturi. Le colonne scarto riportano i massimi assoluti in punti base. Valutabili conta le proposte con stima e risultato osservabile a 21 sedute. Ammissibili riguarda la possibilità di differire sull'intera serie, inclusi gli eventi finali che hanno una previsione ma non ancora un esito. Cambia_D_E confronta le decisioni di D ed E, frazioni_E conta le scelte del 25%, 50% o 75%.

## Stallo e conservazione dei rendimenti

[stallo.py](stallo.py) riparte dai saldi giornalieri e ricostruisce le aperture mensili del calendario locale. I controlli Z e g sono confrontati con le rispettive serie di F13 e F17. T e P sono letti da F22. Si verifica la parità con le tabelle F22 dei quattro controlli. Con `--collaudo` si esegue soltanto la prova pregressa, senza scrivere alcun file. Con `--confronto` si verificano anche le colonne comuni delle tabelle principali F23 sul catalogo e i conteggi delle metà.

[stallo.csv](stallo.csv) riporta un record per area, scenario e regola nei conti avviati nel 2020. I rendimenti percentuali sono ottenuti moltiplicando i fattori mensili. I mesi forti sono definiti a consuntivo dal rendimento di almeno il 10% di H storico nel paniere locale con un giorno di ritardo. H nella colonna regola è il modello di controllo F23. Gli ordinari brevi escludono i mesi forti da gennaio 2022 a novembre 2023 inclusi. Il loro numero varia per paniere.

- Lo stallo si conta dalla 63ª seduta sotto il massimo più recente. Il triennio include le variazioni successive all'apertura iniziale del 2022 fino alla prima apertura del 2025 inclusa. Si conserva il massimo raggiunto prima del 2022. Sono riportati anche i risultati con le soglie a 42 e 84 sedute e con il massimo azzerato all'inizio del triennio.
- Sei richiede almeno 21 sedute di stallo in meno, almeno due punti percentuali in più negli ordinari brevi, calo e rendimento triennali almeno pari a Z e conservazione del fattore e del numero dei mesi forti sugli 82 mesi. Tutti richiede anche lo stallo complessivo e il calo massimo sull'intero storico non peggiori e un CAGR almeno pari. La tolleranza sui rendimenti è di 10⁻⁸ punti percentuali. Il suffisso _30 conta le metà che superano la condizione.
- Senza3 riporta il differenziale in punti percentuali contro Z dopo l'esclusione, in entrambi i conti, dei tre migliori mesi relativi alla base entro ciascuna finestra. Si considerano storico, triennio e ordinari brevi.

La revisione è retrospettiva. Si basa sui dati e sulle opportunità archiviate e non rigenera i portafogli alternativi o tutte le variabili collettive. Le simulazioni condividono periodi, titoli e proposte. La corrispondenza dei calcoli non costituisce una conferma su dati nuovi.
