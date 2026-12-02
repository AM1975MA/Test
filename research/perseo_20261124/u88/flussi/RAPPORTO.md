# U88 · Flussi ETF e scelta mensile del secondo titolo

Confronto storico dal 2 gennaio 2020 al 13 novembre 2026 con 10.000 unità iniziali per conto. Il filtro conserva il secondo ETF già detenuto soltanto se il nuovo candidato è nel 10% delle esposizioni con il maggior afflusso positivo e il vecchio ETF soddisfa i vincoli originari. Il primo titolo, le regole di stop e il calendario della riserva U75 seguono il genitore.

**Decisione. Manteniamo U75 come riferimento per i tre panieri.** Il filtro cambia quattro scelte USA, tre europee e due TR. Negli USA il vantaggio di 1,18 punti di CAGR si concentra nella scelta del 1º novembre 2021. Mantenere SOXX (semiconduttori) invece di comprare EWZ (Brasile) ha aggiunto 6,45 punti al rendimento del conto in quel ciclo. Disattivando soltanto quel veto e ricalcolando gli ordini successivi, il CAGR USA passa al 44,78%, ossia 0,17 punti sotto U75. In Europa e su TR il filtro peggiora il CAGR. [Ricalcolo USA con un veto rimosso per volta](risultati/INFLUENZA_USA.csv)

Sugli ETF USA coperti, maggiori afflussi anticipano un rango di rendimento leggermente peggiore a tre mesi anche dopo il controllo per prezzo e rango Perseo. La correlazione parziale è −0,033 su 80 mesi, con intervallo al 95% da −0,055 a −0,014 e p corretto di 0,0084 sui sei test principali (0,0196 includendo anche le sensibilità). Il controllo sui depositi SEC e i due panieri europei non confermano questa relazione. Il risultato motiva una verifica prospettica del flusso come piccolo correttivo del ranking USA. Soglia e intensità del correttivo richiedono un test separato.

## Confronto principale

Usiamo il flusso di due mesi di calendario prima dell’ordine. Le scelte coperte sono le proposte del secondo ETF con flusso utilizzabile e almeno dieci famiglie confrontabili. Una scelta mensile può confermare un ETF già in posizione.

| Paniere | Scelte coperte | Nel decile alto | Scelte cambiate | CAGR U75 | CAGR filtro | Δ CAGR (punti) | MaxDD U75 | MaxDD filtro |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 36/76 | 7 | 4 | 44,95% | 46,13% | +1,18 | -22,35% | -22,35% |
| Europa | 28/51 | 4 | 3 | 25,32% | 25,05% | -0,27 | -25,64% | -25,99% |
| Trade Republic | 31/64 | 3 | 2 | 28,63% | 27,98% | -0,65 | -21,55% | -21,55% |

Il conto standard applica 15 punti base per lato più una unità per ordine sul singolo strumento. La replica di U75 coincide con ogni apertura del conto pubblicato entro un milionesimo di unità. Ogni differenza di rendimento è calcolata sui conti completi e include le astensioni.

## Sensibilità

| Fonte e ritardo | Paniere | Scelte cambiate | Δ CAGR (punti) | Δ MaxDD (punti recuperati) |
|---|---|---:|---:|---:|
| Ultimo mese, emittenti | USA | 1 | -0,20 | -0,71 |
| Ultimo mese utilizzabile nei depositi SEC | USA | 1 | +0,26 | +0,00 |
| Ultimo mese, emittenti | Europa | 2 | +0,08 | +0,00 |
| Ultimo mese, emittenti | Trade Republic | 1 | -0,73 | +0,00 |

Gli archivi dei due emittenti riportano la data di valorizzazione. Il margine di un mese del test principale riduce il rischio di usare dati pubblicati dopo la scelta. Le revisioni e la completezza storica dei cataloghi restano possibili. Il controllo USA usa la data di deposito dei moduli SEC e può selezionare un mese più vecchio. I due segnali hanno coperture e orizzonti diversi.

## Effetto sugli ordini

Rendimento del conto con filtro meno rendimento U75 dalla decisione alla rotazione successiva. L’ultima rotazione termina alla data finale del test.

