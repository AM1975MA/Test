# L04P17 · Replica e dizionario

Estrarre la cartella p17 e aprire il terminale al suo interno. Versioni in versions.txt. I dati aggregati sono le copie verificate di L04P15M. Per rigenerarli da EQ17 seguire la replica di L04P15M (2863f0f8). I file di mercato e le rose rimangono nel pacchetto privato.

```bash
sha256sum -c manifest.sha256
sha256sum -c input.sha256
python fit.py
sha256sum -c locked.sha256
python score.py
python check.py
python extra.py
python render.py
```

Per ricalcolare solo i punteggi dai file congelati omettere il comando fit. Eseguire i ricalcoli in una copia. Gli hash binari dipendono anche dalle versioni delle librerie. I controlli numerici principali richiedono scarti inferiori a 1e−12.

## File

- *_data.csv.gz, *_locked.csv.gz e roses.csv.gz provengono da L04P15M. Il primo contiene le variabili e M2, il secondo le probabilità precedenti e il terzo i rendimenti delle rose. L’indice all è il catalogo, ex omette i gruppi candidati.
- pred.csv.gz contiene probabilità esterne e due stime continue del rendimento Dpred e Wpred. audit.csv.gz conserva tagli e date in indici di seduta, numerosità, adiacenze, penalità e quattro errori interni nell’ordine della griglia. coef.csv.gz conserva pendenze standardizzate e intercetta sui dati centrati.
- metrics.csv riporta BA, AUC, probabilità, Brier, parità, conteggi. tp e tn sono rialzi e ribassi corretti. false_alarm è un rialzo previsto in ribasso, missed un ribasso mancato. Le medie di perdite per fase non hanno una singola previsione e lasciano vuoti i conteggi. group=all indica le chiusure settimanali, other le altre date. low include il 50% dopo arrotondamento a 12 decimali.
- bands.csv e monthly.csv contengono effetti appaiati, bande e contributi per mese. I confronti sono in pairs in score.py, primo meno secondo. gates.csv applica i cinque criteri primari. checks.csv riporta l’errore della replica numerica. changes.csv confronta le decisioni con D. baskets.csv e basket_summary.csv valutano gli esiti delle 90 rose senza nuovo addestramento. coverage.csv riporta le date.
- extra.py aggiunge controlli esplorativi successivi al piano. extra_locked.csv e weekdays.csv per le sole settimane complete di addestramento, variance.csv per la scomposizione fra partenze e separation.csv per la relazione fra probabilità e segno. Per la perdita quadratica media sulle fasi vale la somma del Brier della probabilità media e della varianza media fra fasi. Il Brier singolo equivale a varianza del segno binario più bias2 più variance meno twice_cov.

## Codici

D è giornaliero, W fine settimana, OLD settimanale originale, N esclude le chiusure dal training. FreqD e FreqW sono le frequenze storiche. Le tre lettere in sequenza indicano campione del fit, origine del percorso di λ e calendario dei residui. I residui sono sempre del fit valutato alla penalità indicata. Dx e Wx scambiano il calendario della validazione interna e della calibrazione, xSelfCal cambia solo la selezione. I prefissi A, B, F seguiti dalla fase partono dalla prima data del pannello e indicano due su quattro consecutive, una su due, una su cinque. Q e T replicano A e B limitando il fit a quartetti interamente maturi. H1–H4 anticipano la chiusura da una a quattro sedute. Il suffisso _D impone percorso D e calendario D, _p0…3 fissa λ a 0,01 / 0,1 / 1 / 10 con calibrazione giornaliera, _own0…3 mantiene il calendario del fit. Senza suffisso ogni modello sceglie λ e calibra sulla propria sequenza. Non usare l’ultima riga priva di M2 come osservazione con esito.
