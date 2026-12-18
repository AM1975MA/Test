# Perseo · ET136 e ET136B · Prevedere l’ordine fra i dieci di R

18 dicembre 2026 · [Rapporto](Perseo_ET136.html) · [243 sintesi](Perseo_ET136_risultati.csv) · [Protocollo ET136](../../../../docs/perseo/esperimenti/2026-12-18_ET136_v1.md) · [Protocollo ET136B](../../../../docs/perseo/esperimenti/2026-12-18_ET136B_v1.md)

**Chi precederà gli altri fra i dieci ETF di R?** La combinazione adattiva A non supera i criteri di ricerca. La correlazione media supera quella di R ma rimane sotto I nei tre panieri. Nessun vantaggio robusto su una permutazione casuale dei medesimi dieci. Mantenere R come riferimento dei nomi e I come confronto di ordine, senza promozioni. Restano invariati L01–06 e L08–15, inclusi segnali di rischio e direzione, rosa, titolari e conto. Nessuna modifica a UNICA, E14 o V01.

## Campione e misure

174 primi piani mensili da gennaio 2022 a ottobre 2026 per USA in USD, EU e Trade Republic (TR) in EUR. Un rappresentante P01 idoneo per famiglia. Dalle aperture successive archiviate sono stati ricostruiti i rendimenti e i ranghi futuri dentro i dieci di R. Confermati i flag di validità e di scostamento di almeno ±5 punti percentuali dalla mediana dei rendimenti validi P01 del paniere. Escluse quattro date prive di esito completo e tre con almeno un dato mancante fra i dieci. Nessuna parità di rendimento nelle 167 decine integre.

La misura principale parte da gennaio 2024. Ogni mese ha lo stesso peso nel suo paniere. La correlazione di Spearman confronta le dieci posizioni, la quota di recupero misura quanti dei due migliori futuri compaiono nei due posti previsti. Per un ordine uniforme casuale dei dieci le attese sono rispettivamente zero e 20%. La correlazione è distinta da NDCG@10 e T2, basate sulle soglie relative al paniere completo. I primi due posti servono alla misura, senza determinare quanti ETF detenere.

| Paniere | Mesi | Spearman R | Spearman I | Spearman A | A − U | Recupero R / I / A |
|---|---:|---:|---:|---:|---:|---:|
| USA | 33 | −0,05859 | +0,07622 | +0,00386 | −0,00955 | 20 / 16 / 11 su 66 |
| EU | 34 | −0,05062 | +0,00214 | −0,01141 | +0,00463 | 17 / 17 / 13 su 68 |
| TR | 32 | +0,01212 | +0,06515 | +0,03144 | 0 | 15 / 16 / 17 su 64 |

In TR, sui 28 mesi principali di ET135, A scende da 0,03144 a 0,01342. Sono utilizzabili quattro mesi aggiuntivi perché non serve la copertura di graduatorie esterne alla decina. In EU, escludendo dalla sola misura le due date successive al limite di conoscenza di UNICA, la correlazione di A passa da −0,01141 a +0,0045. La disponibilità originaria dei cataloghi e le rettifiche dei prezzi restano da certificare. Lo storico è già stato utilizzato.

## Metodi e fonti

R usa i primi venti ET90 e il prodotto intero dei ranghi ET90 e ORIG. I riordina per ORIG i dieci di R. Gli altri sei metodi sono nuovi in questa prova. Ogni segnale è trasformato in rango centrato nella decina. Ingressi congelati ET90, ORIG, volatilità relativa a 63 sedute, probabilità di estremo e probabilità condizionata del segno di ET130. Regressioni con penalità quadratica fissa 0,1. Aggiornamento trimestrale per mercato su scadenze strettamente anteriori al trimestre. Sotto sei mesi utili le regressioni locali ripiegano su R.

