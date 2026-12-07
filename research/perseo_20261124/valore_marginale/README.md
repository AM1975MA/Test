# Perseo · Quanto vale sostituire il titolare dopo i costi?

**7 dicembre 2026.** Il modello che stima il valore netto di un cambio migliora di 0,27 punti il CAGR europeo e peggiora quello degli USA e di Trade Republic (TR). Il controllo più semplice, basato sulla media storica, guadagna tra 0,19 e 0,70 punti di CAGR sui tre panieri. Decide soltanto otto sostituzioni in tre mesi di calendario e perde il vantaggio USA con un'apertura di ritardo. U109 resta il riferimento.

[Protocollo registrato](https://github.com/AM1975MA/Test/commit/92dc07af289403f1f33d5deb4727d7f03a510909) · [Esperimento precedente](../condizioni_combinato/README.md) · [Risultati completi](risultati/)

## Conti netti

Dall'apertura del 2 gennaio 2020 a quella del 2 novembre 2026, 82 intervalli per paniere, capitale iniziale 10.000. Commissioni di 15 pb per lato più un'unità per ordine, prima delle imposte. La stima utilizza una regressione ridge mensile. La versione prudente richiede che il ventesimo percentile della media prevista nei ricampionamenti sia positivo. Il controllo MEDIA decide in base al solo guadagno medio storico regolarizzato, uguale per tutti i candidati di un dato mese.

| Regola | CAGR USA | CAGR Europa | CAGR TR | MaxDD USA | MaxDD Europa | MaxDD TR |
|---|---:|---:|---:|---:|---:|---:|
| U109 | 44,53% | 19,85% | 25,57% | −27,79% | −27,12% | −25,96% |
| Combinato sempre abilitato | 42,25% | 17,29% | 29,26% | −24,93% | −27,12% | −27,29% |
| Combinato sempre abilitato dalla disponibilità della nuova stima | 40,61% | 18,23% | 30,02% | −24,93% | −27,12% | −25,72% |
| MEDIA, solo media passata | 44,86% | 20,04% | 26,27% | −22,76% | −27,12% | −25,96% |
| STIMA, quattro predittori | 40,30% | 20,11% | 22,79% | −31,60% | −27,12% | −27,10% |
| PRUDENTE | 44,09% | 19,85% | 24,40% | −27,79% | −27,12% | −25,96% |

Il piccolo incremento europeo di STIMA scende a +0,01 punti escludendo il 2025. STIMA perde 4,33 punti negli USA e 3,20 su TR con costi doppi. Con un'apertura di ritardo perde 4,22 punti negli USA e 0,74 su TR. PRUDENTE accetta una sola sostituzione in USA, nessuna in Europa e una su TR tra le proposte con esito misurabile.

Nessuna politica primaria guadagna i due punti di CAGR richiesti nei tre mercati. Tutti i 24 intervalli simultanei al 95% comprendono zero. Per STIMA contro U109 i differenziali medi mensili in punti di log-rendimento netto sono −0,247 [−0,719; +0,224] negli USA, +0,018 [−0,172; +0,209] in Europa e −0,187 [−0,678; +0,305] su TR. I calcoli usano numeri senza arrotondamento.

[Conti, sottoperiodi e stress](risultati/scenari.csv) · [24 intervalli simultanei](risultati/intervalli_24.csv) · [Criteri di promozione](risultati/decisioni.csv)

## Che cosa riesce a prevedere la stima

Per ciascuna delle 132 proposte del combinato abbiamo ricostruito la stessa posizione U109 fino all'apertura dell'ordine. Un conto esegue il cambio per quel piano. L'altro tiene il titolare. L'etichetta è il logaritmo del rapporto tra i patrimoni all'apertura successiva al ritorno al piano U109. Comprende stop, riserva, pesi e costi effettivi del modello nativo. Per 129 proposte l'esito è maturato entro il termine del campione. Le prime previsioni con training sufficiente sono del febbraio 2023. Su 100 decisioni a modello disponibile, 97 hanno un esito isolato osservabile.

| Paniere | Opportunità con previsione ed esito | Sostituzioni profittevoli | STIMA accetta | Di cui profittevoli | Riduzione dell'errore quadratico rispetto a MEDIA |
|---|---:|---:|---:|---:|---:|
| USA | 31 | 11 | 16 | 6 | +0,30% |
| Europa | 28 | 11 | 8 | 3 | +1,04% |
| TR | 38 | 19 | 17 | 6 | −12,13% |

Su TR gli episodi accettati da STIMA valgono in media −0,55 punti di log-rendimento netto del conto. Quelli respinti valgono +1,57. Il modello respinge le tre operazioni decisive identificate prima della prova: il passaggio Sudafrica–Turchia nel febbraio 2023 e le due sostituzioni della tecnologia USA con ETF blockchain nell'ottobre e novembre 2024. Prevede rispettivamente −0,94, −0,32 e −0,30 punti di log-rendimento. Gli esiti isolati sono +8,60, +7,77 e +5,91.

Per distinguere disponibilità di opportunità e capacità di riconoscerle abbiamo eseguito anche un replay che conosce in anticipo gli esiti isolati e accetta solo quelli positivi, dopo la stessa data di disponibilità del modello. Ottiene 51,28% negli USA, 23,19% in Europa e 36,29% su TR. È una diagnosi retrospettiva che usa dati futuri. Le interazioni fra ordini e stop impediscono di interpretarla come massimo teorico del conto. Serve a mostrare che in tutti e tre i panieri esistono sostituzioni utili fra i candidati già proposti.

[Errori previsionali](risultati/qualita.csv) · [Cambi accettati e respinti](risultati/cambi.csv) · [Le tre operazioni TR](risultati/tre_episodi_TR.csv)

## Perché il controllo MEDIA migliora in tutti e tre i conti

La media storica diventa positiva soltanto in ottobre e dicembre 2025 e in gennaio 2026 fra i mesi con proposte disponibili. Accetta tre cambi USA, due europei e tre TR. I guadagni sui tre conti sono quindi concentrati temporalmente. Con 30 pb per lato i vantaggi restano positivi (+0,24, +0,19 e +0,61 punti di CAGR). Con un'apertura di ritardo diventano −0,43, +0,24 e +0,80 punti. In un controllo esplorativo che estende a 27 la famiglia di contrasti, tutti e tre gli intervalli per MEDIA contro U109 contengono zero.

Ogni singolo cambio MEDIA è stato ricalcolato anche fino alla fine del campione. **Il 5 gennaio 2026 negli USA, sostituire VB con PALL vale −6,71 punti di log-rendimento all'orizzonte di addestramento e +4,20 punti dopo altre 21 sedute.** Alla fine del campione il differenziale è ancora +4,20 punti. I piani tornano uguali prima delle posizioni effettive. Nel febbraio successivo il registro U109 mostra stop su PALL il 5 e il 12, mentre MEDIA attraversa quelle date con una storia di esecuzione diversa. Negli altri sette episodi la variazione fra l'etichetta e la fine del campione è inferiore a 0,01 punti di log-rendimento. Il caso USA documenta un limite preciso dell'obiettivo usato per addestrare il modello. Il guadagno di MEDIA non basta a stabilire un vantaggio predittivo generalizzabile.

[Otto replay individuali, USA](risultati/diagnosi_media_USA.csv) · [Europa](risultati/diagnosi_media_EU.csv) · [TR](risultati/diagnosi_media_TR.csv) · [Incertezza di MEDIA](risultati/intervalli_media_esplorativi.csv)

## Metodo e verifiche

- Input disponibili prima dell'apertura: vantaggio di probabilità condizionale e vantaggio in log-odds di miglior decile rispetto al titolare, accordo di DIREZIONE e rapporto di rischio al ribasso a 63 sedute. Pesi bilanciati per mese, paniere e proposta. Ridge con penalità 12, trasformazioni calcolate sul solo training. Una ristima a inizio mese, almeno 30 proposte mature e 12 mesi storici. Ogni esito entra dopo la chiusura del proprio intervallo. La regola prudente usa 1.000 ricampionamenti dei mesi di training in blocchi di tre.
- Incertezza finale su 12.000 repliche con blocchi di sei mesi comuni ai mercati. Correzione simultanea su 18 confronti economici e sei previsionali. Storico già utilizzato in ricerche precedenti. L'universo TR è ricostruito e condivide esposizioni con l'Europa.
- 32 impronte verificate su archivi, stati e input del genitore. Riconciliate le 68 proposte della storia troncata al 14 giugno 2024, con 66 etichette mature. Scelte, previsioni, ordini e NAV riprodotti sul prefisso. Controllati 45 abbinamenti di conto, regola e scenario. Scarto di NAV sul prefisso inferiore a 0,000000001 unità monetarie. Il controllo a costi standard coincide con 618 ordini USA, 446 europei e 623 TR del riferimento.
- Per riprodurre, usare gli stati e gli archivi del [genitore](../condizioni_combinato/README.md), estrarre i suoi tre archivi input nella radice di ricerca, impostare PERSEO_WORK e INPUT_PERSEO ed eseguire [riproduci.sh](riproduci.sh). Versioni di riferimento Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0. [Impronte delle fonti](FONTI.sha256).
