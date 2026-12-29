# F06D · Perché il grafico sembra fermo fino al 2024

**Il conto TR con H ed EJ resta quasi venti mesi sotto il massimo del 21 aprile 2022.** Quel giorno vale 13.077,65 €. Scende del 21,12% fino al 20 dicembre e supera di nuovo il massimo il 14 dicembre 2023, a 13.165,33 €. Questo spiega come sia possibile vedere una lunga pausa sul grafico anche con un rendimento del 58,49% nel 2023, anno partito da appena 10.716,07 €.

Nei primi tre anni il capitale cresce del 7,16% complessivo, pari al 2,33% annuo. Comprare e mantenere il riferimento ampio I avrebbe dato il 25,43%, pari al 7,84% annuo, con un calo massimo più profondo, −30,84% contro −21,60%. Il divario si apre nel 2021. Nel 2020 e nel 2022 H con EJ rende più di I.

| TR, scenario centrale | H con EJ | Saldo in € | Passivo I | Saldo in € |
|---|---:|---:|---:|---:|
| 2020 | +9,52% | 10.952 | +5,15% | 10.515 |
| 2021 | +4,96% | 11.495 | +35,51% | 14.248 |
| 2022 | −6,78% | 10.716 | −11,96% | 12.543 |
| 2023 | +58,49% | 16.984 | +19,54% | 14.995 |
| 2024 | +65,16% | 28.051 | +31,18% | 19.670 |
| 2025 | +48,32% | 41.606 | +3,57% | 20.372 |
| Gennaio–ottobre 2026 | +64,88% | 68.600 | +16,12% | 23.655 |

Rendimenti simulati sui piani congelati di [F06](../f06/README.md). I conti partono da 10.000 e proseguono senza azzeramenti. Ogni anno va dalla prima apertura alla prima apertura dell'anno seguente. Il 2 novembre 2026 serve soltanto a valutare il saldo di ottobre. [Protocollo](PIANO.md) · [Saldi e recuperi TR](risultati/cataloghi_TR.csv)

## Nel 2021 il conto ha partecipato poco al rialzo

H con EJ aveva posizioni al termine di 251 sedute su 255 e l'esposizione media stimata era l'87,33%. Il denaro fermo da solo non spiega il divario. Ecco cosa cambia passando dall'indice al conto.

| TR | Indice ideale | Piano H ideale | Stesso piano ritardato | EJ senza costi | EJ con costi |
|---|---:|---:|---:|---:|---:|
| 2020 | +7,94% | −10,55% | −3,52% | +15,94% | +9,52% |
| 2021 | +38,80% | +14,50% | +22,75% | +9,82% | +4,96% |
| 2022 | −12,76% | −9,88% | −6,79% | −1,48% | −6,78% |
| 2020–22 | +30,70% | −7,69% | +10,40% | +25,44% | +7,16% |
| 2023 | +21,04% | +73,69% | +86,67% | +66,54% | +58,49% |

- Nel 2021 il primo ETF del piano, che può cambiare ogni seduta, contribuisce per −18,20 punti logaritmici rispetto all'indice per la sua quota. Il secondo contribuisce per −1,05. Nel 2023 i contributi diventano +31,60 e +4,51. La prima posizione ha anche un peso maggiore. Questi numeri misurano il contributo alle variazioni relative, senza isolare l'effetto del peso da quello della scelta.
- Nel 2021 il piano ritardato al +22,75% scende al +9,82% nel conto senza costi. Rimangono le regole di protezione, le quote intere, le limitazioni di cassa e di volume e la diversa frequenza dei ribilanciamenti. Il confronto non assegna la differenza a una sola regola.
- Nel 2023 tre strumenti producono il 75,70% della somma degli utili dei soli strumenti in guadagno, contro il 53,44% nel 2021. Una sostituzione indiscriminata con l'indice avrebbe rinunciato a parte di quel rialzo. La capacità di riconoscere prima i periodi favorevoli resta da verificare.

