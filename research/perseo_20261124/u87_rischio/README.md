# U87 · Quanto rendimento costa ridurre il drawdown con un budget di volatilità?

**La regola settimanale riduce il peggior drawdown di U75 a 15 pb nei tre panieri, con una perdita di CAGR superiore alla tolleranza predefinita di due punti in ciascuno.** Su Trade Republic, il caso più debole, dal 2020 il drawdown passa da −21,55% a −20,74%. Si cedono 13,18 punti di CAGR per recuperarne 0,81 sul drawdown. A 30 pb l'effetto sul drawdown TR cambia segno.

La prima apertura locale della settimana porta il conto alla quota minore tra 100% e 15% diviso la volatilità annualizzata dei 21 rendimenti U75 disponibili fino all'apertura precedente. Si interviene quando la nuova quota dista almeno dieci punti dall'ultima ordinata. La quota restante è liquidità a rendimento zero. Le quantità negoziate all'apertura includono il gap sul capitale già investito e le commissioni sugli ordini aggiuntivi. [Protocollo fissato prima dei calcoli](PROTOCOLLO.md)

## Il prezzo della protezione

Aperture dal 2 gennaio 2020 o dal 2 gennaio 2024 al 13 novembre 2026. CAGR annualizzato a giorni di calendario e MaxDD ricostruito nelle rispettive finestre. Caso ordinario 15 pb per lato più due unità fisse per variazione aggregata. Il costo unitario è il CAGR ceduto diviso per la riduzione del drawdown, calcolato prima degli arrotondamenti.

| Periodo | Paniere | U75 CAGR / MaxDD | Settimanale CAGR / MaxDD | CAGR ceduto, punti | DD recuperato, punti | Costo per punto DD |
|---|---|---:|---:|---:|---:|---:|
| Intero | USA | 44,95% / −22,35% | 23,36% / −18,34% | 21,59 | 4,01 | 5,38 |
| Intero | EU | 25,15% / −25,64% | 18,01% / −17,21% | 7,14 | 8,43 | 0,85 |
| Intero | TR | 28,53% / −21,55% | 15,34% / −20,74% | 13,18 | 0,81 | 16,26 |
| Dal 2024 | USA | 57,48% / −20,76% | 35,27% / −12,26% | 22,21 | 8,50 | 2,61 |
| Dal 2024 | EU | 31,74% / −25,64% | 21,48% / −17,21% | 10,26 | 8,43 | 1,22 |
| Dal 2024 | TR | 51,84% / −19,00% | 30,14% / −16,76% | 21,70 | 2,24 | 9,69 |

Il peggior episodio TR storico a 15 pb conserva il massimo del 25 gennaio 2021 e il minimo del 19 maggio 2021 in entrambi i conti. Nel periodo dal 2024 U75 raggiunge il minimo il 17 aprile 2025, il conto settimanale il 23 aprile. A 30 pb sull'intero storico il MaxDD di U75 è −22,97%, quello settimanale −24,71%. Con anche un'apertura di ritardo scende a −26,20%. A 15 pb col solo ritardo la protezione del DD storico TR si restringe a 0,41 punti. Sul campione dal 2024 il segno positivo del miglioramento del DD tiene ai due costi e ai due calendari su tutti e tre i panieri. [Finestre, costi, ritardo e date dei drawdown](SINTESI.csv)

## Quanto conta il momento in cui si riduce la quota?

Il controllo mensile misura il costo della maggiore frequenza. Il controllo a budget comparabile investe alla prima apertura del mese la quota media effettivamente detenuta dalla regola settimanale nelle precedenti 63 aperture. Le esposizioni realizzate dell'intero periodo differiscono dal settimanale di 1,88 punti USA, 0,45 EU e 0,78 TR. Il controllo ha bisogno di 63 osservazioni per il primo intervento e riceve con ritardo ogni cambiamento persistente di rischio. I numeri sono osservati a 15 pb, esecuzione ordinaria.

