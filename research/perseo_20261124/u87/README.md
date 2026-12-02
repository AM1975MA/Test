# Perseo U87 · Quando intervenire fra due rotazioni mensili

**Aggiornamento del 2 dicembre 2026.** Il replay degli ordini per singolo strumento ora copre tutti e tre i panieri dal 2 gennaio 2020 al 13 novembre 2026. Sono completati anche il confronto dei rientri a parità di uscita e la prova di adozione in base ai tre anni precedenti. [Rapporto conclusivo con ordini, affidabilità e grafico](../u87_esecuzione/RAPPORTO_STORIA.md)

**Manteniamo U75 come riferimento per la protezione comune. La riserva rivalutata ogni mese merita una verifica prospettica su Trade Republic.** Negli Stati Uniti la stessa regola cede troppo rendimento. In Europa il risultato dipende da quanto CAGR si è disposti a cedere per ridurre il drawdown. L’esame settimanale indiscriminato genera molti più interventi e su TR peggiora entrambe le misure.

## Stessi titoli, stesso segnale, due calendari

Il conto conserva le scelte U44 e il piano di protezione U75. Quando la gamba U44 è in perdita a 20 sedute e, sia a 5 sia a 20 sedute, perde terreno rispetto alla riserva, dimezziamo il peso obiettivo U44 rimasto. La riserva tattica compra l’ETF ampio del conto quando il suo rendimento locale a 20 sedute è positivo, altrimenti tiene cash. Per rientrare U44 deve essere in rialzo a 5 sedute e battere la riserva sullo stesso periodo. Si decide usando esclusivamente aperture precedenti all’ordine e si esegue alla prima apertura utile del calendario scelto. Fra i cambi di stato le quantità restano fisse. [Protocollo iniziale](PROTOCOLLO.md) · [Segnali osservati](SEGNALI.csv) · [Ordini](ORDINI.csv.gz)

**CAGR / massimo drawdown alle aperture**, dal 2 gennaio 2020 al 13 novembre 2026. Due rami del medesimo conto, entrambi con fluttuazione dei pesi di U75 e ordini compensati. Costo nominale di 15 pb per lato, due unità fisse sulla gamba aggregata U44 e una sull’indice; conto iniziale di 10.000, cash infruttifero, prima della fiscalità. La valuta dei conti Europa e TR è l’euro.

| Paniere | U75 | Riserva mensile | Riserva settimanale | Uscite mensili / settimanali |
|---|---:|---:|---:|---:|
| USA | 44,95% / −22,35% | 32,21% / −22,54% | 33,07% / −21,68% | 15 / 50 |
| Europa | 25,15% / −25,64% | 23,67% / −18,15% | 22,69% / −20,49% | 12 / 37 |
| TR | 28,53% / −21,55% | 28,73% / −17,19% | 22,76% / −25,57% | 13 / 51 |

Su TR la regola mensile migliora il rendimento fra le date di picco e minimo in **sette degli otto drawdown U75 superiori al 10%**. Alleggerire ha aiutato durante diversi ribassi; il costo della settimana si vede nei rialzi mancati, nelle commissioni e nelle settimane in cui sarebbe stato preferibile continuare a detenere gli ETF. Il segnale settimanale svantaggia il CAGR TR anche rispetto a quello mensile, di circa 6,01 punti sugli 82 mesi interi (intervallo marginale appaiato al 95% da −11,44 a −1,31 punti). Nel conto USA ci sono 12 episodi U75 oltre il 10% e il mensile attenua 7 discese, ma il costo per il resto del tempo è elevato. [Attribuzione giornaliera aggregata per segno](ATTRIBUZIONE.csv) · [Episodi disgiunti](EPISODI_DRAWDOWN.csv) · [Intervalli sui CAGR](INTERVALLI.csv)

![Drawdown dei tre panieri con controllo mensile e settimanale](DRAWDOWN.png)

## Quanto è robusto il vantaggio su TR?

| Riserva mensile meno U75 sul conto aggregato TR | Δ CAGR | Riduzione MaxDD |
|---|---:|---:|
| Intero, 15 pb | +0,21 punti | +4,37 punti |
| Intero, 30 pb e ticket raddoppiati | +0,46 punti | +3,14 punti |
| Intero, 15 pb e un’apertura di ritardo nel nuovo segnale | −1,04 punti | +4,89 punti |
| Intero, 30 pb e un’apertura di ritardo | −0,83 punti | +2,93 punti |
| Dal 2024, 15 pb | +3,15 punti | +4,74 punti |

Prima del 2024, la stessa regola TR aveva ceduto 1,35 punti di CAGR per recuperare 4,37 punti di drawdown. La riduzione della perdita massima è più stabile dell’incremento di rendimento composto. Sui soli 82 mesi interi l’intervallo appaiato della differenza di CAGR è da −5,29 a +5,28 punti. Per il MaxDD una diagnostica successiva conserva la sequenza di rendimenti giornalieri all’interno dei blocchi mensili di sei mesi e ricostruisce i picchi dopo ogni raccordo. L’intervallo descrittivo TR va da +0,08 a +12,82 punti. Sono intervalli marginali su dati già esaminati. In Europa il mensile cede 1,48 punti di CAGR e recupera 7,49 punti di MaxDD nell’intero periodo; dal 2024 migliora rispettivamente di 0,23 e 9,77 punti. [Finestre, costi e ritardi](SINTESI.csv) · [Incertezza sul drawdown](INTERVALLI_DRAWDOWN.csv)

