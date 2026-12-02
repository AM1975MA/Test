# U87 · La protezione settimanale ML ha mancato i tre peggiori drawdown

**Il riferimento resta U75.** Nella finestra dalla prima apertura del 2022 al 13 novembre 2026 la ridge settimanale ha disposto 68 riduzioni. Ha tenuto il conto interamente investito durante tutti e tre i peggiori drawdown di U75. Su Trade Republic il costo della scelta di quando stare in liquidità è stato di 6,42 punti di CAGR. Il periodo era già stato utilizzato per sviluppare Perseo.

| Paniere | U75, CAGR / MaxDD | Settimanale ML, CAGR / MaxDD | Stesse uscite, rientro fisso a due settimane, CAGR / MaxDD | Controllo al 75%, CAGR / MaxDD |
|---|---:|---:|---:|---:|
| USA | 56,77% / −20,76% | 56,82% / −20,76% | 54,02% / −20,76% | 41,03% / −15,87% |
| Europa | 28,13% / −25,64% | 25,64% / −25,64% | 23,74% / −25,64% | 20,92% / −19,61% |
| Trade Republic | 41,30% / −19,00% | 34,88% / −19,07% | 31,85% / −19,07% | 30,32% / −14,48% |

Il controllo al 75% rende visibile il costo di una protezione permanente. L’esposizione media del modello è stata 95,47% negli USA, 95,75% in Europa e 90,82% su TR. Il 75% è un riferimento stabilito in anticipo e comporta una riduzione maggiore. L’ipotesi registrata richiedeva almeno due punti di miglioramento del drawdown in tutti e tre i conti, con al massimo un punto di minore CAGR per conto. Nessuno dei tre raggiunge la soglia sul drawdown.

## Dove sono avvenute le riduzioni

| Paniere | Uscite | Rientri anticipati dopo una settimana | Episodi chiusi con perdita U75 evitata oltre 0,38% | Costi aggiuntivi effettivi del ML |
|---|---:|---:|---:|---:|
| USA | 18 | 13 | 9 su 18 | 992,38 |
| Europa | 15 | 7 | 3 su 14 | 423,88 |
| Trade Republic | 35 | 23 | 10 su 35 | 747,37 |

Costi in unità monetarie del conto, inizializzato a 10.000 nel 2020. Ogni trasferimento sul portafoglio aggregato paga due ticket e 15 pb per lato. L’ultima uscita europea, il 9 novembre 2026, è ancora aperta alla fine dei dati. Lo 0,38% è il costo indicativo applicato alla sola quota venduta per classificare gli episodi. Il NAV contabilizza i flussi e i costi effettivi del modello.

Fra il picco e il minimo del peggior drawdown U75, il modello ha mantenuto esposizione piena per tutti i 37 intervalli di apertura negli USA (9 settembre–30 ottobre 2026), tutti i 197 in Europa (11 luglio 2024–17 aprile 2025) e tutti i 60 su TR (23 gennaio–17 aprile 2025). Su TR il modello ha poi segnato il proprio minimo il 23 aprile. Nel precedente episodio dal 27 novembre all’11 dicembre 2023 ha lasciato metà capitale in contanti mentre U75 guadagnava il 18,55%.

Con le stesse uscite, il rientro anticipato porta più CAGR del rientro fisso di 2,80 punti USA, 1,90 Europa e 3,04 TR. Questo confronto riguarda il momento del riacquisto dopo le uscite scelte dalla ridge. Gli episodi sono relativamente pochi e alcuni sono condivisi fra mercati.

## Costi, tempi e incertezza

| Scenario | USA, differenza CAGR / MaxDD | Europa | TR |
|---|---:|---:|---:|
| 15 pb, prima apertura della settimana | +0,04 / 0,00 | −2,49 / 0,00 | −6,42 / −0,07 |
| 30 pb, prima apertura della settimana | −0,42 / 0,00 | −2,82 / 0,00 | −7,28 / −0,87 |
| 15 pb, un’apertura aggiuntiva di ritardo | +2,32 / 0,00 | −2,49 / 0,00 | −4,38 / −0,07 |
| 30 pb e un’apertura aggiuntiva di ritardo | +1,84 / 0,00 | −2,88 / 0,00 | −5,38 / −2,17 |

Differenze ML meno U75, in punti percentuali; per il drawdown un valore positivo indica un minimo meno profondo. Sui 58 mesi completi il bootstrap a blocchi di sei mesi dà intervalli descrittivi del differenziale di CAGR di [−4,99; +4,47] punti USA, [−5,29; +0,25] Europa e [−18,47; +0,17] TR. Gli intervalli includono zero e lasciano incerta l’entità del costo futuro del timing. Le date del confronto sui mesi completi differiscono dalla finestra fino al 13 novembre.

## Dati e riproduzione

La fonte è il conto giornaliero U75 verificato da U86. Il segnale della prima apertura locale di ogni settimana impiega solo prezzi delle settimane precedenti. Il primo fit usa 98 settimane mature per ciascun mercato. Sono archiviate 254 previsioni settimanali per conto. Il taglio al 15 giugno 2023 riproduce 76 previsioni per conto e tutti gli ordini e i NAV del prefisso, per tutti gli scenari.

[Protocollo e criterio di valutazione](PROTOCOLLO.md) · [Codice](studio.py) · [Risultati per finestra e scenario](SINTESI.csv) · [Intervalli sui mesi completi](INTERVALLI.csv) · [Controlli](AUDIT.csv) · [Previsioni e bersagli](PREVISIONI.csv.gz) · [Operazioni](ORDINI.csv.gz) · [NAV ed esposizioni](NAV.csv.gz)

Dalla radice del repository:

```bash
python research/perseo_20261124/u87_settimanale_ml/studio.py
```
