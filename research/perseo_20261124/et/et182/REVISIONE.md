# ET182 · Verbale indipendente perseo-revisore

**Inconclusivo sulla robustezza.** Calcolo riprodotto su D2 congelato. **Bloccata la certificazione della disponibilità storica** fino alla verifica sotto indicata. Nessuna candidatura operativa.

Mandato del 21 dicembre 2026. Letti PIANO, DETTAGLIO, ESTENSIONE, sorgenti ET182 e riferimenti ET181/ET12. Test in memoria su r = 1–70, 101–170, 201–270 e controllo r = 0. Escluse le repliche 71–100 di ogni taglia e la passata scartata. Nessuna scrittura esterna.

| Verifica | Criterio e riscontro |
|---|---|
| Indici e conti | Maschera r−1, piani e previsioni per r. Nove gruppi da 70, annidati per taglia. Riprodotti gli otto riferimenti sui 630 e 96 controlli integrali contro ET181. Errori CAGR e drawdown inferiori a 3×10⁻¹⁵ in frazione, ordini e stop coincidenti al 100%. |
| Orologio | 58/58/78 piani USA/EU/TR dal 2022. Nessun ET119 o rango mensile posteriore al piano. Ricostruiti coppie standard e senza vincolo di cluster, modalità giornaliera da finestre precedenti, filtro e calibrazione dei 162 cambi F7 più 4 integrali, esiti M6 chiusi prima del mese. |
| P e V | Ricalcolati 40.740 esempi standard. Sei regressori fino a min(known, prior), esiti maturi dopo una seduta locale, prima del trimestre, ≥12 mesi per area, pesi uniformi per area e poi mese. Ridge indipendente su 23.112 previsioni, errore massimo <2×10⁻¹⁵. In model.py, from_pairs, troncando il futuro e oscurando le etichette immature, zero differenze. Emesse anche 60 previsioni senza esito lordo misurabile. |
| Scelta | Verificati 23.310 record, 1.250 mappe, 10.000 incroci e impronte delle graduatorie. STEP02 E0444 senza C, cluster nel ripiego o tetto, mediana 27,4232%, P10 12,4855%, perdita P90 44,8924%. Su UNICA +5,183 pp fra mediane, +5,820 pp mediana appaiata. Estensione separata BOTH E0244 senza tetto né C al 27,5833%. Pari mediana e P10 con NO_CLUSTER E0244, decide il codice, 88 esiti diversi. |

## Rilievi e limiti

- **Barre D2.** prices.py usa rettifiche validate anche con il fattore successivo (prova/rettifiche.py). TR, r=2, IE00B5MTWZ80, apertura assente nella matrice originaria il 4 dicembre 2023, riscontro il 7. Sulla primaria 299 eseguiti simulati in 102/210 conti TR su barre così integrate. Nessuna formazione intermedia tra barra e riscontro. Serve prova della disponibilità all’epoca o replica senza integrazioni anticipate. Questo limite riguarda gli eseguiti, senza dimostrare uso di etichette future in C. Fonti esterne, orari UTC e catalogo storico non ricertificati.
- **Coppia.** select182.py 70 e 106 usa cluster globali prima della maschera. USA, r=7, 2 settembre 2022, FDN/DBO diventa FDN/XRT ricalcolando i cluster sui soli ammessi. F7 conserva il voto dello slot originario come nel motore storico. Ricalcolandolo sulla coppia finale cambierebbe in 90/162 casi. Precisare entrambe le convenzioni nel piano.
- **C.** P>0,5 e V>0, 7.078 segnali su 23.310 occasioni dal 2024. Su E0444 standard −1,632 pp fra mediane, −0,816 pp appaiati. Tra 622 piani 50/50 senza favorito, 64 hanno dati completi e uno attiva C senza scambiare peso. Escludere le parità dalla stima e previsione cambia 183 segnali su coppie non paritarie. diagnostics.py 37 conta come concentrati 286 piani standard paritari. Alla riga 47 hitV misura vittoria lorda, manca il controllo del segno contro gain netto.
- **Tetto e rischio.** model.py 71 toglie il tetto dal 2020, cambiando il NAV iniziale in 623/630 conti. Toglierlo solo dal 2022 dà 27,4191%. Sulla ricomposizione il vantaggio appaiato di toglierlo è +0,426 pp, banda percentile condizionale 95% da −0,511 a +1,396 pp (12.000 ricampionamenti di mesi comuni, blocchi circolari di 6). Contro UNICA 569/630 superano +1 pp di perdita massima in almeno uno dei quattro scenari. Date e titoli condivisi, selezione multipla, nessuna conferma prospettica.

SHA-256 locale di model.py dopo estrazione di from_pairs `c432b930079cb8924eea32e13ad2acbf017d22d6024c312c34709f896b1f489c`. risultati_630.csv.gz `bf15e0bf232a512d86d4c7e226aad8ad040a5c20a59b0e1ffcb7b7f3c6b3a2f1`.
