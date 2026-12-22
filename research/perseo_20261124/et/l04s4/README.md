# L04S4 · Meno falsi cambi, ma quante inversioni perse?

**Decisione del 23 dicembre 2026. Non adotterei la zona di incertezza sulla media di settore e residuo originale.** Su TR evita il 40,3% dei falsi cambi rispetto alla media senza zona. Allo stesso tempo smette di segnalare il 41,6% delle inversioni che prima intercettava, in termini netti. La precisione dei cambi rimasti passa dal 41,88% al 41,36%. Il segnale cambia meno, senza diventare più affidabile.

## 1 · Il confronto principale su TR

Il decile A2 di L03 contiene il 10% degli ETF idonei con rango ORIG per cui è prevista l’ampiezza maggiore. Nei 34 rinnovi mensili da gennaio 2024 a ottobre 2026 abbiamo selezionato 4.661 posizioni. Su 3.961 esiti osservabili, 2.659 sono movimenti di almeno il 3% in valore assoluto, dall’apertura alla ventesima chiusura. Questo insieme determina l’accuratezza del segno.

Per studiare i cambi servono due rinnovi consecutivi dello stesso ETF, selezionato in entrambi, con due movimenti forti. Abbiamo 1.436 coppie. Il verso effettivo è rimasto invariato 852 volte e si è invertito 584 volte.

| Modello | Accuratezza bilanciata | Falsi cambi su 852 | Cambi su 584 inversioni | Entrambi i segni corretti |
|---|---:|---:|---:|---:|
| Solo settore S | 59,89% | 325 | 224 | 146 |
| Residuo originale R | 50,78% | 177 | 145 | 36 |
| Media B | 55,34% | 290 | 209 | 98 |
| Zona ±0,10 | 55,39% | 212 | 157 | 69 |
| **Zona ±0,20 H20** | **55,19%** | **173** | **122** | **59** |
| Zona ±0,30 | 53,37% | 142 | 100 | 40 |
| Attendere il consenso | 53,39% | 114 | 91 | 24 |
| Zona sul solo settore | 60,46% | 280 | 187 | 126 |
| Zona sul solo residuo | 50,56% | 118 | 87 | 18 |

Il segnale H20 mantiene la direzione precedente quando la media dei due punteggi normalizzati è compresa fra −0,20 e +0,20. La soglia è su una scala da −1 a +1. Non è un rendimento. Fra tutte le 3.753 coppie consecutive selezionate, compresi i casi senza due estremi, H20 cambia previsione 702 volte contro 1.358 per B.

**Un cambio al momento giusto può essere nella direzione sbagliata.** Dei 122 cambi H20 coincidenti con un’inversione, 59 prevedono correttamente entrambi i segni. Gli altri 63 prevedono il passaggio opposto a quello avvenuto. Il modello identifica esattamente il 10,10% delle 584 inversioni, contro il 16,78% di B e il 25,00% di S.

## 2 · Quali errori elimina la zona

Rispetto alla media B, H20 toglie 166 cambi su tratti di verso invariato e ne aggiunge 49 diversi. Il saldo è di 117 falsi cambi in meno. Su tratti di verso opposto toglie 116 cambi e ne aggiunge 29, perdendone 87 netti. Per questo la sola differenza dei conteggi non descrive quali segnali sono spariti.

**89 dei 166 falsi cambi eliminati correggevano una previsione sbagliata.** Ad esempio, con due rialzi reali e una prima previsione negativa, cambiare la seconda previsione in positiva costituisce un falso allarme di inversione ma ripara l’errore sul segno. Quando il verso effettivo resta uguale, H20 sbaglia entrambi i mesi in 313 casi contro 224 per la media semplice.

Fra i 2.659 singoli estremi la memoria modifica 447 direzioni, corregge 208 errori e ne introduce 239. Il richiamo ponderato dei rialzi scende da 43,48% a 38,01%, quello dei ribassi sale da 67,19% a 72,38%. La BA è la media dei due richiami, ponderati per data, famiglia e linea. I conteggi dei cambi sono per singola linea.

## 3 · Stabilità e criteri fissati in anticipo

