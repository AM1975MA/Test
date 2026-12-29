# Ripetere F05

29 dicembre 2026 · La cartella f05 nel fascicolo privato Perseo_F05.zip corrisponde alla revisione su GitHub Test. L'archivio aggiunge curve, movimenti, scelte, ingressi intermedi, tabelle complete, PDF e sorgente dei grafici. Gli archivi dei prezzi, i programmi precedenti e i conti di confronto F04 si conservano separatamente.

## Controlli dal solo ZIP

Usare la radice estratta come directory corrente. Ambiente di calcolo Linux, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, bash e sha256sum. Le asserzioni devono rimanere attive. Il primo blocco ricostruisce anche la statistica simultanea con i semi dei due programmi e verifica le tabelle complete e suddivise. Piattaforme o librerie diverse possono modificare gli ultimi decimali.

```bash
set -euo pipefail
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
Z=$PWD
P="$Z/f05"
T="$Z/tmp04"
R="$Z/tmp05/run"
D=$(mktemp -d)
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f05/privati.sha256
python3 -B "$P/verifica/sintetici.py" "$P/motore.py"
python3 -B "$P/analisi.py" "$R" "$D/agg"
python3 -B "$P/fattori.py" "$R" "$D/agg"
python3 -B "$P/pubblica.py" "$D/agg" "$D/ridotte"
diff -qr "$Z/tmp05/agg" "$D/agg"
diff -qr "$P/risultati" "$D/ridotte"
mkdir -p "$D/interni"
for m in TR USA EU
do
  python3 -B "$P/verifica/interni.py" "$R" "$D/interni" "$m"
  diff "$P/verifica/scelte_$m.csv" "$D/interni/scelte_$m.csv"
done
```

Per rigenerare il PDF dalla radice estratta usare `mkdir -p consegna05` e `python3 -B tmp05/rapporto.py` con ReportLab, PyMuPDF e i caratteri Lato 400 e 700. Adeguare soltanto la cartella dei caratteri in una copia dello script se necessario. Le date interne del PDF possono variare. Usare il PDF presente nello ZIP per il controllo delle impronte.

## Ricalcolo dalle fonti

Scegliere percorsi assoluti. W è la radice dei conti R ottenuta con la [procedura F03](../f03/REPLICA.md) con g++, unzip e gli archivi privati previsti. Controllare nomi e impronte prima di eseguire sorgenti storici e leggere oggetti serializzati in ambiente isolato. Per le versioni degli ingressi consultare [F04](../f04/REPLICA.md). La variabile J indica la radice di Perseo_F04.zip già estratto e verificato. A contiene gli otto ZIP da Perseo_W10.zip a Perseo_W17.zip. I tre percorsi W, J e A vanno definiti prima del blocco successivo.

[fonti.sha256](fonti.sha256) registra il fascicolo F04, i saldi e gli ordini di controllo e gli ingressi principali della radice conti. I prefissi work e tmp04 puntano rispettivamente a W e alla cartella tmp04 di J. Le impronte [privati.sha256](privati.sha256) puntano alla radice di F05. Per il funzionamento dei selettori servono anche gli ingressi W10, W11 e le varianti di F04 inclusi nello ZIP F05. Le copie di confronto dei due ritardi si leggono da F04.

```bash
(cd "$W" && sha256sum --quiet -c "$P/storico/prezzi.sha256")
(cd "$A" && sha256sum --quiet -c "$P/storico/archivi.sha256")
(cd "$W" && sed -n 's|  work/|  |p' "$P/fonti.sha256" | sha256sum --quiet -c -)
(cd "$J" && grep '  tmp04/' "$P/fonti.sha256" | sha256sum --quiet -c -)
mkdir -p "$D/t" "$D/storico" "$D/run" "$D/verifica"
ln -s "$T/r" "$D/t/r"
ln -s "$T/variante" "$D/t/variante"
for lag in 1 2
do
  ln -s "$J/tmp04/rev$lag" "$D/t/rev$lag"
done
T="$D/t"
U="$D/run"
python3 -B "$P/storico/riscontro.py" "$A" "$W" "$D/storico"
cd "$W"
for m in TR USA EU
do
  for script in prova sensibilita coppie
  do
    python3 -B "$P/$script.py" "$T" "$U" "$m"
  done
  python3 -B "$P/verifica/riconcilia.py" "$W" "$T" "$U" "$D/verifica" "$m"
  python3 -B "$P/verifica/riconcilia.py" "$W" "$T" "$U" "$D/verifica" "$m" --sens
  python3 -B "$P/verifica/riconcilia.py" "$W" "$T" "$U" "$D/verifica" "$m" --coppie
  python3 -B "$P/verifica/interni.py" "$U" "$D/verifica" "$m"
done
python3 -B "$P/analisi.py" "$U" "$D/ricalcolo"
python3 -B "$P/fattori.py" "$U" "$D/ricalcolo"
diff -qr "$Z/tmp05/agg" "$D/ricalcolo"
```

## Leggere i risultati

- In tmp05/run ogni prefisso identifica TR, USA o EU. Le chiavi di esiti.csv, coppie.csv e stress.csv identificano i percorsi nelle coppie di file nav e ordini, cn e co, sensnav e sensordini. I movimenti usano indici assoluti di seduta e colonna del catalogo. I file interni, scelte e tagli documentano le decisioni. I contributi per titolo rimangono nel fascicolo privato.
- Le date sono le aperture di valutazione. Il CAGR usa giorni effettivi divisi per 365,2425. MaxDD è la variazione minima dal massimo precedente della curva giornaliera valorizzata all'apertura. Il Sortino usa 252 sedute e soglia zero. Il calo intragiornaliero può essere maggiore. La colonna nel2026 indica rendimento cumulato dei dieci mesi.
- In tmp05/agg i valori percentuali si leggono direttamente. In meta.csv delta è la mediana delle differenze appaiate sulle 30 metà per area. In bande.csv e bande_fattori.csv basso e alto sono estremi simultanei sulla crescita logaritmica annua in punti. I confronti delle metà qui usano la media. In differenze.csv gli scarti logaritmici sono cumulati. Il codice di pubblicazione suddivide le tabelle in risultati senza alterarne i numeri.
- I confronti diagnostici e F05B rimangono separati dal [piano principale](PIANO.md). Le impronte dimostrano l'identità delle copie. La verifica della disponibilità temporale dei dati e quella degli eseguiti del broker richiedono ulteriori evidenze.
