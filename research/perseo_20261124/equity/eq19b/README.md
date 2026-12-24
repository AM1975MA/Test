# EQ19B · Dal ranking USA al conto TR

**EQ20 resta sospeso.** Tre criteri economici su quattro superati. Il ritardo di un’apertura è il punto debole sul catalogo. Il risultato della replica tecnica è positivo. Restano invariati UNICA e F7 storico.

24 dicembre 2026 · Chat ETF «Ok procedi con EQ19B su tutti e tre i punti» · [Piano fissato prima delle stime](https://github.com/AM1975MA/Test/blob/8c3404b3fd6d40180f0902366a2ea06cce0674f1/research/perseo_20261124/equity/eq19b/PIANO.md) · [Origine EQ19](https://github.com/AM1975MA/Test/blob/bdcc706cac7a62d9d5493c1f01147233bbbea21a/research/perseo_20261124/equity/eq19/README.md)

## Decisione economica

CAGR del catalogo TR e mediana delle 90 differenze di CAGR a parità di paniere. Le differenze sono in punti percentuali annui. Per passare a EQ20 servivano quattro segni positivi. R149 indica la graduatoria ricostruita con assegnazione indipendente dall’ordine. Il confronto è U109, a pesi uguali per entrambi.

| Scenario | R149 | U109 | Scarto catalogo | Mediana scarti | Vittorie |
|---|---:|---:|---:|---:|---:|
| Ordinario | 15,49% | 15,39% | +0,11 | +5,01 | 83/90 |
| Solo costo doppio | 13,36% | 13,17% | +0,19 | +5,15 | 83/90 |
| Solo ritardo | 13,79% | 15,65% | −1,86 | +2,96 | 72/90 |
| Stress congiunto | 11,84% | 13,28% | −1,43 | +3,08 | 73/90 |

I due scenari intermedi isolano gli effetti. Il calo massimo quotidiano sul catalogo sale dal 30,85% di U109 al 36,91% di R149 in condizioni ordinarie e dal 28,84% al 40,54% sotto stress. Sharpe ordinario 0,71 contro 0,70. Con 10.000 € iniziali la differenza finale è +167,68 € in ordinario e −1.954,93 € sotto stress. Gli scarti sono calcolati prima degli arrotondamenti.

| Criterio | Scarto | Banda simultanea 95% | Senza miglior mese | Senza migliori tre |
|---|---:|---:|---:|---:|
| Catalogo ordinario | +0,11 | −12,03 / +12,24 | −2,44 | −5,91 |
| Panieri ordinario | +5,01 | −4,75 / +14,77 | +2,98 | +0,12 |
| Catalogo stress | −1,43 | −12,31 / +9,44 | −3,91 | −6,67 |
| Panieri stress | +3,08 | −5,43 / +11,60 | +1,16 | −0,97 |

Le bande comprendono zero. I panieri si sovrappongono e condividono le date. Le vittorie descrivono la diffusione del risultato, senza costituire 90 prove indipendenti. Gennaio 2024 è il mese più favorevole al differenziale. Le omissioni ricompongono i rendimenti residui su base annua senza simulare nuovi ordini. I 5.000 ricampionamenti circolari usano blocchi di sei mesi comuni a tutti i conti e correzione simultanea sui quattro scarti.

## 1. Replica matematica

**12.218 posizioni su 12.218 identiche a H149**, incluse le prime due nello stesso ordine per tutti gli 82 rinnovi. Confronto a valle con l’archivio. I punteggi per la decisione derivano dagli indicatori e da 23 stime annuali per area e famiglia, con sole uscite mature prima di ogni gennaio. La parità riguarda gli ordini di graduatoria. Non si presume l’identità binaria di ogni punteggio.

| Ricostruzione progressiva | Ranghi uguali | Coppie uguali | Anche in ordine |
|---|---:|---:|---:|
| EQ19 con 3.5.0 | 736 | 32 | 23 |
| Pacchetto xgboost-cpu 3.1.3 | 1.830 | 60 | 56 |
| Return con xgboost 3.1.3 completo | 6.667 | 67 | 63 |
| Storico dei benchmark OLC15 | 12.216 | 82 | 82 |
| Precisione originaria dei modelli Hybrid | 12.218 | 82 | 82 |

Verificate le impronte delle quattro matrici Return e delle chiavi per ciascuno degli otto anni, fino a giugno 2026 per le previsioni archiviate. Per il 2026 l’estensione aggiunge 447 righe. Le 894 righe di sovrapposizione sono identiche su 125 e 42 variabili. Con gli stessi dati e semi, il cambio di sola matrice di previsione da DMatrix a QuantileDMatrix lascia 11.832 percentili Return discordanti oltre 0,000001 su 13.410 nel pacchetto CPU. Con la distribuzione completa 3.1.3, sempre su CPU, le differenze scendono a zero e coincidono le descrizioni di 24 × 360 alberi. Il confronto isola il pacchetto compilato. Non identifica quale singola opzione di compilazione spieghi lo scarto.

Il contesto originale usa le chiusure osservate di SPY ed EXSA.DE dal 1° febbraio 2019, con dati mancanti durante l’avvio delle finestre. Ripristinata la disponibilità effettiva degli indicatori, tutte le coppie coincidono. La conversione decimale di ogni previsione XGBoost prima della media, come nel CSV OLC14, elimina anche le due differenze residue di agosto 2025. Nessun peso appreso importato.

## 2. Equivalenti e ripiego locale

Per ciascun leader si conserva il miglior equivalente unico secondo EQ19. La ricerca usa fino a 253 sedute comuni precedenti, almeno 26 intervalli settimanali, errore relativo massimo 0,75 e correlazione minima 0,75. Se entrambi individuano lo stesso ISIN si conserva una sola copia. Si completano i due posti con i primi titoli locali distinti disponibili. Ordinamento finale per ISIN a pesi 50/50.

| Verifica | Catalogo | 90 panieri |
|---|---:|---:|
| Casi verificati | 82 | 7.380 |
| Inversioni che cambiavano i titoli | 21 | 2.027 |
| Inversioni che li cambiano ora | 0 | 0 |
| Coppie effettivamente modificate | 7 | 628 |

I 21 casi misurano la sensibilità ipotetica all’inversione. I sette cambi sono quelli osservati rispetto all’ordine storico. Ordinare soltanto l’esecuzione produce gli stessi risultati economici. Le differenze nascono dalla scelta del sostituto. Ripetendo il conto e annullando uno alla volta ciascuno dei sette cambi, lo scarto di stress resta negativo in tutti e sette i casi.

| Graduatoria e ripiego | Ordinario | Stress |
|---|---:|---:|
| EQ19 con ripiego storico | 12,60% | 8,51% |
| EQ19 con ripiego indipendente dall’ordine | 10,13% | 6,53% |
| Replica H149 con ripiego storico | 16,86% | 13,61% |
| Replica H149 con ripiego indipendente dall’ordine | 15,49% | 11,84% |

Il ripiego storico avrebbe superato le quattro soglie, ma resta sensibile alla posizione USA. Sceglierlo dopo aver visto i risultati cambierebbe il piano. La correzione costa 1,37 punti ordinari e 1,77 sotto stress rispetto alla replica col ripiego storico.

## 3. Quanto si perde su TR

Con pesi 50/50 frazionari, aperture mensili e nessun costo, la coppia USA rende il **46,33% annualizzato in dollari**. La coppia TR rende il **23,70% lordo in euro** sulle date dei piani locali. Il conto prudente arriva al **15,49%**. I primi due valori annualizzano 82 intervalli su 12 mesi. Il conto usa gli effettivi giorni trascorsi. Il divario lordo include valuta, calendario e composizione. Il passaggio al conto include vincoli di acquisto, quote intere, liquidità, costi e gestione dei dividendi.

Rispetto ai rispettivi universi equiponderati, il vantaggio lordo passa da +36,84 punti USA a +16,35 TR. Resta il 44,4% del differenziale. La media TR usa i candidati locali con entrambe le aperture valide, 100.448 su 100.471 osservazioni. I percentili medi delle scelte scendono dal 60,58° al 53,84°.

| Equivalenti distinti | Mesi | Media mensile USA rettificata | Media mensile TR | Correlazione |
|---|---:|---:|---:|---:|
| Due | 43 | 2,67% | 2,09% | 0,98 |
| Uno | 29 | 6,13% | 3,24% | 0,65 |
| Nessuno | 10 | 3,85% | −0,07% | 0,78 |

Per allineare le date si usa la prima apertura USA dal piano TR in avanti, con tre slittamenti. Il lordo USA così allineato vale 51,74%. La correzione mediante il rapporto fra crescita dell’ETF S&P 500 locale e SPY porta al 51,33%. È una stima che include anche differenze di orario e replica, senza un cambio EUR/USD puntuale.

**49 sostituzioni su 164 posizioni spiegano il 78,5% dello scarto logaritmico** fra coppia USA così rettificata e coppia TR lorda. Le altre 115 posizioni sono equivalenti diretti. La scomposizione ripartisce lo scarto logaritmico mensile in proporzione alle differenze di rendimento delle due posizioni. Nelle sette collisioni si mediano i due abbinamenti possibili. È un’attribuzione descrittiva. Le esposizioni USA con le maggiori perdite tra i ripieghi sono USL, PALL, PPLT e UNG.

La stessa graduatoria ristretta ai 74 nomi comuni con i 76 regionali trova due equivalenti in 29 mesi. Il vantaggio di R149 sul conto ordinario rispetto alla versione ristretta è +10,92 punti. Usando la prima coppia locale per entrambe quando non sono entrambe complete, restano 27 mesi di confronto diretto e il divario diventa −3,72 punti. La copertura e il ripiego incidono sulla conclusione.

## Controlli e decisione

Dal 2 gennaio 2020 all’apertura del 2 novembre 2026. Conto EQ17 su aperture nominali Xetra, 10.000 €, 1 € per ordine più 15 punti base per lato, 30 sotto stress di costo. Il ritardo sposta l’esecuzione di una seduta. Acquisti entro l’1% del volume mediano precedente, margine di acquisto 5%, maggiorazione di 50 punti base per vendite oltre il 5% del volume mediano. Dividendi lordi separati. Imposte escluse.

Riprodotti 364 percorsi storici U109 e riconciliati 2.503.971 eseguiti simulati su 8.736 percorsi, inclusi i controlli. Massimo errore sui saldi inferiore a 0,0000001 €. Sul catalogo R149 ordinario, due dei 296 ordini superano il volume riportato, uno dei due con volume nullo. Con filtro di volume a posteriori il risultato scende a 15,11% contro 15,39%. Mancano conferme sull’ammissione storica mensile del broker. Lo storico è già stato utilizzato in fase di sviluppo.

**Prossima verifica proposta.** Tenere fermi ranking e costi. Nei casi senza equivalente distinto, confrontare il primo titolo locale con la liquidità sulla sola quota scoperta. Registrare prima la regola e verificare su nuove date con quotazioni eseguibili. Riaprire EQ20 soltanto dopo il superamento dei quattro criteri con una regola indipendente dall’ordine.

## Tabelle di verifica

[sintesi.csv](sintesi.csv) · [contrasti.csv](contrasti.csv) · [ordine.csv](ordine.csv) · [scambi.csv](scambi.csv) · [trasferimento.csv](trasferimento.csv)
