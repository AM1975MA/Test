# ET138 · Fra i dieci di R, quali ETF finiranno nella coda positiva?

18 dicembre 2026 · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-18_ET138_v1.md) · [Sintesi](summary.csv) · [Bande](bands.csv)

**TR offre un indizio sull’ordine relativo. Le probabilità individuali restano vicine al riferimento storico.** Perimetro invariato, dieci nomi e posizioni R bloccati, sola lettura dei segnali. Nessun aggiornamento degli altri layer. Nessuna promozione.

## 1 · Campione

Gennaio 2024–ottobre 2026, primi piani mensili con dieci esiti validi come ET137C. USA USD, EU e Trade Republic EUR. Fra le aperture successive un forte rialzo supera di almeno 5 punti percentuali la mediana P01, un forte ribasso le resta sotto di almeno 5 punti. Il segno è relativo. L’estremo realizzato identifica il campione di valutazione solo dopo la previsione. Le osservazioni sono ETF-mese.

| Mercato | Mesi completi | Rialzi | Ribassi | Neutri | Mesi con entrambi | Solo rialzi / solo ribassi / nessuno |
|---|---:|---:|---:|---:|---:|---:|
| USA | 33 | 96 | 71 | 163 | 23 | 5 / 4 / 1 |
| EU | 34 | 54 | 55 | 231 | 14 | 12 / 5 / 3 |
| TR | 32 | 138 | 105 | 77 | 16 | 8 / 8 / 0 |

## 2 · Ordine nello stesso mese

Per ogni coppia con esiti opposti, l’AUC dà un punto se il rialzo riceve un punteggio maggiore e mezzo a parità. Si media prima per mese, poi fra mesi con entrambe le code. Il caso vale 50%. P è il modello ET131, N quello di ET122, O il segnale di segno ET119, E la scelta L04 di ET130. R e I sono gli ordini di ET137C. Le percentuali misurano il confronto fra due ETF già finiti agli estremi.

| Mercato | Coppie | P | N | O | E | R | I | P senza riuso |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 143 | 56,99% | 54,17% | 65,37% | 60,30% | 44,63% | 55,18% | 53,26% |
| EU | 79 | 53,27% | 59,29% | 50,06% | 62,62% | 47,86% | 40,71% | 46,43% |
| TR | 213 | 66,03% | 60,88% | 69,67% | 60,50% | 56,83% | 60,06% | 59,69% |

Nessun mercato raggiunge i 24 mesi misti previsti. In TR P registra 51,90% nel 2022–23, poi 56,34%, 57,38% e 81,48% nei tre anni successivi su 6, 4 e 6 mesi misti. Il vantaggio recente dipende molto dal 2026. L’ordine di O è interessante ma il controllo era descrittivo.

**Rischio e alternative.** Nelle posizioni TR con almeno un escluso nella stessa fascia di volatilità ed estremo di ET137C, P raggiunge il 76,00% (10 mesi, 76 coppie), contro 64,17% di N. Senza alternative, 59,67% in 5 mesi. Limitando il confronto a due selezionati nella stessa fascia congiunta, 85,71% su appena 18 coppie in 7 mesi. Sono campioni diversi e sovrapposti, non conferme indipendenti.

## 3 · Probabilità del singolo estremo

Brier medio a pari peso mensile fra i mesi con almeno un estremo. Più basso è meglio. Prevedere 50% dà 0,2500. La frequenza locale usa solo mesi completi precedenti con esiti maturi prima del piano e una osservazione aggiuntiva per classe. Le ultime due colonne riportano le quote medie mensili di ciascuna classe riconosciute alla soglia del 50%.

| Mercato | Mesi | P | N | O | E | Frequenza | Rialzi P | Ribassi P |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 32 | 0,2435 | 0,2398 | 0,2365 | 0,2390 | 0,2490 | 68,12% | 45,63% |
| EU | 31 | 0,2639 | 0,2537 | 0,2516 | 0,2515 | 0,2502 | 35,58% | 55,96% |
| TR | 32 | 0,2488 | 0,2546 | 0,2534 | 0,2517 | 0,2492 | 45,26% | 68,08% |

In TR P migliora il Brier rispetto alla frequenza di appena 0,00039. O ordina meglio ma ha errore maggiore. Un buon ordinamento fra gli estremi aiuta poco se il mese li spinge tutti nello stesso verso.

**[Diagnosi successiva](diagnosi.md).** In TR 105 dei 243 estremi si concentrano nei 16 mesi unidirezionali. Rispetto alla frequenza storica, P riduce la varianza degli errori entro mese di 0,00182 ma aumenta il quadrato dell’errore medio mensile di 0,00143. La seconda componente assorbe circa il 79% del guadagno. Identità descrittiva, non prova dell’esistenza di un fattore comune prevedibile. [Scomposizione](decomposition.csv)

## 4 · Verdetto e controlli

Tutti i 15 confronti comprendono lo zero nell’inviluppo delle bande simultanee al 95%. TR, AUC P meno N +5,14 punti con inviluppo da −22,73 a +33,02. Brier storico meno P da −0,0255 a +0,0263. Bootstrap sincronizzato con 12.000 ricampionamenti per durata e blocchi di 3, 6 e 12 mesi. Nessuna evidenza robusta di superiorità. Storico riutilizzato. La conferma richiede nuovi piani maturi. Proposta per la ricerca successiva, verificare separatamente previsione della direzione comune del mese e differenze relative fra i dieci, usando solo informazioni precedenti al piano.

[Registrazione](https://github.com/AM1975MA/Test/commit/89fe1f34b46df5dd52aaf3123f119ec3ef57431b) · [Punteggi congelati](https://github.com/AM1975MA/Test/commit/22bfa96be9dbb414ac1f56647ab211db97c61d05) · [Misure](https://github.com/AM1975MA/Test/commit/3f23e8805d9887dd883c769d930a0706f186e164) · [Mesi](monthly.csv) · [Storia disponibile](history.csv)

Da research/perseo_20261124/et eseguire `bash et138/replica.sh` nel checkout di ricerca con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0. Verifiche delle impronte, 1.740 selezioni, calendario ET137C, secondo calcolo AUC tramite ranghi medi, Brier per scomposizione e controllo cronologico. Replica locale con sei CSV identici. Stesso autore e stesse fonti.