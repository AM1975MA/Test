# Perseo HF04 · Quando conviene ridurre il sovrappeso?

13 dicembre 2026 · USA, Europa e Trade Republic (TR) · Prova storica sui due titolari

**Terrei invariati i pesi di UNICA.** Il rapporto fra vantaggio previsto e volatilità della differenza migliora in media la stima del rischio di sbagliare il sovrappeso. Il contributo ulteriore dell’incertezza di Toto 2,5B è piccolo e instabile. In 156 decisioni mensili la rete non modifica mai il passaggio al 50/50 rispetto alla stessa regola con i soli dati di mercato. Anche consentendole di variare i pesi gradualmente, il beneficio resta trascurabile e cambia segno fra i panieri.

[Protocollo HF04](https://github.com/AM1975MA/Test/blob/615cb7a2edc3abbf2129defefad5474dc6773b06/docs/perseo/esperimenti/HF04_20261213.md) · [Controprova successiva HF04B](https://github.com/AM1975MA/Test/blob/308d61123d63d1fc04133387603c5cdb149eb109/docs/perseo/esperimenti/HF04B_20261213.md) · [Calcoli congelati e 61 tabelle](https://github.com/AM1975MA/Test/tree/1f05338df490a1811552423af20c661dd1f1f482/research/perseo_20261124/hf_margine) · [Istruzioni e controlli](REPLICA.md)

## 1. Quanto è grande il vantaggio rispetto all’incertezza?

A ogni inizio mese, H identifica l’ETF a cui UNICA assegna più peso, L l’altro. Il margine previsto è il rendimento stimato da T2 per H meno quello per L. Un valore negativo indica che T2 preferisce L. Per stabilire quanto conti il divario, stimiamo la volatilità della differenza tenendo conto della correlazione fra i due ETF. Due titoli possono muoversi molto e procedere quasi insieme.

Il confronto principale riguarda 45 mesi con dati validi per tutti i conti da luglio 2022 a ottobre 2026. La finestra termina alla successiva decisione F7. Le previsioni T2 sono ricostruite in ordine cronologico, la calibrazione usa solo errori già maturati all’inizio di ogni trimestre.

| Misura sui 45 mesi comuni | USA | Europa | TR |
|---|---:|---:|---:|
| Divario previsto assoluto mediano, punti di rendimento | 0,52 | 0,42 | 0,44 |
| Divario realizzato assoluto mediano, punti | 6,62 | 2,91 | 3,33 |
| Semiampiezza mediana della fascia all’80% con Toto, punti | 15,98 | 5,39 | 7,95 |
| Fasce sul divario che escludono lo zero | 0/45 | 0/45 | 0/45 |
| Copertura osservata della fascia con Toto | 80,0% | 82,2% | 77,8% |
| T2 sbaglia il vincitore con margine normalizzato basso | 9/16 | 12/20 | 3/13 |
| T2 sbaglia il vincitore con margine normalizzato alto | 16/29 | 12/25 | 12/32 |

Un margine basso significa che il valore assoluto del divario, diviso per la scala mista del rischio, è sotto o alla mediana locale disponibile all’inizio del trimestre. In Europa la quota di errori di T2 scende dal 60% al 48% passando dal gruppo basso a quello alto. Negli USA resta simile, su TR sale dal 23% al 38%. L’aggiunta di Toto alla scala di volatilità cambia gruppo solo in 3 date USA, 1 europea e 3 TR. La grandezza del margine da sola non distingue in modo uniforme le decisioni affidabili.

La fascia si riferisce alla differenza fra due rendimenti. Il beneficio osservato in [HF03](../hf_affidabilita/README.md) sulle fasce dei singoli titolari europei poteva riguardare anche movimenti comuni. Qui, rispetto alla volatilità storica della differenza, il punteggio d’intervallo con Toto peggiora dell’1,24% negli USA e dell’1,11% in Europa e migliora dello 0,85% su TR. L’inclusione dello zero descrive l’ampiezza delle fasce predittive. L’incertezza statistica sul confronto fra i metodi è misurata separatamente.

[Margini e scale](results/margini.csv) · [Fasce](results/fasce.csv) · [Gruppi](results/gruppi.csv) · [Sette cambi di gruppo](results/cambi_gruppo.csv)

## 2. Quanto aggiunge ogni informazione?

L’obiettivo principale è stimare la probabilità che **il titolo sovrappesato renda meno dell’altro**. È una domanda diversa da quanto spesso T2 indovina il vincitore, perché UNICA può dare più peso a un ETF che T2 ritiene meno promettente.

| Riduzione relativa del punteggio di Brier | USA | Europa | TR |
|---|---:|---:|---:|
| Aggiungere il margine grezzo al controllo di prezzo HF03 | +3,12% | −1,87% | +1,75% |
| Aggiungere il margine normalizzato con volatilità storica | **+1,14%** | **+6,31%** | **+3,62%** |
| Aggiungere poi l’incertezza di Toto | **+0,47%** | **+0,13%** | **+0,14%** |
| Modello completo rispetto al controllo di prezzo HF03 | +4,68% | +4,68% | +5,43% |
| Modello completo rispetto a HF03 con Toto | +1,49% | +6,99% | +4,35% |
| Modello completo rispetto alla frequenza storica locale | +7,70% | −3,17% | +4,47% |

Le prime tre righe sono incrementi successivi con denominatori diversi. Le ultime tre confrontano direttamente il modello completo con ciascun riferimento. Un valore positivo indica probabilità mediamente più vicine agli esiti. La differenza fra il modello completo e il vecchio controllo include anche il margine e la sua normalizzazione.

![Contributo incrementale di Toto e intervalli simultanei al 95%](HF04_Brier.png)

| Contributo specifico di Toto sul Brier | USA | Europa | TR |
|---|---:|---:|---:|
| Mesi con punteggio migliore | 25/45 | 24/45 | 27/45 |
| Variazione media assoluta della probabilità, punti percentuali | 0,32 | 0,38 | 0,26 |
| Miglioramento senza il mese migliore | +0,35% | −0,08% | +0,09% |
| Miglioramento senza i tre migliori | +0,13% | −0,48% | +0,004% |
| Dal 2023 | +0,37% | −0,01% | +0,18% |
| Su mese intero | +0,47% | +0,13% | −0,01% |

Le 36 bande simultanee principali al 95% includono tutte lo zero. Con blocchi di dodici mesi si distingue soltanto il modello completo europeo rispetto al margine grezzo, un confronto che comprende l’effetto della volatilità storica. Anche il beneficio di normalizzare con la sola volatilità cambia segno negli USA togliendo il mese migliore. La stima alternativa basata sulla distribuzione empirica degli errori migliora rispetto alla frequenza locale di 1,13%, 11,52% e 3,41%. Della differenza, il confronto diretto fra scala mista e storica vale −0,29%, +1,23% e +0,39%. Rimane una diagnosi statistica.

[Confronti principali](results/principale.csv) · [Sensibilità](results/sintesi.csv) · [Calibrazione e segnali](results/calibrazione.csv) · [Bande](results/bande.csv) · [Criteri](results/criteri.csv)

## 3. Quanti errori si evitano e quanto valgono?

Con la soglia fissata al 50%, il modello propone pesi pari se ritiene più probabile che H perda contro L. Nei 45 mesi comuni si osserva il seguente esito teorico fra aperture, prima degli attriti e delle difese. Il contributo del sovrappeso rispetto al 50/50 è il divario realizzato moltiplicato per la quota di H eccedente il 50%.

| Quando il modello propone il 50/50 | USA | Europa | TR |
|---|---:|---:|---:|
| Segnalazioni | 6 | 15 | 17 |
| Casi in cui effettivamente H rende meno | 1 | 5 | 9 |
| Contributo medio del sovrappeso quando H vince, punti | +1,94 | +1,06 | +2,37 |
| Contributo medio quando H perde, punti | −2,05 | −0,44 | −0,96 |
| Contributo medio del sovrappeso su tutte le segnalazioni, punti | **+1,28** | **+0,56** | **+0,60** |

**Il caso TR spiega perché la frequenza può ingannare.** Si sarebbero evitate 9 perdite su 17 mantenendo pesi pari. Si sarebbero anche sacrificati 8 guadagni che, in media, valevano più del doppio delle perdite. Nel complesso la riduzione del sovrappeso costava circa 0,60 punti per finestra segnalata. La tabella scompone il rendimento lordo di una singola decisione e non si somma direttamente al CAGR.

Anche osservando solo il segno delle previsioni, il sovrappeso di UNICA mantiene un contributo lordo medio positivo quando T2 preferisce l’altro ETF. Lo scarto è +0,58 punti su 35 casi USA, +0,27 su 38 europei e +0,20 su 29 TR. La semplice discordanza non è un motivo sufficiente per cambiare il piano.

[Attribuzione del sovrappeso](results/sovrappeso.csv) · [Probabilità prima dell’esito](results/previsioni.csv) · [Esiti per finestra](results/esiti.csv.gz)

## 4. Quale integrazione regge sul conto?

I conti simulati includono 58 mesi da gennaio 2022 al 2 novembre 2026, anche quando manca un esito predittivo completo. Nei primi sei mesi le regole studiate mantengono UNICA. Poi ci sono 52 decisioni mensili per conto, 51 con entrambe le posizioni attive. Il piano si mantiene fino alla successiva decisione F7. Il filtro richiede che anche il controllo di prezzo di HF03 proponga il 50/50.

| Scarto di CAGR rispetto a UNICA, punti percentuali annui | USA | Europa | TR |
|---|---:|---:|---:|
| 50/50 quando il rischio supera il 50% | −2,79 | −1,47 | −0,93 |
| 50/50 solo se concordano entrambi i modelli | −1,63 | −1,07 | −0,45 |
| Riduzione graduale del sovrappeso, prova successiva | −3,99 | −0,72 | −1,57 |

Le regole dirette modificano 7, 20 e 20 piani, il filtro 3, 13 e 16. In ognuno dei 24 confronti fra strategie con e senza Toto, considerando le due regole, i tre conti e i quattro scenari, coincidono ordini, posizioni, log mensili e patrimonio. I 45 confronti economici principali con varianza positiva includono lo zero e gli altri sei sono identici. Nessuna regola supera i criteri. Il massimo ribasso europeo si riduce di circa 1,38 punti con la regola diretta e di 1,37 col filtro. Il beneficio sul rischio è trascurabile negli altri due conti.

### HF04B · Quanto costa togliere la soglia?

Visti gli esiti di HF04, abbiamo registrato una sola prova aggiuntiva. Se la probabilità di errore è p, resta la frazione 1−p del sovrappeso. Un peso iniziale del 75% con rischio stimato del 40% diventa 65%. Il capitale complessivo destinato ai due ETF rimane invariato. Si confrontano la frequenza locale, il modello con volatilità storica e quello completo con Toto.

| Effetto di Toto rispetto alla stessa regola graduale senza rete | USA | Europa | TR |
|---|---:|---:|---:|
| Variazione assoluta media del peso, punti percentuali | 0,069 | 0,088 | 0,055 |
| Variazione assoluta massima del peso, punti percentuali | 0,347 | 0,518 | 0,202 |
| Scarto di CAGR, **punti base annui** | +0,16 | +1,72 | −0,53 |
| Saldo logaritmico senza i tre mesi più favorevoli | negativo | negativo | negativo |

Toto cambia il peso in tutte le 51 decisioni applicabili per conto, sempre di poco. Le 27 bande simultanee della controprova includono lo zero. Rispetto a UNICA, il calo massimo peggiora di 3,24 punti negli USA, migliora di 1,89 in Europa e 0,42 su TR. Lo scarto di CAGR rispetto a UNICA resta negativo in tutti e tre anche con costi maggiorati e ritardo combinati. Si tratta di simulazioni al netto degli attriti previsti, prima delle imposte.

[Percorsi con soglia](results/conto_confronti.csv) · [Parità con e senza rete](results/conto_parita_rete.csv) · [Pesi graduali](results/B_pesi.csv) · [Percorsi graduali](results/B_confronti.csv) · [Effetti lordi](results/B_movimenti.csv)

## 5. Decisione di ricerca

Conservare il margine normalizzato per la diagnosi e le fasce individuali di HF03 in osservazione. L’informazione aggiunta da Toto per individuare il sovrappeso errato rimane inconclusiva. Respinte le regole di riequilibrio provate. ORIG, F7, UNICA e le difese restano invariati.

Per una prova futura l’obiettivo più utile è il valore netto del sovrappeso. Stimare separatamente la probabilità di perdere e l’entità dei guadagni e delle perdite. Confrontare il rendimento atteso di mantenere il piano con quello di ridurlo, includendo il costo del passaggio e del possibile ripristino. La distinzione conta anche a parità di probabilità, come mostra il caso TR. Questo obiettivo non è stato addestrato in HF04.

Il campione è piccolo e riutilizza lo storico di HF01–03. Europa e TR condividono esposizioni. I dati della rete e le revisioni dei prezzi non certificano la disponibilità effettiva all’epoca. Nessun risultato è prospettico e nessuna operazione reale è stata effettuata.
