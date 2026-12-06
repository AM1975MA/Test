# Perseo U107 · Ottimizzazione del CAGR netto

**Rettifica del confronto, 6 dicembre 2026.** La «migliore base attiva» di questo test si riferisce ai soli portafogli del primo decile. Sul medesimo periodo il controllo nativo Perseo sui panieri geografici raggiunge 20,39% negli USA, 8,04% in Europa e 18,43% su Trade Republic. La candidata europea U94 arriva al 14,33%. Per valutare il CAGR del progetto si confrontano anche questi conti e le curve storiche U90 e ETF Trader V2. [Confronto ricostruito sulle stesse date](../confronto_storico_20261206/README.md)

Negli USA U107 con una soglia di sostituzione legata alle commissioni raggiunge l’11,87% annuo contro il 10,74% di U100. Il drawdown massimo passa dal −33,77% al −32,58%. In Europa e su Trade Republic i riferimenti attivi precedenti rimangono superiori. Sui tre panieri il riferimento passivo supera il miglior risultato attivo qui confrontato.

## Stesso periodo, stesso capitale

Il confronto copre 82 intervalli mensili chiusi dal 2 gennaio 2020 al 2 novembre 2026. Per ciascun paniere il riferimento attivo è stato fissato prima di U107 fra le versioni recenti già esaminate. La prima variante modifica l’obiettivo di addestramento. La seconda usa in più una soglia per sostituire un ETF. La terza applica la stima economica soltanto alle sostituzioni proposte dal ranking precedente. I pesi-obiettivo sono sempre 1/K nel decile selezionato.

| Paniere | Riferimento attivo | CAGR del riferimento | Nuovo obiettivo | Nuovo obiettivo con soglia | Filtro sulle sostituzioni del riferimento | Riferimento passivo |
|---|---|---:|---:|---:|---:|---:|
| USA | U100 | 10,74% | 9,96% | **11,87%** | 9,89% | SPY 14,86% |
| Europa | U106 a cinque anni | **6,08%** | 4,58% | 2,60% | 5,27% | EXSA.DE 9,39% |
| Trade Republic | U104 | **9,00%** | 5,89% | 6,65% | 7,98% | IE00B5BMR087 14,68% |

I riferimenti passivi sono gli strumenti già presenti come benchmark nei tre universi. Per Trade Republic il riferimento è un ETF S&P 500 in euro, con esposizione diversa dall’ampio paniere multi-asset. Per tutti si usano le stesse barre del progetto, apertura iniziale, valorizzazioni, data finale e commissioni sulle transazioni. Si tratta di rendimenti netti delle commissioni del simulatore, prima di imposte personali.

## Rischio, rotazione e stabilità

| Paniere | Drawdown riferimento attivo → U107 con soglia | Commissioni annue U107 senza → con soglia | Miglior anno U107 con soglia | CAGR senza tale anno, riferimento → U107 con soglia |
|---|---:|---:|---:|---:|
| USA | −33,77% → −32,58% | 2,11% → 0,75% | 2020 | 8,89% → 9,30% |
| Europa | −26,06% → −31,63% | 2,47% → 1,05% | 2021 | 3,86% → 0,44% |
| Trade Republic | −24,57% → −23,87% | 2,55% → 1,46% | 2025 | 7,34% → 4,55% |

Il drawdown include le valorizzazioni a chiusura e alle aperture di rotazione. Le commissioni annue sono la somma delle commissioni giornaliere espresse in frazione del patrimonio del giorno e annualizzate. Il turnover mensile comprende sia vendite sia acquisti. Negli USA passa dal 117% al 42% del capitale introducendo la soglia su U107. In Europa il risparmio di commissioni viene più che compensato dalle posizioni effettivamente detenute.

