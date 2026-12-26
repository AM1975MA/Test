# W08 · Quanto conta una seduta di ritardo?

Perseo ETF · 26 dicembre 2026 · Simulazioni sui cataloghi completi, con regole E0414 e S11 congelate.

**Conservare entrambe per la ricerca.** Su TR il CAGR storico di E0414 resta al 92,93% da gennaio 2024 a ottobre 2026. Con una seduta di ritardo passa al 67,31%. Per S11 si passa dal 92,10% al 70,34%. Gran parte dello scarto nasce nel 2026. I risultati si possono replicare a partire dagli archivi indicati. La disponibilità degli input all’epoca e l’esecuzione reale restano da accertare.

## Il confronto a parità di regole

CAGR composto da gennaio 2024 a ottobre 2026. Il calo massimo è misurato alle aperture. I ritardi si applicano dal 2020, quindi i conti iniziano il 2024 con patrimoni e posizioni diversi.

| Area e modello | Base | Una seduta | Due sedute | Calo base | Calo a una seduta |
|---|---:|---:|---:|---:|---:|
| TR · E0414 | 92,93% | 67,31% | 51,11% | −27,45% | −28,32% |
| TR · S11 | 92,10% | 70,34% | 56,00% | −27,68% | −28,32% |
| USA · E0414 | 101,08% | 98,14% | 87,50% | −27,92% | −25,76% |
| USA · S11 | 115,12% | 100,72% | 85,58% | −30,42% | −31,09% |
| EU · E0414 | 31,21% | 26,68% | 24,05% | −21,63% | −22,26% |
| EU · S11 | 36,89% | 32,16% | 26,01% | −21,75% | −21,15% |

Facendo partire il ritardo solo a gennaio 2024, con le stesse posizioni e lo stesso capitale della base, su TR i CAGR sono 67,24% e 70,29%. Dal 2020, con gestione E dal 2022, E0414 passa dal 40,74% al 37,57% e S11 dal 41,19% al 39,64%. Negli USA sul periodo lungo il ritardo di una seduta migliora entrambi. L’effetto cambia tra mercati e periodi.

## Come si forma lo scarto TR

Rendimenti di periodo, senza annualizzare i primi dieci mesi del 2026.

| Anno | E0414 | E0414 ritardato | S11 | S11 ritardato |
|---|---:|---:|---:|---:|
| 2024 | 71,86% | 70,33% | 70,76% | 72,29% |
| 2025 | 65,09% | 65,57% | 61,41% | 64,55% |
| 2026 fino a ottobre | 126,93% | 52,44% | 130,74% | 59,57% |

Per E0414, dei 25,63 punti di CAGR persi sui 34 mesi, 17,32 derivano dal primo piano del mese, 1,17 dagli altri cambi di obiettivo e 7,14 dagli input di rischio. Per S11 i contributi sono 14,88, 0,03 e 6,84 punti. L’attribuzione di Shapley calcola il contributo medio in tutti i sei ordini di inserimento dei tre ritardi. Include le interazioni. Se si ritarda solo il primo piano mensile il CAGR scende al 73,71% per E0414 e al 75,43% per S11.

Il simulatore sposta i segnali e ricalcola gli ordini. Gli stop restano attivi ai prezzi della seduta. Il ritardo sugli input di rischio comprende distanza dello stop, conferme di rientro e, dove attivi, tetto e shock. In EU il primo giorno del 2020 il ritardo del rischio comporta anche liquidità iniziale. La prima formazione mensile può includere altri cambi di peso. Un obiettivo giornaliero può essere superato dal successivo. I singoli interventi in eventi.csv sono simulazioni separate e non vanno sommati.

Febbraio, marzo e agosto 2026 spiegano il 59,75% dello scarto logaritmico cumulato netto per E0414 e il 73,89% per S11. Fra i singoli cambi di obiettivo il più penalizzante è quello del 3 marzo 2026. Ritardare solo quel piano costa 6,74 punti di CAGR a E0414 e 6,84 a S11.

