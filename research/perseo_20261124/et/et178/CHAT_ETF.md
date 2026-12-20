# Perseo · Registro della chat ETF · ET172–178

**19–20 dicembre 2026. Mandato di ripresa e ottimizzazione dei layer.** Misurare i miglioramenti sull’intero conto e ricomporre la strategia solo in caso di esito positivo. Conservare anche le alternative respinte. I collegamenti rinviano ai fascicoli di ogni prova, con piani, risultati, controlli e limiti. Le sigle delle varianti sono locali alla rispettiva prova.

**Scelta vigente.** UNICA con graduatoria ORIG, coppie F7, pesi selettivi CERTEZZA, stop e rientri SHOCK_DEPTH, esecuzione D2. E14 resta candidata. Nessuna promozione o ottimizzazione combinata. V01, phase1 e casuale restano sospesi. Questo storico è di sviluppo, già riutilizzato. I panieri USA, Europa e Trade Republic (TR) sono separati e hanno sovrapposizioni.

## 1. Quali componenti migliorano la previsione?

| Prova e riferimento | Riscontro in ordine USA / EU / TR | Decisione e limite |
|---|---|---|
| [ET172 A–E](https://github.com/AM1975MA/Test/blob/6f9b97b08d5e4fd568a5e427ba613c99193b4558/research/perseo_20261124/et/et172/README.md) · partenza | Su 84.278 coppie ETF-piano idonee il segno del residuo a 20 sedute raggiunge il 52,56 / 51,68 / 53,49% di accuratezza bilanciata. | Nessun limite inferiore sopra 50% nei 9 confronti sui movimenti ≥3%. Nessun filtro sul conto. |
| [ET173 A–F](https://github.com/AM1975MA/Test/blob/5ec6bfd3306476728c0919fb348840adbbc1e8c8/research/perseo_20261124/et/et173/README.md) · rango e pesi | 112.973 confronti, 49,86 / 49,02 / 50,23% di ordinamenti corretti. 23 sostituzioni. | Guadagni EU e TR fragili. Conservare la graduatoria e i titolari. [Tutti i 15 layer](https://github.com/AM1975MA/Test/blob/5ec6bfd3306476728c0919fb348840adbbc1e8c8/research/perseo_20261124/et/et173/layers.csv). |
| [ET174 A–F](https://github.com/AM1975MA/Test/blob/711f05f81d40523776e4bbd5a5224cf2a9d30286/research/perseo_20261124/et/et174/README.md) · calibrazione e code | L03 riduce il Brier rispetto a ET130 dello 0,33 / 1,09 / 1,35% su 52.270 esiti. L05 migliora nei primi due panieri e peggiora su TR del 3,54%. | Solo TR ha una banda favorevole per L03, errore sui titolari USA +0,46%. [Controllo su nuovi piani](https://github.com/AM1975MA/Test/blob/711f05f81d40523776e4bbd5a5224cf2a9d30286/research/perseo_20261124/et/et174/AVANTI.md) separato. |
| [ET175 A–F](https://github.com/AM1975MA/Test/blob/235606a83664637add5507bbf257e605c3edb418/research/perseo_20261124/et/et175/README.md) · volatilità | 6.591 episodi. Distinguere il segno delle sedute rispetto al solo rapporto di volatilità modifica il Brier condizionato di −0,33 / +4,51 / +0,51%. Una sola scelta differente su 102 piani. | L’aggiunta del rapporto al trend aiuta su TR solo escludendo i rallentamenti. L’accordo con H22 negli USA passa da +1,29 a −0,26 punti togliendo il 4 novembre 2024. |
| [ET176 A–E](https://github.com/AM1975MA/Test/blob/b6d2ad280f866c5616422093a5447f8d9ee8a9fe/research/perseo_20261124/et/et176/README.md) · vantaggio relativo netto | La stima diretta perde contro scarto zero e M2. 48 cambi di peso su 51 proposte. 19 su 46 mature coprono il costo. UNICA guadagna in 64 delle 98 finestre di calo simultaneo. | Confrontati separatamente i due interventi e la combinazione. Il piccolo margine europeo dipende dal 1° aprile 2025 e scompare con un’apertura di ritardo. |
| [ET177 A–G](https://github.com/AM1975MA/Test/blob/1fad836bd8b32d614e6f1fe0f91849fce7c8a10b/research/perseo_20261124/et/et177/README.md) · persistenza | 52 dei 64 guadagni iniziali durano al rinnovo. Su 95 allarmi classificabili, 12 perdite persistenti doppie, 25 singole e 58 assenti. Taglio utile a saldo finale in 11 casi doppi su 12, nessuno anticipato come doppio. | La previsione dei rendimenti riduce l’errore dello 0,90 / 4,22 / 5,45% contro la media. Incertezza compatibile con zero. Componente comune EU e TR, relativa USA. J coincide con la riduzione selettiva. |
| [ET178 A–E](README.md) · beneficio netto delle azioni | 5.805 scenari su 1.161 origini. 450 origini valutabili nel periodo di confronto. L’errore migliora in 6 confronti su 9, il beneficio della scelta in 2 su 6, senza limiti inferiori simultanei positivi. | Su 79 interventi maturi, 28 utili, 50 dannosi e uno neutro. In 2 casi doppi l’uscita arriva dopo un primo taglio del piano. Nessuna ricomposizione. |

## 2. Quanto cambia il rendimento annuo composto?

Scarti in punti di CAGR rispetto a UNICA sui 34 mesi gennaio 2024–ottobre 2026, prima delle imposte, con attriti D2. I rendimenti sono arrotondati dopo il calcolo. Il confronto non costituisce una graduatoria di varianti da selezionare sullo stesso campione.

| Prova | Intervento | USA | EU | TR |
|---|---|---:|---:|---:|
| Riferimento | CAGR UNICA | 67,57% | 28,08% | 65,43% |
| ET172 | CAGR del filtro completo a 20 sedute | 42,17% | 19,40% | 49,27% |
| ET173 | Sostituzioni | −5,05 | +0,77 | +0,74 |
| ET174 | H22, riduzione per rischio di coda | −8,63 | +0,34 | −2,29 |
| ET174 | M2, saldo dei movimenti | −2,59 | −0,32 | −0,17 |
| ET175 | S, dimezzamento del sovrappeso | −1,56 | −0,71 | −0,29 |
| ET176 | A, previsione relativa | −8,33 | +0,26 | −0,44 |
| ET176 | B, esposizione ridotta per cinque sedute | −4,09 | −6,71 | −7,60 |
| ET176 | A e B insieme | −10,73 | −6,62 | −7,52 |
| ET177 | J, combinazione sulla persistenza | +0,09 | 0,00 | −3,28 |
| ET177 | H, taglio congiunto fino al rinnovo | −4,58 | −9,38 | −16,25 |
| ET178 | V, beneficio diretto con cinque azioni | −8,37 | −0,70 | −5,20 |
| ET178 | N, vietata l’uscita completa | −3,82 | −0,90 | −6,56 |
| ET178 | S, solo tagli individuali | −2,92 | −2,98 | −7,05 |
| ET178 | H, solo dimezzamento congiunto | −0,72 | −2,07 | −7,65 |
| ET178 | X, solo uscita completa | −6,52 | −4,12 | −14,48 |
| ET178 | C, conferma nelle due metà | −1,02 | −4,27 | −4,36 |
| ET178 | T, previsione indiretta | −5,30 | −3,09 | −14,29 |

**Orizzonte distinto per i pesi di ET173.** Su 58 mesi 2022–ottobre 2026, UNICA supera il 50/50 di +8,72 / +3,28 / +4,68 punti. Il calo massimo peggiora di 1,58 / 3,27 / 1,63 punti. Il rafforzamento a 75/25 aggiunge +3,30 / +0,85 / +1,16 rispetto al peso base. Le bande simultanee comprendono zero.

## 3. Che cosa resta aperto?

- L03 rimane da verificare su piani nuovi a universo e segno fissi prima di intervenire su graduatoria o pesi. Nessun aggiornamento automatico delle regole o della raccolta.
- La riduzione del drawdown europeo di ET178 è un esito distinto dall’obiettivo di massimo CAGR. Una verifica sul rischio richiederebbe una soglia di costo dichiarata prima del nuovo campione.
- Per riaprire i tagli, confrontare su osservazioni nuove il beneficio previsto e quello realizzato sulle decisioni davvero ammesse, con regola di intervento e riferimento congelati. I 12 episodi doppi sono già stati esaminati. Gli esiti delle singole finestre non si possono sommare sul conto.
- La disponibilità originaria e la completezza dei rendimenti totali rimangono limiti trasversali. Nessun ordine reale. Le tabelle complete, inclusi i risultati nulli, sono nei fascicoli collegati.
