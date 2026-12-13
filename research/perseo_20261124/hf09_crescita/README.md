# Perseo HF09 · Stabilità della crescita degli ETF

13 dicembre 2026 · [Esempio interattivo e 43 cambi simulati](Perseo_HF09.html) · [Dati e codice congelati](https://github.com/AM1975MA/Test/tree/bce2e9cefdf12f3ecd0f2a4a3cda5f52dae63c97/research/perseo_20261124/hf09_crescita) · [Replica](REPLICA.md)

**Manterrei UNICA invariata.** Gli ETF che hanno guadagnato con maggiore regolarità mostrano rendimenti futuri mediamente più alti nel confronto diretto fra i tre migliori e i tre peggiori. Avevano però già guadagnato molto di più. A rendimento passato simile, il vantaggio si riduce e cambia segno fra panieri. Aggiungere la nuova misura alla valutazione degli ETF quasi pari peggiora il conto in tutti e tre i mercati.

## Quale crescita premiamo

Una discesa regolare può avere una traiettoria stabile. Per prendere in considerazione solo la stabilità di una **crescita**, dividiamo 21 sedute in tre tratti e 63 sedute in nove tratti da sette. Misuriamo la quota di tratti in rialzo e quanto sono simili i loro incrementi. Usiamo la media dei punteggi sui due orizzonti.

A parità di +9% in 21 sedute, l’indicatore a 21 sedute vale 100 su 100 per tre incrementi percentuali uguali. Vale 11,1 per un solo rialzo e due periodi piatti. Se il saldo è negativo o nullo vale zero. La regolarità all’interno dei sette giorni resta misurata dagli indicatori di percorso di [HF08](../hf08_ranking/README.md).

Il punteggio è descrittivo. Per verificare se anticipa il futuro lo confrontiamo con gli esiti delle 21 sedute successive e con la decisione successiva di F7, che può cadere prima.

## 1. A parità di rendimento passato

| Confronto fra titoli con crescita più e meno stabile | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Tre migliori contro tre peggiori, differenza di rendimento già ottenuta a 63 sedute | +22,65 pp | +9,18 pp | +11,25 pp |
| Stesso confronto, rendimento nelle 21 sedute successive | +2,22 pp | +0,81 pp | +1,28 pp |
| **Rendimento futuro fra ETF con guadagni passati simili** | **−0,12 pp** | **+0,31 pp** | **+0,08 pp** |
| Frequenza di tre tratti futuri tutti positivi, differenza fra ETF simili | −11,84 pp | +3,81 pp | −1,02 pp |
| Coppie con esito valido / mesi | 100 / 29 | 171 / 40 | 185 / 31 |

Le prime due righe confrontano le terne in 40 mesi comuni ai tre conti, con ripartizione delle parità. Nessuno degli intervalli simultanei principali sulle terne esclude lo zero. Nella verifica successiva a guadagni simili richiediamo entrambi gli ETF positivi a 63 sedute e una differenza massima di due punti percentuali a entrambi gli orizzonti, 21 e 63. Prima facciamo la media tra le coppie della stessa data, poi fra le date. I campioni differiscono e uno stesso ETF può appartenere a più coppie. Queste differenze sono descrittive.

[Terne allineate](results/B_sintesi.csv) · [Intervalli](results/B_bande.csv) · [Coppie simili](results/B_appaiati.csv) · [Confronti per data](results/B_matched.csv.xz)

## 2. Quanto aggiunge alla previsione

Il controllo usa già posizione originale, rendimento passato a 21 e 63 sedute, volatilità e regolarità della traiettoria. Confrontiamo gli stessi esiti con e senza la nuova caratteristica. Il modello si aggiorna ogni trimestre solo con risultati già maturi. Una **riduzione positiva dell’errore** indica un miglioramento. Le prime tre righe hanno 57 mesi comuni. Le ultime due usano i 51 mesi comuni con piano F7 successivo e Top 10 completa.

| Riduzione relativa dell’errore | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Regolarità della crescita futura a 21 sedute | +0,20% | +0,02% | −0,29% |
| Probabilità di tre tratti positivi | −0,13% | +0,44% | −0,60% |
| Rendimento a 21 sedute | −0,08% | −0,21% | −0,26% |
| Probabilità di sorpasso fra vicini con punteggio simile | −0,58% | +0,08% | +0,05% |
| Differenza di rendimento fra gli stessi ETF | −1,56% | −0,44% | −2,02% |

Tutti i 18 intervalli principali sui singoli ETF e i 12 sui confronti fra vicini includono zero. L’errore sulla differenza di rendimento aumenta in tutti i panieri.

[Singoli ETF](results/errori_singoli.csv) · [Confronti fra ETF](results/errori_coppie.csv) · [Intervalli sui singoli](results/bande_singoli.csv) · [Intervalli sulle coppie](results/bande_coppie.csv)

### Quando la graduatoria è incerta

Fra le nove coppie consecutive del mese consideriamo le cinque con distacco entro la mediana. Un sorpasso avviene quando l’ETF subito dietro guadagna più dell’altro fino all’apertura del piano F7 successivo.

| Criterio favorevole al secondo ETF | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Crescita più stabile | 56/111 · 50,5% | 50/108 · 46,3% | 56/106 · 52,8% |
| Volatilità inferiore e percorso più stabile, avviso HF08 | 47/74 · 63,5% | 32/63 · 50,8% | 39/73 · 53,4% |
| Tutti e tre i criteri | 32/50 · 64,0% | 15/35 · 42,9% | 28/51 · 54,9% |

Negli USA il terzo criterio esclude 24 avvisi. Fra questi, 15 avrebbero individuato un sorpasso. Il passaggio dal 63,5% al 64,0% non dimostra un filtro migliore. In Europa la quota di successi diminuisce.

[Sorpassi](results/sorpassi.csv) · [Prime due posizioni e correlazione di rango](results/top2.csv)

## 3. Come cambia UNICA

Nella regola integrata ordiniamo i candidati nelle fasce di punteggio quasi pari di HF08. Usiamo la media dei tre percentili favorevoli di volatilità, stabilità del percorso e stabilità della crescita. Si può sostituire al massimo un titolare e si conserva il suo peso. La verifica alternativa di conferma consente solo il vicino subito dietro se tutti e tre i segnali sono favorevoli.

Il conto autonomo include anche le date senza interventi e le difese automatiche. Dal 3 gennaio 2022 al 2 novembre 2026, 58 mesi, al netto dei costi modellati e prima delle imposte. Tutti gli scarti del CAGR sono in punti percentuali (pp), con arrotondamento finale.

| Scelta | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| CAGR di UNICA | 50,30% | 24,36% | 42,65% |
| CAGR della variante HF08 con due segnali | 50,61% | 21,99% | 41,43% |
| **CAGR della variante con tre segnali** | **48,37%** | **19,20%** | **41,41%** |
| Scarto dei tre segnali su UNICA | −1,93 | −5,16 | −1,23 |
| Scarto dovuto all’aggiunta rispetto a HF08 | −2,25 | −2,79 | −0,02 |
| Cambi di piano rispetto a UNICA | 5 | 15 | 6 |
| Acquisti del sostituto nella seduta | 4 | 15 | 6 |
| Calo massimo, da UNICA alla variante integrata | 24,84% → 24,85% | 18,83% → 18,83% | 26,31% → 26,32% |
| Ordini | 418 → 416 | 261 → 265 | 403 → 402 |
| Scarto con maggiori costi e ritardo | −1,63 | −4,66 | −1,03 |

Soltanto 3, 6 e 1 decisioni cambiano rispetto a HF08. In Europa si perde la precedente riduzione del calo massimo. Rispetto a UNICA, in nessun mercato la regola integrata supera i requisiti economici. Anche la capacità di individuare i due migliori titoli effettivi scende rispetto alla precedente regola in tutti e tre i mercati.

| Altre prove, scarto del CAGR rispetto a UNICA | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Solo rendimento passato a 63 sedute | +4,13 | −2,39 | −0,73 |
| Solo stabilità della crescita | −1,76 | −4,60 | +0,99 |
| Tre segnali richiedendo 64 sedute complete sui due ETF | −1,93 | −5,20 | −1,14 |
| Conferma dell’avviso HF08 con il terzo criterio | +0,31 | −0,09 | +1,09 |
| Crescita su 12 tratti di 5 sedute | +5,94 | −3,49 | +0,96 |

Il +0,99 di Trade Republic della sola crescita diventa −0,34 senza la sostituzione del 3 maggio 2022. La conferma dell’avviso su TR lascia invariate entrambe le operazioni precedenti.

[Conto e stress](results/confronti.csv) · [Metriche](results/metriche.csv) · [Conto comune prima delle difese](results/utilita.csv) · [Criteri](results/criteri.csv) · [Omissioni](results/omissioni.csv.xz)

## 4. Perché esaminare il +5,94 USA con intervalli di cinque sedute

La variante USA ha sei cambi di piano e cinque acquisti del nuovo titolare. Quattro cambi coincidono con la scelta basata sul solo rendimento a 63 sedute. Il vantaggio resiste a ogni singola omissione, con minimo +2,24 pp togliendo il 2 ottobre 2026. Sottraendo i tre mesi più favorevoli, ottobre 2026, novembre 2024 e settembre 2026, il saldo logaritmico cumulato passa da +0,187 a −0,054. Il confronto annualizzato con UNICA ha un intervallo simultaneo che include zero.

Nella verifica esplorativa successiva, aggiungere l’indicatore a cinque sedute a un controllo che conosce anche il rendimento a 60 sedute e l’indicatore principale aumenta l’errore di previsione del rendimento USA dello 0,21%. Tutti i nove intervalli economici esplorativi comprendono zero. Il risultato USA resta un’ipotesi da controllare su nuove date.

[Dettaglio cambi](results/C_cambi.csv) · [Previsione](results/C_singoli.csv) · [Confronti di classifica](results/C_coppie.csv) · [Intervalli sui conti](results/C_conto.csv)

**Decisione di ricerca.** Nessun cambiamento a F7, UNICA o alle regole operative. L’avviso USA di HF08 rimane più semplice da seguire senza imporre la conferma della crescita stabile.

[Protocollo HF09](https://github.com/AM1975MA/Test/blob/56f79cde4836bdaef7bd3adc1090130f4180cd00/docs/perseo/esperimenti/HF09_20261213.md) · [Confronto successivo HF09B](https://github.com/AM1975MA/Test/blob/4bb558380c70901c4bc4c34c533b3f0723219b99/docs/perseo/esperimenti/HF09B_20261213.md) · [Approfondimento HF09C](https://github.com/AM1975MA/Test/blob/abc10d0df44613960b0dd014af963ea279d09a31/docs/perseo/esperimenti/HF09C_20261213.md)
