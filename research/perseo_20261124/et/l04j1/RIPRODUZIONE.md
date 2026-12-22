# Replica L04J1

L’archivio privato include le statistiche sufficienti per la stima, gli esiti congelati, le previsioni, i controlli, le maschere di catalogo e dei panieri senza nomi dei titoli. I risultati numerici sono calcolati in ambiente privato. Julius ha eseguito solo Julius.py su dati sintetici. Il controllo automatico ha impedito il trasferimento del dataset derivato al servizio.

## Procedura

Estrarre lo ZIP in una cartella vuota. Eseguire dalla radice con Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, BLAS a un thread. Confrontare prima di rigenerare. Per l’HTML serve pandoc. Per la replica del controllo sintetico serve threadpoolctl. Julius ha usato Python 3.13.14 e SciPy 1.17.1.

```bash
export OPENBLAS_NUM_THREADS=1
sha256sum -c integrita.sha256
python J1/lock.py
sha256sum -c J1/locked.sha256
python J1/score.py
python J1/calibra.py
sha256sum -c J1/locked_b.sha256
python J1/score_b.py
python J1/check.py
python J1/report.py
python J1/Julius.py
```

Per ricostruire anche l’input ridotto, estrarre et172/*20.npy da Perseo_ET172.zip, final/pred*20.npy, final/log*20.csv e final/meta*.npz da Perseo_L04S1.zip, priv2 e s2 da Perseo_L04S2.zip. Usare final, non preparazione. Eseguire prima python J1/prepare.py. Le impronte dei tre archivi sono in J1/input.sha256. I file originali restano privati. Prima della stima sono state controllate anche le impronte delle singole matrici di S1 e S2. Nessuna riscarica dei prezzi. Differenze di librerie possono alterare gli ultimi decimali.

## Convenzioni

- Perseo_J1_input.npz usa il prefisso TR, USA o EU. t indica il mese da 0 a 33, fa è conservato come fam, orig è la posizione originaria, R il residuo, B la probabilità di estremo, f la frequenza e old la quota direzionale di B di L04S1. Z contiene i quattro ranghi, y il rendimento semplice, stats le ultime sedute, il numero di eventi e le matrici 5×5 centrate per giornata. bits e groups codificano le selezioni S2, con il catalogo nell’ultima riga e le altre 90 righe ordinate come in score.py. Le date sono locali per area.
- J1_lock.npz conserva per ogni riga q, q senza R, probabilità di rialzo forte, fascia centrale e ribasso forte. J1_tempi.csv registra la cronologia dell’addestramento. J1b_lock.csv riporta le quote di ciascun gruppo. Per cat la colonna Q è C, per gli altri gruppi è la quota specifica S. Per generare le probabilità di C sostituire q con Q del catalogo del piano e usare B invariata.
- Nei CSV, il punto è il separatore decimale. BA e richiami sono percentuali, i relativi scarti punti percentuali, Brier e probabilità frazioni. gain_Brier è f meno J, gain_BA è J meno R, gain_R è Brier senza R meno Brier J. In J1b_risultati gain è f meno S. In J1b_controllo gain è f meno C. Le omissioni riguardano il solo punteggio. Il test esatto dell’ipotesi sul valore atteso usa due sottosequenze con uscite anteriori al successivo ingresso della stessa parità. Ciascun fattore ha media condizionale uno sotto l’ipotesi. La media aritmetica dei prodotti mantiene media uno anche se le sottosequenze sono dipendenti. I rapporti osservati sono descrittivi per via della selezione retrospettiva.
- O_dec indica il primo decile ORIG fra gli idonei, O_10 i primi dieci. I primi venti sono ordinati originariamente per ORIG, i pareggi nel riordino per segnale conservano la posizione. Gli esiti mancanti non vengono rimpiazzati. Il calcolo dei loro limiti riguarda la media grezza per linea e non la media per data e famiglia. Le finestre 20 sedute con volume positivo sono ereditate da ET172 e possono sovrapporsi.
- In J1_mesi una data con una sola classe non ha BA definita. AUC usa coppie di linee della stessa data, mezzo punto per parità e peso uguale alle date con entrambi i versi. Per gli intervalli si ricampionano mesi interi con le stesse estrazioni sulla coppia di modelli, senza rifare il fit. Tutti i risultati sono storici e privi di costi di esecuzione.