[Attribuzione](risultati/attribuzione.csv) riporta i rendimenti percentuali composti e, separatamente, i contributi in punti logaritmici. Le sei colonne con suffisso `_log` si sommano a 100 × log naturale del rapporto fra saldi EJ. Si riprendono da F06 le componenti di indice, cassa, prima e seconda posizione e ritardo. Il residuo viene ricalcolato per EJ. I due piani ideali riequilibrano le quantità frazionarie a ogni apertura. Il piano ritardato parte liquido nella prima seduta.

## Quanto pesano le operazioni

Nel 2020–22 TR con EJ deteneva posizioni a fine seduta 728 volte su 766. Su 48 strumenti e 357 movimenti simulati, per 883.105 € di acquisti e vendite complessivi, gli stessi ordini hanno generato 2.451,59 € lordi. Da questi vanno sottratti 357 € di commissioni fisse, 1.324,66 € di attrito proporzionale e 53,86 € di slittamento sugli stop e sulle uscite in coda. Restano **716,07 €**, con arrotondamento solo alla fine. Questi importi derivano dal modello dei costi di F06.

Il calcolo successivo riesegue ogni conto da 10.000. Al variare dei costi cambiano anche le quantità acquistabili e le operazioni successive. Per questo gli effetti dei singoli interventi non si sommano.

| Un intervento alla volta su TR | 2020–22 | 2023 | 2024–ottobre 2026 |
|---|---:|---:|---:|
| H con EJ | +7,16% | +58,49% | +303,91% |
| Senza commissione fissa | +10,53% | +61,13% | +310,44% |
| Senza attrito proporzionale | +20,81% | +64,37% | +355,20% |
| Senza slittamento | +7,55% | +58,71% | +306,57% |
| Senza seduta aggiuntiva di ritardo | +2,84% | +62,07% | +319,81% |
| Senza stop e avvisi collegati | −9,24% | +57,73% | +205,54% |
| Tutti i costi azzerati | +25,44% | +66,54% | +363,79% |
| Tutti i costi e ritardo azzerati | +19,76% | +70,15% | +378,12% |

Nel primo triennio il conto senza costi arriva a 12.543,79 €, appena 31 centesimi sopra I con costi. La coincidenza finale nasconde il forte ritardo nel 2021. La rimozione degli stop nel triennio porta il calo massimo a −34,10%. Ridurre le compravendite superflue e misurare la partecipazione ai rialzi meritano una prova dedicata. L'eliminazione delle protezioni ha peggiorato il risultato in questa simulazione.

[Flussi e concentrazione](risultati/flussi.csv) · [Interventi TR](risultati/varianti_TR.csv) · [USA](risultati/varianti_USA.csv) · [EU](risultati/varianti_EU.csv)

## Il problema dipende anche dal catalogo

| 2020–22 centrale | H con G | H con EJ | H con EK | BP con EJ | Passivo I | Metà EJ sopra I |
|---|---:|---:|---:|---:|---:|---:|
| TR | +0,12% | +7,16% | +2,13% | +19,09% | +25,43% | 5/30 |
| USA | +123,52% | +95,62% | +90,24% | +86,96% | +23,72% | 22/30 |
| EU | +14,55% | +17,19% | +8,50% | −2,45% | +9,72% | 2/30 |

Nel solo 2021 **nessuna delle 30 metà TR con EJ supera I**. Venti sono positive, la mediana è +3,54%. Nel 2023 ne prevalgono 18 e fra gennaio 2024 e ottobre 2026 ne prevalgono 26. Sul 2020–23 il catalogo intero batte I (+69,84% contro +49,95%), ma soltanto 9 metà ci riescono. Le metà sono sottoinsiemi sovrapposti degli stessi mercati e periodi. I conteggi sono descrittivi.

