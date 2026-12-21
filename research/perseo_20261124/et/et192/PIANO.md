# ET192 · Cosa migliora DIN ed E0013?

21 dicembre 2026 · Chat ETF «Verifica a che punto è arrivato l'ultimo test». Mandato dopo [ET191](https://github.com/AM1975MA/Test/commit/e80f848abab05ce68a88370692a040897ec863ce) di provare le quattro varianti su USA, EU e TR. Confronto retrospettivo sullo storico D2. A e B sono repliche note da ET188. C e D sono specificazioni di ricerca fissate qui, senza selezione di parametri sui risultati. Nessun avvio di V01 o modifica operativa.

## 1. Quali varianti e quali confronti diretti?

Stessi titoli, calendario, riserva, stop e regole del rispettivo genitore salvo quanto segue. A e B usano i segnali congelati. I cambi di B, C e D iniziano il 2 gennaio 2024, con lo stato maturato dal rispettivo genitore.

- A · DIN originale di ET185, confronto con UNICA. Selezione NO_CLUSTER, pesi dinamici, TRAIL corretto, Freno e rientro, senza tetto di crisi o shock.
- B · DIN + O_7 contro A. Avviso fra i due ETF di DIN, solo nelle letture settimanali extra ammesse da ET188, con piano attivo e data fra sette giorni ancora nello stesso mese. Spostare fino a due terzi per cinque sedute o al successivo piano se precedente, una volta ogni venti sedute al massimo. Nessuna azione obbligatoria.
- C · DIN + difese contro A. Aggiungere solo il tetto di esposizione g e la protezione dallo shock sistemico del motore di UNICA con rientro dal blocco. Mantenere i pesi e lo stop adattivo di DIN. Il tetto è sull'esposizione, non garantisce un calo massimo.
- D · E0013 con concentrazione modulata contro E0013 e controllo E14. A ogni piano dalla prima apertura 2024, ridurre solo la porzione aggiuntiva rispetto a E14. Utilizzare E14 + λ × (E0013 − E14), λ = min(1, volatilità del secondo / volatilità del favorito). Volatilità campionarie sui rendimenti logaritmici da 64 chiusure anteriori al piano, minimo 42 coppie di rendimenti valide. In caso di dati insufficienti o denominatore nullo, λ = 0. Mantenere lo stesso coefficiente fino al piano successivo. Verificare l'equivalenza con il calcolo prima di TRAIL. Nessuna leva.

## 2. Cosa succede su ciascun mercato?

Tre cataloghi separati e 90 panieri di verifica per area (30 al 40%, 30 al 60%, 30 all'80%, indici ET182). TR unica destinazione futura, USA ed EU controlli. Riferimenti UNICA, F7, E14, E0013 e UNICA con O_7. Riprendere le matrici originali ET190, ET188 e le dipendenze in [ORIGINE.txt](ORIGINE.txt), SHA-256 d0aeabe9d2a3c3f3ca9b364a59b823afa27cb780ef8d88e9fe4f2a8c9d4f7514. Verificare disponibilità simulata, anticipo degli input, coerenza dei genitori, ordini e patrimonio. Valute locali, ante imposte. Attrito 15 pb per lato più una unità per ordine, stress con 30 pb, un'apertura di ritardo, insieme con altri 10 pb sugli stop.

Principale 34 mesi dal 2 gennaio 2024 al 2 novembre 2026. Controllo sovrapposto a 58 mesi dal 3 gennaio 2022. CAGR, massimo calo alle aperture come perdita, Sharpe e Sortino mensili annualizzati a soglia zero come ET191, costi e attività. Differenze fra mediane e mediane degli scarti appaiati. Contare miglioramenti contemporanei degli indici e verificare quanto pesano i mesi migliori. Nessun portafoglio misto.

## 3. Cosa merita di avanzare per TR?

Stessi cinque filtri ET190 sul singolo conto rispetto a UNICA, separati dal confronto diretto. CAGR base almeno +1 punto e almeno F7, calo aggiuntivo al massimo 1 punto nei quattro scenari, vantaggio non negativo sotto ogni stress e somma logaritmica relativa positiva senza i tre migliori mesi. Mostrare il filtro comune e, per O_7, richiedere anche vantaggio di CAGR sul proprio genitore. Contare anche le terne di uguale indice che passano in tutte le aree. Per la priorità di ricerca considerare prima il catalogo TR, poi la frequenza dei superamenti sui 90 TR. Un miglioramento di rischio con sacrificio di rendimento va indicato separatamente.

Sul caso base a 34 mesi ricampionare 4.000 calendari mensili comuni a blocchi circolari di 6 mesi, sensibilità 3 e 12, seme ET191. Bande simultanee al 95% da massimo scarto standardizzato per CAGR, Sharpe e Sortino, tre aree, cataloghi e mediane dei 90, sette confronti (quattro contro UNICA e B, C, D contro il rispettivo genitore). Escludere interi calendari se rapporti indefiniti nelle serie necessarie. L'incertezza non copre la selezione storica. Revisione indipendente e replica prima del verdetto. Dati individuali privati, aggregati e programma su Test. Aggiornare Smart Wiki e Markdown unico.
