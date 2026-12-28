# W26 · Cosa hanno colto i quattro percorsi storici

28 dicembre 2026 · Chat ETF «Ok procedi con W26 per capire come i 4 percorsi storici hanno anticipato Corea e auriferi e se il segnale è generalizzabile ad altri settori». Seguito di [W25 e W25B](../w25/README.md). [Piano depositato prima dei risultati](https://github.com/AM1975MA/Test/blob/35970f3249c248afeeba460cac12763eb772b2ea/research/perseo_20261124/et/w26/PIANO.md) · [Origine dei segnali](origini/ORIGINE.md) · [Revisione separata](revisione/REVISIONE.md).

**Esito.** In maggio la selezione ha seguito un rialzo coreano già molto avanzato. In agosto ha intercettato il recupero dei produttori d’oro. S11 sostiene soprattutto il secondo ingresso. Il segnale storico non supera i criteri di trasferimento fissati nel piano. Restano invariati Ridge 0,1 + UNICA e W21-N. Nessun aggiornamento del portafoglio.

## 1. Come si sono formate le due scelte?

| Panieri TR | 5 maggio 2026 · Corea | 4 agosto 2026 · Auriferi |
|---|---:|---:|
| Panieri con ingresso | 26/30 | 26/30 |
| Posizioni aperte | 28 | 26 |
| Dirette / per scorrimento della lista | 15 / 13 | 11 / 15 |
| 21 sedute fino alla vigilia | +39,61% | −7,71% |
| Prime cinque sedute dopo l’ingresso | +10,13% | +17,41% |
| Fino all’apertura successiva di riferimento | +28,32% | +24,64% |
| Entrambi gli estremi rinviati di una seduta | +20,32% | +22,12% |

I rendimenti sono medie lorde per posizione sugli ETF scelti. Le misure pregresse usano le chiusure, quelle successive le aperture fino al 2 giugno e al 2 settembre. Ogni strumento può ricorrere in più panieri. Sono due episodi già individuati da W25. Le 54 posizioni hanno ordini simulati di apertura e nessuna era già detenuta alla vigilia. Su altri mesi l’esposizione perde, ad esempio −21,03% sugli auriferi in marzo 2026 e −15,78% in Corea in ottobre 2026. [Episodi](riepiloghi/episodi.csv) · [Singoli ETF](riepiloghi/linee.csv) · [Precedenti](riepiloghi/precedenti.csv).

La classifica U76 combina i punteggi RETURN al 47,5% e HYBRID al 52,5%. Il secondo usa 21, 42 e 63 sedute e la memoria degli ultimi tre segnali. Il punteggio serve a ordinare candidati. Può privilegiare un settore anche dopo una flessione.

- **Corea.** IQQK, FLXK, LKOR e DBX8 sono ai primi quattro posti il 30 aprile. IQQK passa dal 15° al 1° tra le varianti senza e con memoria. Senza memoria il migliore coreano è ottavo. Nel catalogo completo il 4 maggio resta solo VVSM nel conto U90. U108 completa la coppia con il primo regionale IQQK e U109 la trasferisce. Ridge colloca IQQK al 247° posto.
- **Auriferi.** Il migliore è già terzo a maggio e secondo a giugno. Il 31 luglio sei produttori nei primi dieci di RETURN occupano i primi sei posti combinati. IS0E è terzo per RETURN, undicesimo per HYBRID e primo dopo la fusione. Manca la variante di luglio senza memoria. Falliscono i filtri locali per replicare BNO e USO. U90 compra IS0E il 3 agosto. Scartata la riserva SXR8, passano RARE e IS0E. Ridge colloca IS0E al 403° posto. F7 non modifica i due ingressi.

### Quanto conta ciascun percorso?

UNICA, E0013 ed E0414 ricevono la stessa coppia grezza con vincolo sul gruppo di ETF simili. Nel ripiego S11 può lasciare cadere questo vincolo. I percorsi si differenziano anche per l’esposizione attiva. Nel voto D ogni coppia distinta ha un voto ripartito fra le sue copie. Sono quindi al massimo **due proposte storiche distinte**. Per ogni esclusione ho ricalcolato il voto sui percorsi superstiti.

| Percorso escluso | Quota del voto storico sulla Corea | Posizioni coreane residue | Quota sugli auriferi | Posizioni aurifere residue |
|---|---:|---:|---:|---:|
| UNICA | 18,8% | 28 | 12,8% | 26 |
| E0013 | 23,4% | 28 | 12,2% | 26 |
| E0414 | 24,9% | 28 | 17,5% | 22 |
| S11 | 32,9% | 25 | 57,5% | 12 |
| Tutti e quattro | 100% | 0 | 100% | 0 |

Quote calcolate prima dell’esclusione e prima della normalizzazione finale del capitale. Solo nel caso senza S11, quattro panieri presentano quasi parità di voto sugli auriferi. A tolleranza 10⁻¹⁴ il conteggio può variare da 9 a 13. Il conteggio con tutti i percorsi è stabile. [Voti](riepiloghi/percorsi.csv) · [Esclusioni](riepiloghi/rimozioni.csv) · [Spareggi](revisione/spareggi.csv) · [Ingressi diretti e ripieghi](riepiloghi/origini.csv).

## 2. Il segnale si trasferisce ad altri settori?

Ho rimosso da TR i quattro ETF coreani e i sette produttori d’oro di W25B e ricalcolato la selezione. Dal confronto settoriale escono inoltre tutti i metalli preziosi e le linee senza settore W19. Per ogni paniere e mese confronto il rendimento medio dei settori presenti in almeno una delle due proposte grezze con quello degli altri settori. Ogni famiglia pesa una volta. Richiedo ultima chiusura e almeno 100 rendimenti validi su 126. Le etichette vanno dalla seconda apertura locale alla seconda apertura successiva. Ottobre 2026 termina al saldo del 2 novembre.

| 30 panieri per area | Mesi vinti | Scarto in punti/mese | Banda simultanea 95% | Fino al 2025 | Nel 2026 | Riduzione dell’errore quadratico medio in punti² |
|---|---:|---:|---:|---:|---:|---:|
| TR | 20/34 | +0,81 | −1,31 a +2,94 | +0,16 | +2,37 | −0,149 |
| USA | 22/34 | +1,22 | −1,01 a +3,44 | +0,48 | +2,99 | +0,113 |
| EU | 20/34 | +0,22 | −1,33 a +1,77 | −0,07 | +0,93 | +0,066 |

Ogni mese ha lo stesso peso dopo la media sui panieri con confronto. I tre cataloghi interi separati danno +1,19, +1,86 e +0,39 punti in 30, 29 e 30 mesi utili. Togliendo a posteriori il mese migliore di ciascuna area, sui panieri restano +0,45, +0,79 e +0,04 punti. In tecnologia lo scarto è +1,42 in TR, +2,47 negli USA e −0,07 in EU. Nei materiali è +1,71, −1,90 e +0,15. Questi esempi sono descrittivi. [Settori e segnali](riepiloghi/settori.csv) · [Per anno](riepiloghi/trasferimento.csv) · [Per mese](riepiloghi/mesi.csv) · [Omissione](riepiloghi/omissione.csv).

### Verifica fuori campione

- 34 mesi esterni da gennaio 2024 a ottobre 2026, 15 partizioni in due metà complementari per area e tre cataloghi. Totale di 3.162 combinazioni fra universo e mese per scenario e 29.168 osservazioni esterne di settore. I panieri condividono titoli e date.
- Per ogni mese, universo e settore, walk-forward annidato con storia crescente dal 2022. Il settore verificato è assente sia dalla stima sia dalla taratura del nuovo modello. Uso esclusivamente esiti conclusi entro la prima apertura del mese precedente a ciascun taglio, almeno otto mesi per stimare e sei origini interne valutabili per scegliere la penalizzazione Ridge fra 1, 0,1 e 0,01. Media, scala e imputazione sono interne a ogni stima. Le variabili di prezzo si fermano a fine mese precedente. Verifica a storia troncata su tre date di ciascun universo.
- Il modello di base usa momentum a 21, 63 e 126 sedute e volatilità a 21. Aggiungere la proposta storica porta l’errore quadratico medio TR da 22,905 a 23,054 punti². Il controllo autonomo che aggiunge forza a cinque sedute e distanza dal massimo a 63 peggiora in tutte le aree. Le bande al 95% per le tre misure principali coprono insieme 18 confronti. Uso 10.000 ricampionamenti circolari sincronizzati di blocchi di sei mesi e il massimo scarto assoluto standardizzato, senza ristima. Tutte le bande principali includono zero. Il piano richiedeva limiti inferiori positivi sia sul differenziale sia sulla riduzione di errore in tutte le aree e segni stabili prima del 2026. [Intervalli](riepiloghi/intervalli.csv).
- [W26B](COMPONENTI.md), esplorativo dopo la lettura delle classifiche. Il miglior percentile per settore di RETURN, HYBRID o della fusione, aggiunto singolarmente, non dà alcun miglioramento con limite inferiore positivo su 18 confronti separati. RETURN peggiora in EU sui panieri, con riduzione di errore pari a −0,146 punti² e banda da −0,288 a −0,004.
- [W26C](FASI.md), esplorativo dopo W26 e W26B. Fra settori provenienti da un calo a 21 sedute misurato a fine mese, in TR il differenziale è +1,90 punti su 21 mesi, 14 favorevoli, banda da −0,15 a +3,95. Fino a fine 2025 è +1,67, sul catalogo intero del periodo +0,47. USA +0,14 ed EU +0,46 sui rispettivi panieri. Dopo una variazione non negativa gli scarti sono +0,21, +1,22 e −0,49. Aggiungere la selezione per fase al controllo con fase aumenta l’errore TR di 0,279 punti², con banda da +0,015 a +0,543 su nove confronti separati. Il recupero TR resta un’ipotesi da verificare su date nuove. [Fasi](riepiloghi/fasi.csv) · [Intervalli](riepiloghi/intervalli_fasi.csv).

## 3. Il contributo economico regge senza gli undici ETF?

Per isolare la scelta dei nomi confronto i 13 percorsi (DP) con i nove Ridge (NP), a gestione comune. Ogni posto attivo riceve il 50% del budget, con le protezioni di Ridge 0,1 + UNICA. Simulazioni ante imposte con 10.000 EUR per TR ed EU e 10.000 USD per USA, quote intere sul 95%, ticket di 1, 15 punti base per lato e 10 ulteriori sugli stop. Due prove separate con ritardo di una seduta e con 30 punti base per lato. Dimensionamento al prezzo di apertura teorico, dividendi TR separati.

| Area | Mediana dello scarto di CAGR in punti | Panieri migliori | Fino al 2025 | Ritardo | 30 pb | Intero | Variazione appaiata del calo massimo sui panieri, positiva se migliora |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR | −8,19 | 6/30 | −12,26 | −8,00 | −8,32 | +15,25 | +3,10 |
| USA | +10,30 | 21/30 | +7,47 | +8,20 | +9,64 | +36,79 | −2,10 |
| EU | −3,42 | 9/30 | −4,36 | −3,44 | −3,73 | +3,86 | +0,01 |

La differenza mediana è calcolata sui conti appaiati. La banda TR va da −24,24 a +7,86 punti. Il confronto W25B tra D con tutti i pesi e le protezioni originarie e il singolo Ridge R risponde a un’altra domanda e si riconcilia a −0,31 punti sui panieri TR e +9,09 sull’intero TR. [Conti](riepiloghi/conti.csv) · [Confronti appaiati](riepiloghi/confronti.csv). I singoli anni nei CSV indicano rendimenti di periodo. Il totale e il periodo 2024–2025 sono annualizzati.

## 4. Quali verifiche restano aperte?

Il walk-forward annidato è verificato per le nuove regressioni. I piani sono ricalcolati con stime locali di Ridge, S11 e distanze ET12 e con i controlli W25. La [ricostruzione delle origini](origini/ORIGINE.md) coincide su 92.434 ranghi e 78 piani TR. I punteggi originari, alcune variabili comuni e gli ordini del conto di provenienza restano input storici congelati. I modelli a monte potevano vedere strumenti e settori poi esclusi nella nuova regressione. Mancano disponibilità puntuale degli universi, orari certificati ed eseguiti reali. Lo storico è già stato analizzato. Non si può certificare l’intera catena in tempo reale.

- [Calendario](riepiloghi/calendario.csv). Alla seconda apertura TR di settembre 2024 e 2025 era ancora attivo il piano di agosto. In EU in 32 mesi su 34 il piano risale alla seduta precedente. Il confronto usa quanto previsto dal piano in vigore.
- [Copertura](riepiloghi/copertura.csv). Il 4 dicembre 2023 TR ha appena 22 aperture rettificate. Novembre e dicembre 2023 mancano fra gli esiti interni utilizzabili. Integrando gli esiti di addestramento mancanti con prezzi nominali e dividendi, il peggioramento TR passa da 0,149 a 0,182 punti². Nel test esterno mancano 1.344 rendimenti su 128.976 linee TR conteggiate con ripetizioni, ma ogni aggregato di settore ha un esito valido.
- [Revisione](revisione/REVISIONE.md). Riconciliati 393.347 ordini e 1.860 curve di conto. Ricalcolate con SVD 175.008 previsioni e scelte della penalizzazione per W26 e W26B. L’intervallo simultaneo considera i confronti del rispettivo gruppo, senza correzione per l’intera storia di Perseo.

## Riproduzione

Replica in directory pulita riuscita dai [17 archivi verificati](input.sha256) e dagli [input di origine](origini/input.sha256). Corrispondono tutte le impronte dei [18 riepiloghi](esiti.sha256), dei [329 file di calcolo](privati.sha256) e dei [7 risultati di origine](origini/esiti.sha256). Lo ZIP privato contiene W26, i dettagli di stima, gli ordini e gli estratti per la verifica di origine. Per rigenerare tutto occorrono anche gli archivi precedenti elencati nel manifesto. Le quotazioni e i dettagli privati rimangono fuori dal repository.

Dalla directory che contiene solo W26 estratta, su Linux con Bash, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, unzip e sha256sum, eseguire `bash W26/replica.sh /percorso/archivi`. I controlli separati sono descritti in [REVISIONE.md](revisione/REVISIONE.md). Per rigenerare il PDF usare `python W26/rapporto.py` con ReportLab 4.4.10 e i font Inter indicati nello script. [Impronta del PDF](rapporto.sha256) relativa alla versione generata dal codice e inclusa nello ZIP. La versione salvata separatamente ha struttura PDF diversa con testo, rendering e collegamenti verificati identici.
