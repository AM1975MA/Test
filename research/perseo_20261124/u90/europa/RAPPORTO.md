# Perseo U90 dal 2020 e origine del divario europeo

**Cataloghi storici USA149, EU165 e TR1846.** Il progetto ha corretto la geografia dei panieri con U91. I rendimenti riportati qui si riferiscono alla composizione precedente. [Panieri attivi e verifica delle rotazioni](../../u91/README.md)

U90 è il riferimento di ricerca promosso sui tre panieri. I risultati riguardano il periodo dalla prima apertura del 2 gennaio 2020 all’apertura del 13 novembre 2026. Si parte con 10.000 unità di valuta locale. Il caso base usa 15 punti base per lato più una unità monetaria per ordine, prima delle imposte. Il massimo drawdown è misurato alle aperture.

| Paniere | Capitale finale | Rendimento cumulato | CAGR | MaxDD |
|---|---:|---:|---:|---:|
| USA | 143.101 USD | +1.331,01% | 47,35% | −22,70% |
| Europa | 45.380 EUR | +353,80% | 24,65% | −24,71% |
| Trade Republic | 67.262 EUR | +572,62% | 32,01% | −20,19% |

## Dove nasce la distanza

| CAGR | USA | Europa | TR |
|---|---:|---:|---:|
| U44, strategia di base | 44,95% | 25,34% | 24,85% |
| U75, con la protezione | 44,95% | 25,32% | 28,63% |
| U90, con i pesi momentum | 47,35% | 24,65% | 32,01% |

| Divario di CAGR in punti percentuali | Già presente in U44 | Effetto differenziale della protezione U75 | Effetto differenziale dei pesi U90 | Divario finale |
|---|---:|---:|---:|---:|
| USA meno Europa | +19,61 | +0,03 | +3,07 | +22,70 |
| TR meno Europa | −0,49 | +3,80 | +4,05 | +7,36 |

Le colonne sono differenze fra conti storici consecutivi sugli stessi intervalli. I valori esatti si sommano prima dell’arrotondamento. La componente U44 comprende insieme universo, selezione locale ed esecuzione del conto. Per distinguere l’effetto dell’universo da quello della graduatoria serve un confronto a parità di esposizioni e valuta.

