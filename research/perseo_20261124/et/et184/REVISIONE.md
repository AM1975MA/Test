# Perseo ET184 · Verbale indipendente

**INCONCLUSIVO** il primato statistico. **RESPINTO** il passaggio della prova di rischio. Nessun nuovo **CANDIDATO**. UNICA resta il riferimento, E14 la candidata precedente. Nessun rilascio, pubblicazione o ordine autorizzato.

## Scelte congelate e verifica

Ricalcolo da `train.npy` e `valid.npy` secondo `et184/PIANO.md`. Coincidono **14/14 scelte** tra 190 ricette, incluse nove annuali ai tagli di novembre 2023–25, 2.280 punteggi e 36 riscontri annuali. CAGR mediano in valuta locale dopo attriti D2, prima delle imposte. Scarti in punti percentuali (pp). Valori ricalcolati salvo indicazione diversa.

| Criterio congelato | Scelta | Punteggio in selezione | CAGR sui 270 | CAGR sui 90 TR |
|---|---|---:|---:|---:|
| Stabilità sui 630 | V | 22,015% | 22,480% | 28,818% |
| CAGR sui 630 | S10 | 28,134% | 27,477% | 30,685% |
| Stabilità sui 420 USA/EU | E0244_00000 | 21,159% | 27,536% | 30,167% |
| Stabilità sui 210 TR | E0344_10000 | 39,211% | 25,864% | 28,652% |
| Stabilità con vincolo P90 | F7 | 18,976% | 20,970% | 25,166% |
| Riferimento | UNICA | — | 20,930% | 25,370% |

Stabilità misurata dalla mediana delle 47 mediane mobili a 12 mesi. Finestre adiacenti condividono 11 mesi. Spareggi per P10 delle finestre, CAGR mediano e codice. Repliche 1–70 e 71–100 disgiunte per taglia, taglie annidate 40/60/80%, 90 conti per area in verifica. Esclusi i tre cataloghi interi. Stessi 58 mesi dal 03/01/2022 al 02/11/2026, TR incluso nei 270. Il registro ET182 riporta 139 ISIN comuni a EU e TR.

## Matrice delle condizioni

| Condizione | Valore | Soglia | Esito ed evidenza |
|---|---|---|---|
| Integrità del conto | 684.000 CAGR da NAV e log mensili, errore massimo 7,8×10⁻¹⁶ in frazione | <10⁻¹², tolleranza di replica | Conforme su entrambe le matrici, anno di 365,2425 giorni |
| Filtro P90 in selezione | Solo F7 e UNICA ammessi, peggiore scarto F7 +0,932 pp | ≤+1 pp in 3 aree × 4 scenari | Superato da F7, `selezione.csv` |
| Massimo sui 270 | S00 **28,064%**, contro S10 +0,587 [−3,093, +4,268] pp | Limite inferiore simultaneo >0 contro 23/23, +1 pp di rilievo descrittivo | **INCONCLUSIVO**, 0/23. Contro UNICA +7,135 [−11,080, +25,350] pp |
| Massimo su TR | S11 **33,431%**, contro A11 +0,586 [−9,383, +10,555] pp | Stessa regola | **INCONCLUSIVO**, 0/23. Contro UNICA +8,061 [−28,215, +44,336] pp |
| Molteplicità | 0/276 differenze significative sui 270 e 0/276 su TR, nessuna degenere. Minimi p corretti 0,7803 e 0,9630 | Banda simultanea al 95% che escluda zero | **INCONCLUSIVO**. Tre intervalli semplici sui 270 escludono zero, nessuno regge la correzione |
| Perdita massima rispetto a UNICA | Rispettano il limite S00 39/270, S11 8/90 TR, F7 156/270 e 79/90 TR | Aggravamento ≤1 pp per ogni conto in base, cost, lag e joint | **RESPINTO**. Già in base, replica 71, S00 USA +4,694 pp e S11 TR +5,916 pp. Solo UNICA passa ovunque |

