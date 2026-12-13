# Perseo HF08 · Quando la classifica è incerta, conviene cambiare ETF?

13 dicembre 2026 · [Esamina le scelte nel file HTML](Perseo_HF08.html) · [Codice e 61 tabelle congelate](https://github.com/AM1975MA/Test/tree/f2a9a43d99776e4770879a849de43558c4534faa/research/perseo_20261124/hf08_ranking) · [Replica e verifiche](REPLICA.md)

**Manteniamo UNICA invariata.** Negli USA, quando il punteggio è ravvicinato, il secondo ETF supera più spesso il precedente se ha sia volatilità inferiore sia traiettoria più stabile. L’avviso riguarda soprattutto titoli che UNICA non deve comprare o sostituire. In Europa e su Trade Republic la differenza di frequenza resta incerta.

## 1. Quando il secondo può superare il primo

Abbiamo ritrovato i punteggi originali a monte della classifica ORIG e ricostruito tutte le 2.460 posizioni della Top 10 dal 2020. Ogni mese i dieci ETF formano nove coppie consecutive. Il distacco è piccolo se non supera la mediana dei nove distacchi, calcolata prima di osservare gli esiti. In ciascun paniere, su 51 mesi comuni del 2022–2026, otteniamo 255 confronti ravvicinati e 204 più distanti. Lo stesso ETF può comparire in due confronti. Gli intervalli tengono insieme i confronti dello stesso mese.

Per **sorpasso** intendiamo un rendimento maggiore dell’ETF subito dietro, dall’apertura della decisione alla successiva decisione F7. Chiamiamo **avviso** il caso in cui, fra due ETF vicini per punteggio, quello subito dietro è meno volatile e più stabile. La frequenza riguarda i confronti fra ETF, prima dei costi e delle difese del conto.

| Frequenza di sorpasso | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Distacco ampio | 53,4% | 45,6% | 54,9% |
| Distacco piccolo | 46,3% | 51,4% | 49,4% |
| **Distacco piccolo con avviso** | **47/74 · 63,5%** | **32/63 · 50,8%** | **39/73 · 53,4%** |
| Altri confronti ravvicinati | 71/181 · 39,2% | 99/192 · 51,6% | 87/182 · 47,8% |
| Differenza in punti percentuali | +24,3 | −0,8 | +5,6 |
| Intervallo simultaneo esplorativo al 95% | +4,1 a +44,4 | −18,1 a +16,6 | −10,6 a +21,9 |

Il distacco piccolo da solo segnala più errori soltanto in Europa, senza supporto statistico. Negli USA l’avviso distingue due gruppi. Lo scarto fra i gruppi resta positivo nelle verifiche con blocchi di 3, 6 e 12 mesi, prezzi rettificati e partenza dal 2023. **La probabilità di sorpasso con avviso ha però un intervallo dal 47,7% al 79,3%** nella verifica principale a 6 mesi. La soglia del 50% resta plausibile. Anche il rendimento incrementale è incerto.

La distinzione fra i gruppi è stata esaminata dopo aver visto i primi esiti. Le verifiche condividono quasi tutto lo storico. Il segnale statunitense va registrato su nuove date prima di trarne una regola operativa.

[Conteggi](results/errori.csv) · [Le quattro combinazioni dei due segnali](results/base_segnali.csv) · [Intervalli HF08B](results/B_bande.csv)

### Le due misure migliorano la previsione dell’errore?

Il confronto trimestrale usa solo esiti già maturi. La stima di partenza conosce posizione e distacco. Aggiungiamo volatilità e stabilità, misurando la riduzione del punteggio di Brier, cioè dell’errore quadratico medio delle probabilità previste. Un valore positivo indica un miglioramento.

| Riduzione relativa dell’errore | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Solo volatilità, tutti i vicini di classifica | +1,31% | circa 0% | −0,30% |
| Solo stabilità, tutti i vicini di classifica | −0,12% | −0,15% | −0,15% |
| Entrambe, tutti i vicini di classifica | +1,02% | −0,12% | −0,56% |
| Entrambe, solo distacchi piccoli | +1,12% | +0,02% | −0,43% |

Tutti i 21 intervalli principali sui differenziali di Brier comprendono lo zero. Negli USA, sul totale dei confronti, aggiungere stabilità alla volatilità aumenta l’errore dello 0,29%. Il valore incrementale della stabilità nella previsione delle probabilità rimane da dimostrare. Le probabilità stimate servono alla diagnosi. Non decidono gli ordini.

[Brier](results/brier.csv) · [Intervalli](results/brier_bande.csv) · [Stime e date di maturazione](results/stime.csv)

## 2. Come abbiamo integrato i due segnali nella selezione

[HF07](../hf07_unica/README.md) variava i pesi di due titoli già scelti. Qui **manteniamo i pesi previsti da UNICA e cambiamo al massimo un ETF**. La volatilità è la deviazione standard degli ultimi 21 rendimenti giornalieri. La stabilità combina regolarità rispetto alla retta fra gli estremi, profondità e durata dei cali e concentrazione del movimento nelle tre giornate più mosse, a 21 e 63 variazioni. Usiamo solo chiusure precedenti all’apertura. I due punteggi favorevoli sono percentili fra i dieci ETF.

**Prova principale HF08.** Dividiamo ORIG in fasce. Partiamo dal primo ETF e includiamo i successivi distanti al massimo un distacco mediano dal primo della fascia. Dal primo escluso inizia una nuova fascia. Questo evita di unire molti ETF lontani fra loro per una successione di piccoli distacchi. Dentro ogni fascia ordiniamo per la media dei due punteggi. Per cambiare un titolare di UNICA il candidato deve essere nella stessa fascia, superarlo nella misura scelta, rispettare i vincoli di famiglia e gruppo di rischio e giustificare il costo preventivato. Nessun recupero dal rango 11. Restano le difese automatiche.

**Verifica successiva HF08B.** Consideriamo esclusivamente il vicino immediatamente successivo quando entrambi i segnali lo favoriscono e il distacco è piccolo. Questa definizione applica l’avviso direttamente alla coppia, anche se cade sul confine fra due fasce. Si tratta di una verifica esplorativa distinta.

### Prima della simulazione del conto

| Top 10 e prime due posizioni, da ORIG alla media nelle fasce | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Correlazione di rango media con l’esito | 0,104 → 0,120 | 0,177 → 0,174 | 0,070 → 0,089 |
| Quota dei due migliori effettivamente individuati | 23,5% → 22,5% | 33,3% → 32,4% | 18,6% → 20,6% |
| Differenza media di rendimento dei primi due, in punti base | +0,16 | −2,74 | −0,48 |
| Calo massimo medio evitato fra aperture, in punti base | +12,57 | +18,71 | +8,78 |

I primi due sono equiponderati per questa diagnosi. Il calo richiede tutte le aperture intermedie e dispone di 33 mesi comuni. Le altre misure ne hanno 51. I miglioramenti della correlazione negli USA e su TR non si traducono in un aumento affidabile del rendimento dei primi due.

[Misure di classifica](results/top2.csv) · [Intervalli](results/top2_bande.csv) · [Rischio](results/calo_bande.csv)

## 3. Sostituzioni e patrimonio

Conti autonomi dal 2020. Periodo di confronto dal 3 gennaio 2022 al 2 novembre 2026. Si usano tutti i 58 mesi per mercato, compresi quelli senza interventi. Costi di 15 punti base per lato più 1 per ordine, prima delle imposte. Gli scarti di CAGR sono in punti percentuali (pp), prima degli arrotondamenti.

| Regola di scelta | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| CAGR di UNICA | 50,30% | 24,36% | 42,65% |
| **CAGR con la media nelle fasce** | **50,61%** | **21,99%** | **41,43%** |
| Cambi con la media nelle fasce | 2 | 16 | 7 |
| Scarto della media nelle fasce | +0,31 | −2,37 | −1,22 |
| Solo volatilità nelle fasce | −8,14 | −6,89 | −1,22 |
| Solo stabilità nelle fasce | +2,89 | −1,87 | +0,29 |
| Solo ordine ORIG nelle fasce | +2,12 | −8,61 | 0,00 |
| Qualità media senza fasce | −16,12 | −20,34 | −12,70 |
| Fasce dimezzate | −1,85 | −4,59 | −1,20 |
| Entrambi migliori nella fascia | +0,31 | −2,11 | +0,81 |
| **Avviso sul vicino HF08B** | **+0,31** | **−0,40** | **+1,09** |
| Cambi con avviso sul vicino | 2 | 3 | 2 |

| Da UNICA alla media nelle fasce | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Calo massimo alle aperture | 24,84% → 24,84% | 18,83% → 16,81% | 26,31% → 26,32% |
| Volatilità annua dei rendimenti semplici | 25,57% → 25,59% | 18,90% → 18,13% | 25,56% → 25,39% |
| Ordini | 418 → 415 | 261 → 257 | 403 → 402 |
| Stop | 56 → 55 | 10 → 9 | 38 → 38 |
| Costi cumulati nella valuta del conto | 11.753 → 11.841 | 3.257 → 3.225 | 5.830 → 5.826 |

Nello stato comune UNICA, la media nelle fasce propone 2, 14 e 7 cambi. Nel conto europeo autonomo cambiano i costi preventivati, con tre decisioni diverse e due sostituzioni nette in più. Sui 51 mesi comuni le scelte migliorano l’utilità lineare dopo i costi preventivati in 2 casi su 2 negli USA, 8 su 13 in Europa e 2 su 6 su TR. L’Europa perde in media 20,1 punti base per mese della verifica, perché le perdite dei casi sfavorevoli superano i guadagni.

[Conti](results/metriche.csv) · [Scarti e stress](results/confronti.csv) · [Utilità e rimpianto](results/utilita.csv) · [Criteri](results/criteri.csv) · [Intervalli del conto](results/conto_bande.csv)

### Dall’avviso al possibile acquisto

| Filtro sui 51 mesi comuni | USA | Europa | Trade Republic |
|---|---:|---:|---:|
| Avvisi tra le coppie della Top 10 | 74 | 63 | 73 |
| L’ETF davanti è un titolare UNICA | 7 | 4 | 4 |
| Sostituzioni ammissibili prima del costo | 3 | 4 | 3 |
| Acquisti simulati | 2 | 2 | 2 |

Sui 58 mesi completi si aggiunge l’acquisto europeo del 2 maggio 2025. I sette acquisti complessivi mostrano il limite pratico dell’avviso.

- **USA.** Il 4 marzo 2024 il terzo ETF ha volatilità giornaliera dell’1,11% contro il 4,20% del secondo e stabilità di 53,5 contro 14,6 su 100. Al 2 aprile lo supera di 12,36 punti di rendimento. Senza questa operazione il vantaggio di CAGR scende da 0,31 a 0,008 pp. Ritardando gli ordini di una seduta il confronto scende a −0,07 pp. Il +2,89 pp della stabilità da sola è fragile a sua volta. Diventa −0,73 pp omettendo il 2 ottobre 2026.
- **Europa.** La regola principale riduce il calo massimo di 2,02 pp e perde 2,37 pp di CAGR. L’avviso sul vicino limita la perdita a 0,40 pp, con calo massimo quasi invariato.
- **Trade Republic.** Il vantaggio di 1,09 pp con l’avviso sul vicino diventa −0,25 pp senza il 3 maggio 2022. La serie di almeno uno dei due ETF presenta chiusure mancanti nelle 64 sedute precedenti quella decisione.

[Passaggi](results/B_passaggi.csv) · [Candidati](results/B_proposte.csv) · [Conto dell’avviso](results/B_metriche.csv) · [Omissioni dell’avviso](results/B_omissioni.csv) · [Omissioni della prova principale](results/omissioni.csv.xz)

**Decisione.** Registrare l’avviso negli USA per verificare sulle prossime date se distingue i probabili errori di classifica. Conservare il piano UNICA in tutti i panieri. Nessuna regola supera insieme le verifiche di capacità predittiva, stabilità del risultato e valore sul conto.

[Protocollo principale](https://github.com/AM1975MA/Test/blob/a65077ba587dbec855fe408ac69bb6d080eb45df/docs/perseo/esperimenti/HF08_20261213.md) · [Protocollo esplorativo successivo](https://github.com/AM1975MA/Test/blob/0966021a50114a736c811f8c66d513f7782b11db/docs/perseo/esperimenti/HF08B_20261213.md)
