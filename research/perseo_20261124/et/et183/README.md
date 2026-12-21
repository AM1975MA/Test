# Perseo · ET183 · Crescita e perdita nei tre conti

21 dicembre 2026 · [Piano iniziale](PIANO.md) · [Decisioni fissate](SCELTE.md) · [Revisione del calcolo a terzi](REVISIONE.md) · [Rapporto interattivo privato](https://chatgpt.com/library?file_id=libfile_fde3_f-18fd8ea94270819183554d8b1cc54f47_549d1bce98388191a0aeb13709c4eff9&account_id=personal)

**Esito della verifica.** Tutte le 21 ottimizzazioni a pesi fissi che massimizzano il CAGR mediano sotto il limite del 25% sui 210 abbinamenti iniziali superano quel limite sui 90 di verifica. Anche il valore migliore della perdita P90 fra queste 21 scelte è 25,37%. Cercare il minimo di perdita per ciascuna regola dà alternative interessanti. La loro selezione comparativa è successiva alla verifica. Nessuna promozione. UNICA rimane il riferimento ed E14 la candidata precedente.

## 1. Quale crescita a pesi fissi?

Tre aree in ordine USA, EU, Trade Republic (TR). Su 900 panieri ET182 formare 300 terne di uguale numero e quota di catalogo, dal 3 gennaio 2022 al 2 novembre 2026. In ciascuna taglia del 40, 60 e 80% dei ticker il gruppo di scelta include le repliche da 1 a 70 e quello di verifica le repliche da 71 a 100. In totale 630 e 270 panieri. I risultati ET182 di tutti erano già stati visti. L'atto di riservare le ultime 90 terne limita la selezione sulle nuove combinazioni. Titoli e date continuano a sovrapporsi.

5.152 ripartizioni senza leva, anche con un'area a zero, passo dell'1% e terzi esatti. 21 regole per 108.192 combinazioni. Il P90 della perdita massima è il 90° percentile delle cadute massime dal precedente picco, misurate come grandezze positive sulle aperture comuni. Il CAGR è calcolato sul patrimonio composto di ciascuna terna. Tutte le statistiche tengono conto dei costi simulati prima delle imposte. [Risultati statici](out/statiche.csv) e [frontiere fissate](out/frontiera_fissata.csv).

| Regola e criterio | USA/EU/TR % | CAGR mediano 90 | P10 CAGR 90 | Perdita P90 sui 90 |
|---|---|---|---|---|
| E0244 a terzi | ⅓ ciascuno | 31,34% | 18,70% | 25,06% |
| E0244 libera | 75/0/25 | 37,35% | 21,10% | 37,85% |
| E0244 al 25% | 43/24/33 | 33,37% | 19,60% | 27,04% |
| E0244 minimo rischio | 29/37/34 | 30,50% | 17,99% | 24,80% |
| E0344 senza shock, libera | 70/0/30 | 38,37% | 22,83% | 35,95% |
| E0344 senza shock, al 25% | 43/24/33 | 33,71% | 20,61% | 26,31% |
| E0344 con shock a terzi | ⅓ ciascuno | 31,52% | 19,26% | 25,39% |
| E0344 con shock, minimo rischio | 34/38/28 | 31,08% | 18,50% | 24,56% |
| E0444 con C a terzi | ⅓ ciascuno | 30,51% | 19,49% | 24,38% |

**Interpretazione.** La scelta congiunta di regola e pesi sui 210 ricade su S00. Con 43/24/33 la perdita P90 passa dal 24,94% al 26,31%. La stessa ripartizione sulla regola principale A00 passa dal 24,99% al 27,04%. D00 a minima perdita è il confronto fisso con la mediana più alta tra le alternative ordinarie della tabella che rispettano entrambi gli obiettivi sui 90. Parte da 31,71% e 23,17% sui 210. Su 300 vale 31,48% e 23,88%. Il 23% è irraggiungibile sui 210 per A00 e D00. In questi due casi la riga lim23 replica il minimo di rischio. Il campo fallback lo segnala.

Sui 90, con D00 a 34/38/28, 52 terne superano individualmente il 30% con perdita entro il 25%. In 8 casi la perdita supera il 25%, arrivando al 33,54% nel peggiore. A parità di pesi il CAGR supera UNICA in 89 casi con vantaggio mediano di 6,86 punti. Solo 14 rispettano il precedente vincolo di peggiorare la perdita di UNICA al massimo di un punto in ciascuno dei quattro scenari D2.

**Massimi storici calcolati sui 300 già osservati.** S00 78/0/22 arriva a 38,27% e 39,20%. Con vincolo del 25%, S00 46/31/23 arriva a 33,52% e 24,95%. Questi dati incorporano la verifica nella selezione. [Massimi descrittivi](out/massimi_descrittivi.csv).

## 2. Che cosa cambia con i singoli componenti?

[Definizioni](out/regole.json) e [differenze appaiate](out/effetti.csv). A, B, D e S corrispondono a E0244, E0444, E0344 con protezione shock ed E0344 senza protezione shock. Tutte e quattro le ricomposizioni usano riserva, Freno e TRAIL corretto, senza tetto di crisi o vincolo di cluster nel ripiego. La prima cifra indica l'ultimo scambio F7, la seconda la concordanza C. Il valore 1 indica attivazione. I titolari F7 restano a monte anche con prima cifra zero. C cambia il favorito quando l'altro ha probabilità di vittoria oltre il 50% e previsione del vantaggio netto positiva. Stime trimestrali come ET182. Cinque controlli separati sono UNICA, F7, E14, E0414 ed E0414+C nella versione standard.

- A terzi E0444 B00 → B01 porta la mediana da 31,67% a 30,51% e la perdita P90 da 27,18% a 24,38%. La concordanza ha un possibile ruolo di protezione. Anche E0414 a terzi passa da 30,26% e 28,00% a 28,48% e 24,96% con C.
- E0244 a terzi con lo scambio F7 passa da 31,34% a 31,11%, con 56 risultati invariati su 90. Su E0344 a 34/38/28 lo scambio riduce la mediana dal 31,08% al 30,74%, a parità di perdita P90 arrotondata.
- A terzi S00 meno D00 produce −0,09 punti di scarto tra le mediane, mentre il 73,33% degli scarti appaiati è positivo. Cambiare insieme shock e composizione dei mercati impedisce di attribuire tutto il vantaggio a un singolo componente.

## 3. Scegliere i pesi sul passato

[Percorsi annuali](out/temporali.csv) · [Risultati per anno](out/anni_verifica.csv) · [Vantaggi rispetto ai pesi fissi](out/vantaggio_pesi.csv). Dal 2 gennaio 2024 al 2 novembre 2026, 34 mesi. Ogni gennaio si usano solo le 210 terne iniziali, fino alla prima seduta comune di novembre precedente. Regola costante nei tre anni. I massimi storici del patrimonio e i costi proseguono attraverso il cambio di anno.

- S00 al 25% sceglie 65/35/0, 51/25/24 e 37/22/41. Sulle 90 terne la mediana annua composta è 50,04% con perdita P90 23,50%, contro 46,33% e 21,10% a terzi. Il vantaggio mediano appaiato è +3,04 punti, intervallo percentile a blocchi del 95% da −4,07 a +11,68. I rendimenti mediani del 2024, 2025 e dei primi dieci mesi del 2026 sono 6,26%, 83,18% e 63,51%. Senza limite si arriva a 59,68% e 30,85%.
- A00 al 25% sceglie 59/41/0, 51/25/24 e 34/23/43. Mediana 48,08% con perdita P90 23,75%, contro 45,61% e 20,46% a terzi. Vantaggio mediano +2,37 punti, da −4,98 a +12,04. D10 con F7 e protezione shock arriva a 48,57% e 23,18%.
- Entrambi gli intervalli includono zero. Le regole sono nate anche sulla storia usata qui. La verifica temporale riguarda il momento della scelta dei pesi di ogni regola. Gli ultimi 22 mesi incidono molto. Il risultato dei 34 mesi e quello dei 58 mesi hanno periodi diversi.

## 4. Quanto regge il risultato?

[Costi](out/stress.csv) · [Criterio UNICA](out/limite_UNICA.csv) · [Rimescolamento delle terne](out/abbinamenti.csv) · [Blocchi temporali](out/blocchi.csv).

- 1.196 aperture comuni, 58 mesi e pesi ripristinati ogni mese. Indici sintetici dei tre conti D2, con stato ereditato dal 2020. Aree valorizzate separatamente, USA divisa per USD per EUR dell'ultima data disponibile strettamente precedente. [Cambi indicativi BCE](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.it.html) tramite Frankfurter e Longbridge. Le aperture hanno orari differenti. Le osservazioni discrete possono trascurare perdite infragiornaliere.
- Costo D2 di 15 punti base per lato più un'unità monetaria per ordine. Ulteriori 30 punti base sul totale assoluto dei trasferimenti, acquisti e vendite, esclusi inizio e fine. D00 a minimo rischio dà 31,11% a cambio fermo senza trasferimenti onerosi, 31,28% col cambio storico, 31,08% con i costi di trasferimento. Con 30 punti base per lato, un'apertura di ritardo e altri 10 punti base sugli stop scende al 24,34%. Eliminando 112 integrazioni D2 a segnali e coppie fissati risulta 30,83%.
- Gli obiettivi aggregati di D00 a minimo rischio sono rispettati in 456 rimescolamenti su 500 entro taglia. Con 4.000 ricampionamenti circolari comuni di blocchi di sei mesi sono rispettati nel 28,85% dei casi. A tre e dodici mesi le frequenze sono 26,65% e 33,05%. Simulazioni condizionate ai percorsi realizzati, senza riaddestramento né nuova selezione. Queste frequenze non rappresentano probabilità future.

## 5. Verifica e replica

[Piano depositato prima dei calcoli](https://github.com/AM1975MA/Test/commit/14167eec986dc25f61c1a048def3713c989a7ea3) · [Pesi depositati prima della verifica](https://github.com/AM1975MA/Test/commit/061780b4a93e2a462bef7da699a4fe97357e21af) · [Ricalcolo da quote](out/controprova.csv) · [Tagli temporali](out/taglio_temporale.csv).

Scaricare ed estrarre Perseo_ET183.zip dalla Library privata ETF. Dalla directory di estrazione, eseguire `bash et183/replica.sh` per controllare le impronte e ricalcolare 378 riepiloghi dalle 21 serie di indici. Per la replica integrale usare `bash et183/replica.sh /percorso/archivi` con Perseo_ET173.zip, Perseo_ET181.zip e Perseo_ET182.zip nella stessa directory di input. Si crea una directory nuova. Il rapporto interattivo si può rigenerare anche con `python -B et183/rapporto.py`. Ambiente verificato Linux, Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17, scikit-learn 1.8, unzip e g++ con OpenMP. Il pacchetto contiene i dati privati necessari al controllo breve. Le sole tabelle pubblicabili in Test non bastano per eseguire i due script.

La seconda replica integrale ha riprodotto i 37 file di risultati, i tre file di origine derivati e gli indici dei conti, oltre al rapporto HTML. I confronti sui CSV compressi riguardano il contenuto decompresso. Scarto massimo inferiore a 5 × 10⁻¹³ sui 22.500 confronti con il calcolo alternativo per quote. Le 126 decisioni annuali coincidono anche con il taglio fisico delle serie. La revisione indipendente originaria riguarda A00 a terzi sulle 210 terne di scelta. L'estensione degli altri controlli e la replica sono verifiche interne.

**Punto di ripresa.** Conservare D00 34/38/28 e B01 a terzi come confronti fissi, A00 e S00 con pesi annuali contro le stesse regole a terzi. Usare nuove date con tradabilità, rendimenti totali, disponibilità storica e cambio eseguibile verificati. Conservare il limite rispetto a UNICA e distinguere gli esiti per singola area. Nessuna operazione reale.
