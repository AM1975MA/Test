# Perseo HF05 · Quanto vale il sovrappeso scelto da UNICA?

13 dicembre 2026 · USA, Europa e Trade Republic (TR) · Simulazione storica

**Manterrei UNICA invariata.** L’incertezza di Toto 2,5B aiuta in media a stimare il valore del sovrappeso rispetto allo stesso modello basato sui prezzi. Il vantaggio è fragile. In Europa e su TR, prevedere sempre un vantaggio nullo dà un errore quadratico inferiore. Solo negli USA la previsione completa batte tutti i riferimenti principali in media. Anche lì i dati non bastano per concludere che il miglioramento sia ripetibile.

**Dove entra l’informazione?** Su 149 occasioni idonee, aggiornare solo la probabilità di errore lascia invariate tutte le scelte. Aggiornare solo gli importi previsti di guadagno e perdita riproduce 17 dei 18 cambi della versione completa. Terrei questo confronto in osservazione, senza modificare gli ordini.

[Apri le 18 decisioni nel lettore HTML scaricabile](Perseo_HF05.html) · [Guida alla replica](REPLICA.md) · [Codice e 61 tabelle congelate](https://github.com/AM1975MA/Test/tree/3adc9a79b50af5eeac6b8af31e576e0f66a075a0/research/perseo_20261124/hf_valore)

## Come si passa dalla previsione alla scelta

UNICA assegna più peso a uno dei due ETF. Lo indichiamo con H. Perdere significa rendere meno dell’altro ETF, anche quando entrambi salgono. A inizio mese stimiamo la probabilità di perdere, il vantaggio medio se H vince e lo svantaggio medio se perde, fino alla successiva decisione F7. La differenza fra i due importi ponderati per le probabilità, moltiplicata per il peso di H oltre il 50%, è il valore atteso lordo del sovrappeso.

Se il vantaggio previsto di passare al 50/50 sulla quota effettivamente investibile supera il costo incrementale stimato del cambio e del ripristino, diamo lo stesso peso ai due ETF fino al prossimo piano. Restano gli stessi nomi e le stesse difese. Nessun intervento con una sola posizione utilizzabile o un blocco. Il conto paga solo gli attriti delle operazioni simulate. Il preventivo serve a decidere.

Per isolare il contributo di Toto confrontiamo due versioni costruite nello stesso modo. La prima usa previsioni T2, prezzi, volatilità, correlazione e pesi. La seconda aggiunge l’informazione ricavata dall’ampiezza tra i quantili 10 e 90 di Toto. Entrambe usano le probabilità già prodotte in [HF04](../hf_margine/README.md), ciascuna nella propria versione. Restano separati il confronto con la strategia UNICA e il confronto con la stessa regola senza rete.

## 1. Capacità predittiva

Fra luglio 2022 e ottobre 2026 ciascun conto ha 52 previsioni. Misuriamo l’errore sul valore lordo del sovrappeso nei 45 mesi con esito valido in tutti i panieri. Una riduzione positiva dell’errore quadratico medio (MSE) favorisce la previsione completa. Le percentuali misurano il cambiamento relativo dell’errore.

| Riferimento per la previsione completa | USA | Europa | TR |
|---|---:|---:|---:|
| Stessa stima di probabilità e importi senza Toto | **+3,05%** | **+0,26%** | **+4,62%** |
| Probabilità senza rete e importi medi storici | +2,61% | −1,43% | −8,73% |
| Differenziale stimato direttamente senza Toto | +7,23% | +0,90% | −11,01% |
| Differenziale stimato direttamente con Toto | +1,85% | −5,13% | −8,93% |
| Media storica locale del differenziale | +11,18% | −10,21% | −1,14% |
| Differenziale T2 originale | +6,71% | −5,68% | −11,23% |
| Vantaggio previsto sempre nullo | **+6,47%** | **−10,99%** | **−13,10%** |

La rete riduce l’errore rispetto alla stessa regola senza rete in 25, 25 e 26 mesi su 45. La previsione completa individua il segno del valore del sovrappeso in 29, 22 e 24 mesi. **Sottostima il vantaggio medio di tenerlo**. Negli USA stima +0,250 punti di rendimento contro +0,988 realizzati, in Europa +0,063 contro +0,242 e su TR +0,086 contro +0,484. Gli importi sono per finestra sulla coppia, prima di applicare esposizione, stop e costi del conto.

| Riduzione del MSE rispetto alla versione senza Toto | USA | Europa | TR |
|---|---:|---:|---:|
| Date valide locali, 51 / 52 / 45 | +4,69% | +1,16% | +4,62% |
| Dal 2023, 40 mesi comuni | +2,20% | +2,43% | +3,99% |
| Fino al mese intero, 45 mesi comuni | +3,05% | +0,26% | +4,31% |
| Esiti rettificati D2, 47 mesi comuni | +2,97% | −0,23% | +4,63% |
| Escluso il miglior mese dei 45, per conto | +1,18% | −2,89% | +4,57% |
| Esclusi i migliori tre mesi dei 45, per conto | −1,40% | −11,31% | +1,86% |

Tutti i 42 intervalli simultanei principali al 95% comprendono zero. Le stime trimestrali usano soltanto esiti già maturati. Il primo adattamento dispone di appena tre sconfitte europee e quattro vittorie TR. La ricostruzione D2 cambia anche i mesi ammessi, con le previsioni ferme. Le date valide europee prese da sole danno lo stesso risultato con o senza D2.

[Confronti principali](results/principale.csv) · [Sensibilità](results/sintesi.csv) · [Medie ed errori](results/componenti.csv) · [Errori per data](results/errori.csv)

## 2. Che cosa cambia nelle decisioni

HF05B scompone il risultato dopo aver letto la prova principale. Ripetendo le otto combinazioni delle tre componenti con e senza Toto, possiamo misurare quanto conta ognuna anche quando interagisce con le altre.

| Riduzione del MSE della singola componente | USA | Europa | TR |
|---|---:|---:|---:|
| Probabilità di errore, punteggio di Brier | +0,47% | +0,13% | +0,14% |
| Vantaggio nei soli casi vinti da H | +0,61% | +2,84% | +4,40% |
| Svantaggio nei soli casi persi da H | −1,58% | −10,90% | −5,37% |
| Vittorie / sconfitte osservate | 31 / 14 | 27 / 18 | 25 / 20 |

La stima dello svantaggio, presa da sola nei mesi di sconfitta, peggiora ovunque. Nel valore complessivo entra però in tutti i mesi moltiplicata per la probabilità di sconfitta e sottratta al guadagno atteso. Gli errori delle due stime possono compensarsi. Nella scomposizione di Shapley del risparmio di MSE complessivo, il termine relativo alle perdite contribuisce per +2,88, +1,12 e +3,81 punti percentuali. Questo risultato riguarda l’interazione fra le stime. Sarebbe fuorviante concludere che Toto preveda meglio l’entità di una perdita quando si verifica.

| Passaggi al 50/50 e decisioni discordanti | USA | Europa | TR |
|---|---:|---:|---:|
| Date idonee su 52 | 48 | 51 | 50 |
| Senza Toto | 18 | 13 | 24 |
| Con Toto, solo costo incrementale di ingresso | 19 | 20 | 29 |
| Con Toto, incluso ripristino stimato | **16** | **13** | **24** |
| Nuovi interventi / interventi annullati da Toto | 2 / 4 | 3 / 3 | 3 / 3 |
| Cambi favorevoli su 6, valutati singolarmente | 5 | 2 | 4 |

Solo il **2 giugno 2025 in Europa** la probabilità modifica la decisione una volta che sono già cambiati gli importi. Con esposizione al 50%, il beneficio lordo del 50/50 scende da 4,152 a 3,227 punti base, contro un costo stimato di 3,254. Il modello mantiene UNICA. Simulando una sola scelta, il 50/50 avrebbe guadagnato circa 20 punti base in più alla seduta successiva alla data del nuovo piano. È un caso in cui tre centesimi di punto base sul preventivo cambiano l’ordine.

[Scelte per componente](results/attribuzione_segnali.csv) · [Otto combinazioni per data](results/B_incroci_date.csv) · [Contributi medi](results/B_componenti.csv) · [Preventivi](results/preventivi.csv) · [Sensibilità ai costi](results/costi.csv)

## 3. Valore netto della singola scelta

Abbiamo cambiato un’unica decisione per volta partendo dallo stesso patrimonio, dalle stesse posizioni e dallo stesso stato delle difese di UNICA. Lo scarto è misurato all’apertura successiva alla data programmata per il nuovo piano. Delle 149 date idonee, 147 hanno la valorizzazione alla data del piano e 146 quella successiva. Tutti i 53 interventi scelti sono valutabili.

| Esito sulla stessa finestra | USA | Europa | TR |
|---|---:|---:|---:|
| Date con esito successivo disponibile | 47 | 50 | 49 |
| Riduzione MSE del beneficio netto rispetto alla regola senza rete | +2,04% | +0,97% | +3,36% |
| Riduzione MSE del beneficio netto rispetto a zero | **+12,92%** | **−4,31%** | **−5,73%** |
| Correlazione di rango fra previsione ed esito netto | 0,39 | −0,01 | 0,14 |
| Cambi al 50/50 convenienti fra quelli scelti | 8/16 | 5/13 | 14/24 |
| Beneficio medio previsto sugli interventi, punti base | +32,91 | +14,91 | +34,65 |
| Beneficio medio realizzato sugli interventi, punti base | **+75,39** | **−56,52** | **−9,49** |

Su TR il modello suggerisce più cambi vincenti che perdenti, ma i cambi sfavorevoli costano di più. Negli USA bastano otto successi su sedici per produrre una media positiva. Le medie si riferiscono a scelte isolate, con una base di capitale diversa per ogni data. Non si possono sommare per ottenere la crescita del conto.

[Esiti delle singole azioni](results/isolati.csv) · [Confronti anche sul campione comune](results/isolati_sintesi.csv)

## 4. Conti completi e attriti

Simulazione da 10.000 unità di valuta nel gennaio 2020, USD negli USA ed EUR negli altri due conti. Misuriamo il CAGR dal 3 gennaio 2022 al 2 novembre 2026 sui patrimoni allora disponibili. I primi sei mesi del confronto seguono UNICA. Gli scarti sono punti percentuali annui. Ogni variante è stata simulata separatamente con i costi e le protezioni del conto.

| Variante | USA | Europa | TR |
|---|---:|---:|---:|
| CAGR UNICA | 50,30% | 24,36% | 42,65% |
| CAGR modello completo con Toto | **53,57%** | **22,68%** | **42,99%** |
| Scarto su UNICA con la sola soglia di probabilità HF04 | −2,79 | −1,47 | −0,93 |
| Scarto con il differenziale medio storico | −4,03 | 0,00 | −1,72 |
| Scarto con probabilità senza rete e importi storici | +2,56 | −1,99 | −1,64 |
| Scarto con previsione diretta senza rete | −2,51 | −2,02 | −1,79 |
| Scarto separando probabilità e importi, senza rete | +0,73 | −1,28 | −1,25 |
| **Scarto completo su UNICA** | **+3,27** | **−1,69** | **+0,34** |
| **Contributo di Toto rispetto alla stessa regola senza rete** | **+2,53** | **−0,41** | **+1,59** |
| Scarto completo su UNICA, costi e ritardo combinati | +2,94 | −1,30 | +0,42 |
| Scarto completo su UNICA, dal 2023 | +0,62 | −2,17 | +0,30 |
| Scarto completo su UNICA, omessa la singola decisione più favorevole | +1,00 | −2,11 | −0,66 |

La regola HF04 è replicata senza modifiche e include il 4 gennaio 2023 negli USA, quando HF05 avrebbe escluso la scelta per un blocco. Omettendo quella data la regola di sola probabilità perde ancora 0,83 punti su UNICA. Le altre cinque varianti applicano lo stesso filtro di ammissibilità.

Il calo massimo del modello completo è 24,84% negli USA, 17,46% in Europa e 26,31% su TR. L’Europa recupera 1,37 punti di calo rispetto a UNICA, gli altri due cambiano di meno di 0,01 punti. Nei tre conti il saldo logaritmico rispetto a UNICA diventa negativo togliendo i tre mesi più favorevoli. Tutti i 50 intervalli economici stimabili comprendono zero. Nel restante confronto il metodo storico europeo replica UNICA senza interventi.

Per separare il contributo delle sei decisioni cambiate per paniere abbiamo simulato tutti i 64 sottoinsiemi per ciascuno. Togliendo le tre decisioni con il miglior contributo attribuito a Toto, il margine sulla stessa regola senza rete si riduce a +0,37, −0,61 e −0,01 punti. Su TR l’effetto delle sole tre cancellazioni è +1,60 punti, quello dei soli tre interventi aggiunti è −0,01 punti.

[Metriche e costi](results/conto_metriche.csv) · [Scarti e stress](results/conto_confronti.csv) · [Omissioni](results/conto_omissioni.csv) · [Attribuzione per data](results/B_date.csv) · [Riepilogo dei 192 percorsi](results/B_sintesi_date.csv)

## 5. Perché Trade Republic passa da una media negativa a un CAGR positivo

Nel conto intero il vantaggio si forma in gran parte dopo la finestra usata per valutare la singola previsione. Su TR, eseguendo solo i 20 cambi nei mesi comuni, lo scarto su UNICA è −1,94 punti di CAGR. I quattro cambi esterni, eseguiti da soli, valgono +2,31 punti. Il contributo cruciale risale al **2 novembre 2023**, quando entrambi i modelli avevano suggerito 50/50. Nessun merito specifico della rete per quella scelta.

Nei dati originali mancano le aperture di entrambe le posizioni il 4, 5 e 6 dicembre. Il ribilanciamento slitta al 7. Nella verifica successiva HF05C abbiamo mantenuto fissi i segnali e ricalcolato il conto con le rettifiche D2 e con la variante prudente di Q2.

| TR, caso base | Originale | D2 | Prudente |
|---|---:|---:|---:|
| Data di ribilanciamento a dicembre 2023 | 7 dic | 4 dic | 4 dic |
| CAGR del modello completo | 42,99% | 44,02% | 44,02% |
| Scarto su UNICA, punti | +0,338 | +0,336 | +0,336 |
| Scarto su UNICA senza il 2 novembre, punti | −0,664 | −0,669 | −0,669 |
| Solo il 2 novembre, rispetto a UNICA, punti | +1,007 | +1,011 | +1,011 |

La correzione anticipa l’effetto e cambia il rendimento assoluto di entrambi i conti. Rimane la dipendenza dalla singola scelta. I prezzi ricostruiti a posteriori non certificano la disponibilità delle quotazioni al momento degli ordini.

[Effetti per orizzonte](results/B_log_sintesi.csv) · [Dettaglio di dicembre](results/C_dicembre_TR.csv) · [Conti rettificati e riconciliazioni](results/C_conti.csv)

## Decisione di ricerca

Conservare ORIG, F7 e UNICA. Negli **USA** vale la pena registrare su nuove date, prima dell’apertura, il beneficio netto previsto con e senza Toto e confrontarlo con la singola azione simulata. In **Europa** manca una relazione utile tra previsione e risultato netto. Su **TR** distinguere le cancellazioni di cambi da quelli nuovi, mantenendo registrate entrambe le direzioni. Usare ovunque lo stesso confronto anche con la previsione zero. Nessuna soglia specifica per mercato e nessuna modifica automatica.

[Protocollo HF05 precedente alle stime](https://github.com/AM1975MA/Test/commit/b215d5f19283d45edaab192eea525444b7306e90) · [HF05B successivo ai primi risultati](https://github.com/AM1975MA/Test/commit/d3e118c536b7dd8c5e62c4a73cc0483d8a0fbc1b) · [HF05C successivo alla diagnosi TR](https://github.com/AM1975MA/Test/commit/fb5cf2631b32eb67d9634e1e35a6977e482dbaa1)