F è la frequenza dei cambi di previsione quando il verso effettivo resta uguale. T è la frequenza dei cambi quando il verso effettivo si inverte, a prescindere dalla direzione. Prima degli esiti abbiamo richiesto F inferiore, perdita massima di 2 punti di accuratezza bilanciata e di 5 punti di T rispetto sia a S sia a B. I due margini sono scelte di ricerca.

| H20 meno confronto, punti | Stima TR | Blocchi di 3 mesi | Blocchi di 6 mesi |
|---|---:|---:|---:|
| F rispetto a S | −17,84 | da −26,16 a −8,59 | da −25,94 a −8,21 |
| F rispetto a B | −13,73 | da −19,71 a −8,52 | da −18,80 a −9,23 |
| T rispetto a S | −17,47 | da −27,25 a −9,24 | da −27,65 a −10,75 |
| T rispetto a B | −14,90 | da −26,51 a −7,58 | da −29,41 a −8,56 |
| Accuratezza rispetto a S | −4,70 | da −9,84 a +0,06 | da −8,22 a −1,04 |
| Accuratezza rispetto a B | −0,14 | da −3,59 a +3,28 | da −3,32 a +3,04 |

Solo le due verifiche di F passano. Le quattro bande su T restano interamente sotto la perdita massima accettata. I risultati si basano su 10.000 ricampionamenti circolari appaiati per lunghezza, correzione di Bonferroni sui sei confronti per lunghezza e controlli omettendo ciascun anno. Il ricampionamento conserva i conteggi delle transizioni storiche, senza crearne ai confini dei blocchi.

| TR, periodo | BA senza zona | BA H20 | F senza zona → H20 | T senza zona → H20 |
|---|---:|---:|---:|---:|
| 2024 | 54,67% | 51,89% | 35,83 → 20,86% | 30,64 → 20,23% |
| 2025 | 55,18% | 57,11% | 30,14 → 15,96% | 47,14 → 20,00% |
| Gen–ott 2026 | 58,05% | 57,43% | 36,03 → 23,24% | 33,21 → 21,77% |

Sulle 1.346 coppie TR senza sovrapposizione delle venti sedute, F passa dal 32,40% al 19,52% e T dal 35,41% al 20,82%. Anche considerando tutti i rendimenti non nulli, F scende dal 33,41% al 16,95% e T dal 36,83% al 21,13%. La perdita di reattività rimane.

## 4 · TR, USA ed EU

| Decile A2 | Coppie stabili / invertite | BA media → H20 | F media → H20 | T media → H20 |
|---|---:|---:|---:|---:|
| TR | 852 / 584 | 55,34 → 55,19% | 34,04 → 20,31% | 35,79 → 20,89% |
| USA | 72 / 54 | 50,52 → 49,98% | 25,00 → 15,28% | 27,78 → 14,81% |
| EU | 74 / 60 | 56,40 → 55,92% | 45,95 → 31,08% | 35,00 → 23,33% |

Su 90 panieri ET182 per area, H20 riduce F rispetto sia a S sia a B in 90 panieri TR, 87 USA e 85 EU. Anche T scende rispetto a entrambi in 90 TR, 83 USA e 90 EU. **Nessuno dei 270 panieri passa simultaneamente i sei criteri puntuali.** I panieri condividono titoli, modelli e date. La ripetizione misura sensibilità alla composizione, senza fornire 270 campioni indipendenti.

| TR, altri perimetri | Coppie estreme | BA media → H20 | Falsi cambi | Inversioni segnalate |
|---|---:|---:|---:|---:|
| Catalogo idoneo | 5.444 | 55,51 → 56,55% | 1.424 → 689 | 685 → 396 |
| Decile ORIG | 863 | 56,47 → 57,22% | 219 → 127 | 102 → 68 |
| Primi 10 ORIG | 51 | 51,53 → 54,37% | 4 → 1 | 7 → 4 |
| Titolari F7 | 5 | 61,11 → 62,75% | 0 → 0 | 0 → 0 |

Il catalogo beneficia leggermente sul segno medio, ma perde inversioni. Su F7 TR le 46 osservazioni estreme producono appena cinque coppie confrontabili, una sola inversione vera. Non è possibile stabilire se il mantenimento aiuti i titolari.

## 5 · Astensione e conferma settoriale

