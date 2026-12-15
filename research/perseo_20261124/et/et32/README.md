# Perseo · Quanto vale il secondo ETF?

**15 dicembre 2026 · ET32–34.** Test retrospettivo su D2 già studiato. **Esito inconclusivo sulla prevedibilità, nessuna promozione.** UNICA resta ufficiale, ET14-E con Freno ET08 (E14) rimane la candidata. Il 90/10 e il solo favorito restano controlli di ricerca. V01 ferma. Nessun ordine reale.

Il [protocollo](Protocollo.md) è stato registrato in [41b0560](https://github.com/AM1975MA/Test/commit/41b05601a893f782f740f61b4b85fc434931fd53) dopo D01-K e prima dei calcoli nuovi. Le [attribuzioni ET34-B](Estensione.md) e la [diagnosi ET34-C](Confine.md) sono successive alla lettura dei risultati. Nessuna revisione esterna.

## ET32 · Effetto sullo stesso conto

58 piani mensili dal gennaio 2022 all'ottobre 2026 per mercato. In ogni piano lo stato iniziale di E14 è lo stesso per tutte le undici simulazioni fino al successivo piano mensile o all'apertura del 2 novembre. Le 20 revisioni aggiuntive TR aggiornano i nomi mantenendo la politica sui ruoli. Saldo e minimo sono differenze medie in punti percentuali di E14 rispetto al solo favorito. Minimo misurato dal capitale di inizio piano alle aperture, compreso il valore iniziale.

| Paniere | Δ saldo finale | Δ minimo | Piani con minimo Solo sotto −5% | Δ minimo in questi piani | Δ finale in questi piani |
|---|---:|---:|---:|---:|---:|
| USA | −0,73 | +0,40 | 12 | +1,77 | +2,08 |
| Europa | −0,25 | +0,11 | 13 | +0,63 | +0,21 |
| TR | −0,39 | +0,51 | 18 | +1,23 | +1,19 |

Il gruppo sotto −5% si identifica solo a posteriori. [Esiti del singolo piano](out/episodi.csv) · [Sintesi delle alternative](out/valore.csv) · [Differenze E14](out/dettaglio.csv). Queste prove misurano il cambiamento complessivo della regola, incluso il monitoraggio. I percorsi di un mese non sono concatenabili.

## ET33 · Prevedere il beneficio

Ridge comune, 14 segnali antecedenti, 23–56 mesi di stima progressiva e un mese di esclusione. Punteggio dato da crescita logaritmica più metà del minimo logaritmico rispetto al capitale iniziale. Il peso di un mezzo è una preferenza di ricerca. Per cambiare E14 si richiede un vantaggio di punteggio nel 75% di 499 ricampionamenti a blocchi. Le probabilità lineari limitate sono due diagnostiche separate. Il primo esito confronta i prezzi di apertura dei due ETF individuati all'inizio del piano. Il secondo confronta Solo ed E14 al netto sul conto reinizializzato.

| Paniere | Riduzione MSE saldo | Riduzione MSE minimo | Riduzione Brier favorito | Riduzione Brier Solo | Piani 1 / 2 / 3 ETF |
|---|---:|---:|---:|---:|---:|
| USA | +4,84% | +4,80% | −3,42% | −5,99% | 18 / 16 / 0 |
| Europa | −8,95% | −4,12% | −0,52% | −2,60% | 12 / 22 / 0 |
| TR | +10,95% | +0,77% | −3,21% | +4,65% | 9 / 25 / 0 |

Riferimento dato dalle medie storiche sulle stesse osservazioni. I dieci errori continui per piano sono prima mediati entro il piano. I 12 intervalli simultanei principali includono zero. In 38 casi il filtro ha respinto una modifica, compresa l'unica proposta a tre ETF. In altri 11 E14 aveva già il massimo punteggio. Il 90/10 fisso è stato scelto una sola volta. [Segnali](out/segnali.csv) · [Previsioni](out/previsioni.csv) · [Decisioni](out/scelte.csv) · [Errori](out/capacita.csv) · [Calibrazione](out/calibrazione.csv).

## ET34 · Conti autonomi

Stesso conto E14 fino al primo piano del 2024. 34 mesi di valutazione da gennaio 2024 a ottobre 2026. CAGR / massimo calo dal picco alle aperture, in percentuale. 10.000 USD per gli USA e 10.000 EUR per ciascun altro conto all'avvio dello storico nel 2020. Liquidità infruttifera, frazioni, 15 punti base per lato più 1 per ordine, prima delle imposte. I mesi civili iniziano alla prima apertura e possono precedere la decisione mensile.

| Strategia | USA | Europa | TR |
|---|---:|---:|---:|
| E14 | 76,99 / −20,98 | 29,39 / −17,33 | 81,01 / −26,25 |
| Solo | 101,93 / −27,92 | 36,28 / −19,77 | 92,51 / −30,37 |
| 90/10 | 93,49 / −25,67 | 32,09 / −20,65 | 91,65 / −28,77 |
| Margine | 97,17 / −27,92 | 29,18 / −21,72 | 91,68 / −26,97 |

Margine non supera le soglie registrate. In Europa perde 0,21 pp di CAGR su E14 e il massimo calo peggiora di 4,39 punti. Negli USA il calo peggiora di 6,94 punti. In TR guadagna 0,03 punti annui sul 90/10 ma perde circa 2,06 punti nello stress congiunto. Le rotazioni battute sono 28, 3 e 32 su 33. La medesima sequenza di regole ruotata è un controllo descrittivo. Tutte le nove bande simultanee economiche primarie includono zero. A dodici mesi di blocco emergono due eccezioni tra le due famiglie, stima del minimo peggiore in Europa e vantaggio su Storico negli USA. Entrambe svaniscono a tre e sei mesi. In totale 34 mesi distinti, con possibile dipendenza tra mercati. Le bande riguardano il percorso realizzato e non correggono per l'intera ricerca storica.

[Conti e stress](out/conti.csv) · [Annuali](out/annuali.csv) · [Rendimenti mensili](out/mensili.csv) · [Piani con revisioni](out/piani.csv) · [Curve](out/curve.csv) · [Ordini](out/ordini.csv) · [Bande](out/bande.csv) · [Momento della scelta](out/momento.csv) · [Rotazioni](out/rotazioni.csv). Ordini e curve giornaliere sono archiviati per dieci strategie base dal 2024. La colonna minimum di mensili è logaritmica, la colonna minimum di episodi è semplice.

## ET34-B/C · Diagnosi successiva

- Su 58 mesi il 90/10 rende 63,35%, 27,13%, 57,79% annui. Spostare il 10% dalla liquidità al secondo ETF, lasciando invariato il bersaglio del primo, aggiunge rispettivamente circa 3,97, 1,65 e 3,24 punti annui. Il calo massimo migliora rispetto alla liquidità solo in Europa. [Cassa e limite](out/cassa.csv).
- Nelle 128 configurazioni per paniere, il 90/10 rende sempre più di E14 con un calo massimo sempre più profondo. Rispetto a Solo, vince contemporaneamente su entrambe le misure 0 volte negli USA, 0 in Europa e 90 in TR. Le configurazioni condividono la stessa storia. [Perturbazioni](out/sensibilita90.csv) · [Sintesi](out/robustezza.csv) · [306 ripristini](out/ripristini.csv) · [Esclusione degli ultimi tre mesi](out/taglio.csv).
- Nel test 99,9/0,1 europeo basta monitorare il secondo anche senza comprarlo per cambiare il massimo calo. IBCJ.DE era secondo il 1° marzo 2024 e favorito dal 2 maggio. Il 12 giugno il rialzo massimo dal prezzo di riferimento era 9,85% oppure 6,54% con una soglia dell'8%. La flessione successiva del 9,25% fa sospendere soltanto la posizione con storia da marzo per sei sedute. Una differenza analoga riguarda il 1° settembre 2025. [Prova di confine](out/confine.csv) · [Memoria](out/memoria.csv) · [Divergenze](out/divergenze.csv) · [Stop](out/stop_confine.csv).
- Con monitoraggio dei due nomi e limite del 50% uniformi anche al 100/0, il passaggio al 90/10 sui 34 mesi riduce il massimo calo di 2,25, 2,22 e 1,60 punti al costo di 8,56, 1,94 e 1,06 pp annui. In Europa il 100/0 con le stesse regole del 90/10 presenta un massimo calo del 22,87% contro il 19,77% della versione autonoma. [Controllo uniforme](out/comune.csv). È una misura successiva per isolare il meccanismo. Non sostituisce il confronto principale.

## Riproduzione e limiti

Usare la struttura e i tre archivi privati descritti in [D01-K](../et28/README.md), con et32 accanto a et28 e agli archivi estratti. Dipendenze aggiuntive sui CSV di et28 denominati adattive, frontiera, perturbazioni e solo_perturbazioni. Avviare dalla cartella et32.

```bash
bash replica.sh
sha256sum -c SHA256SUMS
python report.py
```

Il report è generato nella cartella superiore. SHA-256 del rapporto distribuito `d4e590e876417e8e6d8820bc26ccec25b323ea50b0b6c4935144f5fe0f14969d`. Le 29 tabelle sono identiche tra due esecuzioni. Controlli su 33 confronti contro D01-K, prefissi E14 identici, saldi da quantità firmate, somme logaritmiche, date e ricalcolo Ridge. Per le perturbazioni il limite originario del 75% di ET12 è superato costruendo in una copia locale i pesi 90/10 con tetto del superstite. Il conto centrale è verificato prima delle perturbazioni. Nessun cambio al motore operativo.

Un dato precedente mancante TR al 3 maggio 2023 è trattato con ultimo prezzo osservato per la distanza dal massimo. Le differenze mancanti sono ignorate. 108 valorizzazioni precedenti ripetute nelle simulazioni mensili, nessun ribilanciamento bloccato nei 1.914 episodi. Rose europee ricostruite tra agosto e ottobre 2026, esito qualitativo invariato fermandosi a luglio. Niente certificazione della disponibilità storica degli ETF, dei prezzi eseguibili o della sequenza intragiornaliera. Sono simulazioni su uno storico già analizzato.

**Prossima verifica.** Registrare prima del piano i due nomi e la stessa storia di monitoraggio per tutti i pesi, incluso zero. Conservare separatamente il costo di ridurre il favorito e il beneficio di acquistare il compagno. Valutare su dati nuovi il confronto fra 100/0, 90/10, 90 più cassa ed E14 prima di riaprire la selezione delle soglie.
