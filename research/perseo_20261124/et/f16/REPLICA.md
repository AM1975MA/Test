# Replica di F16

L'archivio privato `Perseo_F16.zip` nella cartella ETF comprende la cartella f16 con i sorgenti e i risultati aggregati, sim16 con dati derivati riservati, ordini e previsioni, il grafico logaritmico e le impronte. Verificare in una directory vuota dopo l'estrazione.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f16/privati.sha256
```

- Una chiave come lungo_FULL_c1_P specifica periodo, composizione, scenario e regola. Gli scenari sono in criteri.py. Ogni gruppo ha la sua sequenza di osservazioni. La riga FULL è il catalogo. Non mescolare mai i saldi di gruppi o periodi diversi.
- Nei file settimanali fit sono conservati h (prima apertura di settimana), x (stati F15), p (quattro stime per probabilità e severità), pred e base, conteggi e indice della memoria. Le 18 variabili sono le 15 di Z, I e H e la partecipazione su 5, 21, 63 sedute di F15. Sel pari a −1 indica media o attesa. I valori mancanti della severità in assenza di evento sono esclusi dalla sua calibrazione.
- Nei file dei piani ids e w identificano le posizioni attive e i pesi, q le quote attiva e indice, f il metodo di esecuzione (bit 1 per budget separati, bit 2 per quantità congiunte). Nei file pesi l'ordine dei candidati è Z h a b o d e r v x e dei selettori N L C P. Esito contiene lo scarto logaritmico di ritardo realizzato e serve soltanto ex post e sugli indici maturi. Voti riporta numero, ultimo indice e numero di forti maturi, seguiti da utilità, utilità corretta, ammissioni c1 e doppie. I dati non contengono indicazioni di esecuzione reale.

## Ricostruzione dalla catena privata

Copiare solo f16 in una nuova directory. A indica la directory degli archivi privati in [archivi.sha256](archivi.sha256). Ripristinare gli stessi input di F15, inclusi i piani della variante h. Alcuni archivi intermedi sono ripristinati solo per il controllo delle impronte. I formati NPZ non richiedono pickle. Usare le versioni della [replica F15](../f15/REPLICA.md) con le asserzioni attive. I test possono riscrivere gli aggregati nella nuova copia.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f16/archivi.sha256")
mkdir -p tmp8/data sim8
unzip -q "$A/Perseo_F06.zip" -d orig
unzip -q "$A/Perseo_F07.zip" 'sim3/*'
unzip -q "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*' -d tmp8/data
unzip -q "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -q "$A/Perseo_W17.zip" 'W17/privato/universo.csv' 'W17/privato/*/*ridge.npz' -d tmp8/data
unzip -q "$A/Perseo_F02.zip" 'F02/privato/pred*' 'F02/privati.sha256' -d tmp8/data
unzip -q "$A/Perseo_F08.zip" 'f08/mercato.py' 'f08/mercati.sha256' 'f08/privati.sha256' 'sim8/*' 'sim8c/*'
sha256sum --quiet -c f08/privati.sha256
python3 -B f08/mercato.py tmp8/data orig sim8
sha256sum --quiet -c f08/mercati.sha256
unzip -q "$A/Perseo_F09.zip" 'f09/privati.sha256' 'sim9/*' 'sim9b/*'
sha256sum --quiet -c f09/privati.sha256
unzip -q "$A/Perseo_F10.zip" 'f10/privati.sha256' 'sim10/*' 'sim10b/*'
sha256sum --quiet -c f10/privati.sha256
unzip -q "$A/Perseo_F11.zip" 'f11/privati.sha256' 'sim11*/*'
unzip -q "$A/Perseo_F11_stime.zip" 'sim11/*'
sha256sum --quiet -c f11/privati.sha256
unzip -q "$A/Perseo_F12.zip" 'f12/privati.sha256' 'sim12*/*'
sha256sum --quiet -c f12/privati.sha256
unzip -q "$A/Perseo_F13.zip" 'f13/privati.sha256' 'sim13*/*'
sha256sum --quiet -c f13/privati.sha256
unzip -q "$A/Perseo_F14.zip" 'f14/privati.sha256' 'sim14*/*'
sha256sum --quiet -c f14/privati.sha256
unzip -q "$A/Perseo_F15.zip" 'f15/privati.sha256' 'sim15*/*'
sha256sum --quiet -c f15/privati.sha256
mkdir -p sim16 f16/{risultati,audit}
python3 -B f16/quantita.py
for m in TR USA EU
do
  python3 -B f16/conto.py orig sim3 sim8 sim13r sim16 "$m"
done
python3 -B f16/revisione/verifica.py sim3 sim13r sim15 sim16 f16/revisione
python3 -B f16/verifica_conto/collaudo.py
python3 -B f16/verifica_conto/verifica.py orig sim8 sim13r sim16 f16/audit TR USA EU
python3 -B f16/analisi.py sim3 sim11 sim12 sim13r sim14 sim14b sim16 f16/risultati sim15b
python3 -B f16/diagnosi.py sim13r sim16 f16/risultati
python3 -B f16/attribuzione.py sim8 sim3 sim13r sim15b sim16 f16/risultati
python3 -B f16/costi.py sim8 sim13r sim15b sim16 f16/risultati
python3 -B f16/sintesi.py f16/risultati
python3 -B f16/grafico.py f16/risultati sim3 sim13r sim15b sim16 Perseo_F16_log.png
```

Confrontare prima gli array e gli ordini e poi i risultati aggregati. Le impronte identificano i file consegnati, non la compressione di una nuova esecuzione. Le verifiche indipendenti sono descritte in [conto](verifica_conto/README.md) e [cronologia](revisione/README.md).