**Europa rispetto agli USA.** L’86,4% del divario finale di CAGR esiste già con U44. Nel 2022 U44 USA fa +72,02% e U44 Europa −3,96%. Con U90 diventano +67,53% e −4,28%. Dai singoli ordini USA emergono tre contributi al log-rendimento del 2022: UNG +18,99 punti, TUR +16,04, USL +11,81. Sono esposizioni al gas naturale, alle azioni turche e al petrolio. Nello stesso anno gli strumenti peggiori per il conto europeo comprendono Nasdaq 100 (−7,01 punti), S&P 500 (−4,63) e retail europeo (−3,58). Le cifre misurano il contributo al conto con i pesi e le date effettive. [Contributi annuali per titolo](contributi_annuali.csv) · [Elenco prodotti e ticker USCF](https://secure.alpsinc.com/MarketingAPI/api/v1/Content/uscfinvestments/uscfinvestments-taxst-20251110.pdf) · [iShares MSCI Turkey ETF](https://www.ishares.com/us/products/239689/ishares-msci-t)

**Europa rispetto a Trade Republic.** In U44 l’Europa era avanti di 0,49 punti di CAGR. U75 ha destinato capitale alla riserva in 3 rotazioni europee contro 14 TR, su 83. Il suo contributo al CAGR è stato −0,03 punti in Europa e +3,78 su TR. Il solo mese con inizio il 1º settembre 2026 ha reso 5,63 punti in più con U75 rispetto a U44 su TR. I pesi momentum hanno poi sottratto 0,67 punti di CAGR all’Europa e aggiunto 3,38 punti a TR. La ponderazione è intervenuta in 51 rotazioni in Europa e 61 su TR. Nel 2025 il conto UE ha reso +10,01% e TR +38,33%. Sul conto TR VanEck Gold Miners e VanEck Junior Gold Miners hanno contribuito rispettivamente +10,41 e +8,28 punti di log-rendimento. Entrambe le classi, identificate per ISIN, erano fuori dal catalogo EU165 usato nel test.

**Costi, liquidità ed esposizioni disponibili.** La liquidità media alle aperture dopo quella iniziale era 8,25% in Europa, 9,09% su TR e 13,15% negli USA. Il contributo annuo diretto delle commissioni al log-rendimento è −3,96 punti in Europa, −4,78 su TR e −5,38 negli USA. L’Europa sosteneva il costo più basso e teneva la minore liquidità media. Il benchmark S&P 500 dei due conti in EUR rendeva il medesimo 14,79% annuo. “Europa” identifica il paniere di negoziazione EU165, che comprende anche azioni USA e settori globali tramite ETF. VanEck Semiconductor è stato il maggiore contributore sia sul conto Europa sia su TR, rispettivamente +10,84 e +10,44 punti di log-rendimento annuo. La copertura delle **altre** esposizioni vincenti è una pista concreta. La presenza di un ISIN in catalogo e la disponibilità storica di una replica equivalente sono verifiche distinte.

## Rendimenti annuali dai conti continui

| Anno | USA | Europa | TR |
|---|---:|---:|---:|
| 2020 | +18,74% | +5,27% | +3,91% |
| 2021 | +16,65% | +27,55% | +2,23% |
| 2022 | +67,53% | −4,28% | +0,99% |
| 2023 | +43,67% | +54,43% | +73,98% |
| 2024 | +69,25% | +27,41% | +40,08% |
| 2025 | +56,56% | +10,01% | +38,33% |
| 2026 fino al 13 novembre | +62,00% | +63,11% | +85,98% |

Ogni anno va dalla prima apertura alla prima apertura dell’anno seguente. Il 2026 termina alla data di valutazione comune. Le capitalizzazioni annuali si concatenano senza salti. I conti USA ed europei hanno valute diverse e si confrontano qui come simulazioni in valuta locale.

## Riproduzione e perimetro

Eseguire `python attribuzione.py` in un checkout del progetto con Python, pandas e NumPy. Il codice usa lo storico già pubblicato al commit `b445dd6bf9134c56304bf656d51388edd75bdbee`. Ricostruisce le quantità dagli ordini e il contante dai controvalori e dalle commissioni, poi verifica al centesimo le NAV di ogni seduta. La massima differenza effettiva è inferiore a 0,000001 unità monetarie. Il profitto lordo giornaliero per ETF è la variazione di valore fra aperture meno il controvalore netto scambiato nel giorno iniziale. Le commissioni sono una voce separata. Il fattore log(1+r)/r collega i contributi al log-rendimento totale. I punti di contributo così ottenuti si sommano in scala logaritmica. I differenziali U44/U75/U90 usano invece i CAGR aritmeticamente confrontabili.

La simulazione a due date del mese resta la proposta separata documentata prima di questa analisi. I risultati presentati qui sono interamente quelli della strategia U90 promossa. Per isolare il limite del paniere EU165, il confronto successivo dovrebbe verificare, alle date originarie, le repliche disponibili in EUR delle esposizioni USA e TR che hanno generato il maggior divario, poi confrontarle con i titoli scelti da U90 senza modificare pesi e protezione. Le opportunità identificate a consuntivo servono all’attribuzione e richiedono un distinto test prospettico per un eventuale uso di selezione.

[Conti e drawdown](conti.csv) · [Rendimenti annuali](anni.csv) · [Mesi](mesi.csv) · [Divari](divari.csv) · [Attribuzione integrale per ETF](contributi_etf.csv) · [Codice](attribuzione.py) · [Test a due date proposto](../PROSSIMA_PROVA.md)
