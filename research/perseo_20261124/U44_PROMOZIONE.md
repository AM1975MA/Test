# U44, riferimento di ricerca

28 novembre 2026. Perseo adotta U44 con addestramento locale per ciascun paniere come riferimento per gli esperimenti successivi. La decisione accetta il lieve deterioramento del massimo drawdown su Europa e Trade Republic a fronte del CAGR più alto. U38 resta il controllo storico. Lo stato operativo è di ricerca e backtest.

La configurazione usa la regola e le soglie U44. I fit vengono eseguiti separatamente su USA149, Europa165 e Trade Republic1846 con esiti maturati prima della decisione. Il conto mantiene U38 prima che il modello locale abbia almeno 24 periodi maturi utili all'azione e al filtro della proposta debole. Negli USA il veto diventa operativo il 1º giugno 2022. Su Europa e Trade Republic il 1º settembre 2022. Negli ultimi due panieri si applica l'estensione U45 che usa la graduatoria locale precedente all'apertura, con gli stessi filtri di ammissibilità. La variante addestrata insieme sui tre panieri è una prova distinta con esito sfavorevole.

## Confronto integrale con U38

Dal 2 gennaio 2020 all'apertura del 1º luglio 2026. I conti includono un'unità monetaria per ordine. Un delta positivo di MaxDD indica una riduzione della perdita massima.

| Paniere | CAGR U38 → U44 a 15 pb per lato | MaxDD U38 → U44 a 15 pb per lato | Δ CAGR a 30 pb | Δ MaxDD a 30 pb |
|---|---:|---:|---:|---:|
| USA | 43,89% → 47,16% | −26,49% → −22,35% | +3,17 pp | +4,02 pp |
| Europa | 25,58% → 26,52% | −25,42% → −25,64% | +0,88 pp | −0,35 pp |
| Trade Republic | 28,61% → 28,71% | −26,58% → −26,95% | +0,02 pp | −0,36 pp |

U44 aumenta il CAGR USA ed europeo in entrambi i sottoperiodi 2020–2022 e 2023–2026. Su Trade Republic il delta passa da **−1,14 punti** nel primo sottoperiodo a **+1,76 punti** nel secondo, a 15 pb. Il primo sottoperiodo include la fase iniziale in cui U44 replica U38. Sul conto intero, gli intervalli al 95% del vantaggio annualizzato di rendimento logaritmico attraversano zero nei tre panieri. La sensibilità che omette i tre mesi più favorevoli cambia il segno del vantaggio in tutti e tre. In U45 il replay che esclude la sostituzione con EWZ nel marzo 2025 annulla quasi il vantaggio di MaxDD USA nella finestra comune dopo l'avvio. La promozione è una scelta del riferimento di lavoro e il vantaggio storico ha forza diversa per paniere.

## Configurazione da riprodurre

Il test U44 originale riguarda gli USA. U45 documenta l'estensione separata per paniere, la stima congiunta e quella sugli altri due. U46 contiene il replay integrale deciso qui, con codice, informazioni di addestramento, conti e periodi annuali. La sua nuova strategia senza ticker fissi rimane un esperimento distinto. I prossimi confronti partono dal conto `U44_LOCALE` del replay integrale.

[Rapporto U44](u44/RAPPORTO_PERSEO_U44.md) · [Rapporto U45](u45/RAPPORTO_PERSEO_U45.md) · [Rapporto U46](u46/RAPPORTO_PERSEO_U46.md) · [Delta integrali e per anno](u46/results/CONFRONTO_U38_U44.csv).
