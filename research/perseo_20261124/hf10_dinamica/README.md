# Perseo HF10 · La stabilità della crescita aiuta a scegliere fra ETF vicini?

13 dicembre 2026 · [Protocollo prima degli esiti](https://github.com/AM1975MA/Test/blob/6c0c4beea5964e58c2bf1ce104a9c103f1ce1400/docs/perseo/esperimenti/HF10_20261213.md) · [Approfondimento HF10B](https://github.com/AM1975MA/Test/blob/bba090c778365254813798e1d4dec75d8539e14f/docs/perseo/esperimenti/HF10B_20261213.md) · [Calcoli congelati](https://github.com/AM1975MA/Test/tree/947fe929f71a125c0a92df44665a92b653d7d9d6/research/perseo_20261124/hf10_dinamica) · [Metodo e replica](REPLICA.md) · [Rapporto interattivo da scaricare](Perseo_HF10.html)

**Variazione e Dinamica sono respinte per la candidatura V01. Manteniamo UNICA.** Aggiungere il cambiamento della stabilità e poi la sua accelerazione peggiora in tutti e tre i panieri sia la previsione del sorpasso tra titoli ravvicinati sia il risultato del conto rispetto al solo livello. Le differenze predittive fra vicini restano compatibili con zero. Manca una prova di utilità, e il vantaggio USA di Variazione si inverte togliendo una sola scelta.

## Quanto aggiunge alla classifica

Un ETF può salire regolarmente ma cominciare a perdere continuità. Misuriamo la regolarità dei rialzi su 20, 40 e 60 sedute, in tratti da cinque. Per ciascun orizzonte confrontiamo il valore attuale con quelli di 20 e 40 osservazioni prima. Il primo cambiamento misura il miglioramento o il deterioramento. L’accelerazione misura se quel cambiamento si rafforza. Può essere positiva anche se il livello è ancora in calo.

Il controllo conosce posizione, distacco, rendimento passato su più orizzonti, volatilità, stabilità del percorso e livello della crescita regolare. Stimiamo i sorpassi fra posizioni consecutive al piano F7 successivo. Su 51 mesi comuni troviamo 255 coppie con distacco piccolo per paniere. Due confronti dello stesso mese possono includere un ETF in comune.

| Aumento relativo dell’errore fra vicini | USA | Europa | TR |
|---|---:|---:|---:|
| Probabilità di sorpasso, aggiungendo la variazione | 0,68% | 1,75% | 2,17% |
| Probabilità di sorpasso, aggiungendo anche l’accelerazione | 0,79% | 2,34% | 2,86% |
| Differenziale di rendimento, aggiungendo la variazione | 1,43% | 1,35% | 0,13% |
| Differenziale di rendimento, aggiungendo anche l’accelerazione | 1,05% | 1,67% | 0,81% |

Un aumento indica una previsione peggiore. L’errore di Brier con entrambe le misure passa da 0,2600 a 0,2621 negli USA, da 0,2533 a 0,2593 in Europa e da 0,2555 a 0,2627 su TR. L’aumento mantiene il segno dal 2023, nelle coppie senza lacune e sulle rettifiche D2. L’accelerazione riduce di 0,38% l’errore sul differenziale USA rispetto alla sola variazione. Rimane peggiore del controllo.

Nessun vantaggio ha un limite inferiore simultaneo positivo nei 36 confronti. Tra tutte le coppie, su TR, aggiungere l’accelerazione alla variazione peggiora la previsione del differenziale con intervallo sotto zero per blocchi di sei mesi. Questo risultato perde supporto con tre mesi e su D2. La correlazione media di rango sale di poco con Dinamica ma la quota dei due migliori ETF futuri intercettata scende dal 23,5 al 21,6% negli USA, dal 33,3 al 31,4% in Europa e dal 18,6 al 17,6% su TR.

[Errori](results/errori.csv) · [Intervalli](results/pred_bande.csv) · [Primi due](results/top2.csv) · [Coppie per mese](results/base_coppie.csv.xz)

## Quale piano sarebbe cambiato

Per il conto proviamo regole semplici distinte dalle regressioni usate per misurare l’informazione. Un ETF può sostituire un titolare di UNICA nella stessa fascia di punteggio se il vantaggio giustifica il costo e supera i vincoli. Pesi invariati. Ogni variante segue poi il proprio percorso, con gli stop previsti. I confronti sono in punti di CAGR netto simulato rispetto a UNICA sui 58 mesi dal 3 gennaio 2022 al 2 novembre 2026. CAGR di UNICA pari a 50,30% USA, 24,36% Europa e 42,65% TR.

| Regola di scelta | USA | Europa | TR |
|---|---:|---:|---:|
| Livello sui tre orizzonti | +3,75 | −1,20 | −0,25 |
| **Variazione**, livello e cambiamento | **+3,30** | **−1,85** | **−0,64** |
| **Dinamica**, anche accelerazione | **+0,04** | **−4,38** | **−1,34** |
| Dinamica solo a 20 sedute | −3,31 | −7,31 | −2,35 |
| Dinamica solo a 40 sedute | +3,68 | −0,18 | −1,03 |
| Dinamica solo a 60 sedute | +5,86 | −4,37 | −0,69 |
| Insieme di HF08, volatilità e percorso | +0,31 | −2,37 | −1,22 |
| Settimane di HF09, solo livello a 60 | +5,94 | −3,49 | +0,96 |
| Filtro, Settimane se il titolare peggiora e lo sfidante migliora a 60 | 0,00 | +0,13 | 0,00 |

Le due candidate cambiano entrambe 6 piani negli USA, 16 in Europa e 6 su TR. Divergono fra loro solo due volte in ogni mercato. A stato iniziale comune, l’effetto medio dopo il preventivo di transizione è +3,85 / −16,62 / −0,24 punti base per mese per Variazione e +6,39 / −37,81 / +0,35 per Dinamica. Su 13 sostituzioni valutabili di Dinamica in Europa, 8 guadagnano. Le altre perdono abbastanza da annullare il vantaggio. I soli successi non misurano il valore della decisione.

## Perché fermarsi prima di V01

| Verifica | Variazione, USA / Europa / TR | Dinamica, USA / Europa / TR |
|---|---:|---:|
| ΔCAGR contro F7, minimo 0 pp | +6,87 / −1,27 / +0,54 | +3,61 / −3,81 / −0,16 |
| Peggiore ΔCAGR dei tre stress, minimo 0 pp | +3,04 / −1,94 / −0,59 | −0,13 / −4,62 / −1,25 |
| ΔCAGR dal 2023, minimo 0 pp | +4,38 / −3,91 / −0,68 | −0,43 / −6,99 / −1,68 |
| ΔCAGR peggiore togliendo una scelta, richiesto positivo | −0,33 / −3,02 / −1,96 | −1,74 / −5,53 / −2,65 |
| Saldo log cumulato senza i tre mesi più favorevoli, richiesto positivo | −0,092 / −0,144 / −0,082 | −0,084 / −0,245 / −0,106 |

Il primo requisito violato è quello predittivo. Sul conto solo Variazione USA raggiunge i +0,50 pp richiesti tra le due candidate. Escludendo la scelta del 2 ottobre 2026 passa da +3,30 a −0,33 pp. Il massimo calo resta entro il punto di tolleranza per entrambe in ogni scenario. Nessuno degli 87 confronti economici offre un limite simultaneo inferiore positivo. Due coincidono con il riferimento perché Filtro non cambia mai il piano negli USA e su TR, senza intervallo stimabile.

Anche i +5,86 pp USA della verifica a 60 sedute restano inferiori ai +5,94 del semplice livello a 60 e il saldo log residuo è −0,056. Scegliere l’orizzonte separatamente per mercato dopo aver letto questi dati renderebbe il risultato ancora meno affidabile.

[Matrice dei criteri](results/criteri.csv) · [Confronti e stress](results/confronti.csv) · [Omissioni](results/omissioni.csv.xz) · [Utilità sullo stesso piano](results/utilita.csv) · [Conti](results/metriche.csv)

## L’avviso su Trade Republic

L’avviso si attiva quando il secondo migliora in media sui tre orizzonti mentre il primo peggiora. Nei duelli vicini vince 19 volte su 41 negli USA (46,3% contro 46,3% senza avviso), 21 su 40 in Europa (52,5% contro 51,2%) e **17 su 27 su TR** (63,0% contro 47,8%). Su TR nel 2022–2023 si osservano otto successi su otto casi. Dal 2024 restano 9 vittorie su 19. Se anche l’accelerazione deve concordare, i successi scendono a 4 su 12 su tutto il campione TR.

**Verifica esplorativa HF10B dopo aver visto i conteggi.** L’indicatore binario non migliora la previsione del sorpasso su TR. Il Brier aumenta di 0,000515 sul controllo. Usando il massimo budget di preferenza di HF08, il confronto fra posizioni adiacenti nella stessa fascia produce soltanto sei scelte possibili sui tre conti. Si tratta di una diversa regola rispetto a Filtro, che richiede anche il livello superiore a 60 sedute e applica il relativo preventivo.

| Paniere | Data del piano | Rango prima → dopo | Peso conservato | Effetto sul periodo in pp |
|---|---|---:|---:|---:|
| USA | 2 settembre 2026 | 1 → 2 | 25% | −0,81 |
| Europa | 1 dicembre 2025 | 8 → 9 | 66,7% | −6,76 |
| Europa | 1 luglio 2026 | 5 → 6 | 66,7% | −5,11 |
| TR | 2 febbraio 2022 | 2 → 3 | 25% | +0,38 |
| TR | 3 maggio 2022 | 1 → 2 | 75% | +1,89 |
| TR | 5 gennaio 2026 | 1 → 2 | 75% | −3,35 |

L’effetto misura il differenziale tra le aperture dei due piani F7 consecutivi, moltiplicato per il peso e depurato del preventivo di transizione, a parità di stato iniziale. Le tre scelte TR includono due guadagni che insieme valgono meno dell’unica perdita. Non si può stimare da questi casi il rendimento di un conto autonomo. La capacità predittiva dell’avviso resta **inconclusiva**. Nessuna modifica alla strategia, nessun ingresso in V01. Per riconsiderarlo servirebbero nuovi casi realmente utilizzabili, registrati prima di conoscerne l’esito.

[Avvisi per anno](results/avviso_anni.csv) · [Scelte ammissibili](results/avviso_azioni.csv) · [Bande dell’avviso](results/avviso_bande.csv) · [Calcolo delle sei righe](lettore.py)