Nel 2020–22 TR con EJ registra +7,16% in c1, +13,40% in c2, −2,09% in s1 e +2,66% in s2. Le metà sopra I sono rispettivamente 5, 4, 1 e 1. Sia il divario iniziale sia la sensibilità agli attriti sono presenti anche cambiando le ipotesi di esecuzione.

| Catalogo | Conti interi | Sottoinsiemi |
|---|---|---|
| TR | [Saldi](risultati/cataloghi_TR.csv) | [Metà](risultati/meta_TR.csv) |
| USA | [Saldi](risultati/cataloghi_USA.csv) | [Metà](risultati/meta_USA.csv) |
| EU | [Saldi](risultati/cataloghi_EU.csv) | [Metà](risultati/meta_EU.csv) |

## Definizioni e controlli

- H e BP sono i piani già disponibili in F06. G corregge la conferma successiva allo stop. EJ misura il primo stop dal prezzo pagato e rinvia gli incrementi dopo un avviso. EK rinvia gli incrementi sotto il prezzo del primo acquisto. L'indice ideale è investito al 100% e reinveste le distribuzioni. I usa lo stesso riferimento con un acquisto su quote intere, obiettivo di impiego del 95% stimato alla vigilia, nessuna riduzione aggiuntiva, nessuno stop. Nel motore F06 il primo acquisto TR avviene il 30 gennaio 2020 sia per H con EJ sia per I.
- Il costo fisso è di un'unità per movimento. In c1 e c2 l'attrito proporzionale è 15 punti base, lo slittamento 10 e il limite di volume 10%. In s1 e s2 sono rispettivamente 30, 50 e 1%. Il numero indica una o due sedute di ritardo aggiuntivo. In TR le distribuzioni sono accantonate nel saldo e non spese. EU e USA usano prezzi rettificati. In EU il piano ideale ha quattro intervalli con almeno un'apertura mancante e l'indice due, gestiti come in F06.
- Il massimo calo è misurato fra aperture con massimo inizializzato sul primo saldo della finestra. Il recupero riporta la prima apertura successiva al minimo che raggiunge di nuovo il picco, anche dopo la finestra. La cella resta vuota se non avviene entro il campione. Il CAGR usa i giorni effettivi divisi per 365,2425. Le finestre 2026 sono parziali.
- I flussi assommano variazioni di prezzo, distribuzioni, differenze tra prezzi di esecuzione e aperture, spese. Il lordo a ordini invariati restituisce le spese e lo slittamento, mantenendo le uscite alle soglie effettive prima dello slittamento. L'esposizione media è una stima a prezzi d'apertura delle quantità rimaste dopo le operazioni della giornata, in rapporto al saldo d'apertura. La concentrazione si basa sul contributo netto cumulato di ogni strumento nella finestra.
- Le dodici repliche H con EJ coincidono con F06 nei saldi e negli ordini. I conti G, EK, BP e le 90 metà si rileggono direttamente dal fascicolo. La riconciliazione giornaliera di cassa, distribuzioni e posizioni su H con EJ e su I in c1 ha tolleranza 0,000001. Le annualità erano già visibili prima di questa diagnosi. Non sono una nuova prova indipendente né risultati di negoziazione reale.

## Replica locale

Usare la radice di Perseo_F06.zip verificato come `orig`, con impronta in [PIANO.md](PIANO.md). Eseguire dalla directory contenente `orig` e `f06d`, con Python 3.12.16, NumPy 2.3.5 e pandas 2.2.3. Il codice imposta un solo thread. Tenere privati i file NPZ.

```bash
set -euo pipefail
unset PYTHONOPTIMIZE
(cd orig && sha256sum --quiet -c CONTENUTI.sha256)
D=$(mktemp -d)
python3 -B f06d/calcola.py orig "$D/privato" "$D/risultati"
diff -qr f06d/risultati "$D/risultati"
(cd "$D/privato" && sha256sum -c ../risultati/privati.sha256)
```

[Codice](calcola.py) · [Controlli](risultati/repliche.csv) · [Impronte degli output privati](risultati/privati.sha256)