Negli USA U107 con soglia resta sopra U100 in tutte e sette le esclusioni annuali. Il margine di CAGR va da +0,05 punti senza il 2024 a +1,84 senza il 2026. Nel 2024–2026 il CAGR è 20,38% contro 18,17% di U100. Sull’intero periodo la differenza è +1,14 punti e l’intervallo descrittivo al 95% va da −3,80 a +5,81 punti. Le esclusioni misurano la concentrazione del risultato. I modelli conservano lo storico a loro disposizione al momento di ogni decisione. L’intervallo usa 10.000 ricampionamenti appaiati per blocchi di tre mesi. Questi anni sono già stati usati per sviluppare versioni precedenti del progetto.

## Dove si perde rendimento rispetto al passivo

La classificazione dei mesi per segno del rendimento del benchmark è effettuata a consuntivo. La tabella riporta rendimenti netti medi mensili.

| Paniere e regola attiva | Mesi con riferimento in rialzo o invariato | Attivo / passivo in tali mesi | Mesi in ribasso | Attivo / passivo in tali mesi |
|---|---:|---:|---:|---:|
| USA, U107 con soglia | 55 | +3,33% / +3,91% | 27 | −3,57% / −4,06% |
| Europa, U106 a cinque anni | 51 | +3,03% / +3,44% | 31 | −3,42% / −3,41% |
| Trade Republic, U104 | 52 | +2,43% / +3,83% | 30 | −2,03% / −3,21% |

## Come viene addestrato U107

Per ogni ETF la nuova etichetta è il contributo alla crescita logaritmica di una posizione equiponderata, usando come punto di partenza il rendimento medio dei candidati con rendimento osservabile nel mese. Questo impiega l’ampiezza economica di guadagni e perdite e tiene conto della dimensione della posizione. È una stima marginale su un portafoglio di riferimento. Il CAGR finale si calcola sul portafoglio realmente simulato. Il calcolo dell’etichetta interessa solo i mesi già chiusi prima della decisione e non interviene sulla formazione del paniere.

Il selettore con soglia attribuisce un bonus di 0,003 al punteggio economico dei ticker già selezionati con apertura osservata al precedente ordine. Approssima una vendita e un acquisto allo 0,15% per lato. Le commissioni effettive sono addebitate una sola volta dal conto. La prova aggiuntiva conserva le posizioni comuni del ranking di riferimento e decide solo fra i nuovi proposti e i precedenti candidati a uscire. Quest’ultima ipotesi è stata formulata dopo la prima prova. I risultati di tutte le combinazioni, comprese le sfavorevoli, sono disponibili nelle tabelle complete.

La ricostruzione delle barre U92 verifica le quattro impronte SHA-256 dei dati originali. Sono stati riconciliati 984 rendimenti mensili netti storici di U100, U103, U104 e U106 a cinque anni. Una ripetizione su barre fisicamente troncate al 30 giugno 2025 riproduce i punteggi e le selezioni fino al taglio. Il logaritmo composto dei tratti giornalieri corrisponde al rendimento apertura-apertura per ciascun modello e mese. Nelle statistiche senza un anno i rendimenti vengono concatenati sui soli giorni inclusi.

[Protocollo](protocollo.md) · [Sintesi e drawdown](risultati/sintesi.csv) · [Rendimenti per anno](risultati/annuali.csv) · [Senza ciascun anno](risultati/esclusioni.csv) · [Intervalli](risultati/incertezza.csv) · [Benchmark](risultati/benchmark.csv) · [Mesi in rialzo e in ribasso](risultati/mesi_rialzo_ribasso.csv)

## Riproduzione

Dalla radice del progetto, con le barre U92 in CACHE e una directory temporanea WORK:

```bash
P=research/perseo_20261124/u107
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in USA EU TR
do
  python "$P/crescita.py" "$m" "$CACHE" "$WORK" "$P/risultati"
  python "$P/conferma.py" "$m" "$CACHE" "$WORK" "$P/risultati"
done
python "$P/sintesi.py" "$WORK" "$P/risultati"
python "$P/benchmark.py" "$CACHE" "$WORK" "$P/risultati"
```
