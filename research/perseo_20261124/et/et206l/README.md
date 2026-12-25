# ET206-L · Verifica LEAN del conto TR

25 dicembre 2026 · Chat ETF «integra LEAN in Perseo e ripeti il test ET206 su TR con 10.000 euro». [Piano](https://github.com/AM1975MA/Test/blob/2b771e27f0d21c32a1a4c57c9f4ec4e90c187e88/research/perseo_20261124/et/et206l/PIANO.md) · [Estensione](ESTENSIONE.md) · [ET206-R](../et206/README.md) · [ET207](../et207/README.md)

## 1. Il motore riproduce il risultato?

Sì, per tutti i 22 modelli C nei tre scenari principali. Replica del conto sul catalogo TR intero, 1.742 aperture dal 2 gennaio 2020 al 2 novembre 2026, 105 date di piano, 95 ISIN nei segnali su 1.848. EUR 10.000 all'inizio, capitalizzazione senza versamenti, prima degli ordini, nessuna liquidazione finale, imposte escluse. Drawdown espresso come perdita positiva fra aperture. È una replica tecnica su dati e piani già esaminati. Restano fuori il riaddestramento, i sottopanieri, i rami A e H e la conferma fuori campione.

| Modello | CAGR base | Calo base | Finale base | CAGR P | Calo P |
|---|---:|---:|---:|---:|---:|
| UNICA | 23,49% | 26,02% | 42.291,21 € | 19,69% | 17,55% |
| U-A | 33,00% | 26,02% | 70.193,45 € | 23,65% | 17,38% |
| X | 28,76% | 26,74% | 56.276,79 € | 22,93% | 17,45% |

U-A base supera UNICA di 9,50 punti di CAGR, stesso calo massimo dal 9 gennaio al 19 marzo 2020. U-A registra 482 ordini e 37 stop, UNICA 557 e 58. Massimo retrospettivo base fra i 22 per E0414-A al 36,23% con calo del 26,69%. Nello stress P il massimo passa a E0013-AO al 24,91% con calo del 25,11%. Le graduatorie dipendono dal conto. Nessuna promozione.

## 2. Come si confrontano LEAN e Python?

Python usa il motore originale C++ richiamato da gap206, con verifica contro gli archivi di ET206 per Q e P e contro gap206 per le 51 combinazioni principali. LEAN 2.5.18356 su .NET 10 riceve i piani e i segnali a monte, inclusi flag di conferma e distanze. Ricalcola in C# esposizione, rientri, allerte, budget e ordini. Non importa eseguiti o patrimonio Python. Usa dati personalizzati in EUR con orario convenzionale alle 12 UTC e mercato tecnico sempre aperto, nessuna conversione. Le barre giornaliere simulano apertura e successiva verifica dello stop sul minimo. Lo stop attiva un ordine a mercato al minore tra apertura e barriera meno lo slittamento. Commissioni e prezzi usano modelli di esecuzione personalizzati. Nei due casi teorici simultanei Q e nominale senza vincoli si verifica la cassa a fine ribilanciamento, poiché l'ordine per ISIN può comprare prima di vendere. Negli altri casi si vende prima e si controlla la capienza a ogni acquisto.

Il riepilogo standard LEAN di U-A base contiene solo il conto investibile di 69.564,80 €, CAGR 32,789% e calo 26,1%. Su tutti i percorsi il CAGR stampato è riprodotto dal saldo senza dividendi separati con esponente 365/2496,5. Con 2.496 giorni e anno di 365,2425 giorni il CAGR prima dei dividendi è 32,8213%. Includendo 628,64 € accantonati alle rispettive date, ET206 raggiunge 32,9963% e calo 26,0177%. Il file confronto.csv conserva entrambe le letture. Per ET206 usare lean_cagr e lean_dd, calcolati nel codice C# dalla curva alle aperture.

**Controlli.** 120 confronti originari, di cui 113 allineati e sette divergenze su X frazionario. Tutte le 66 coppie Q, base e P coincidono. In sette scenari aggiuntivi la stessa regola di spareggio ripristina la parità. Nei 120 confronti allineati, 209.040 valorizzazioni e 60.812 eseguiti per motore, scarto massimo di patrimonio sotto 0,000001 € e di entrambe le metriche sotto 0,000001 punti. Date, sequenza, ISIN, tipo, quantità, prezzo e costo verificati con gli eventi LEAN. Nessuna indipendenza statistica fra scenari.

**Diagnosi conservata.** La prima implementazione arrotondava la capienza frazionaria al più vicino. LEAN ha respinto ordini per insufficienze infinitesime. Ora la capienza sequenziale frazionaria è arrotondata per difetto a 12 decimali con riserva di 0,00000001 €. Nelle maschere pari da 2 a 14 di X le richieste di pari controvalore possono ancora invertirsi per differenze di precisione. Massimo scarto giornaliero 404,03 €, massimo scarto assoluto di CAGR 0,045 punti. La maschera 4 differisce solo nella sequenza entro le tolleranze monetarie. Il controllo separato stable dà precedenza all'indice di catalogo minore entro 0,0000001 € in entrambi i motori. Per l'attribuzione X si usano questi sette controlli. Restano disponibili le righe std divergenti. Nessuna modifica alle strategie storiche.

## 3. Quanto pesa ogni vincolo?

Q su barre rettificate e frazioni dà a U-A il 34,50% di CAGR con calo 26,32%. Il passaggio alle barre nominali con dividendi separati vale −0,871 punti. Per la base ET207 le quote intere contribuiscono +0,018 punti e il margine del 5% −0,648 in media sui due ordini di inserimento. Nessun tetto di volume nella base. A parità del resto, azzerare separatamente 1 € per ordine, 15 pb per lato o 10 pb per stop aumenta il CAGR di 0,71, 5,62 e 0,30 punti. Insieme portano al 39,68%. Gli effetti di rimozione non si sommano.

Nel conto P storico lo Shapley sulle 16 combinazioni nominali, mediato sui 24 ordini di inserimento, attribuisce +0,009 punti alle quote intere, −0,434 al margine, −8,326 al tetto di acquisto dell'1% e −1,225 alla maggiorazione di 50 pb sulle vendite oltre il 5% del volume mediano precedente. Separatamente rimane l'effetto dati. Aggiungendo solo il tetto alla base si ottiene 23,73% con calo 17,31%, solo la maggiorazione 30,62% con calo 26,56%, entrambi 23,65% con calo 17,38%. La caduta dell'esposizione media dal 92,00% al 59,53% spiega perché rendimento e rischio calano insieme. Il tetto riduce 142 richieste nel conto P e resta esclusivamente uno stress.

**Scelta.** UNICA resta il riferimento. Verificare su nuove date la formazione delle coppie, le 23 revisioni e la quotazione per la quantità richiesta. Sette ordini U-A base superano il volume giornaliero Xetra osservato, due in P. Le barre non provano la disponibilità o la liquidità storica su TR. I risultati escludono fiscalità e dati di esecuzione reali. Nessun avvio di V01.

## Riproduzione

Copiare questa cartella con nome lean206 in una directory Linux nuova. Inserire i cinque archivi privati in inputs/ETF secondo input.sha256. Servono Bash, .NET SDK 10, Python 3.12 con NumPy, pandas, SciPy e scikit-learn, g++ C++17, curl e unzip. Eseguire `bash lean206/replica.sh`. Il programma verifica le impronte, usa i metadati LEAN al commit fissato e scarica il pacchetto da NuGet. JOBS regola il parallelismo. In caso di timeout di chiusura il singolo processo viene ripetuto una volta. Per il solo controllo sull'archivio privato estratto usare `python lean206/check.py` dalla radice.

In results206 i suffissi std indicano le regole originali, stable lo spareggio, ticket, impact e slip il singolo costo azzerato, free tutti e tre azzerati. Maschera −1 per Q, 0 per nominale frazionario, altrimenti sommare 1 per quote intere, 2 per margine, 4 per tetto e 8 per maggiorazione. Base 3 e P 15. Il campo cash è la cassa disponibile dopo gli ordini. nav è il patrimonio prima degli ordini, comprensivo della riserva dividendi. Eventi e serie private restano nell'archivio della Library. I CSV aggregati usano percentuali, punti percentuali ed euro.

Due esecuzioni con rigenerazione degli input hanno fornito CSV di confronto e attribuzione identici byte per byte. [Confronti](confronto.csv) · [Attribuzione](attribuzione.csv) · [Impronte](verifica.sha256).
