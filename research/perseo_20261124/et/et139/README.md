# ET139 A/B/C · La previsione comune tende al rialzo e non protegge dai ribassi

18 dicembre 2026 · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-18_ET139ABC_v1.md) · [Sintesi e anni](summary.csv) · [Bande](bands.csv) · [Conteggi](counts.csv)

**Non adottare la combinazione C.** TR mostra la criticità più evidente. A prevede sempre una maggioranza positiva. C assegna una probabilità di segno positivo sopra il 50% a tutti i 105 ribassi forti relativi. P ne riconosce 65 alla stessa soglia. Negli USA C è peggiore del segnale storico E in tutte le durate del bootstrap. Nessun vantaggio robusto dei tre moduli. La prova riguarda questa specifica stima.

## Campione e decisione

Piani di gennaio 2024–ottobre 2026 con dieci esiti R validi. USA USD, EU e Trade Republic EUR. Un rialzo o ribasso forte è uno scarto di almeno 5 punti percentuali dalla mediana mensile P01 fra aperture. Il segno è relativo. Stesso calendario ET138, stessa graduatoria, stessi dieci per data. Stime locali dal 2022 con finestre crescenti, ammettendo solo esiti conclusi prima del piano. Le osservazioni sono ETF-mese. Nessuna modifica degli altri layer, nessun portafoglio simulato o ordine.

## A · Direzione comune

A stima la quota positiva fra gli estremi con una regressione regolarizzata sui segnali medi P, N e O, ponderati per la probabilità di estremo congelata. F usa la frequenza storica maturata. Errore quadratico medio inferiore è preferibile. Le maggioranze escludono i pareggi e i mesi senza estremi.

| Mercato | Mesi con estremi | Errore A | Errore F | Errore 50% | Maggioranze corrette A | Previsioni negative A su mesi decisivi |
|---|---:|---:|---:|---:|---:|---:|
| USA | 32 | 0,09926 | 0,09684 | 0,09785 | 16/26 | 2 |
| EU | 31 | 0,15326 | 0,16447 | 0,16425 | 17/29 | 2 |
| TR | 32 | 0,16272 | 0,16353 | 0,16431 | 20/31 | 0 |

In TR la quota prevista resta tra 50,56% e 60,19%. Anche dire sempre rialzo dà 20 risposte corrette. In EU l’errore scende ma il modello identifica una sola delle 12 maggioranze negative. [Saldi per direzione](votes.csv)

## B · Differenze fra gli ETF

B apprende gli scarti dal gruppo con i soli mesi maturi. L’AUC misura quanto spesso assegna un punteggio maggiore al rialzo che al ribasso di una coppia nello stesso mese. Media a pari peso per mese misto, caso 50%. P è il segnale di ET131. Le ultime due colonne includono anche i neutri e usano i ranghi futuri di ET136.

| Mercato | Mesi misti | AUC B | AUC P | Spearman B sui dieci | Recupero dei primi due B |
|---|---:|---:|---:|---:|---:|
| USA | 23 | 38,29% | 56,99% | −0,113 | 15,15% |
| EU | 14 | 64,11% | 53,27% | −0,022 | 22,06% |
| TR | 16 | 54,70% | 66,03% | −0,030 | 25,00% |

L’unico miglioramento descrittivo di AUC è europeo. Nessun mercato raggiunge i 24 mesi misti previsti. In EU l’indizio fra estremi non si estende al rango dell’intera decina.

## C · Ricombinazione

C aggiunge gli scarti B ad A conservando la quota prevista. BF applica gli stessi scarti a F. Il Brier del segno è l’errore quadratico medio fra estremi, con mesi equiponderati. Più basso è meglio. E è la scelta L04 storica. Le ultime colonne contano singoli eventi alla soglia del 50%, senza mediare per mese.

| Mercato | C | A | BF | F | P | E | Rialzi riconosciuti C | Ribassi riconosciuti C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 0,25414 | 0,25142 | 0,25168 | 0,24900 | 0,24349 | 0,23904 | 55/96 | 19/71 |
| EU | 0,24777 | 0,23901 | 0,25862 | 0,25022 | 0,26391 | 0,25151 | 46/54 | 6/55 |
| TR | 0,24806 | 0,24841 | 0,24887 | 0,24923 | 0,24884 | 0,25166 | 133/138 | 0/105 |

**TR.** C indica appena 7 segni negativi su 320, cinque sono rialzi e due neutri. Il lieve vantaggio di Brier rispetto a P si concentra nel 2025 e si inverte nel 2024 e 2026. Controllo descrittivo successivo, aggregando anche coppie di mesi diversi l’AUC di C è 45,85% contro 57,02% di P. Il problema riguarda anche l’ordine fra mesi, quindi non basta presumere che spostare la soglia risolva il difetto. Nessuna soglia ottimizzata.

**Controllo su tutti i dieci.** A probabilità di estremo invariata, il Brier dei ribassi peggiora rispetto a P in USA (0,16176 contro 0,16058), EU (0,13990 contro 0,13821) e TR (0,24060 contro 0,23117). Quello dei rialzi peggiora in USA (0,22241 contro 0,21952), migliora in EU (0,13618 contro 0,13767) e TR (0,29449 contro 0,30372). C non soddisfa il criterio in nessun mercato.

## Verifiche e ripresa

Bande simultanee al 95% su 27 differenze orientate al miglioramento, 12.000 bootstrap sincronizzati a blocchi circolari di 3, 6 e 12 mesi. Nessun limite inferiore positivo. USA, differenza Brier E meno C −0,01510, inviluppo da −0,02849 a −0,00172. Storico riusato. Non è conferma su nuovi mesi.

Replica da research/perseo_20261124/et con `bash et139/replica.sh`. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0. Verifica input, frequenze ET138, ranghi ET136, confronto con minimi quadrati aumentati e ricerca dello spostamento tramite Brent per 1.740 stime. Nove CSV riprodotti con le stesse impronte. Verifica interna dello stesso autore.

[Protocollo](https://github.com/AM1975MA/Test/commit/a6c5ad06105fdf3eca5bd80ad28eae50eb607189) · [Previsioni](https://github.com/AM1975MA/Test/commit/07be4896f9db0deb353fc32959713577262c3c22) · [Misure](https://github.com/AM1975MA/Test/commit/137a81a987cc45b92593c6970f28ac640552fab1) · [Finestre e coefficienti](fit.csv) · [Mesi](monthly.csv)

**Proposta da valutare.** Prima di ricombinare, verificare se un segnale comune anticipa le maggioranze negative meglio di una previsione costante. Misurare separatamente il riconoscimento di entrambi i versi e tenere fisso P per l’ordine individuale. Nessuna promozione o riapertura di filoni sospesi.