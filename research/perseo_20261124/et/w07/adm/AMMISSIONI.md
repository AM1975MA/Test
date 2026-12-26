# W07 · Ammissioni prima del ranking, gruppi e composizione regionale

**Metodo.** Da gennaio 2020 a ottobre 2026, 82 formazioni per catalogo. Ripristino del calendario giornaliero U87 e dei prezzi U76 attraverso U19, OLC108 e OLC100. Su TR la chiusura rettificata richiede prezzo positivo, volume positivo e indicatore osservato. Su USA ed EU valgono le maschere di osservazione U19 e il raccordo ai prezzi OLC100 da luglio 2026. A ogni prima apertura mensile usata da U76 viene letta soltanto l'ultima chiusura precedente. La graduatoria impiega il punteggio storico a dieci cifre, con metodo max sulle parità. Verifica delle date dei punteggi locali e USA prima della formazione.

| Area | Identificativi | Righe | Ammesse | Differenze di ammissione | Differenze di rango |
|---|---:|---:|---:|---:|---:|
| TR | 1.846 | 151.372 | 103.761 | 0 | 0 |
| USA | 149 | 12.218 | 12.218 | 0 | 0 |
| EU | 165 | 13.530 | 11.957 | 0 | 0 |
| Totale | | 177.120 | 127.936 | 0 | 0 |

**Gruppi.** U87 dà priorità ai due componenti del piano U75 e poi al rango, prende un solo rappresentante per famiglia e ricostruisce i gruppi U46 sugli ultimi 126 rendimenti fino alla vigilia. Quando mancano gruppi U91 ricostruisce dagli ammessi ordinati per rango. Verifica delle coppie regionali con il catalogo U91 e il veto U67. In USA ed EU il riscontro avviene sulla coppia risultante, su TR anche su ogni assegnazione U87.

**Limiti.** Il controllo non richiede la variabile di ammissione archiviata per decidere. Rimangono di archivio il perimetro dei simboli e le famiglie, i punteggi e i piani U75. Le maschere descrivono le quotazioni presenti nelle serie scaricate. I cataloghi, le revisioni dei dati e la disponibilità presso il broker a ogni data restano da documentare. Le coppie regionali U91 rappresentano soltanto una possibile fonte per U109.

**Ripristino.** Eseguire in adm/ con i file di fonti.sha256. Estrarre Perseo_F29/frozen in adm/ da Perseo_F29_Ricerca.zip, workhist nella directory superiore da Perseo_ET208.zip, W06/ingressi in ../old/ da Perseo_W06.zip. La classificazione TR1846 proviene da PERSEO_U40/inputs. Verificare le impronte prima di leggere gli archivi, che includono oggetti pandas serializzati. Eseguire con Python 3.12 e dipendenze NumPy, pandas e SciPy.

```bash
sha256sum -c fonti.sha256
python pannelli.py USA EU TR
python ammissioni.py USA EU TR
```

I pannelli di prezzi generati restano privati. I file *_audit.csv e *_u91.csv conservano i risultati. La colonna chiave distingue la replica per data esatta e la sola sensibilità per mese nelle date discordanti.

**Riscontro.** Tutte le 246 decisioni regionali U91 coincidono, inclusi i casi di liquidità. Le 151.372 assegnazioni di gruppo TR coincidono, comprese 42.737 classificazioni e le assenze di gruppo. Nessuna discrepanza fra famiglie o coappartenenze.

**Sensibilità al calendario.** Il 3 gennaio 2023, il 3 settembre 2024 e il 2 settembre 2025 TR ed EU presentano uno scarto di una seduta tra la formazione U76 e la decisione U75. U87 cerca la data esatta e in quelle sedute non trova i ranghi locali. U91 li aggancia per mese, ma se U87 ha già creato almeno un gruppo mantiene quella classificazione ristretta. Allineando per mese anche U87, cambiano tre decisioni regionali TR e due EU. In particolare il 2 settembre 2025 su TR la seconda scelta regionale passa da IE00BQQP9F84 a IE0002Y8CX98. La prova conserva i genitori U75 e non cambia la regola adottata. Lo scarto è una dipendenza dal calendario, non dimostra l'uso del futuro.
