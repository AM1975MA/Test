# Replica L04P16

Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Estrarre il pacchetto privato di P16. Usare le tre fonti private originali in /ETF. Collocare Perseo_EQ17_dati.zip e Perseo_L04P10.zip sotto input/ETF e Perseo_L04P14.zip sotto /mnt/data o adattare il solo percorso nel manifesto di input. Dalla cartella contenente p16 eseguire

```bash
set -e
unzip -qo input/ETF/Perseo_EQ17_dati.zip 'pannelli/*'
unzip -qo input/ETF/Perseo_L04P10.zip 'priv2/*.npz'
unzip -qo /mnt/data/Perseo_L04P14.zip
sha256sum -c p16/input.sha256
for a in TR USA EU
do
  python p16/daily.py "$a"
done
python p16/fit16.py
sha256sum -c p16/locked.sha256
python p16/score16.py
python p16/check.py
python p16/extra.py
```

daily.py riusa la costruzione dell'indice in build.py di P14, cambia solo calendario, orizzonte ed esportazione. locked.csv.gz contiene previsioni ed esiti separati per area, indice, calendario e modello. W identifica l'ultima seduta della settimana. 0–4 identificano lunedì–venerdì. In metrics.csv gain è il Brier del riferimento meno quello del modello. Riferimento frequenza dei rialzi per il mercato e D per i gruppi. In bands.csv A-B indica Brier di A meno quello di B. Per le differenze di regime e di giorno si sottraggono i rispettivi vantaggi. In extra.csv vs_conditional è il vantaggio sulla frequenza dello stesso regime calcolata sul passato. group_gain è il vantaggio di onlyM su D. I dati sono privati, sul ramo rimangono codice, impronte, controlli e aggregati.