| Fonte | Paniere | Data | Proposta | Mantenuto | Differenza nel ciclo |
|---|---|---|---|---|---:|
| EMITTENTE_M1 | Europa | 2023-02-01 | EXV3.DE | XS8R.DE | +0,14 punti |
| EMITTENTE_M1 | Europa | 2023-07-03 | EXV6.DE | IUSN.DE | +0,31 punti |
| EMITTENTE_M2 | Europa | 2020-08-03 | EXH5.DE | EXXX.DE | +0,35 punti |
| EMITTENTE_M2 | Europa | 2023-08-01 | EXV2.DE | EXV6.DE | -1,33 punti |
| EMITTENTE_M2 | Europa | 2024-08-01 | QDVE.DE | VVSM.DE | -0,44 punti |
| EMITTENTE_M1 | Trade Republic | 2025-10-01 | IE00B4M7GH52 | IE00B6R52036 | -3,95 punti |
| EMITTENTE_M2 | Trade Republic | 2020-09-01 | IE00BD3V0B10 | IE00B1TXHL60 | +0,41 punti |
| EMITTENTE_M2 | Trade Republic | 2025-10-01 | IE00B4M7GH52 | IE00B6R52036 | -3,95 punti |
| EMITTENTE_M1 | USA | 2020-02-03 | SOXX | USL | -0,90 punti |
| EMITTENTE_M2 | USA | 2021-11-01 | EWZ | SOXX | +6,45 punti |
| EMITTENTE_M2 | USA | 2022-12-01 | EPOL | TUR | +2,92 punti |
| EMITTENTE_M2 | USA | 2024-07-01 | SOXX | PALL | -0,53 punti |
| EMITTENTE_M2 | USA | 2024-08-01 | EWN | PALL | -2,88 punti |
| SEC | USA | 2024-08-01 | EWN | SOXX | +1,25 punti |

## Informazione aggiuntiva rispetto a Perseo

Correlazione di rango media fra flusso M−2 e rendimento successivo dopo aver controllato per il rango Perseo, il momentum e la volatilità. Un valore negativo indica rendimenti successivi mediamente più deboli per le esposizioni che hanno raccolto più capitale. L’incertezza conserva blocchi contigui di mesi. I valori p corretti considerano i sei confronti principali.

| Paniere | Orizzonte | Mesi utilizzabili | Correlazione parziale | Intervallo 95% | p corretto Holm |
|---|---:|---:|---:|---:|---:|
| USA | 1 mesi | 82 | -0,025 | [-0,047, -0,002] | 0,166 |
| USA | 3 mesi | 80 | -0,033 | [-0,055, -0,014] | 0,008 |
| Europa | 1 mesi | 62 | +0,004 | [-0,027, +0,036] | 1,000 |
| Europa | 3 mesi | 59 | +0,008 | [-0,041, +0,056] | 1,000 |
| Trade Republic | 1 mesi | 68 | -0,013 | [-0,037, +0,010] | 0,809 |
| Trade Republic | 3 mesi | 65 | -0,016 | [-0,038, +0,008] | 0,733 |

## Fonti e tracciabilità

Ho letto 352 archivi State Street e 1397 dei 1451 documenti del catalogo iShares esaminato. Dopo i controlli di qualità 344 fondi State Street e 1.385 fondi o classi iShares hanno almeno un mese di flusso misurabile. Il controllo SEC usa 28 archivi trimestrali. Il campione di fondi disponibili oggi, la copertura parziale delle scelte storiche e la sovrapposizione fra Europa e TR limitano l’inferenza. I risultati riguardano simulazioni storiche, con MaxDD alle aperture.

[Protocollo](PROTOCOLLO.md) · [Riproduzione](RIPRODUZIONE.md) · [Risultati completi](risultati/SINTESI.csv) · [Stress su costi e ritardo](risultati/STRESS.csv) · [Diagnostica del rango](risultati/IC_INCREMENTALE.csv) · [N-PORT SEC](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets) · [Fondi iShares USA](https://www.ishares.com/us/products/etf-investments) · [Catalogo State Street](https://www.ssga.com/us/en/intermediary/etfs).
