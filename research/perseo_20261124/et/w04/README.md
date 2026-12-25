# W04 · Quanto conta il secondo ETF?

Perseo ETF · 25 dicembre 2026 · [Piano in sette punti](https://github.com/AM1975MA/Test/blob/48e31c235bf205ae6e1b7e5bc23b68162aa24676/research/perseo_20261124/et/w04/PIANO.md) · [Controllo aggiuntivo](https://github.com/AM1975MA/Test/blob/d8b62213f70930bd9e8ac0c37873f1d3731ab7f6/research/perseo_20261124/et/w04/INTEGRAZIONE.md)

**La domanda pratica.** Se parto con 10.000 € su Trade Republic, cambiare il secondo ETF migliora davvero la scelta? In W03 il rendimento annuo composto era passato dal 18,51% al 28,12%. Quel confronto cambiava due cose insieme. Cambiava l'ETF e cambiava quanto denaro la strategia lasciava investito.

**Cosa abbiamo scoperto.** Quando i due ETF si muovono quasi insieme, UNICA dimezza l'importo obiettivo. La coppia originale ha fatto scattare la riduzione 26 mesi su 55. Con il secondo ETF meno correlato è successo solo 2 volte. La quota effettivamente investita in media è passata dal 66,8% all'86,5%.

| Simulazione TR da aprile 2022 a ottobre 2026 | Saldo finale | Rendimento annuo | Calo massimo |
|---|---:|---:|---:|
| ETF originali e 26 riduzioni | 21.799,38 € | 18,51% | 31,06% |
| ETF originali e le stesse 2 riduzioni della nuova coppia | 31.035,38 € | 27,99% | 33,64% |
| Secondo ETF meno correlato e 2 riduzioni | 31.174,54 € | 28,12% | 31,03% |

**Con lo stesso calendario di riduzione restano 139,16 € di differenza sull'intero periodo.** La quota media investita è stata rispettivamente 84,64% e 86,49% nei due scenari con due riduzioni. La nuova coppia ha anche avuto un calo massimo inferiore di 2,61 punti in questo confronto. Con le 26 riduzioni originali per entrambe, cambiare il secondo ETF riduce invece il rendimento dal 18,51% al 17,75%. Le altre protezioni e i pesi relativi continuano a reagire ai prezzi. Lo stesso calendario non garantisce lo stesso investimento giornaliero.

**Decisione.** Tenere come riferimento di ricerca Ridge fisso con UNICA. Il test non dimostra che si sappia scegliere un secondo ETF migliore. Restare più investiti ha aiutato in questo periodo e può aumentare le perdite in altri. Nessuna regola operativa è stata cambiata.

## Quanto contano le operazioni fortunate?

Su TR il filtro a 63 sedute ha cambiato il secondo ETF 24 volte. Togliendo un cambio per volta, 13 hanno aiutato e 11 hanno penalizzato. Per ogni prova si ripristina la coppia originale alla data scelta e si rifà l'intero conto, inclusi gli stop. Le decisioni mensili successive restano quelle registrate.

| TR | Rendimento annuo | Con più costi e ritardo |
|---|---:|---:|
| Coppia originale | 18,51% | 14,36% |
| Coppia meno correlata | 28,12% | 19,45% |
| Ripristinando la coppia originale il 2 settembre 2025 | 21,45% | 12,55% |
| Ripristinando la coppia originale nelle tre date più favorevoli al filtro | 17,24% | 9,35% |

Le tre date sono 2 settembre 2025, 3 maggio 2023 e 2 settembre 2026. Sono state individuate a posteriori per misurare la fragilità. La sostituzione cambia anche la riserva. Azzerando invece solo i tre migliori differenziali di rendimento mensile, il vantaggio residuo è +0,51 punti annui. I due esercizi rispondono a domande diverse.

## I sette controlli

Il primo ETF è rimasto sempre quello di Ridge con penalità 0,1. L'ETF alternativo è cercato fra i nove candidati successivi. La tabella mostra il rendimento annuo composto a costi base. USA ed EU servono a verificare se il risultato si ripete altrove. Le etichette statiche sono diagnostiche.

| Regola per il secondo ETF | TR | USA | EU |
|---|---:|---:|---:|
| Riferimento invariato | 18,51% | 13,12% | 16,02% |
| Correlazione su 21 sedute | 25,12% | 19,14% | 15,99% |
| Correlazione su 63 sedute | 28,12% | 17,57% | 15,77% |
| Correlazione su 126 sedute | 18,16% | 17,19% | 15,81% |
| Correlazione su 252 sedute | 30,86% | 15,29% | 15,83% |
| Finestra scelta sui dati precedenti | 28,63% | 16,03% | 15,99% |
| Soli giorni di ribasso del mercato | 28,37% | 16,61% | 16,57% |
| Tolta la componente di mercato | 25,21% | 18,24% | 16,75% |
| Tolte le componenti di mercato e settore ove disponibili | 27,82% | 17,63% | 16,70% |
| Area geografica diversa | 5,73% | — | — |
| Settore diverso | 23,77% | 15,32% | 12,76% |
| Famiglia diversa | 17,09% | 12,73% | 14,63% |
| Tre classificazioni diverse insieme | 22,28% | — | — |
| Rendimento previsto con penalità per correlazione | 18,30% | 5,79% | 12,13% |
| Scelta fra le regole quantitative nelle finestre interne | 26,25% | 13,45% | 16,02% |

**1. Durata.** La soglia è 0,80. Su 21, 63, 126 e 252 sedute sono richiesti rispettivamente 15, 45, 90 e 180 rendimenti comuni. In mancanza di una scelta valida rimane il secondo originale. Il 30,86% a 252 sedute è un massimo osservato a posteriori. La scelta dinamica fra le quattro finestre è una prova separata.

**2. Ribassi.** Si usano solo le giornate negative del benchmark del mercato nelle precedenti 126 sedute, con almeno 30 osservazioni comuni. I riferimenti sono IE00B5BMR087, SPY ed EXSA.DE.

**3. Mercato e settore.** Regressioni su 126 sedute. Prima si rimuove il rendimento spiegato dal mercato, poi la componente di settore depurata dal mercato. La media settoriale esclude i primi dieci e richiede almeno due altri strumenti osservabili per giorno. Per il primo ETF la seconda correzione è disponibile in 31 mesi TR, 38 USA e 30 EU. Negli altri resta la prima. Non si può attribuire l'intero risultato alla separazione settoriale.

**4. Geografia, settore e famiglia.** Si usano nomi, indici e gruppi degli archivi U64, U69 e U91. Sono classificazioni approssimate, senza portafogli storici completi dei fondi. La diversa area geografica identificabile era disponibile in 36 mesi TR e in nessun mese degli altri due cataloghi, che hanno etichette regionali troppo ampie. Il trattino indica nessun confronto discriminante. Le tre differenze insieme sono verificabili in 13 mesi TR. Per la sola famiglia ci sono alternative in 55, 1 e 46 mesi rispettivamente. I mesi senza alternativa conservano la coppia originale.

**5. Rendimento e dipendenza.** Il rendimento relativo logaritmico a 21 sedute, limitato a ±20% prima della centratura, è stimato con Ridge sulle variabili W03. Alla previsione si sottrae la parte positiva della correlazione a 63 sedute moltiplicata per 0,005, 0,01 o 0,02. Si sceglie fra questi tre coefficienti sul rendimento netto dei soli conti interni conclusi. La scelta globale include anche coppia originale, quattro durate e filtro sui ribassi. Nessuna etichetta statica contribuisce alle scelte principali.

**6. Gestione.** Ripetendo le prove su TR, il rendimento cambia anche per effetto della liquidità, della ponderazione, dello stop fisso al 5,5% e del blocco dei rientri. Ogni riga applica la stessa modifica a entrambi i conti. Le altre regole, inclusa la protezione dei profitti, restano attive. Il primo titolo da solo con obiettivo iniziale del 100% e modalità di recupero originale rende 32,18% TR con calo massimo 38,18%, 8,59% USA e 28,96% EU. È un confronto con rischio di concentrazione diverso.

| Gestione TR | Due ETF originali | Secondo ETF meno correlato |
|---|---:|---:|
| UNICA con regole proprie | 18,51% | 28,12% |
| Date di riduzione originali per entrambi | 18,51% | 17,75% |
| Date di riduzione della nuova coppia per entrambi | 27,99% | 28,12% |
| Pesi relativi, riserva e modalità di recupero originali | 18,51% | 15,79% |
| Senza dimezzamento per correlazione | 29,09% | 29,26% |
| Pesi uguali senza dimezzamento | 27,86% | 24,69% |
| Rientro consentito dalla seduta dopo lo stop | 10,55% | 15,51% |
| Senza stop fisso | 12,74% | 22,20% |

**7. Fragilità.** Togliendo le tre sostituzioni più redditizie per singolo mercato, il filtro a 63 sedute scende a 17,24% TR, 13,78% USA e 14,14% EU. I riferimenti sono 18,51%, 13,12% e 16,02%. Il 2 settembre 2025 non era una data di piano USA. Alla decisione del 3 settembre USA le due coppie coincidevano.

## Verifiche e limiti

**Tempi.** Simulazioni retrospettive sui 55 mesi da aprile 2022 a ottobre 2026, con ultima valorizzazione all'apertura del 2 novembre. Il modello si aggiorna a ogni seconda seduta mensile su dati locali fino alla vigilia. Come in W03 usa nove variabili, almeno 100 variazioni valide su 126, almeno 12 gruppi di stima e un esito a 21 sedute con più di 10 osservazioni. Le scelte adattive usano almeno 12 intervalli interni progressivi, con un minimo prescritto di cinque sedute di separazione a entrambi i livelli. I minimi osservati sono 17 e 18. Le regole fisse non richiedono selezione interna di parametri.

**Controlli sui dati.** Nessuna differenza in 165 ricalcoli con dati troncati e 30 prove aggiuntive con prezzi futuri alterati. Le 1.485 ricostruzioni dei conti interni usano solo intervalli maturi. I 972 controlli supplementari di percorso confermano ordini e saldi fino al taglio. I piani originali e con filtro a 63 sedute e i rispettivi conti sono allineati a W03. Wolfram Language ha verificato dai rendimenti mensili i quattro saldi TR incrociando nomi e riserva. Non è emerso uso del futuro nel codice controllato. Restano possibili revisioni delle fonti e distorsioni dovute al catalogo disponibile oggi.

**Incertezza.** Bootstrap appaiato e circolare, 50.000 repliche con blocchi di sei mesi. Per ciascun mercato si confrontano con la coppia originale il filtro a 63 sedute, la durata adattiva, i ribassi, la penalità e la scelta globale. Nessun vantaggio confermato al 95% con correzione simultanea sui 15 confronti. In EU la scelta globale replica esattamente il riferimento. Su TR i +9,61 punti del filtro hanno una banda da −5,36 a +24,58. Solo usando blocchi da 12 mesi la durata adattiva TR esclude zero, risultato non stabile con blocchi da 3 e 6 mesi. La verifica aggiuntiva sullo stesso calendario di due riduzioni dà +0,125 punti con banda simultanea da −16,20 a +16,45. L'incertezza non consente di concludere che le scelte siano equivalenti. Lo storico era già stato utilizzato in W03.

**Esecuzione simulata.** Conti da 10.000 euro su TR ed EU e 10.000 dollari negli USA. TR usa quote intere, margine d'acquisto del 5%, barre nominali Xetra e dividendi separati. Gli altri due conti usano frazioni e prezzi rettificati. Unità fissa per ordine, 15 punti base per lato e 10 aggiuntivi sugli stop. Lo scenario combinato raddoppia i costi variabili e ritarda di una seduta. Con il tetto dell'1% del volume storico, solo come prova di stress, il rendimento TR passa a 6,19% per la coppia originale e 7,58% per quella meno correlata. Otto e dieci ordini base rispettivamente superano il volume giornaliero registrato. Imposte personali escluse. Disponibilità degli strumenti, spread ed eseguiti su Trade Republic non verificati.