- **Q, P e T** stimano rispettivamente la posizione futura, il confronto fra due ETF a rischio simile e l’appartenenza ai primi due. S04, Poh e altri, *Building Cross-Sectional Systematic Strategies by Learning to Rank*, motiva il confronto tra stima puntuale e ordinamento su coppie. P ammette rapporto di volatilità entro 1,05 e probabilità di estremo entro un punto. Accuratezza media di P su tali coppie pari a 46,4%, 47,5% e 56,4% con 115, 296 e 165 confronti. Tra questi solo 14, 12 e 12 hanno esiti forti opposti. Le coppie dello stesso mese dipendono tra loro.
- **B** combina metà dei coefficienti di Q locali con metà della media degli altri due mercati quando tutti hanno sei mesi. S12, Poh e altri, *Transfer Ranking in Finance*, suggerisce il trasferimento in presenza di poche osservazioni. In TR B supera Q di circa 0,133 in correlazione. Senza i tre mesi più favorevoli il segno cambia.
- **U e A** combinano i sei ordinamenti precedenti. U usa pesi uniformi. A usa una media tra pesi uniformi e pesi proporzionali all’esponenziale negativo degli errori quadratici mensili cumulati, scontati di 0,9 per mese utile. L’adattamento si ispira a S06, Zhang e altri, *Forecasting Stock Returns with Model Uncertainty and Parameter Instability*, e S14, Borrageiro e altri, *Sequential asset ranking in nonstationary time series*. Le implementazioni sono adattamenti lineari. A non dimostra un vantaggio robusto su U.

## ET136B · Dove finiscono i due previsti

Dopo la misura si sono confrontati i due estremi interni contro il caso per tutti gli otto metodi. Negli USA R intercetta 20 vincitori ma anche 17 ultimi su 66 posizioni. A intercetta 11 vincitori e cinque ultimi. In EU A ne conta 13 e 14 su 68. In TR i conteggi sono 17 e 16 su 64. Nessuna banda simultanea del saldo tra quota alta e quota bassa esclude zero. Solo Q negli USA presenta a tutte le lunghezze una minore frequenza negli ultimi due e nelle code complessive, con appena sette vincitori interni. La riduzione dei perdenti può accompagnarsi a una riduzione dei vincitori.

La debolezza dell’ordine interno non dimostra che la selezione dei dieci sia priva di informazione. Prima di ulteriori ottimizzazioni, isolare quanto del risultato sul paniere derivi dalla composizione della decina e quanto dal suo ordine, confrontando gli stessi candidati con ordini casuali e con decine abbinate per rischio. Conservare nuove date per una verifica indipendente.

## Replica e controlli

Da `research/perseo_20261124/et` eseguire `bash et136/replica.sh` nel checkout completo del ramo di ricerca. Ambiente Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0. Ripristinare la copia privata autorizzata `inputs/ETF/Perseo_Q_Ricerca_20261213.zip` con SHA-256 `471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424`. Nessun prezzo grezzo in questa cartella.

- ET136 · [registrazione](https://github.com/AM1975MA/Test/commit/11ae304fb1a83eedca80b0e80c47bae66c342213) · [posizioni](https://github.com/AM1975MA/Test/commit/a0a925582c13e93ae0d7716b84ab4c01ff97f85e) · [misure](https://github.com/AM1975MA/Test/commit/dea868fc8ec6a63866fd3c140f597cb6f3cd2ea6) · [controprova](revisione.md). [Finestre e coefficienti](lock/fit.csv), [pesi](lock/weights.csv), [copertura](out/coverage.csv), [ranghi interni](out/realized.csv), [mesi](out/monthly.csv), [sintesi](out/summary.csv), [bande](out/bands.csv), [cambi](out/moves.csv), [ORIG esterno](out/orig.csv).
- ET136B · [registrazione](https://github.com/AM1975MA/Test/commit/e033abe7a2dc68c1c749ca36665411565de7659d) · [misure](https://github.com/AM1975MA/Test/commit/af25cf1022cb49573310712cc9d9b9c496734c4a) · [controprova](b/revisione.md). [Estremi](b/summary.csv), [mesi](b/monthly.csv), [posizioni](b/positions.csv), [bande](b/bands.csv).
- Riconciliate 334 righe mensili R e I di ET135. Verifica indipendente con scomposizione ai valori singolari su 240 vettori di stima, 60 aggiornamenti dei pesi e 1.740 osservazioni per metodo. Le due famiglie dei test comprendono rispettivamente 90 e 120 contrasti. Ciascuna usa 12.000 ricampionamenti sincronizzati su calendario con blocchi di 3, 6 e 12 mesi, bande simultanee al 95% e lacune preservate. Numeri arrotondati separatamente.
