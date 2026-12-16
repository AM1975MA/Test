# Perseo · ET64–66 · Quanto vale prevedere il vincitore?

16 dicembre 2026 · USA, Europa e Trade Republic (TR) · [Rapporto interattivo](https://chatgpt.com/library?file_id=libfile_fde3_f-7654938a338c8191a398ecd26fccbaf3_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Scheda iniziale](../../../docs/perseo/esperimenti/2026-12-16_ET64-66_v1.md) · [Convenzioni](convenzioni.md)

**STABILE respinta nei tre panieri. Capacità predittiva aggiuntiva inconclusiva.** UNICA invariata, E14 candidata, V01 ferma e phase1 sospesa. Nessuna modifica operativa. La prova non cambia i due titolari selezionati a inizio piano. Cambia la distribuzione del capitale tra loro. Il risultato di [ET63](../et63/README.md) sulla selezione della coppia resta distinto.

## ET64 · Quale informazione aggiungono le vittorie giornaliere?

Il favorito A ha il maggior peso iniziale. B è il secondo ETF. BASE usa peso, moto, rialzi, volatilità e distanza dai massimi. REL aggiunge la frequenza relativa di vittorie giornaliere di A contro B sulle ultime 21 sedute, REG anche il regime di volatilità del differenziale. L'esito è il rendimento semplice lordo di A meno quello di B tra le aperture di due piani principali, in punti. I nomi rimangono fermi fino alla scadenza per misurare la previsione. I conti possono cambiare prima.

| 58 mesi per mercato | USA | EU | TR |
|---|---:|---:|---:|
| Corrette scegliendo sempre A | 36 | 34 | 24 |
| Corrette BASE → REL | 29 → 27 | 34 → 35 | 32 → 30 |
| A previsto da REL | 37 | 55 | 6 |
| Brier BASE | 0,2657 | 0,2452 | 0,2492 |
| Brier REL | 0,2629 | 0,2423 | 0,2498 |
| Brier della frequenza locale progressiva | 0,2515 | 0,2473 | 0,2497 |
| AUC REL | 0,405 | 0,511 | 0,475 |
| Errore quadratico differenziale REL / zero, punti² | 277,73 / 273,72 | 30,68 / 29,25 | 133,12 / 138,44 |
| Errore quadratico ampiezza REL / media, punti² | 144,65 / 153,02 | 12,77 / 13,30 | 68,39 / 65,98 |
| Copertura banda indicativa 10–90% | 77,6% | 82,8% | 69,0% |

Il Brier misura l'errore quadratico delle probabilità, inferiore è meglio. Una previsione fissa al 50% dà 0,25. L'AUC misura la capacità di ordinare i mesi in cui vince A prima dei mesi in cui vince B. Il livello casuale è 0,5. In EU il 60,3% di scelte corrette di REL vale una sola vittoria in più del favorito fisso. Nell'intersezione di 51 mesi la precisione di REL è 45,1%, 58,8% e 49,0%. Nei 30 mesi rigorosi con entrambi i titolari nella rosa e scadenza coincidente scende a 43,3%, 46,7% e 46,7%.

**Solo 5 decisioni su 174 cambiano verso con l'aggiunta della continuità.** La sola correzione giusta riguarda EU a novembre 2024. Le quattro errate sono USA a ottobre 2023 e agosto 2025, TR a settembre e dicembre 2022. Ciascuna delle cinque probabilità REL è a meno di 1,2 punti percentuali dalla parità. Il controllo momentum a 63 sedute coincide col favorito in 58, 58 e 57 piani. Questi confronti sono fortemente dipendenti.

[Previsioni](out/forecasts.csv) · [Errori e intervalli predittivi](out/scores.csv) · [Risultati per anno](out/forecast_years.csv) · [Decisioni discordanti](out/reversals.csv)

## ET65 · Quando astenersi

DIRETTO segue il vincitore previsto, MARGINE richiede concordanza e oltre 0,60 punti di vantaggio. STABILE richiede anche conferma della direzione e del superamento della soglia in almeno 375 delle 500 ristime a blocchi. Intervento 75/25 e astensione 50/50. La quota di conferme misura sensibilità al campione. Non stima la probabilità di vincere.

| Su 58 mesi | USA | EU | TR |
|---|---:|---:|---:|
| Interventi MARGINE → STABILE | 41 → 15 | 15 → 1 | 48 → 32 |
| Scelte di A / B con STABILE | 9 / 6 | 1 / 0 | 0 / 32 |
| Corrette STABILE | 6/15 | 1/1 | 20/32 |
| Vantaggio lordo medio rispetto a 50/50, punti per piano inclusi i neutri | +0,208 | +0,012 | +0,366 |
| Su 1.000 direzioni casuali, rendimento medio almeno pari | 232 | 507 | 138 |
| Su 1.000 direzioni casuali, accuratezza almeno pari | 872 | 507 | 112 |
| Su 1.000 sottoinsiemi dei mesi MARGINE, rendimento almeno pari | 448 | 294 | 153 |
| Corrette scegliendo i mesi più lontani da 0,5, stessa numerosità | 3/15 | 1/1 | 19/32 |

Ogni sequenza casuale inclina il peso sugli stessi mesi attivi, con identica concentrazione. L'ultima coppia di controlli seleziona invece lo stesso numero di mesi da MARGINE dopo aver osservato la numerosità attiva. Le 1.000 repliche condividono lo storico. Il numero di sequenze che superano il modello non è una probabilità di successo futura. Sui 51 mesi comuni, con le estrazioni originali ET63, 230, 501 e 199 raggiungono il rendimento STABILE. Sui 30 rigorosi diventano 209, nessuna misura EU per assenza di attività, e 600. Su TR la precisione scende a 9/18. Il mese europeo unico non consente una stima affidabile.

[Stabilità](out/stability.csv) · [Decisioni](out/directions.csv) · [Confronti casuali](out/monkeys.csv) · [Pari numerosità](out/equal_count.csv) · [Percorsi](tables/)

## ET66 · Che cosa rimane sul conto

CAGR simulato con attriti, prima delle imposte. Inizializzazione nel 2020 con 10.000 unità per mercato. Le nuove regole si applicano dal primo piano del 2022. Misura principale tra la prima apertura di gennaio 2022 e quella del 2 novembre 2026. A ogni primo cambio di coppia o ruolo si torna alla prescrizione E14 per il resto del mese, incluso nel controllo PARI. La variante CONTINUO mantiene l'equiponderazione anche sui nuovi titolari. Le protezioni del motore restano attive.

| Misura | USA | EU | TR |
|---|---:|---:|---:|
| UNICA | 50,30% | 24,36% | 43,69% |
| E14 | 56,87% | 25,16% | 54,44% |
| PARI, 50/50 con ripristino | 46,61% | 21,74% | 52,87% |
| CONTINUO, 50/50 ET35 | 46,61% | 21,74% | 48,62% |
| DIRETTO | 57,79% | 24,80% | 49,07% |
| MARGINE | 54,96% | 21,05% | 50,38% |
| **STABILE** | **49,22%** | **21,90%** | **52,23%** |
| STABILE con astensione su E14 | 54,10% | 25,16% | 52,67% |
| Calo massimo STABILE / E14 | −21,81% / −20,98% | −15,56% / −17,33% | −23,38% / −26,25% |
| Ordini STABILE / E14 | 314 / 323 | 251 / 257 | 354 / 350 |
| Turnover annuo STABILE / E14 | 23,21× / 24,41× | 18,88× / 20,22× | 28,40× / 29,06× |

| Criterio per STABILE, scarti in punti | USA | EU | TR |
|---|---:|---:|---:|
| ΔCAGR vs E14, minimo +0,50 | −7,65 | −3,26 | −2,21 |
| ΔCAGR vs PARI, minimo +0,50 | +2,61 | +0,16 | −0,64 |
| ΔCAGR vs E14 con costi doppi | −7,11 | −2,92 | −1,96 |
| ΔCAGR vs E14 con ritardo | −5,66 | −2,05 | −0,82 |
| ΔCAGR vs E14 con stress congiunto | −5,23 | −1,77 | −0,65 |
| Miglioramento del calo massimo vs E14, minimo −1 | −0,83 | +1,77 | +2,87 |
| Δ crescita log annua vs E14, intervallo simultaneo 95% | −5,00 [−17,87, +7,88] | −2,64 [−8,81, +3,54] | −1,44 [−14,91, +12,03] |
| Δ crescita log annua vs PARI senza i tre contributi migliori | −1,81 | +0,001 | −2,55 |

Le soglie economiche falliscono anche se i cali massimi restano nei limiti. Includendo l'avvio comune dal 2020, STABILE cresce del 45,74%, 19,17% e 35,09% contro E14 al 50,98%, 21,41% e 36,47%. Dal 2024, 66,06%, 24,89% e 71,61% contro 76,99%, 29,39% e 81,01%. Prezzi e universi storici non certificati. I valori assoluti elevati richiedono cautela.

[Conti per periodo e scenario](out/accounts.csv) · [Anni](out/annual.csv) · [Soglie](out/contrasts.csv) · [Contributi](out/contributions.csv) · [Bande](out/bands.csv) · [Ordini e capitale giornaliero](tables/)

## Dove si perde il vantaggio su TR

[Diagnosi registrata a risultati noti](diagnosi.md). A differenza della misura predittiva, il conto applica il peso modificato solo finché i nomi e i ruoli non cambiano. In 18 piani TR avviene un cambio, di cui 9 con STABILE attivo. USA ed EU non hanno cambi analoghi nei 58 mesi. Lo stesso 50/50 con e senza ripristino produce quindi risultati diversi solo su TR.

| TR, contributi al differenziale annuo log rispetto a PARI | Piani | Corrette | Coppia fissa lorda | Conto simulato |
|---|---:|---:|---:|---:|
| Attivi con cambio | 9 | 8 | +4,69 | −0,20 |
| Attivi senza cambio | 23 | 12 | −0,80 | −0,20 |
| Neutri | 26 | — | 0,00 | −0,03 |
| Totale, punti prima dell'arrotondamento delle righe | 58 | 20 | +3,89 | −0,42 |

L'esito lordo positivo è concentrato nelle posizioni che cambiano prima della scadenza. Il caso maggiore è il piano del 3 gennaio 2024. Il primo cambio è già il 4 gennaio. Con la coppia fissa fino al 2 febbraio il vantaggio lordo sarebbe di 9,09 punti nel mese. Il contributo alla crescita log annua passa da +1,87 a −0,12 punti. La differenza fra i due percorsi include anche difese, esposizione, costi e ordini. I dati non permettono di assegnarla tutta ai cambi. Classificare i mesi in anticipo secondo la futura presenza di un cambio introdurrebbe informazione successiva. Le differenze residue nei mesi neutri includono gli effetti dei patrimoni di partenza e dei costi fissi.

In TR B vince 20 volte su 32 nei mesi attivi e 14 su 26 negli altri. In USA la variante secondaria REG raggiunge il 63,61% di CAGR. Si discosta da DIRETTO solo in settembre 2022, gennaio 2024 e agosto 2025. Peggiora il calo massimo di 1,38 punti rispetto a E14 e il differenziale annuo log rispetto a E14 scende da +4,21 a −3,15 punti togliendo i tre maggiori contributi. Nessun recupero di una regola dopo aver visto i risultati.

[Raccordo mensile](out/bridge_months.csv) · [Somme](out/bridge.csv) · [Frequenze di B](out/win_B.csv) · [Sensibilità REG](out/reg_sensitivity.csv)

## Verifica e replica

- [Base immutabile](https://github.com/AM1975MA/Test/tree/570d8e527c20cce18e268def902aab0cf7efc724) e [convenzioni](https://github.com/AM1975MA/Test/commit/83b70e03d032fe93676e8a389da26443a6cc1d7d). [Pannello e parità](https://github.com/AM1975MA/Test/commit/05a7101d04fa6e1f6c9e0f39868d0870a588f80a) · [Previsioni prima del confronto](https://github.com/AM1975MA/Test/commit/abf14c1881fca7f58e02b672c1a7e9fb1499594e) · [Conti](https://github.com/AM1975MA/Test/commit/a6bdd2237d9cf5c0f0283792166a2cf49f2af5a0) · [Misure e scheda della diagnosi](https://github.com/AM1975MA/Test/commit/bf7e753dbcd3e7acdfc7994bb3c33cc271fa3cb8) · [Verifiche](https://github.com/AM1975MA/Test/commit/cf04dab3c43e7a59404232431139375e7898e794).
- [246 piani](out/signals.csv) dal 2020 a ottobre 2026. Due esiti EU assenti, maggio e giugno 2020, esclusi solo dall'apprendimento. Minimo 17 sedute congiunte su 21 e 49 su 63. In cinque piani europei di gennaio l'informazione del piano è datata 31 dicembre e la chiusura del 30. Entrambe precedono l'apertura. I tre mercati pesano ugualmente nella stima espansiva, senza il mese precedente né esiti in scadenza dal primo del mese in avanti.
- [36 controlli](out/parity.csv) superati. Scarto massimo sul patrimonio rispetto a ET55 di 5,01×10⁻⁹ unità. Con 15 punti base per lato e 1 unità per ordine, stress a 30 punti base, ritardo di una seduta e combinazione con 10 punti base sugli stop. 144 percorsi, 249.696 valorizzazioni, 66.076 eseguiti simulati includendo avvio, confronti e stress. Non sono osservazioni statistiche indipendenti.
- Due famiglie di 12 e 15 confronti appaiati. 12.000 campioni circolari comuni per lunghezza, massimo assoluto standardizzato al 95%. Nessuno dei 27 intervalli principali a sei mesi esclude lo zero. Solo Brier USA rispetto a BASE esclude zero a dodici mesi, senza conferma a tre e sei. Nessuna correzione per l'intera storia di ricerca. Precedenti risultati e vincitori già osservati. Sono conclusioni retrospettive.
- Replica integrale con 37 output identici per SHA-256. Controllo indipendente di un secondo agente su segnali, 522 previsioni con ottimizzatore diverso, 29.000 ristime REL con campioni espliciti e 432 riepiloghi contabili. Nessuna divergenza di decisione. La replica autonoma in [verify.py](verify.py) include un secondo calcolo delle stime puntuali con BFGS e minimi quadrati aumentati, scarto inferiore a 1,6×10⁻⁸ nelle probabilità. La revisione interna al progetto non certifica l'universo dei fondi, gli orari, i prezzi eseguibili o le rettifiche.
- Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Linux, asserzioni attive. Ripristinare gli archivi privati Perseo_ET12_ET14_Ricerca.zip, Perseo_ET20_Ricerca.zip e Perseo_Q_Ricerca_20261213.zip da /ETF in research/perseo_20261124/et/inputs/ETF. Impronte in [ET55](../et55/inputs.sha256), [dipendenze](inputs.sha256) e [output](SHA256SUMS). Nessun prezzo originale negli ordini archiviati. Dalla cartella research/perseo_20261124/et eseguire i comandi seguenti. L'ultimo controllo strutturale richiede lxml.

```bash
bash et64/replica.sh
python et64/mobile.py
python et64/qa.py
```

Per controllare le sole tabelle già salvate, senza archivi di prezzo, eseguire `(cd et64 && sha256sum -c SHA256SUMS)`. Per la verifica numerica usare una copia pulita, `OPENBLAS_NUM_THREADS=1 python et64/verify.py`. Lo script rigenera le quattro tabelle della diagnosi.

## Ripresa

[Registro vuoto delle previsioni](out/future_schedule.csv) e [registro separato degli esiti](out/future_outcomes.csv) per i 24 mesi da gennaio 2027 a dicembre 2028 su ciascun paniere. Sono modelli da copiare, senza previsioni o automazioni. Salvare impronta dei dati, codice, segnali, ora UTC e scelta prima dell'apertura, anche se neutra. Registrare l'esito solo dopo la successiva apertura principale collegandolo all'impronta della previsione. Mantenere i mesi mancanti espliciti. Riesame dopo la maturazione dell'ultimo piano. Servono archivi aggiornati per implementare il calcolo futuro.

**Proposta da registrare separatamente.** Stimare il beneficio netto del cambio di peso fino al primo fra sostituzione, inversione dei ruoli e piano seguente. Generare esiti appaiati a stato iniziale identico con difese e costi E14. La data futura dell'evento può determinare l'esito, mai la decisione iniziale. Confrontare anche con il semplice mantenimento del peso e la scelta fissa di B. Nessun avvio automatico.