**Replica di `blocchi.py`.** Somme dirette dei log su nove blocchi circolari da sei mesi più quattro mesi del decimo, comuni a tutti. Su 4.000 repliche con seme 20261227, il massimo assoluto dei 552 contrasti centrati e studentizzati dà un valore critico di 4,794045. Scarto massimo da `coppie.csv` 1,34×10⁻¹³. Stessi primi tra 190, banda separata ±36,153 pp. I 3.780 MaxDD base verificati sui NAV giornalieri coincidono. Per gli stress ho usato i MaxDD registrati.

**Fragilità.** S00 contro S10 registra 20 vittorie, 227 pari e 23 sconfitte, mediana appaiata 0 pp. Cambiano 87 coppie, ma solo 83/17.460 piani sui titoli a peso positivo, in 10 mesi. S11 contro A11 su TR registra 50/0/40, mediana appaiata +0,291 pp e 1.285/7.020 piani discordanti in 51 mesi. Conteggio alla formazione, prima delle protezioni. Omettendo luglio 2022 a percorsi invariati, entrambi i margini si invertono (−0,128 e −0,282 pp).

**Previsione.** Ristima P/V trimestrale dal 2024 sui regressori archiviati. Maturazione alla seduta dopo la fine e prima del trimestre, ultimo esito escluso. Minimo 18 mesi contro 12 richiesti. Un terzo per area, poi pari peso per mese e piano nel mese. Anche la scelta USA/EU incorpora stime con TR. Su TR standard 3.767/3.870 casi valutabili, 80 senza stima e 23 senza esito lordo. Brier di P 0,25465 contro 0,25000 e MSE di V 0,002047 contro 0,002039 a zero.

**Fonte e limite.** AM1975MA/Test, revisione assegnata `638d5ce788328ff606ebaa0f20b549e06d51c74d`, `PIANO.md`, `SCELTE.md` ed estratti locali di protocollo e registro. SHA-256 di `scelte.json` conforme al sigillo. **BLOCCATO** il riscontro dell’anteriorità per assenza della storia Git e dei documenti di indirizzo originali. Replica nel percorso di calcolo integrale con `python -B tmp184/indipendente.py`.

**Prossimo controllo proposto.** Verificare disponibilità storica delle barre D2 ed eseguiti sotto stress. Per cambiare verdetto servono 23 limiti inferiori positivi e rispetto del rischio. La conferma futura V01 richiede nuove date, politica, potenza, durata e riesame prestabiliti. Lo storico riusato resta esplorativo.

## Riscontro del coordinatore dopo il verbale

La revisione indipendente è avvenuta in locale. Dal connettore GitHub ho verificato tre depositi distinti del 21 dicembre 2026. Gli orari qui sotto sono italiani.

- [Piano iniziale](https://github.com/AM1975MA/Test/commit/186662f717b2e3a05f136fdfc66b8b7abd0e4afb) alle 14:44:13.
- [Scelte sulle 630 composizioni](https://github.com/AM1975MA/Test/commit/638d5ce788328ff606ebaa0f20b549e06d51c74d) alle 14:46:42. Ho riletto e confrontato le scelte remote prima dell'avvio della simulazione ET184 sulle 270.
- [Primi esiti e disegno supplementare](https://github.com/AM1975MA/Test/commit/c2f897ccbd475b0a01c4f222b9db0ffc739bcf66) alle 14:52:08.

La sequenza documenta i depositi. I dati sottostanti erano già stati esaminati. Il riscontro di esecuzione è stato esteso a [4.914 conti sotto stress](out/contabilita_stress.csv) per UNICA, E14, S00, S11, R2 e R3 sui 270 e sui tre cataloghi interi, con prezzi, ticket, quantità e valore giornaliero ricostruiti a partire dagli ordini simulati. La prima verifica del prezzo di stop applicava anche a UNICA la distanza variabile del Freno. L'audit corretto applica il 5,5% fisso di UNICA e riproduce esattamente i prezzi registrati. Nessun cambiamento alle simulazioni. Resta aperto il riscontro della disponibilità dei dati di mercato nelle rispettive date.
