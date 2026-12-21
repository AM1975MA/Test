# ET183 · Revisione indipendente del misto

**EXTRA a terzi esatti rispetta entrambi i criteri sui 210 abbinamenti di selezione.** Il CAGR mediano è **31,653710%** e il P90 della perdita massima è **23,531789%**. Il raccordo con ET182 a cambio fermo e senza costi di trasferimento è riuscito su tutti i 210.

## Riscontro numerico

Dal 3 gennaio 2022 al 2 novembre 2026 conto 1.196 aperture comuni e 58 intervalli mensili. La perdita massima è il drawdown giornaliero espresso in valore positivo.

| Misura | EURUSD storico e 30 pb | Cambio fermo e 0 pb |
|---|---:|---:|
| CAGR P10 | 20,136604% | 20,064074% |
| CAGR mediano | 31,653710% | 31,647994% |
| CAGR P90 | 43,018524% | 43,147257% |
| Perdita massima mediana | 18,411148% | 19,949012% |
| Perdita massima P90 | 23,531789% | 24,754154% |
| Perdita oltre il 25% | 13/210 (6,19%) | 21/210 (10,00%) |
| CAGR > 30% e perdita ≤ 25% | 114/210 (54,29%) | 111/210 (52,86%) |

La differenza rispetto al raccordo è +0,005716 punti percentuali sul CAGR mediano e −1,222365 sulla perdita P90. Cambio e costo variano insieme, quindi la differenza non identifica il contributo di ciascuno.

- **Raccordo per abbinamento.** Confronto per `r` con `et182/out/comuni_conti.csv.gz`, solo EXTRA/MIX in selezione. Scarti assoluti massimi in frazione di 5,0571 × 10⁻¹⁴ sul CAGR, 4,9932 × 10⁻¹⁴ sulla perdita giornaliera e 4,9127 × 10⁻¹⁴ su quella mensile. Tolleranza di 10⁻¹⁰. Ho verificato a parte anche i sei quantili della riga `EXTRA,MIX,train` di `misti_comuni.csv` entro 10⁻¹².
- **Controllo aritmetico in memoria.** Ho ricalcolato gli stessi NAV in euro con rapporti dalla prima apertura del mese e il doppio delle sole vendite. Lo scarto assoluto massimo rispetto al calcolo per quote, prima e dopo i trasferimenti, è 3,91 × 10⁻¹⁴ su capitale iniziale 1.

## Metodo e perimetro

Lo script legge direttamente `et182/out/nav_{USA,EU,TR}.npz` o i corrispondenti `_POST.npz`. Abbina per taglia e replica nelle tre aree. Solo le repliche 1–70 per taglia 40/60/80% diventano serie numeriche, con identificativi 1–70, 101–170 e 201–270. Negli archivi compressi il lettore salta i blocchi esclusi per posizione, senza interpretarne i valori. Nessuna ispezione o statistica sui 90 abbinamenti di verifica. Nessun codice di progetto importato.

1. Interseco i calendari e divido il NAV USA per gli USD per EUR dell'ultima data strettamente anteriore a ogni apertura. EU e TR sono già in euro. Al 3 gennaio 2022 uso 1,1326 del 31 dicembre 2021 e al 2 novembre 2026 uso 1,1172 del 30 ottobre.
2. Investo 1 senza costo iniziale. Mantengo le quote fino alla prima apertura comune del mese successivo. Ai 57 ribilanciamenti dal 1° febbraio 2022 al 1° ottobre 2026 deduco `0,003 × Σ |V × wᵢ − Aᵢ|`. V è il NAV lordo, wᵢ il peso obiettivo e Aᵢ il valore dell'area prima dello scambio. Sono incluse vendite e acquisti. Ripartisco il netto ai nuovi pesi. Il 2 novembre è solo valutazione finale.
3. Calcolo la perdita massima dal picco progressivo scorrendo ogni giorno prima il NAV lordo e poi quello netto. Annualizzo per giorni effettivi divisi per 365,2425. I quantili sui risultati individuali usano interpolazione lineare.

## Replica locale

```bash
python3 -B tmp183/revisione.py --regola EXTRA --pesi terzi
```

`--dettaglio` aggiunge i 210 risultati individuali al JSON. Rendimenti, perdite e frequenze sono frazioni. Le regole ammesse sono EXTRA, MAIN, POST e UNICA. Un vettore come `--pesi '40,30,30'` fissa le percentuali USA, EU, TR per l'intero periodo. `terzi` evita arrotondamenti.

Tre vettori nella stessa stringa separati da `;` valgono per 2024, 2025 e 2026. Si parte il 2 gennaio 2024. Ci sono 34 intervalli e 33 ribilanciamenti interni. Il percorso concatenato mantiene capitale e picco tra gli anni. Per i risultati annui il confine è il NAV prima del ribilanciamento di gennaio, così il costo del passaggio ricade una sola volta sull'anno entrante. Il 2026 termina il 2 novembre. Il passaggio di pesi e la contabilizzazione dei costi sono stati controllati anche con prezzi fittizi.

## Limiti e tracciabilità

Il controllo riguarda l'aggregazione dei NAV D2 già comprensivi dello stato e dei costi interni ET182. Non ricostruisce ordini o segnali. Gli indici sono sintetici, prima delle imposte, con orari di apertura diversi. Le repliche condividono titoli e date. Il risultato di selezione non costituisce una verifica fuori campione. Nessuna ricerca di pesi o confronto tra strategie.

Il mandato identifica il deposito `14167eec986dc25f61c1a048def3713c989a7ea3`. La radice locale non contiene `AGENTS.md` con il profilo `perseo-revisore` né la storia Git del deposito. Ho seguito il mandato esplicito e la copia locale di `et183/PIANO.md`, senza poter verificare il commit. Il piano ha SHA-256 `554931c6e20b1e4daf4440ea2e20406fc02b5a22fc16b5001f1adbc7522a0a0f`. L'impronta di `et183/eurusd.csv` coincide con quella dichiarata nel piano e viene verificata a ogni esecuzione.
