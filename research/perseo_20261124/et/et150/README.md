# ET150 A–E · Quanto prima si può riconoscere un episodio?

18 dicembre 2026 · [Protocollo](https://github.com/AM1975MA/Test/blob/d2a73422f2c2a8e8a609941b259d4418422e21d5/docs/perseo/esperimenti/2026-12-18_ET150ABCDE_v1.md) · [Previsioni bloccate](https://github.com/AM1975MA/Test/blob/beee8908e997deb8f8d5822138ac263fda229527/research/perseo_20261124/et/et150/lock.csv)

**Decisione.** A–D conclusi. E eseguito sullo storico, conferma indipendente aperta. Conservare il modello congiunto come candidato per i movimenti estremi e la soglia ET149 come riferimento per contenere i falsi. Nessun aggiornamento operativo a UNICA, R, altri layer, costi, pesi o ordini.

## Perimetro e memoria

Tutti gli idonei P01 del piano mensile disponibile, un rappresentante per famiglia. USA in USD, EU e Trade Republic (TR) in EUR. [ET148](../et148/README.md) per tag e idoneità, [ET149](../et149/README.md) per prezzi e confronto. 1.084.498 ETF-giorno validi dal 2022, 703.151 da gennaio 2024 a ottobre 2026. Due sedute valide con tag assente per candidarsi. Percorsi incompleti esclusi. Tag multipli ammessi. L'etichetta può maturare dopo la fine del piano, gli episodi distinti richiedono anche l'idoneità all'inizio e nelle due sedute precedenti. 166.672 inizi raggiungibili, di cui 136.817 TR. Finestre sovrapposte, titoli correlati, disponibilità storica e rendimento totale da verificare. Risultati descrittivi su date riutilizzate.

Alla chiusura t si aggiorna solo l'origine t−6 con esito concluso a t−1. Nessuna finestra mobile di addestramento. Conservati pesi e somme dei gradienti quadratici AdaGrad, conteggi annuali cumulativi, dati giornalieri e avvisi per ricostruire le pause. Ripresa da fine 2025 identica per tutte le 232.492 righe di punteggi 2026 e stati finali. Due esecuzioni, otto CSV identici.

## A e C · Precursori e classificatori

Tre obiettivi per ognuno dei 13 tag e dei tre mercati, 117 logistiche incrementali. Rispetto a full ET149 aggiunti cinque rendimenti log giornalieri ×80 limitati a ±3, presenza dei tag a 1, 3 e 5 sedute e almeno una volta da 2 a 10 sedute prima. Il confronto onset misura il contributo collettivo. early cerca il primo inizio tra terza e quinta seduta, joint cerca tag entro cinque con prezzo coerente dall'apertura seguente alla quinta chiusura. Prezzo lordo positivo per R, negativo per D, ±4% nella direzione prevista per R4 e D4, entro ±1% per S.

| Decile per tag | Avvisi valutabili | Falsi | Precisione tag | Episodi intercettati | Di cui con 3–5 sedute di anticipo | Avvisi con tag e prezzo corretto |
|---|---:|---:|---:|---:|---:|---:|
| ET149 full | 837.524 | 647.564 | 22,68% | 89.878 | 52.388 | 15,24% |
| onset | 837.278 | 646.415 | 22,80% | 88.214 | 52.451 | 15,29% |
| early | 837.035 | 689.377 | 17,64% | 72.155 | 57.591 | 12,81% |
| joint | 836.988 | 657.564 | 21,44% | 79.497 | 51.723 | 15,48% |

Falso = nessun inizio del tag entro cinque sedute osservabili. Più avvisi possono riguardare un episodio. Per l'anticipo distinto conta il primo avviso valido nei cinque giorni precedenti ciascun inizio. Per la precisione early conta il primo inizio dopo ciascun avviso. Il tasso early sugli avvisi sale dal 9,70% all'11,14%. Aumenti di episodi anticipati USA +370, EU +265, TR +4.568. Crescono anche i falsi in tutti e tre.

## B · Dopo la prima apparizione

[Transizioni](transition.csv) per i 13 tag. Su cinque sedute successive complete ha priorità l'inizio del tag opposto con stesso numero, poi presenza del tag originale in quarta o quinta seduta, altrimenti esaurimento. I laterali non hanno opposto. È una misura di persistenza che può includere una ricomparsa. Un tag esaurito può coincidere con prezzi ancora in crescita o calo.

| Inizio | Valutabili | Prosecuzione | Esaurimento | Inversione |
|---|---:|---:|---:|---:|
| R4 | 4.955 | 674 | 4.159 | 122 |
| D4 | 4.091 | 1.186 | 2.774 | 131 |

## D · Astensione

gate tiene il decile onset se la probabilità congiunta è almeno metà di quella di inizio e il tag opposto candidabile non è più probabile. filter10 aggiunge due sedute di pausa per ETF e tag. Nessun reintegro. La precisione passa dal 22,80% al 24,54% con gate e al 23,72% con filter10. I falsi scendono a 255.945 con filter10, la copertura dal 52,93% al 40,91%.

## E · Stessa copertura per mercato

Il riferimento p30 è il decile ET149 con punteggio ≥30% e pausa cinque sedute. [Interpolazione](matched.csv) tra budget giornalieri adiacenti per copertura in ogni mercato. Le altre politiche hanno pausa due. Stime arrotondate, 57.150 episodi distinti per politica (34,29%). La composizione per tag può variare. Nessuna soglia ricavata da questa interpolazione viene usata nelle previsioni.

| Politica | Falsi | Episodi con anticipo 3–5 |
|---|---:|---:|
| p30 | 81.794 | 23.177 |
| ET149 con pausa | 182.552 | 27.650 |
| Astensione | 192.086 | 30.425 |
| Congiunto | 219.242 | 32.817 |
| Anticipo | 305.438 | 43.355 |

Nel solo 2026 a 19.940 episodi i falsi sono rispettivamente 28.737, 59.382, 63.833, 71.680 e 101.407. Sottoperiodo già visto. P01 termina in ottobre. Per completare E servono nuovi piani e prezzi con esiti maturi. Congelare i criteri prima della verifica.

## Controllo esplorativo · Quanta strada era già stata percorsa?

[timing.csv](timing.csv) esamina 5.031 R4 e 4.331 D4. Primo avviso 3–5 sedute prima del tag, avanzamento netto nella direzione attesa ≤1% dalla chiusura cinque sedute prima del tag fino all'avviso, poi almeno 4% nella direzione prevista dall'apertura successiva alla quinta chiusura. Include movimenti iniziali contrari e anticipo di cinque sedute con avanzamento iniziale zero. Non identifica con certezza il minimo o massimo. Criterio introdotto dopo le misure principali, utilizzabile solo per valutazione.

| Modello | R4 | D4 | Totale | Avvisi R4 e D4 | Falsi sul tag |
|---|---:|---:|---:|---:|---:|
| full | 524 | 533 | 1.057 | 134.925 | 120.668 |
| early | 709 | 722 | 1.431 | 134.879 | 125.292 |
| joint | 805 | 715 | 1.520 | 134.966 | 124.863 |
| p30 | 6 | 6 | 12 | 3.910 | 2.393 |

joint rispetto a full passa da 78 a 129 negli USA, 121 a 146 in EU e 858 a 1.245 in TR. La copertura su questo criterio passa dall'11,29% al 16,24%. Gli avvisi riferiti ai soli R4 e D4 restano molto imprecisi. Per esempio su 5.381 avvisi D4 USA di joint seguono 389 ribassi ≥4% e 560 rialzi ≥4% ([code di prezzo](tails.csv)). Priorità successiva alla capacità di distinguere la direzione a parità di anticipo e di falsi per tag.

## Replica e lettura

Dalla radice delle cartelle et, eseguire bash et150/replica.sh con PERSEO_Q sull'archivio Q originale e i prerequisiti ET145, ET148 e ET149 ricostruiti come nei rispettivi README. Il pacchetto contiene i dati giornalieri derivati ET148, stati e maschere ET150, codice e risultati. Per consultare gli avvisi senza Q eseguire python et150/query.py USA 2026-10-02 joint. Le colonne raw.csv riportano avvisi, successi entro cinque, primo successo a 3–5, prezzo, tag e prezzo, primo successo a 3–5 con prezzo, episodi possibili, raggiunti e anticipati. since=2024 include il 2026. I numeri nei nomi delle politiche con pausa due indicano il percentile di budget in punti percentuali, arrotondato per eccesso. all comprende tutti i candidati.