| Paniere | Quota media settimanale / budget | Settimanale CAGR / MaxDD | Mensile CAGR / MaxDD | Budget passato CAGR / MaxDD |
|---|---:|---:|---:|---:|
| USA | 58,99% / 60,87% | 23,36% / −18,34% | 23,97% / −18,71% | 23,80% / −22,29% |
| EU | 80,10% / 80,55% | 18,01% / −17,21% | 17,92% / −18,93% | 18,28% / −20,58% |
| TR | 72,79% / 73,58% | 15,34% / −20,74% | 17,22% / −22,51% | 18,60% / −19,95% |

Su TR il controllo a budget comparabile cresce di più e ha un DD meno profondo sull'intero campione. Dal 2024 fa il 33,80% di CAGR con DD −16,89%, contro 30,14% e −16,76% settimanale. Per USA ed Europa gli interventi settimanali hanno un DD integrale meno profondo del budget passato e cedono rispettivamente 0,44 e 0,27 punti di CAGR. Il differenziale di CAGR fra settimana e budget ha un intervallo marginale a blocchi che include zero su ciascun paniere e in entrambe le finestre. Gli intervalli usano gli 82 o 34 mesi completi, escluso il mese parziale di novembre 2026. Il confronto integrale di CAGR nella prima tabella include anche il 2–13 novembre. [Confronti appaiati](CONFRONTI.csv) · [Intervalli sui mesi completi](INTERVALLI.csv)

Nel conto settimanale i ribilanciamenti aggiuntivi ammontano a 92 USA, 77 EU e 109 TR. Il controvalore mosso, sommando acquisti e vendite in rapporto al patrimonio dell'apertura di ciascun ordine, corrisponde in media a 2,40, 1,95 e 3,13 volte il capitale ogni anno. Le volatilità annualizzate effettive sono 17,06%, 15,37% e 17,18%. Il target del 15% si basava sul rischio passato. Limiti di leva, ritardi e variazioni del rischio incidono sulla volatilità realizzata.

## Replicabilità e perimetro

Lo studio usa i sei NAV U75 archiviati in U86. Il motore U74 inizializza il capitale a 10.000 e tratta il conto U75 come una quota frazionabile. I costi degli ordini del sottostante sono già incorporati. Alle nuove operazioni aggiunge la tariffa su ciascun controvalore e due ticket (quattro nello stress). Tutti i segnali sono congelati sul riferimento a 15 pb. Le sedute trascorse a peso ridotto mantengono osservabile il conto ombra. Il controllo di replica aggiunge un confronto diretto con i NAV giornalieri U75 a 15 pb e con i sei riepiloghi integrali pubblicati da U75. L'analisi dei costi rimane un'approssimazione per le singole esecuzioni degli ETF. Le escursioni infragiornaliere, le imposte individuali e l'idoneità storica completa al broker restano fuori da questo conto. Gli anni e i panieri erano già stati esaminati. I test su TR ed EU condividono parte delle esposizioni.

I prefissi a ottobre 2022, giugno 2023 e febbraio 2025 riproducono esattamente decisioni congelate, saldi, quantità, date e ordini fino al taglio per ognuna delle 48 combinazioni. Il controllo indipendente rilegge 83.824 righe giornaliere e ricostruisce il saldo dell'apertura seguente da peso effettivo, valore precedente, spese e variazione del sottostante. Controlla inoltre le 2.676 operazioni presenti nelle repliche dei diversi scenari. [Audit](AUDIT.csv) · [Decisioni](DECISIONI.csv.gz) · [Ordini](ORDINI.csv.gz) · [NAV ed esposizioni](NAV.csv.gz)

Per riprodurre le tabelle dalla radice di Perseo, con Python, NumPy 2.3.5 e pandas 2.2.3.

```bash
python research/perseo_20261124/u87_rischio/rischio.py
python research/perseo_20261124/u87_rischio/verifica.py
```