**Astensione.** Se la zona produce una previsione sospesa anziché mantenere il segno precedente, si conserva il 58,57% delle selezioni TR A2 e il 38,09% delle coppie estreme. L’accuratezza è 58,43% sugli estremi con risposta, contro 60,58% del solo settore sui medesimi casi. I periodi sospesi non vengono saltati per costruire coppie artificiali.

**Verifica esplorativa successiva.** Poiché la media attenuava molto il segnale settoriale, abbiamo registrato un’ulteriore regola dopo aver visto il primario. Si segue il settore, tranne quando la sua intensità normalizzata è al massimo 0,20 e il residuo originale propone il segno opposto. In questo caso si mantiene la previsione precedente.

| Decile A2 | BA settore → conferma | Falsi cambi | Inversioni segnalate | Panieri entro i tre margini vs S |
|---|---:|---:|---:|---:|
| TR | 59,89 → 60,40% | 325 → 312 | 224 → 207 | 85/90 |
| USA | 47,01 → 47,52% | 21 → 17 | 17 → 18 | 76/90 |
| EU | 56,25 → 55,79% | 29 → 29 | 22 → 21 | 0/90 |

Su TR la conferma aggiunge 0,51 punti di BA e riduce F di 1,53 punti rispetto al settore. Entrambe le bande marginali al 95% includono zero per queste due differenze. T cala di 2,91 punti. Rispetto alla zona sul solo settore la conferma recupera 20 cambi su inversioni vere al prezzo di 32 falsi cambi in più. Il suo vantaggio non è dimostrato. I tre margini esplorativi contro S sono un confronto più limitato del primario a sei condizioni.

## 6 · Metodo e riproducibilità

- Le previsioni derivano dagli stessi due stadi walk-forward di L04S3. Il settore è il differenziale tra probabilità condizionata di rialzo del modello solo settoriale e frequenza storica. R è il residuo originale di ET172 basato sui gruppi statistici, diviso per la volatilità a 60 sedute e per la radice di 20. Si utilizzano i segnali disponibili prima dell’apertura, senza ricorrere ai rendimenti futuri per aggiornare lo stato.
- Per confrontare le intensità, si ordina il valore assoluto di ogni segnale fra gli idonei del mercato nello stesso mese. Si sottrae 0,5 al rango medio in caso di parità, si divide per il numero di idonei e si ripristina il segno. La media B pesa ugualmente i due valori. Se non c’è un pronostico del mese immediatamente precedente, H20 riparte dal segno della media. Zero è una chiamata positiva. Lo stato è per ETF del catalogo, indipendente dall’ingresso in una rosa.
- Prime aperture P01 su tre mercati, 55.088 righe. Le previsioni originarie ammettono solo esiti conclusi prima del rinnovo. L04S4 ha ripetuto i calcoli su ogni prefisso dei 102 rinnovi, con segnali identici. Ricalcolo indipendente dei 550.880 segnali delle dieci regole, delle transizioni e delle statistiche principali. Esiti mancanti esclusi senza rimpiazzo. Il filtro dei volumi richiede scambi in tutte le venti sedute.
- Le date sono storiche e già esplorate. I cataloghi sono ricostruiti, con prezzi corretti. Il test misura utilità predittiva e persistenza, senza dimostrare causalità economica o rendimento di una strategia. ORIG, F7, UNICA e protezioni restano invariati. Per riesaminare la conferma servono date nuove e un numero maggiore di vere inversioni dei titolari.

[Piano](https://github.com/AM1975MA/Test/blob/15da84b6eede3601a0e38de50a9b3205f70c4f98/research/perseo_20261124/et/l04s4/PIANO.md) · [Blocco prima degli esiti](https://github.com/AM1975MA/Test/commit/fd4616d353919882a27aab573c97d4c7f4df6519) · [Risultati primari](https://github.com/AM1975MA/Test/commit/bf808158ee6bd57faa131dd0529ea86a7fc49349) · [Regola supplementare](https://github.com/AM1975MA/Test/commit/f35a55be35b99b71a5996f05053c9eb6a576fa39) · [Segnali supplementari](https://github.com/AM1975MA/Test/commit/7b6e70d2fcdd3d7fd73db86bb176e166f6239bd5) · [L04S3](https://github.com/AM1975MA/Test/blob/4686cbf39be72c79c8b90ea5514a8da9a4bbd6a0/research/perseo_20261124/et/l04s3/README.md).