### Rientro settimanale dopo un’uscita mensile

Dopo il primo esperimento abbiamo circoscritto l’alleggerimento mensile alle coppie in cui nessuna delle due esposizioni è confermata dalla Top10 locale. Sul conto USA la condizione congiunta di assenza e debolezza non genera uscite. In Europa si aprono tre protezioni: controllare il recupero ogni settimana alza il CAGR dal 23,00% al 24,08%, ma U75 raggiunge il 25,15% con lo stesso MaxDD. Su TR la rivalutazione mensile con conferma ottiene 29,00% / −20,74%, l’anticipo settimanale 28,54% / −21,14%. Nel secondo caso chiudere una difesa in anticipo ha anche permesso due ulteriori aperture mensili di difesa. Sul periodo dal 2024 l’anticipo TR ha favorito il CAGR a prezzo di un peggior drawdown rispetto alla sola conferma mensile. [Protocollo successivo](PROTOCOLLO_CONFERMA.md) · [Finestre e stress](SINTESI_CONFERMA.csv) · [Calendario dei cambi](CAMBI_CONFERMA.csv) · [Intervalli](INTERVALLI_CONFERMA.csv)

### Altre famiglie valutate

- **Machine learning settimanale.** Dal 2022, a parità di uscite, il rientro appreso ha aggiunto 2,80 punti di CAGR USA, 1,90 Europa e 3,04 TR rispetto all’attesa fissa di due settimane. L’intera strategia contro U75 ha invece prodotto +0,04, −2,49 e −6,42 punti. In tutti e tre i panieri ha tenuto piena esposizione durante l’intera discesa che ha generato il MaxDD U75 della finestra. [Confronti e previsioni](../u87_settimanale_ml/README.md)
- **Dimensionamento settimanale per volatilità.** Il budget del 15% annuo riduce i tre drawdown nominali. Sul periodo integrale servono 5,38 punti di CAGR per recuperare un punto di MaxDD negli USA, 0,85 in Europa e 16,26 su TR. Su TR un controllo mensile a esposizione media simile ha un CAGR maggiore e un drawdown meno profondo. La letteratura suggerisce di distinguere gli stati di volatilità estrema e documenta gli ostacoli a trasferire nel conto reale i miglioramenti stimati a posteriori. [Risultati Perseo](../u87_rischio/README.md) · [Bongaerts, Kang e van Dijk](https://doi.org/10.1080/0015198X.2020.1790853) · [Cederburg et al.](https://doi.org/10.1016/j.jfineco.2020.04.015)
- **Allerta anticipata dalle opzioni.** Il rapporto VIX/VIX3M, usato solo per prevedere lo stress, ha suggerito un taglio del 25% in 14 settimane su 359, concentrate in cinque episodi condivisi. Il MaxDD migliora di 1,59 punti USA, 0,98 Europa e 0,00 TR. I CAGR perdono rispettivamente 0,77, 0,11 e 0,47 punti. [Stati Cboe e confronto con volatilità realizzata](../u87_allerta/README.md) · [Definizione delle scadenze Cboe](https://www.cboe.com/tradable_products/vix/term_structure)
- **Scelta del secondo ETF.** Il confronto separa una sostituzione di titolo da una variazione della quota investita. Il controllo Faber e la regressione ridge sono stati valutati su 58 mesi; per i primi 54 sono stati verificati anche gli stop e i rientri del motore originale. Il filtro costi, il perimetro dei candidati e la disponibilità degli strumenti determinano quali ordini vengono realmente modificati. [Conto mensile e controllo nativo](../u87_selezione/README.md)

## Riscontro sulle posizioni reali della simulazione

Nei quattro mesi e mezzo dal 1º luglio al 13 novembre 2026 il replay per singolo ETF TR ricostruisce tutti i 38 ordini e il patrimonio U75. La variante mensile chiude a **+1,01% di rendimento e −10,72% di MaxDD** con 39 ordini, contro **−0,62% e −12,91%** del riferimento. A parità di filtro di conferma mensile il rientro anticipato del 12 ottobre costa 1,79 punti di rendimento cumulato e peggiora il drawdown di 1,57 punti rispetto all’attesa della rotazione. [Rendimenti, aperture e ordini per ISIN](../u87_esecuzione/README.md)

## Riprodurre il conto e le verifiche

Dalla radice del ramo di ricerca usare Python 3 con pandas e NumPy; matplotlib genera la figura. Per le altre famiglie occorrono le dipendenze descritte nei rispettivi rapporti. Le fonti di questo conto sono `u86/results/BASE_RISERVA.csv.gz`, `u86/results/BASE_U75.csv.gz`, `u75/SEGNALI.csv`, `u73/confronto_completo/MESI.csv` e il simulatore di U75. I rapporti nativi dettagliano gli archivi di prezzi, scelte e ordini usati nei relativi confronti. Nessun ticker entra nel nuovo segnale. La replica integrale a due costi riproduce U75 prima di qualsiasi confronto e la storia troncata al 15 giugno 2023 riproduce NAV e ordini antecedenti al taglio. I MaxDD utilizzano le aperture giornaliere e possono sottostimare le perdite infragiornaliere.

```bash
python research/perseo_20261124/u87/riserva.py
python research/perseo_20261124/u87/conferma_locale.py
python research/perseo_20261124/u87/drawdown.py
python research/perseo_20261124/u87/grafico.py
```