## Il 2 febbraio 2026 bastavano 7,38 punti base

Nel conto TR l’ETF IE00BQQP9G91 apre a 91,31 dopo una chiusura a 100,10. La barriera aggiornata è 91,0828, appena 0,0672 sotto il minimo registrato di 91,15. Con la distanza della seduta precedente la barriera sale a 91,9363 e la simulazione vende subito a 91,31. All’apertura successiva il prezzo è 103,94. Il rendimento del conto E0414 tra le due aperture è +13,66% in base e −0,30% con ritardo.

Modificando nel conto ritardato solo la distanza dello stop di quel giorno, E0414 sale dal 67,31% al 75,58% e S11 dal 70,34% al 78,76%. Tenendola aggiornata tutti i giorni, i CAGR sono 76,27% e 78,70%. Nel conto base abbassare il solo minimo del 2 febbraio dello 0,10% riduce i CAGR a 84,15% e 83,35%. La distanza aggiornata usa informazioni fino alla chiusura precedente. La perturbazione del minimo è una prova di sensibilità scelta dopo aver visto l’episodio. Serve il confronto con minimi, spread e orari della sede effettiva.

## Ricostruzione delle decisioni

1. **U44 e controllo U47.** Ricostruiti 198 stati con alternative e 1.684 rami da checkpoint U20–U27. Tutte le 357 stime controllate hanno esiti maturi. Coincidono 9.900 valorizzazioni a 15 e 30 punti base e 468 decisioni fino a giugno 2026. Con l’estensione a ottobre, a 15 punti base coincidono 1.864 movimenti U44, inclusi 174 stop. Il controllo U47 a proposte congelate è ricostruito dal protocollo con U46. Il sorgente originale manca e le altre varianti U47 restano fuori da questa verifica.
2. **U75.** Rigenerati i 25 campi di 498 righe, comprese sei del 2 novembre escluse dal rendimento. L’attivazione per fase del veto USA nelle etichette ausiliarie risolve sei scarti senza cambiare le riserve. A 15 punti base si contano 14 mesi di riserva TR, zero USA e tre EU. Sul nastro U87 congelato coincidono 1.887 ordini del ramo U75 di U90.
3. **Conto finale.** La revisione indipendente dei 54 conti principali riconcilia 19.219 movimenti e 93.636 valorizzazioni. Per tutti i 12 conti in comune con W07 coincidono esattamente patrimoni giornalieri e ordini. La verifica del conto finale riparte dai piani ET190 e dalle previsioni S11 archiviate. I controlli a monte sono separati. Restano gli scarti intermedi di MOMENTUM_2020 USA ed EU, le dipendenze da U87, F7, protezioni e versioni archiviate. Il risultato non costituisce una validazione indipendente del rendimento.

## Metodo e replica

Ogni conto investe 10.000 in valuta locale dal 2 gennaio 2020. Azioni frazionarie, costo di 15 punti base per lato più 1 per ordine, senza tetto ai volumi. Valorizzazione finale all’apertura del 2 novembre 2026. Il calendario usa giorni effettivi e anno di 365,2425 giorni. Nessuna nuova ottimizzazione. Controllo Ridge 0,1 + UNICA separato e invariato. Eseguiti TR e date nuove assenti.

Il pacchetto privato include le serie simulate. Per rigenerarle, usare una cartella di lavoro nuova e ripristinare per nome e impronta gli archivi privati in fonti.sha256, stati/fonti.sha256 (percorsi relativi a stati) e u75/fonti.sha256. I file derivati dagli ZIP sono estratti dallo script. Eseguire `bash W08/replica.sh` dalla cartella madre. Richiede Python 3.12, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, zstandard, compilatore C++17, Git, unzip e Pandoc. Per la sola lettura aprire il rapporto HTML. I verbali in stati, u75 e revisione descrivono dipendenze e verifiche.
