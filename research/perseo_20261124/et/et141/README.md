# ET141 · Quanto aggiunge ogni indicatore alla previsione della maggioranza?

18 dicembre 2026 · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-18_ET141_v1.md) · [Misure complete](summary.csv) · [Mesi cambiati](switches.csv) · [Bande](bands.csv)

**Nessuna aggiunta supera i criteri di robustezza.** La distanza di Wasserstein migliora i tre mercati quando la velocità è assente. Inserita nel modello completo ET140B, non aumenta in alcun mercato il numero di maggioranze negative individuate. Gli altri layer, i nomi e le posizioni dei dieci ETF di R restano invariati.

## Contributi singoli in punti percentuali

Gennaio 2024–ottobre 2026. Si prevede quale segno prevarrà fra gli ETF dei dieci che si discostano di almeno 5 punti percentuali dalla mediana mensile P01 fra aperture. È una maggioranza relativa, non la direzione assoluta di mercato. Esclusi pareggi e mesi incompleti. USA 18 maggioranze positive e 8 negative, EU 17 e 12, Trade Republic 20 e 11. La BA è la media fra le percentuali di maggioranze positive e negative riconosciute. Una previsione costante vale 50%.

H contiene le variabili ET140B tranne la velocità, per isolarne l’effetto. B è ET140B completo. Ogni riga aggiunge un solo indicatore. Le prime tre colonne misurano il guadagno su H, le ultime tre su B. Le cifre arrotondate possono differire di un centesimo dalle differenze calcolate a mano.

| Indicatore | H USA | H EU | H TR | B USA | B EU | B TR |
|---|---:|---:|---:|---:|---:|---:|
| BA di partenza | 52,78% | 43,87% | 43,18% | 55,56% | 48,04% | 43,18% |
| Velocità | +2,78 | +4,17 | 0,00 | inclusa | inclusa | inclusa |
| Accelerazione | −3,47 | +2,94 | 0,00 | 0,00 | −4,17 | 0,00 |
| Variazione della dispersione | +3,47 | +2,94 | +7,05 | +2,78 | 0,00 | −2,05 |
| Asimmetria | −6,25 | +1,72 | −5,00 | −2,78 | −2,45 | 0,00 |
| Concentrazione HHI | −9,03 | 0,00 | −4,55 | −2,78 | −4,17 | 0,00 |
| Wasserstein-1 | +4,86 | +10,05 | +12,05 | −4,17 | +2,94 | +2,95 |
| Correlazione media | −9,03 | −4,17 | −4,55 | +6,94 | −8,33 | −9,09 |

**Velocità e accelerazione.** La velocità su M da sola riproduce il 74,31% USA di ET140 (37,50% di partenza). Su H aggiunge solo 2,78 punti. L’accelerazione non migliora la BA in alcun mercato su B. L’incremento dipende dalle informazioni già disponibili.

**Dispersione, asimmetria e concentrazione.** La variazione della dispersione porta B USA al 58,33% e riduce il Brier di 0,0020. Asimmetria e concentrazione non migliorano la BA su B. Sono statistiche della distribuzione dei logit dei dieci, non dei rendimenti futuri.

**Correlazione.** Negli USA su B la BA sale al 62,50%, ma l’AUC scende di 0,0694 e il Brier peggiora di 0,0153. Cambiano quattro decisioni, due migliorano e due peggiorano. La BA dà maggiore peso ai pochi mesi negativi. Nessun vantaggio coerente nei tre mercati.

## Wasserstein e riconoscimento delle maggioranze negative

W1 è la media delle dieci distanze assolute fra i punteggi logit P ordinati nei due piani consecutivi. Misura l’entità del cambiamento, senza indicarne la direzione. La composizione dei dieci può cambiare.

| Mercato | BA H + W1 | BA B + W1 | Positive B → B + W1 | Negative B → B + W1 |
|---|---:|---:|---:|---:|
| USA | 57,64% | 51,39% | 11 → 14 su 18 | 4 → 2 su 8 |
| EU | 53,92% | 50,98% | 5 → 6 su 17 | 8 → 8 su 12 |
| TR | 55,23% | 46,14% | 10 → 13 su 20 | 4 → 3 su 11 |

Il Brier scende con W1 nei tre mercati su entrambe le basi. Tuttavia su H + W1 vale 0,258, 0,272 e 0,267, peggio di 0,250 assegnando sempre 50%. In TR l’incremento di 12,05 punti su H corrisponde a cinque correzioni e un errore introdotto. La banda simultanea a blocchi di tre mesi va da −23,95 a +48,10 punti. Con sole 11 maggioranze negative un singolo riconoscimento cambia la BA di 4,55 punti.

**[Diagnosi esplorativa successiva](extra.csv).** Rispetto a B, sostituendo W1 con la sola ampiezza dello spostamento della media non ponderata, la BA europea sale al 61,03% (+12,99 punti). Con W1 fra distribuzioni centrate scende al 39,71%. In TR W1 centrata sale al 48,18%, ancora sotto il 50%. La quota di ticker sostituiti cambia la BA di +3,47 / −4,17 / 0,00 punti. Sono confronti separati, non una scomposizione additiva. Ipotesi da verificare su date nuove, senza promozione.

## Controlli e riproducibilità

Stima logistica bilanciata ET140 con soli mesi maturi dal 2022. I rendimenti semplici giornalieri per la correlazione terminano alla chiusura precedente al piano. Su 63 variazioni si richiedono 42 osservazioni comuni per coppia. Disponibili 7.828 correlazioni su 7.830, tutte quelle del periodo principale. Le sole coppie mancanti sono in EU il 2 ottobre 2023 e TR il 2 novembre 2022. [Variabili](features.csv) · [Previsioni](predictions.csv)

39 contrasti. Cinque non cambiano alcuna decisione e non hanno variabilità. Le bande simultanee al 95% degli altri 34 comprendono zero a tutte le durate. Bootstrap circolare sincronizzato su 34 mesi, blocchi di 3, 6 e 12 mesi, 12.000 estrazioni per durata. Una replica a 3 mesi priva di una classe è stata scartata. Storico già usato. Non è conferma indipendente.

Dal percorso research/perseo_20261124/et eseguire `bash et141/replica.sh`. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Ripristinare la copia privata autorizzata inputs/ETF/Perseo_Q_Ricerca_20261213.zip o impostare PERSEO_Q al percorso locale. SHA-256 471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424, correzioni ET126. Nessun prezzo grezzo nel deposito. Secondo calcolo di W1, asimmetria, correlazioni, regressioni, BA e AUC principali. Replica interna con sette CSV identici.

[Protocollo](https://github.com/AM1975MA/Test/commit/693aba40d057b4e657a30a271420446a89dbceb8) · [Blocco previsioni](https://github.com/AM1975MA/Test/commit/082b29a6aa989a7037e1fca3998f4ddbb7264e10) · [Misure e piano diagnostico](https://github.com/AM1975MA/Test/commit/34d262d223d419bb33c7b75a001cc8786f398b21)