# F23-TR · Libertà di scelta degli ETF

31 dicembre 2026 · Chat Perseo «vorrei vedere come si comporta f23 libera di operare su tutti i etf tr». [Piano antecedente ai conti](https://github.com/AM1975MA/Test/blob/458a8fff73be70e1a2c3ceac959822cd3fc95fc1/research/perseo_20261124/et/f23tr/PIANO.md) · [F23 di origine](https://github.com/AM1975MA/Test/blob/e890569816581c9693f5ab1167cfc28dfa6e1900/research/perseo_20261124/et/f23/README.md) · [Controllo successivo sul ritardo](DIAGNOSI.md) · [Misure](risultati/risultati.csv)

**E libera recupera terreno nel 2022–23 ma lo perde nel 2024.** Il vantaggio nei mesi ordinari è concentrato e la perdita di tre grandi rialzi pesa sul risultato finale. Nessuna versione libera di E supera l'originale per capitale finale nei quattro scenari. Conservare F13 Z come riferimento del progetto. La proposta qui esaminata rimane sperimentale.

## 1. Quali ETF erano accessibili?

L'universo è il catalogo storico W17 di TR, con 1.848 linee di cui 1.846 con prezzi. Il piano FULL di origine aveva già accesso al catalogo a monte. I 95 nomi osservati nei piani a peso positivo erano il risultato della selezione. F23 stabiliva la quantità di una rotazione proposta. La variante libera estende il punteggio di F23 anche alla scelta di chi far entrare.

Nel caso base 1.841 linee risultano idonee almeno una volta. Oltre alle due senza prezzi, l'indice resta autonomo e quattro linee non raggiungono mai alla verifica la capienza storica necessaria per una quota. Di 160 candidature, 29 precedono la maturazione del modello, 59 hanno una stima uguale per tutti, 14 non hanno un'uscita e 4 riguardano indice o vincoli. Restano 54 graduatorie con 1.075–1.485 alternative, mediana 1.240. In totale 1.617 linee entrano in almeno una graduatoria con capacità di distinguere gli ETF. Il piano cambia 53 candidature in 40 sedute fra 3 febbraio 2022 e 5 novembre 2024. E libera compra 91 strumenti distinti, compreso l'indice, con 21 nomi assenti dai piani iniziali. E originale ne compra 94. Dal 2025 non ci sono nuove sostituzioni in c1. I saldi e la storia delle posizioni restano diversi. [Copertura dei quattro scenari](risultati/copertura.csv)

## 2. Come si è aperta la selezione?

Il [motore](motore_tr.py) deriva da F23. Una chiamata prima della costruzione degli obiettivi attivi assegna i nomi usando soltanto stato precedente del conto, prezzi e volumi noti, storie valide e regole del [selettore](simula.py). Ogni nuova candidatura incontra una posizione in uscita, in ordine decrescente di peso e valore. L'alternativa con stima migliore può subentrare fino alla fine della candidatura. Restano fermi calendario, due obiettivi attivi, indice, pesi, budget al 95%, quote intere, stop, limiti su incassi e volume. Eseguiti parziali e sospensioni possono lasciare posizioni residue. Nessun filtro sul settore, sui vincitori passati o sul controvalore medio in euro.

Il piano è comune a g (cambio intero richiesto), E (scelta della quota con margine di prudenza in calma o stallo) e X (calma e stallo insieme). Ciascun conto ha il proprio saldo e le proprie quantità. Il confronto primario è E libera contro E. X è supplementare. Il criterio di scelta è il vantaggio stimato del cambio intero rispetto al rinvio, in punti base di patrimonio. Si riutilizzano gli stimatori mensili annidati di F23 su coppie preselezionate e i cinque orizzonti di 5, 10, 21, 42 e 63 sedute. Questo impiego come classifica fra molti ETF è un'estrapolazione. La verifica riguarda la libertà di scegliere i nomi al rinnovo delle candidature. Non rimuove le tutele di esecuzione e non comporta un nuovo addestramento sull'intero spazio delle coppie.

## 3. Che cosa succede sull'intero periodo?

Dal 2 gennaio 2020 al saldo del 2 novembre 2026. 82 mesi con 10.000 euro, distribuzioni e costi inclusi, imposte escluse. Simulazione storica sul TR richiesto, senza riaprire USA, EU o i 90 panieri. [Anni](risultati/annuali.csv) · [Mesi](risultati/mensili.csv) · [Differenze](risultati/differenze.csv)

| Misura c1 | E | E libera | X | X libera |
|---|---:|---:|---:|---:|
| Saldo finale in euro | 95.367 | 89.927 | 100.727 | 87.220 |
| Rendimento annualizzato | 39,10% | 37,91% | 40,21% | 37,29% |
| Calo massimo | −23,82% | −30,91% | −23,76% | −30,86% |
| 22 mesi ordinari | −2,12% | +41,96% | −2,12% | +37,73% |
| 2022–23 | +57,98% | +94,24% | +57,98% | +88,43% |
| 2022–24 | +139,24% | +124,92% | +154,05% | +117,98% |
| Stallo nel triennio in sedute | 366 | 296 | 314 | 296 |
| Stallo totale in sedute | 539 | 516 | 487 | 516 |
| Mesi forti confermati | 13/13 | 10/13 | 13/13 | 10/13 |
| Eseguiti | 993 | 1.266 | 1.001 | 1.262 |
| Costi cumulati in euro | 8.021 | 8.495 | 8.318 | 8.335 |

E libera guadagna 5,10% nel 2022 e 84,82% nel 2023 contro −5,03% e +66,36%. A fine 2023 il saldo è 29.469 € contro 23.968 €. Nel 2024 guadagna il 15,79% contro il 51,43% e chiude a 34.123 € contro 36.294 €. Il calo massimo della versione libera va dal 22 marzo 2024 al 22 aprile 2025. Nello stesso caso base g libero termina a 79.600 € contro 97.458 € di g. Le decisioni sulle quantità di E recuperano parte della differenza del piano libero.

## 4. Il miglioramento è stabile?

Lo stallo conta dal 63° giorno di Borsa sotto il massimo storico. La riduzione netta di 70 sedute nel triennio deriva da 119 → 129 nel 2022, 168 → 33 nel 2023 e 79 → 134 nel 2024. L'attesa massima sull'intero campione si allunga da 345 a 366 sedute. Il risultato dei 22 ordinari è composto da gennaio 2022 a novembre 2023 escluso luglio 2022. [Togliendo i tre mesi più favorevoli](risultati/omissioni.csv) per scarto logaritmico, giugno e novembre 2022 e aprile 2023, il margine scende da 44,09 a 1,09 punti.

I 13 mesi forti sono fissati sul riferimento H con almeno +10%. Luglio 2022 passa da +10,80% a −3,06%, settembre 2024 da +16,98% a +3,75%, novembre 2024 da +12,16% a +4,72%. Il rendimento composto nei 13 scende da +816,39% a +544,41%. Nei restanti 69 sale da +4,07% a +39,55%. Questi aggregati sono descrittivi e non sono periodi negoziabili separatamente.

[A 21 sedute](risultati/coppie.csv) 19 delle 53 alternative superano la candidatura originaria. Scarto lordo mediano −3,83 punti, controvalore di vigilia stimato con il volume mediano pari in mediana al 17,5% di quello della proposta originaria. Confronto di singoli strumenti acquistati in ipotesi all'apertura e tenuti senza stop, al lordo dei costi e con stacchi. Le finestre si sovrappongono. La bassa liquidità è un indizio da approfondire, non una spiegazione causale.

## 5. Che effetto hanno ritardo e costi?

| Scenario | Saldo E | Saldo E libera | Ordinari E libera | Stallo triennale E libera | Criteri superati |
|---|---:|---:|---:|---:|---:|
| c1 · base 1 seduta | 95.367 € | 89.927 € | +41,96% | 296 | 3/9 |
| c2 · base 2 sedute | 75.086 € | 33.649 € | −8,53% | 493 | 0/9 |
| s1 · stress 1 seduta | 49.572 € | 41.471 € | +0,87% | 504 | 2/9 |
| s2 · stress 2 sedute | 37.915 € | 20.589 € | +1,03% | 420 | 2/9 |

Base con capienza 10%, fisso 1 € più 15 pb per lato, altri 10 per gli stop. Stress con capienza 1%, 1 € più 30 pb e altri 50 per gli stop. In c2 cambiano anche le stime del modello e i nomi scelti. [Controllo aggiuntivo](risultati/ritardo.csv) con piano libero c1 congelato e quantità ricalcolate da E a due sedute, saldo 65.560 €, ordinari +29,88%, 302 sedute in stallo nel triennio e 9/13 mesi forti. A parità di esecuzione e modello di quantità c2, ricalcolare anche il piano porta il saldo da 65.560 € a 33.649 €. L'effetto comprende l'evoluzione dei conti. La differenza fra c1 e c2 non misura il puro slittamento dei prezzi.

[Nove criteri](risultati/criteri.csv) rispetto a ciascun originale. Servono almeno 21 sedute di stallo in meno nel triennio, due punti in più nei 22 ordinari e nessun peggioramento su rendimento e calo del triennio, numero e rendimento dei mesi forti, stallo totale, calo massimo e rendimento annualizzato. Nessun confronto supera tutti i criteri.

## Controlli, limiti e replica

Ricalcolati i modelli mensili e verificata la maturazione. E, X e g originali coincidono con gli archivi per ogni saldo e ordine dei quattro scenari. Z è importata e controllata. E e X coincidono anche per decisioni e vincoli. Il verificatore contabile separato già usato per F23 ricostruisce 48.776 saldi e 44.851 eseguiti su 28 conti, con scarto massimo inferiore a 0,000000001 €. Nessuna apertura mancante durante il possesso. Per i tre conti liberi c1 sono stati ripetuti i saldi a sei tagli su piani congelati. I calcoli simultanei delle variabili e dei punteggi sono stati verificati con 1.459 riscontri scalari inclusi i vincitori. Il controllo aggiuntivo del ritardo ha tre conti a parte. Si tratta di verifiche tecniche sullo storico già esaminato. Disponibilità puntuale sul broker, copertura di titoli cessati e trasferibilità su date nuove rimangono da confermare.

**Riesame suggerito.** Prima di riaprire il confronto di portafoglio, misurare su proposte mai usate nella stima se una classifica addestrata direttamente sul rendimento relativo netto rispetto al nome originale sopravvive al ritardo di una e due sedute e al costo di liquidità. Includere l'opzione di conservare il piano. Datare l'universo di ogni seduta. Nessun ordine reale.

Il pacchetto privato Perseo_F23_TR.zip contiene codice, rapporti, saldi, proposte e ordini simulati. Controllo senza prezzi dopo l'estrazione in una directory vuota con `sha256sum --quiet -c CONTENUTI.sha256` e `python3 f23tr/controlli.py`. I CSV simtr/*_nomi.csv e *_copertura_ETF.csv riportano proposte e identificativi. Nelle matrici stime di simtr le colonne indicano giorno del piano, proposta, candidato, punteggio in pb e presenza dei dati collettivi. L indica la selezione libera. Gli ordini di X in sim23x seguono la chiave E di F23.

Per rigenerare da zero usare una copia separata. Ripristinare gli [ingressi F23](../f23/REPLICA.md) con i 13 archivi privati e recuperare sim23 e sim23x da Perseo_F23.zip oppure ricostruirli secondo F23. [Impronte in ingresso](ingressi.sha256) e [tracciati privati](privati.sha256). Python 3.12, NumPy, pandas e Matplotlib. Per il collaudo facoltativo del rapporto impostare CHROMIUM sul browser locale con Playwright per Node disponibile.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 f23tr/simula.py TR
python3 f23tr/analisi.py
python3 f23tr/ritardo.py TR
python3 f23tr/controlli.py
python3 f23tr/grafico.py
python3 f23tr/rapporto.py
node f23tr/test.cjs
```
