# ET207 · Liquidità e rendimento di Perseo su Trade Republic

25 dicembre 2026 · Chat ETF «mantieni l’1% solo come stress test». [Piano](https://github.com/AM1975MA/Test/blob/072597a3eec6122525f6d504b86bafd770bdb33d/research/perseo_20261124/et/et207/PIANO.md) · [Approfondimento dopo il primo risultato](https://github.com/AM1975MA/Test/blob/8061576fe1c22873575e291096be2219d7ce88ec/research/perseo_20261124/et/et207/INTEGRAZIONE.md)

**Decisione dell’utente. Il limite dell’1% resta esclusivamente nello stress.** Tenere separati i vincoli del broker e le ipotesi del simulatore. UNICA resta il riferimento. U-A è la prima candidata per una prova prospettica, con X e U-M come confronti. Nessun avvio di V01 o ordine. Non è stato identificato un CAGR futuro affidabile.

## 1. Liquidità

Su 1.848 codici di partenza, 95 ISIN nelle coppie storiche C e 87 nella ricostruzione A, 43 comuni. Tutti i 139 sono nel [catalogo italiano TR consultato](https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf). Non dimostra disponibilità alle date degli ordini. Per i 95 di C, rilevazioni XSTU in EUR del 23 dicembre 2026, ore 21:59:39–59. A miglior lettera 93 coprono 10.000 €, a denaro 95. In lettera IE00BGBN6P67 mostra 909,30 € e IE00BYZK4776 1.107,25 €. Spread intero mediano 52,96 pb. I 95 link, volumi, quantità e orari sono nell’archivio privato. Verifiche aggiuntive esterne Tradegate BSX e LS Exchange, non sommabili. [Best Price e Direct Price](https://support.traderepublic.com/it-it/925) hanno modalità diverse. [Listino](https://traderepublic.com/it-it?openModal=pricing-scheme) 1 € e 2 € per operazione, oltre a spread e spese applicabili. [Margine indicativo](https://support.traderepublic.com/it-it/765-Why-do-I-get-a-message-that-my-balance-is-insufficient-when-placing-an-order) per acquisti a mercato 5%. Gli [stop](https://support.traderepublic.com/it-it/901) possono avere un esito peggiore della barriera.

Su U-A C, 482 ordini teorici, 103 sopra 10.000 € per effetto della capitalizzazione. Mediana 5.235 €, massimo 57.496 €. Sette superano il volume giornaliero Xetra e altri sette superano il controvalore sul lato pertinente della fotografia esterna. Sono gruppi disgiunti. I primi comprendono 2 acquisti e 5 vendite. Nessun eseguito TR verificato. Le barre giornaliere non misurano il book. Mancano quotazioni sincronizzate, instradamento, disponibilità storica, prezzi effettivi e parziali.

## 2. Stima condizionata alla selezione

82 mesi dal 2 gennaio 2020 alla prima apertura del 2 novembre 2026, 10.000 € iniziali. Quote intere, dividendi lordi separati, commissione 1 €, margine temporaneo 5%, attrito ipotetico di 15 pb per lato più 10 pb per stop, imposte escluse. Calendarizzazione e previsioni ET206-R congelate. Prezzo d’apertura usato per dimensionare ed eseguire. Il massimo calo è fra aperture. Risultati retrospettivi su dati già studiati.

| U-A | Base | 30 pb | 30 pb, stop +20 e ritardo di una seduta | Calo base |
|---|---:|---:|---:|---:|
| C, 82 piani storici più 23 revisioni | 33,00% | 27,53% | 24,97% | 26,02% |
| CM, storico solo mensile | 24,66% | 20,01% | 17,33% | 30,33% |
| AM, autonomo sul calendario di CM | 10,28% | 6,28% | 0,34% | 35,85% |
| A, autonomo con le sue date | 10,32% | 6,36% | 0,50% | 34,67% |

CM e AM usano i piani EQ13T e il Freno di origine. C meno CM vale 8,34 punti, CM meno AM 14,38 e AM meno A −0,04. Il secondo confronto include tutte le altre differenze di costruzione, incluse stime e gestione. A è un'altra selezione, non una previsione di C. A fine 2025 U-A C segnava 25,04% annuo e A −0,86%. Da gennaio a ottobre 2026 i due conti rendono rispettivamente 83,63% e 106,01%. Ripartendo liquidi da 10.000 € in 47 finestre triennali sovrapposte, A ne perde 31 e C nessuna. Né il campione né le 90 maschere sono indipendenti.

Con il solo supplemento sulle vendite grandi U-A C vale 30,62%. Con solo tetto 1% vale 23,73%, con entrambi 23,65% nel vecchio stress P. Con un sovraccosto simulato di 50 pb su entrambi i lati sopra il 5% della mediana delle 20 sedute passate, senza tetto, C rende 28,60% e A 8,37%. Le prove con [XLM](https://cashmarket.deutsche-boerse.com/cash-en/trading/etfs-etps/xetra-liquidity-measure-etfs) individuale da extraETF usano metà del valore per lato e 10 pb ulteriori ipotetici su tutti gli ordini. C vale 29,27% e A 7,94%. Con una seduta di ritardo 26,98% e 2,35%. XLM mensile e taglia effettiva non documentati per le schede. Si applicano dati successivi al test soltanto come sensibilità di costo. Nessuna calibrazione storica del broker.

## 3. Miglioramento e limiti

C base, UNICA 23,49%, U-A 33,00%, X 28,76%, U-M 28,00%, U-R 26,24%. U-A mantiene la gestione UNICA e usa lo stop adattivo ET08 tra 5,5% e 12%. Calo 26,02% su entrambe, 37 stop contro 58. U-A supera UNICA in 83/90, mediana dei differenziali +4,56 punti. CAGR mediano U-A 18,77% e X 19,23%. Su U-A e U-M il saldo relativo resta positivo togliendo i tre mesi di vantaggio maggiore (+10,40% e +8,62%). Su X −9,30%. U-A con stop fisso nel solo febbraio 2026 scende al 29,00%. I tre migliori mesi relativi spiegano circa l’80% del vantaggio logaritmico. Banda simultanea indicativa al 95% della differenza U-A contro UNICA −5,91 / +24,92 punti su 10.000 ricampionamenti appaiati a blocchi circolari di sei mesi, sei alternative distinte, senza correggere per tutte le prove svolte prima di ET207.

Nessuna nuova variante supera U-A sul catalogo. U-M usa distanza intermedia. U-R riduce la quota investita al rinnovo in proporzione alla distanza massima dello stop. Sharpe 1,07 contro 1,02 per U-A ma perde rendimento. Saltare aggiustamenti minori della stessa coppia non cambia C. Con due tranche sugli ingressi grandi, U-A sale a 33,02% ma il calo aumenta a 26,48%, 20/90 migliorano. Con penalità simmetrica il CAGR va da 28,60% a 29,70% e migliorano 80/90. Non introdurre il frazionamento senza dati dei costi per quantità. Nei controlli esteri di ET206-R su quote frazionarie U-A superava UNICA di 1,21 punti USA e 1,05 EU, non trasferibili direttamente al conto TR.

**Verifica decisiva.** Ricostruire da dati datati la selezione U109 e le 23 revisioni incluse quelle inframensili, preservando il primo disaccordo. Confrontare in parallelo su date future piani congelati e quotazioni del broker per la quantità richiesta, inclusi ordini ineseguiti. Riesaminare il confronto soltanto dopo aver distinto selezione effettivamente riproducibile, disponibilità e costi.
