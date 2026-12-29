# F11 · Quali informazioni aiutano davvero Perseo?

29 dicembre 2026 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/e5b5b64abe5aa254f8b38ace108aff063b2bb3c2/research/perseo_20261124/et/f11/PIANO.md) · [Controllo a calendario autonomo](https://github.com/AM1975MA/Test/blob/a4147b12b77d3a9b91803fa3d6c3450085ca99d6/research/perseo_20261124/et/f11/RISCONTRO.md) · [Sensibilità numerica](https://github.com/AM1975MA/Test/blob/e8dc50a2d7fb8fa020e1682a8a058ea9b5c3e411/research/perseo_20261124/et/f11/SOGLIA.md) · [Interazione esplorativa](https://github.com/AM1975MA/Test/blob/2510e31fb06c5a8effad1445207088207a97aaf4/research/perseo_20261124/et/f11/INTERAZIONE.md) · [Replica](REPLICA.md)

**Decisione.** Tenere EJ come riferimento e J e G di F10 come controlli. Tenere T e Q per un confronto su date nuove. I maggiori progressi sul catalogo TR vengono dalla modifica dei rientri settimanali. La quasi totalità del risultato di Q è già presente in T, che utilizza gli otto indicatori settimanali originari. Le informazioni aggiuntive migliorano alcuni aspetti della graduatoria, ma il vantaggio sui primi due ETF e sul conto non è confermato. Nessuna promozione operativa.

## Il capitale prima del 2024

10.000 € simulati su TR dal 2 gennaio 2020. Ogni mese va dalla prima apertura alla prima apertura del mese successivo. Il 1° dicembre 2023 è il saldo di novembre, prima di un singolo mese eccezionale. Il CAGR e il calo massimo coprono 82 mesi fino all'apertura del 2 novembre 2026. La colonna centrale è un rendimento cumulato su 23 mesi, da inizio 2022 a fine novembre 2023.

| Piano | 1 dic 2023 | 23 mesi | Fine 2023 | CAGR totale | Calo max | Saldo finale |
|---|---:|---:|---:|---:|---:|---:|
| I · S&P 500 tramite SXR8.DE | 14.509 € | +1,83% | 14.995 € | 13,43% | −30,84% | 23.655 € |
| H · EJ | 11.739 € | +2,12% | 16.984 € | 32,55% | −25,13% | 68.600 € |
| Z · F09 | 14.528 € | +6,44% | 21.072 € | 34,46% | −24,12% | 75.649 € |
| J · F10 mensile | 15.278 € | +3,19% | 22.242 € | 37,04% | −23,15% | 86.137 € |
| G · F10 graduale | 14.746 € | +1,69% | 21.462 € | 37,97% | −23,76% | 90.218 € |
| L · F11 principale | 15.038 € | +2,12% | 21.874 € | 38,30% | −23,55% | 91.702 € |
| O1 · selettore con dati originari | 15.163 € | +2,30% | 22.073 € | 38,54% | −23,77% | 92.789 € |
| D · indicatori di ribasso | 15.918 € | +6,54% | 21.882 € | 35,28% | −22,65% | 78.850 € |
| T · rientro con otto indicatori | 15.337 € | +4,96% | 22.330 € | 38,78% | −23,76% | 93.899 € |
| Q · rientro con nuove variabili | 15.409 € | +5,13% | 22.435 € | 38,79% | −23,63% | 93.949 € |

Q guadagna il 26,42% nel 2021 contro il 27,70% di J e il 35,51% del passivo. Nel 2022 perde il 7,43% contro il 7,51% di J. A luglio 2023 rende il 5,85% contro il 4,02% di J. Da gennaio a novembre 2023 il suo recupero è più rapido, ma non basta a eliminare lo stallo.

Il 4 dicembre 2023 inizia la prima sequenza di 21 sedute in cui Q e T rimangono almeno al livello del 21 aprile 2022. Sono 592 giorni contro i 602 di J, G e L. F09 aveva già recuperato nella stessa data. Il dato è riconoscibile solo dopo le 21 osservazioni. Le sedute complessive in cui il conto non raggiunge un massimo da almeno 63 sedute scendono da 541 per J a 491 per T e Q. D arriva a 466. I grafici del capitale rimangono in scala logaritmica.

[Saldi alle aperture mensili](risultati/saldi_TR.csv) · [Risultati annuali](risultati/anni.csv) · [Mesi](risultati/mensili.csv) · [Recuperi](risultati/recuperi.csv)

## Le dodici variabili aggiunte al Ridge

R ristima i nove coefficienti di base. Si aggiungono tre indicatori alla volta, poi tutti e dodici. L'IC è la correlazione di rango fra previsione e risultato a 21 sedute. Il rendimento lordo medio dei primi due è misurato sulle sole date con entrambi i risultati disponibili per la variante e per R. Il conto conserva invece il primo ETF e consente di sostituire solo il secondo con il capolista. Include vincoli e costi.

| Modello TR | IC medio | Date comuni | Coppia R | Coppia nuova | Differenza | CAGR conto |
|---|---:|---:|---:|---:|---:|---:|
| R · nove variabili | 0,053 | 66 | 3,26% | 3,26% | 0,00 pp | 36,05% |
| A · accelerazione e regolarità | 0,056 | 66 | 3,26% | 1,86% | −1,40 pp | 32,51% |
| B · sensibilità al mercato e rendimenti residui | 0,080 | 66 | 3,26% | 1,92% | −1,34 pp | 36,47% |
| V · volumi | 0,054 | 66 | 3,26% | 1,68% | −1,58 pp | 34,51% |
| D · ribassi e asimmetria | 0,067 | 63 | 3,40% | 1,92% | −1,48 pp | 35,28% |
| X · tutte le 21 variabili | 0,078 | 66 | 3,26% | 2,41% | −0,85 pp | 34,84% |

**B è il caso più istruttivo.** Migliora l'IC in 30 metà su 30 TR, 27 USA e 29 EU. Sul rendimento dei primi due prevale soltanto in 11, 5 e 11 metà rispettivamente. Sul catalogo TR i mesi della coppia almeno al +10% scendono da 10 a 7 sulle stesse 66 date. La prima lettura di B su tutte le 67 coppie disponibili era +1,85%. Il confronto appaiato a +1,92% esclude la data senza riscontro per R. Un miglioramento sulla parte centrale della graduatoria può coesistere con scelte peggiori ai vertici.

Il calcolo usa ranghi contemporanei per composizione e non elimina titoli per le nuove informazioni mancanti. Su TR la copertura va dal 66,6% dell'efficienza del percorso al 96,8% della tenuta nei ribassi. La correlazione prezzo-volume copre l'86,7%. Attenzione alle serie sparse. Gli esiti futuri assenti rimangono mancanti. Lo storico mensile utile comincia a febbraio 2021 su TR e USA e a marzo in EU.

[Date comuni](risultati/coppie_comuni.csv) · [Copertura](risultati/copertura.csv) · [Graduatoria TR](risultati/previsioni_TR.csv) · [Sottopanieri](risultati/vittorie_ranking.csv)

## Esito delle cinque prove

1. **Riconoscere la validità della graduatoria.** M raggiunge il 33,16% annuo su TR, P con il filtro di affidabilità il 32,77%. Separando le sette revisioni iniziali di attesa, il filtro blocca cinque revisioni. Le coppie bloccate rendono in media il 6,39%, quelle ammesse lo 0,94% su 50 valutabili. Pochi veti, nessuna evidenza che il filtro protegga dai periodi sfavorevoli. [Diagnosi](risultati/filtro.csv).
2. **Aumentare la quota dell'indice.** Nei primi anni solo 2 delle 8 segnalazioni settimanali TR favorevoli all'indice trovano conferma. La combinazione tra calendario mensile, soglia e quota già raggiunta lascia S identica a J su TR e USA. In EU modifica sei mesi e porta il CAGR dal 16,13% al 16,52%. Il confronto TR è inconcludente perché la regola non modifica il conto. [Decisioni](risultati/selettore.csv).
3. **Adattare la memoria.** In TR M sceglie 15 volte la memoria a dodici mesi e 16 la combinazione con il regime. Le restanti 38 revisioni usano la storia uniforme. La coppia migliora di 0,31 punti a 21 sedute rispetto a Y con sola memoria lunga, ma il conto scende dal 34,54% al 33,16%. Per il selettore principale L, le variabili nuove valgono −0,18 punti di CAGR rispetto a O a calendario comune e −0,24 rispetto a O1 autonomo. [Scelte](risultati/scelte_ranking.csv).
4. **Riconoscere i rientri.** La nuova regola chiede una probabilità di ripartenza superiore alla frequenza passata. F10 usava la probabilità del primo rialzo. T e Q scelgono la memoria sulle previsioni passate. Q può aggiungere ampiezza a 5 e 21 sedute, volatilità e dispersione. Prima di dicembre 2023 i falsi segnali TR calano da 28 con G a 6 con Q, ma anche le conferme scendono da 5 a 3 su 30 ripartenze. Su 308 settimane l'errore quadratico medio della probabilità è 0,20824 per Q e 0,20761 per T. Q cambia le istruzioni di J in sei mesi, quattro iniziali. In settembre 2024 rende il 16,85% contro il 9,81% di J. Escludendo quel mese dai rendimenti già emessi il vantaggio annualizzato scende da 1,75 a 0,50 punti. [Settimane](risultati/settimane_TR.csv) · [Interventi](risultati/rientri.csv).
5. **Premiare la continuità.** In TR il selettore L sceglie J per 26 mesi, P per 18 e Q per 38. La penalità rispetto al voto di sola crescita N cambia due mesi e porta il CAGR dal 37,70% al 38,30%. Senza settembre 2024 il vantaggio di L rispetto a J è circa 0,01 punti. Nei 13 mesi di EJ da almeno +10% il rapporto tra fattori composti è 99,27% per L, 99,23% per T e 98,65% per Q. Questa misura confronta i prodotti dei fattori di crescita. Q rimane sotto EJ in 7 dei 13 mesi. [Dipendenza](risultati/dipendenza.csv) · [Mesi forti](risultati/mesi_forti.csv).

## Quanto regge il risultato

| Area | CAGR J | CAGR G | CAGR F11 L | CAGR Q | CAGR T | Q sopra J prima di dic 2023 | Q sopra J sul CAGR | Q sopra G sul CAGR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TR | 37,04% | 37,97% | 38,30% | 38,79% | 38,78% | 4/30 | 11/30 | 24/30 |
| USA | 42,30% | 42,72% | 44,17% | 42,16% | 42,18% | 13/30 | 10/30 | 16/30 |
| EU | 16,13% | 16,33% | 16,36% | 16,23% | 16,11% | 9/30 | 8/30 | 18/30 |

Su TR Q raggiunge sei dei nove criteri. Restano sotto obiettivo il rendimento dei 23 mesi rispetto a F09, il calo massimo rispetto a J e la conservazione dei mesi forti di EJ. Nessuna regola raggiunge tutti i criteri sul catalogo o sulle metà TR. Con due sedute di ritardo Q rende il 34,07% contro il 32,49% di J. Nello stress s2 Q scende al 21,37% contro il 21,47% di J e un calo massimo del 26,94% contro il 26,34%. Con capienza ridotta e costi più alti il vantaggio si perde.

**Interazione esplorativa.** Sostituire il secondo ETF con D insieme ai rientri Q fa salire il risultato dei 23 mesi dal 5,13% al 7,47%. La quota del fattore composto nei mesi eccezionali scende all'80,87%. Limitare la modifica ai mesi in cui EJ è già in stallo da 63 sedute porta le due misure al 5,87% e 92,39%. Anche questa estensione perde sul CAGR rispetto a Q. [Esiti](extra/catalogo_TR.csv).

**Incertezza.** 10.000 ricampionamenti di mesi comuni in blocchi circolari di 6, con sensibilità a 3 e 12. Intervalli simultanei al 95% per famiglia, finestra e scenario. Per la differenza di crescita logaritmica annualizzata di Q rispetto a J sul catalogo TR, l'intervallo in punti va da −3,30 a +5,85. Per Q rispetto a T va da −0,55 a +0,57. Per l'IC di B rispetto a R va da −0,026 a +0,079. Nessun confronto principale supera la correzione nei quattro gruppi di risultati centrali a sei mesi. Le metà si sovrappongono e condividono il riferimento. L'intero storico è già stato osservato in altre prove. La correzione copre la famiglia indicata, non tutta la ricerca precedente.

## Controlli e limiti

Il walk forward annidato ripete selezione e validazione sui percorsi interni maturi di ogni composizione. Il controllo distinto ha replicato le scelte di 6.386 revisioni mensili e 29.016 previsioni settimanali. Margine minimo osservato di 17 e 5 sedute. I tagli temporali e gli esiti ricalcolati non hanno evidenziato uso del futuro nei passaggi verificati. La verifica della graduatoria parte dai punteggi prodotti e ricalcola esiti e scelte. La replica di R verifica anche i punteggi rispetto a F08.

Nel confronto a calendario comune, su TR 12 date interne disponibili per le sole variabili originarie vengono escluse per mancanza di un esito di un altro modello. Il controllo separato P1, E1, O1 riparte dai tre modelli F08. La differenza fra L e O1 rimane sfavorevole su TR. Due attivazioni USA nelle metà 09B e 14A hanno una media teoricamente nulla ma positiva per arrotondamento. La ripetizione con tolleranza 10⁻¹² cambia alcune varianti secondarie, fino a 0,16 punti di CAGR in c1, senza effetti sul selettore L o su TR. [Verifica delle memorie](verifica_memorie/README.md) · [Sensibilità](risultati/sensibilita.csv).

Riconciliati 9.984 conti, 16.995.160 saldi e 10.823.437 eseguiti simulati. Scarto massimo inferiore a 8,74 × 10⁻¹¹ unità monetarie. Il test di controllo ha anche rilevato 15 anomalie introdotte su copie. Conto centrale con quote intere, una seduta di ritardo, limite di capienza del 10%, commissione unitaria, 15 punti base più 10 sugli stop, cassa disponibile prima delle vendite e limite del 95%. Imposte escluse. Mancano book, disponibilità storica certificata ed eseguiti reali del broker. I risultati restano simulazioni. [Controllo contabile](verifica_conto/README.md) · [Totali](risultati/riscontro.csv).

**Punto di ripresa.** Misurare su date nuove il vantaggio di T su G e J. Per la graduatoria usare come verifica economica la qualità dei primi due e il rendimento della sostituzione del secondo, mantenendo separata la misura dell'ordine dell'intero universo.
