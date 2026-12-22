# ET201 · Quanto si può comprimere la graduatoria?

**Su TR si può presentare una riga per gruppo e lasciare accessibili tutti i codici.** Fra i classificati ORIG la riduzione media mensile è del 41,03%. Una selezione obbligatoria di un solo codice per gruppo migliora il rapporto fra correlazione media e deviazione standard. Peggiora però il rendimento relativo dei primi dieci. Nessuna delle due regole supera entrambe le condizioni di segnale del [piano](PIANO.md).

## Regola mensile

Alle 34 prime aperture mensili da gennaio 2024 a ottobre 2026 si riparte da tutti i candidati ORIG dell’area. Si usano le ultime 127 chiusure rettificate fino alla vigilia. Un log-rendimento richiede due chiusure consecutive osservate. Il primo codice ancora libero nella classifica diventa capogruppo. Raccoglie i codici liberi con almeno 110 rendimenti comuni sui 126 disponibili e correlazione di Pearson almeno 0,95 con lui. Nessuna concatenazione. Una correlazione elevata con il capogruppo non garantisce esposizioni o rischi equivalenti fra tutti i componenti.

I gruppi sono comuni ai 90 panieri della stessa area e vengono intersecati con ciascun paniere. A conserva tutto. H tiene il primo presente per posizione ORIG. M tiene il mediano fra i presenti, preferendo il migliore dei due centrali quando il numero è pari. I codici fuori classifica restano intatti. Un rientro è un codice classificato in due mesi consecutivi, escluso nel primo e riammesso nel secondo. Si contano gli episodi, con possibili ripetizioni dello stesso codice.

## Risultati del segnale sul catalogo TR

| Misura | A | H | M |
|---|---:|---:|---:|
| Classificati medi | 1.552,2 | 914,3 | 914,3 |
| Gruppi distinti fra i primi dieci | 6,88 | 10 | 10 |
| Rientri in 33 transizioni | 0 | 2.821 | 3.326 |
| Copertura media degli esiti | 93,34% | 89,27% | 89,26% |
| Correlazione media dei ranghi (IC) | 0,12131 | 0,12175 | 0,12385 |
| IC medio / deviazione standard | 0,33190 | 0,35143 | 0,35333 |
| Primi dieci meno mediana di A, 20 sedute | +1,762% | +0,936% | +1,174% |
| Ricambio mensile dei primi dieci | 75,15% | 78,79% | 78,18% |
| Mesi in cui si esclude il migliore osservabile | 0 | 10 | 12 |

Il numero di gruppi varia da 710 a 1.122. Comprendendo anche i codici fuori classifica rimangono in media 1.210 su 1.848. La compressione del catalogo intero è quindi circa il 34,5%. Il gruppo più grande arriva a 159 codici. Le righe di uno stesso gruppo possono contenere informazione sulla concentrazione della graduatoria. Una vista espandibile potrebbe mostrare quanti dei primi dieci sono rappresentati, il rango di ciascuno e le alternative disponibili, lasciando intatte le decisioni. Questo uso a fini di lettura non è stato testato come nuova regola di investimento.

L’IC è la correlazione di Spearman fra preferenza ORIG e rendimento D2 da apertura ad apertura dopo 20 sedute, limitata ai codici ammessi con entrambe le aperture osservate. I primi dieci sono scelti prima della verifica della copertura e senza ripescaggio. La mediana di riferimento comprende tutti i codici classificati valutabili di A. Il ricambio conta i nuovi codici rispetto ai dieci del mese precedente. Il migliore perso è il singolo codice con rendimento massimo fra quelli osservabili di A, a parità prevale il rango ORIG. Un altro codice del gruppo può restare disponibile. L’unità qui è il codice, mentre ET200 misurava la famiglia. Il segnale va confrontato con i risultati di conto separati.

## Confronti e limiti

H e M superano rispettivamente 87 e 88 dei 90 controlli casuali per rapporto IC medio su deviazione standard, solo 10 e 23 per differenziale dei primi dieci. Ogni controllo esclude a ogni mese lo stesso numero di codici classificati, estratti uniformemente senza ripetizioni, seme 20261227. Questi controlli sul segnale sono distinti dai 90 panieri economici.

Le differenze H−A e M−A del rapporto segnale/rumore sono +0,0195 e +0,0214, con intervalli puntuali al 95% da −0,0123 a +0,0589 e da −0,0114 a +0,0636. Per i primi dieci gli scarti sono −0,825 e −0,588 punti percentuali con intervalli da −1,853 a +0,028 e da −1,897 a +0,489. Si usano 12.000 calendari comuni a blocchi circolari di sei mesi, seme 20261233. Ogni campione ricalcola il rapporto e la mediana dei controlli. Il ricambio ricampiona le transizioni osservate per data di arrivo. Il campione è già studiato e gli esiti a 20 sedute possono sovrapporsi.

Il differenziale dei primi dieci su TR migliora nel 2024, peggiora nel 2025 e nel 2026. Nei dieci mesi del 2026 A ha in media 5,9 gruppi nei primi dieci e un differenziale di +4,00%, H +1,61% e M +1,47%. In EU si passa da 149 a 79 classificati medi e in USA da 74 a 47. In entrambe le aree il rapporto segnale/rumore e il differenziale dei primi dieci scendono con entrambe le regole.

## Verifica e replica

Da lab eseguire `python et201/riduzione.py`. Le maschere sono prodotte prima della lettura degli esiti. Per ogni area, la prima data, la diciottesima e l’ultima sono ricostruite sui prefissi tramite covarianze centrate dirette, verificando tutte le assegnazioni di gruppo, il catalogo e un paniere per fascia. La causalità è condizionata alla graduatoria ORIG fornita, alle serie rettificate e alla composizione ricostruita a posteriori.

[Codice](riduzione.py) · [Gruppi mensili](out/riduzione.csv) · [Medie](out/rumore.csv) · [Per anno](out/rumore_anni.csv) · [Intervalli](out/rumore_blocchi.csv)
