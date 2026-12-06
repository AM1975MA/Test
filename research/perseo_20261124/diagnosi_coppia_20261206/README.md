# Diagnosi di selezione e pesi dopo U110

Il controllo è U109, dal 2 gennaio 2020 al 2 novembre 2026. Due ETF ammessi, commissione 1 per ordine, 15 punti base per lato, prima delle imposte. Le prove sono esplorative sul campione già studiato. Le serie giornaliere di controllo corrispondono a U109. Per le varianti di portafoglio, NAV e ordini del replay interrotto al 14 giugno 2024 corrispondono al periodo comune del replay completo.

## Pesi degli ETF già selezionati

Quando U90 termina la seduta con una sola famiglia e questa è fra le due gambe attive di U109, si porta il suo peso ad almeno due terzi della quota investita nella coppia, a partire dall'apertura seguente. La quota aggiuntiva viene dall'altra gamba. Il capitale destinato alla liquidità resta in cassa e il motore esegue le protezioni di U109. Lo stesso criterio vale per tutti i mercati. Il frazionamento a terzi proviene dai pesi ordinari del progetto.

| CAGR netto | USA | Europa | TR |
|---|---:|---:|---:|
| U109 | 44,53% | 19,85% | 25,57% |
| Concentrazione condizionale | 46,03% | 19,99% | 26,62% |
| Pesi pari quando entrambe le gambe sono attive | 40,62% | 19,15% | 25,15% |
| Pesi U109 solo con vantaggio storico cumulato positivo della gamba più pesante, altrimenti pesi pari | 40,51% | 19,26% | 25,09% |

Con la concentrazione cambiano i pesi obiettivo in 60 sedute USA, 33 europee e 162 TR. Con un'apertura di ritardo la variante rende il 43,59% contro il 45,01% negli USA. Su TR, escludendo i semiconduttori, rende il 16,06% contro il 17,06%. Dal 2024 TR rende il 58,44% contro il 60,29%. I drawdown massimi del caso base coincidono con U109 alla seconda cifra decimale. Le colonne con costi raddoppiati, ritardo e semiconduttori in cassa sono replay separati da confrontare sempre al corrispondente controllo.

## Origine delle opportunità mancate

Il confronto riguarda la coppia disponibile all'apertura della prima seduta in Europa e della seconda negli USA e su TR. Si misura il rendimento lordo di ciascuna gamba fino all'apertura della rotazione mensile successiva. Le successive operazioni intramensili e gli stop appartengono al replay di portafoglio. Il decile superiore è il 10% delle famiglie con entrambe le aperture osservate. La composizione dei cluster usa le informazioni precedenti alla rotazione. Servono due famiglie identificate, due rendimenti osservabili e almeno dieci famiglie confrontabili.

| Paniere | Rotazioni confrontabili | Coppia con almeno un ETF nel decile superiore | Nessun componente dei due cluster nel decile superiore | Gamba sovrappesata migliore nelle coppie con pesi diversi |
|---|---:|---:|---:|---:|
| USA | 82 | 45 | 31 | 51/82 |
| Europa | 80 | 38 | 33 | 46/79 |
| TR | 80 | 41 | 31 | 31/80 |

In 95 delle 118 rotazioni senza un ETF del decile superiore nella coppia, i due cluster selezionati non contenevano alcun membro di quel decile. Il resto del paniere comprende molti più ETF, soprattutto su TR. Il conteggio localizza le opportunità a posteriori. Una strategia operativa deve prevedere quando il passaggio a un altro cluster paghi, prima dei costi di esecuzione e dopo di essi.

## Controllo sulla sostituzione di una gamba

Alla formazione della coppia, il previsore U94 ad addestramento progressivo cerca il miglior punteggio esterno ai due cluster. Propone il cambio della gamba di peso minore se il punteggio dello sfidante è più alto. Le etichette del modello sono utilizzate solo dopo la conclusione del rispettivo mese. Sull'intervallo successivo lo sfidante batte la gamba uscente 36 volte su 79 negli USA, 31 su 76 in Europa e 21 su 57 su TR. Altre due sostituzioni TR sono prive di un rendimento completo. Nei 212 casi valutabili, la presenza di almeno una famiglia del decile superiore scende da 109 a 85. Questa è una verifica sui rendimenti lordi dei singoli ETF. Le statistiche di portafoglio nella tabella precedente provengono dal motore completo.

La prova successiva proposta è stimare il rendimento incrementale netto della sostituzione di ciascuna delle due gambe rispetto al mantenimento, su traiettorie del ticker e conferma delle altre famiglie del suo cluster. In prima battuta si mantengono calendario, pesi e protezioni originali. La validazione richiede coppie abbinate e dati maturati prima di ogni scelta.

## Riproduzione

Preparare i file dei tre mercati e i prefissi con le istruzioni della [verifica U110](../u110/README.md). Esportare PERSEO_WORK con la stessa directory di lavoro, impostare INPUT_PERSEO al percorso degli archivi U92/U30 ed eseguire dalla directory di questa diagnosi. Il file ZIP include i CSV analitici e le NAV giornaliere.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for mercato in USA EU TR; do
  python diagnosi.py "$mercato" "$INPUT_PERSEO"
  python pesi.py "$mercato" "$INPUT_PERSEO"
  python sfidante.py "$mercato"
done
```
