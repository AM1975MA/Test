# ETF-RD-X5 · Evidenze da mantenere nel progetto

31 dicembre 2026 · Chat ETF «Ok annota bene le cose positive e procedi». Studio retrospettivo da X3 e X4. F13 Z resta il riferimento. W solo in simulazione. Nessuna modifica ad Alfy, F26 e produzione.

## 1. Prevedere l'ampiezza relativa

Volatilità e beta migliorano la probabilità di finire in uno dei due quinti estremi. Il Brier scende dell'8,4–11,8% rispetto alla frequenza comune nelle sei combinazioni. Il modello completo aggiunge le due forze relative. A 21 sedute, classificando prima dell'ingresso, il quinto con maggiore probabilità di un esito estremo ha uno scarto assoluto medio dalla mediana dei rendimenti fra 3,25 e 3,69 volte quello del quinto meno esposto.

| Area | Frequenza osservata nel quinto alto | Nel quinto basso | Scarto assoluto alto / basso |
|---|---:|---:|---:|
| TR | 69,0% | 20,9% | 6,07 / 1,64 punti percentuali |
| USA | 64,7% | 18,9% | 6,03 / 1,86 punti percentuali |
| EU | 58,7% | 11,5% | 3,84 / 1,12 punti percentuali |

**Uso di ricerca** · Misurare il rischio relativo dei candidati prima di stabilire la quantità. Un esito estremo può essere favorevole. L'effetto sul verso condizionato all'estremo non supera i test di precisione. [Probabilità](esiti5/estremi.csv) · [Ampiezza](esiti5/ampiezza.csv) · [Bande](esiti5/bande_estremi.csv).

## 2. Usare la storia lunga una volta sola

[X3–X4](https://github.com/AM1975MA/Test/blob/d150bc3beb7b6c980474adacff2abf0662cda072/research/perseo_20261124/et/rd_x3/README.md) mostrano la sovrapposizione fra media storica relativa e momentum triennale. Il triennio riduce ancora il Brier degli estremi a 21 sedute rispetto a volatilità, beta e momentum annuale dello 0,27% TR, 0,59% USA, 1,28% EU. Guadagno piccolo e positivo su ogni fase non sovrapposta e togliendo un anno per volta. Dopo ricalibrazione il margine è preciso in USA ed EU, incerto su TR. L'aumento di AUC non è preciso in alcuna area. A 5 sedute manca conferma comune. [Incrementi](esiti5/bande_ampiezza.csv) · [Ricalibrazione](esiti5/bande_verifica.csv).

## 3. Calibrare prima di usare

A 21 sedute la ricalibrazione su esiti già maturi abbassa il Brier del modello completo in tutte le aree. Nel quinto più esposto TR, a date comuni, porta la stima dal 57,1% al 63,1% contro il 70,2% osservato. Rimane uno scarto ancora più grande sul sottoinsieme degli acquisti Z. Sulle 65 richieste c1 TR ricalibrabili, 65,4% previsto e 84,6% realizzato. **Mantenere come misurazione parallela** e verificare copertura e precisione su nuovi piani prima di modificare pesi. [Verifica](esiti5/verifica.csv) · [Acquisti](esiti5/verifica_acquisti.csv).

## 4. Distinguere il rischio di prezzo dalla capienza

Nel simulatore Z c1 dal 2024 il rapporto quantità inviata/capienza colloca bene in graduatoria le richieste a rischio di esecuzione incompleta su TR ed EU, AUC 0,810 e 0,916. Su TR 58 richieste incomplete su 116 al massimo intero e 18 su 314 entro il 25% senza saturazione. Negli USA c1 i sette casi incompleti su 268 dipendono tutti dal limite di prezzo. Conservare il rapporto già sostenuto da [G4](https://github.com/AM1975MA/Test/blob/e0a98670f7ae9266ff71a9e57a9d584e384d7e13/research/perseo_20261124/et/etf_rd_gruppi/g4/README.md), distinguendo qui l'invio singolo dalla liquidazione di G4. Il calendario USA di X3B resta informativo sul volume, con scarso effetto sulle quantità eseguite simulate. La previsione del salto di apertura di X3 non giustifica limiti più ampi. [Cause](esiti5/cause.csv) · [Fasce](esiti5/fasce.csv) · [Ordini](esiti5/incompletezza.csv).

## Condizione per cambiare decisione

Su nuove date registrare in parallelo i candidati, l'esposizione al rischio relativo, l'importo rispetto alla capienza e gli esiti compresi i mancati eseguiti. Verificare su posizioni e quantità praticabili quanto rischio viene ridotto e quanto rendimento positivo si perde. Confrontare con Z e con il solo rischio di base, a selezione e costi invariati. Ogni eventuale modifica del conto richiede una prova economica dedicata. L'edizione storica dei cataloghi e i delisting non sono certificati. TR ed EU si sovrappongono. La replica tecnica non fornisce un secondo campione.
