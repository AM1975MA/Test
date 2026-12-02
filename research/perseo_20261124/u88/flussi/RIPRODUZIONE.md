# Riprodurre il test U88

I file in `risultati/` contengono le classifiche, le decisioni e i movimenti simulati. `PUNTEGGI.csv.gz` contiene le esposizioni nei mesi in cui è disponibile un confronto fra almeno dieci famiglie. `SEGNALI.csv` include anche le astensioni, le proposte del genitore e, per la candidata B coperta da SEC, l'accession e la data di disponibilità. `DECISIONI.csv` spiega l'esito di ogni proposta. `ORDINI.csv.gz` e `NAV.csv.gz` permettono di verificare le differenze sui singoli strumenti.

## Risultati dagli ordini archiviati

Eseguire i comandi da questa directory con Python 3.12, pandas, NumPy e SciPy. Per i diagnostici sui rendimenti usare la cache dei prezzi di [U87 selezione](../../u87_selezione/README.md).

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python valuta.py /percorso/perseo_u87_cache
python incrementale.py /percorso/perseo_u87_cache
```

## Ordini dai segnali archiviati

Occorrono il workspace nativo U47, gli archivi originali nella sua directory `inputs/` e le directory U48–U87 del repository, come descritto nella [ricostruzione del conto](../../u87_esecuzione/RAPPORTO_STORIA.md). Usare una cache nuova per ogni diversa revisione di input. I file pickle intermedi sono creati e riletti soltanto localmente.

```bash
native=/percorso/workspace_u47
cache=/percorso/cache_u88
mkdir -p "$cache"
for mercato in USA EU TR; do
  python motore.py run "$native" "$native/inputs" "$cache" "$mercato" || exit 1
done
python unisci.py
python influenza.py "$native" "$native/inputs" "$cache"
```

## Segnali dai documenti ufficiali

Servono anche openpyxl e lxml. I manifesti in `fonti/` identificano gli archivi pubblici e le impronte del download. Gli emittenti aggiornano retrospettivamente i propri file. Le elaborazioni troncano il campione al 13 novembre 2026. Per ripetere i risultati storici esatti anche dopo revisioni delle fonti si possono usare i segnali archiviati. La mappa dei ticker SEC e i cataloghi degli emittenti sono quelli reperibili il 2 dicembre 2026.

```bash
fonti=/percorso/cache_fonti
python scarica.py "$fonti"
python ishares.py "$fonti" --campione-fissato
python prepara.py "$fonti"
python prepara.py "$fonti" --ishares-only
python segnali.py "$fonti" risultati
```

Gli archivi USA iShares usano un identificatore con prefisso `US-TICKER-`. I fondi europei e TR vengono collegati attraverso l'ISIN. Nel calcolo del flusso si usa il NAV della seduta precedente, la variazione di quote e il patrimonio della classe a inizio mese. Per iShares USA il patrimonio è ricostruito da NAV × quote. I giorni con dati mancanti o incoerenti e i mesi con discontinuità sospette attivano i filtri di qualità. Prima del test i documenti vengono ricavati dai cataloghi generali.

Il controllo SEC conserva il primo deposito pubblico disponibile per mese, serie e classe e la prima pubblicazione del denominatore. Le date devono precedere l'ordine di almeno un giorno intero. Si usa il campo della prima mensilità trimestrale del modulo, dopo aver verificato che il patrimonio iniziale si riferisca alla stessa classe. Il dato stima la pressione netta e può includere effetti tecnici dell'emittente. Una diversa convenzione dell'emittente nell'etichettare le mensilità può alterare la misurazione. Gli archivi trimestrali disponibili al download terminano a settembre 2026.

`STRESS.csv` confronta 15 e 30 punti base per lato, mantenendo il ticket di una unità per ordine, e un'apertura di ritardo sugli ordini del nucleo U44. La sequenza delle scelte e il calendario della riserva restano quelli dello scenario principale. Il drawdown è misurato alle aperture dei singoli mercati. Il conto assume quantità frazionarie e non considera la fiscalità personale.

I diagnostici contano una volta ogni famiglia, controllano per rango Perseo, momentum a 21, 63 e 126 sedute e volatilità a 63 sedute. Gli intervalli al 95% utilizzano 5.000 ricampionamenti di blocchi di sei mesi. Per le correlazioni parziali `p_holm_primari` corregge i sei confronti M−2 fra mercati e orizzonti. `p_holm_tutti` comprende anche le sensibilità. Mercati e orizzonti condividono parte di ETF e mesi.
