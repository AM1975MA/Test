# L04P4 · Meno falsi cambi senza perdere inversioni?

**24 dicembre 2026 · Mantenere il settore S su A2.** Il filtro combinato PR riduce i falsi cambi su TR, ma perde 11 inversioni che S riconosce e ne aggiunge due. Il risultato migliore fra le varianti con entrambi i vincoli è circoscritto ad agosto e settembre 2025. Non cambiano UNICA, ORIG, F7, pesi o difese.

[Piano](https://github.com/AM1975MA/Test/blob/68d6bfad2b489a7d8abfac39126e8290c70c0b32/research/perseo_20261124/et/l04p4/PIANO.md) · [Blocco prima dei punteggi](https://github.com/AM1975MA/Test/commit/0374fff1e6893d4a2ea69028f8075fc0ed9a75ba) · [Controllo successivo](https://github.com/AM1975MA/Test/blob/9503d6e3762105f4ceaed521ee03fab82aba9bd8/research/perseo_20261124/et/l04p4/CONTROLLO.md) · [Confronto casuale](https://github.com/AM1975MA/Test/blob/9d40eb76e0a871a504cd5e4c84b2c4e0c9fbf099/research/perseo_20261124/et/l04p4/PARITA.md) · [Replica e dizionario](RIPRODUZIONE.md) · [Controllo tecnico](audit.txt)

## 1. Il filtro combinato non protegge tutte le inversioni

Il campione principale A2 comprende il 10% degli ETF con maggiore ampiezza prevista da L03. Ogni apertura usa solo informazioni fino alla seduta precedente. Un estremo è un movimento assoluto di almeno il 3% fra l'apertura e la ventesima chiusura con volume positivo in tutte le sedute. Su due mesi adiacenti valutiamo lo stesso codice, selezionato con esito estremo in entrambi. A verso stabile un cambio di previsione può introdurre un errore oppure correggerlo. La metrica storica dei falsi cambi comprende entrambi. Un'inversione esatta richiede **entrambi i segni corretti**.

| A2 | Accuratezza bilanciata S → PR | Falsi S → PR | Danni S → PR | Esatte S → PR | Perse / nuove | Panieri rigorosi |
|---|---:|---:|---:|---:|---:|---:|
| TR | 59,89 → 59,88% | 325 → 314 | 148 → 133 | 146 → 137 | 11 / 2 | 0/90 |
| USA | 47,01 → 47,53% | 21 → 19 | 10 → 9 | 6 → 6 | 0 / 0 | 52/90 |
| EU | 56,25 → 54,57% | 29 → 30 | 18 → 18 | 16 → 12 | 4 / 0 | 0/90 |

I denominatori sono rispettivamente 852, 72 e 74 prosecuzioni e 584, 54 e 60 inversioni. Gli USA superano i criteri puntuali su A2, ma l'effetto sparisce rimuovendo l'intervento del 4 settembre 2024. Quattro decisioni modificate, solo due coppie estreme interessate. In EU le quattro inversioni perse sono concentrate in due date. Nessun mercato supera tutti i criteri con le bande simultanee e le omissioni annuali. Su TR la differenza del tasso di falsi è −1,29 punti, con banda da −4,08 a +0,66 a sei mesi. Per le inversioni esatte la differenza è −1,54 punti, negativa anche togliendo un anno a turno. [Tabelle](summary.csv) · [Bande](bands.csv) · [Panieri](baskets.csv)

## 2. Che cosa aggiungono persistenza e scambi?

Quando S era corretto e ora propone di invertire, StopV3 mantiene il verso precedente se il gruppo prima gli si oppone e poi rientra. La variante P richiede che nelle due ultime finestre da 40 sedute si conservi almeno il 50% dei vicini iniziali. R richiede scambi continui del ticker e di almeno l'80% dei vicini attuali. PR richiede entrambe le condizioni. Ogni variante conserva S nei casi in cui non interviene. Tutte sono misurate sulla stessa selezione.

| TR A2 | Previsioni modificate | Falsi | Danni | Recuperi | Esatte | Perse / nuove |
|---|---:|---:|---:|---:|---:|---:|
| Settore S | 0 | 325 | 148 | 177 | 146 | 0 / 0 |
| StopV3 | 201 | 278 | 72 | 206 | 128 | 51 / 33 |
| Solo P | 70 | 295 | 114 | 181 | 144 | 14 / 12 |
| Solo R | 131 | 324 | 119 | 205 | 112 | 41 / 7 |
| PR | 46 | 314 | 133 | 181 | 137 | 11 / 2 |
| RiskPR | 9 | 321 | 144 | 177 | 147 | 0 / 1 |

**La persistenza da sola è il filtro più informativo su TR fra i due singoli.** Perde due inversioni in saldo, ma ne sostituisce dodici e ne perde quattordici. Richiedere anche R esclude casi favorevoli. Nei 20 passaggi estremi con P e senza R il veto evita 17 errori e impedisce 3 inversioni a parità di previsione precedente. Nei 28 con P e R il bilancio è 17 contro 11. Nei 44 con R e senza P è 14 contro 30. Nei 35 senza entrambi è 28 contro 7. Sono gruppi piccoli, con possibili differenze nei dati e negli strumenti. Non implicano che convenga preferire ETF poco scambiati. [Quattro celle](cells.csv)

Nei 46 interventi PR troviamo 45 esiti disponibili, 14 piccoli, 18 prosecuzioni estreme e 13 inversioni estreme. Restringendo alle coppie A2 confrontabili in entrambi i mesi si ottengono i 28 interventi come secondo mese. Con precedente comune corretto, i danni passano da 148 a 131 e le inversioni riconosciute da 146 a 135. La storia del metodo cambia anche il primo segno delle coppie successive. Questo spiega la differenza rispetto ai 133 danni e alle 137 esatte della tabella. [Origini comuni](origins.csv)

Con soglie al 30% e al 70% insieme a R i falsi TR sono 321 e 317, con 125 e 143 esatte. Nessuna delle due soglie elimina la perdita. Con scambi regolari anche nei gruppi estesi di L04P3 in entrambi i mesi, su 165 coppie TR A2 i falsi salgono da 26 a 28 con PR, con 21 esatte contro 23. Su finestre disgiunte PR conserva il limite, da 285 a 274 falsi ma da 135 a 126 esatte. [Scambi](sensitivity.csv) · [Finestre](disjoint.csv)

## 3. Le probabilità separate aiutano solo in poche date

Stimiamo prima la probabilità di un estremo, poi la probabilità di inversione condizionata all'estremo. Ne ricaviamo tre probabilità che sommano a uno. RiskPR applica il veto PR solo se la prosecuzione estrema supera l'inversione estrema di almeno 10 punti. La regola era nel piano. La sua analisi dettagliata è successiva al confronto principale.

Su TR A2 i nove interventi toccano otto famiglie e quattro date. Due il 3 dicembre 2024 e uno il 2 ottobre 2026 terminano con movimenti piccoli. Quattro il 4 agosto e due il 3 settembre 2025 sono prosecuzioni estreme. Su 852 coppie stabili i falsi calano da 325 a 321, tutti e quattro i cambi evitati erano dannosi. **L'inversione aggiuntiva dipende dalla correzione del primo segno.** A precedente S comune le inversioni individuate restano 146. Togliendo il 2025 sparisce l'intero vantaggio. [Omissioni per data](omit.csv) · [Annate](annual.csv)

La differenza sui falsi è −0,47 punti, banda a sei mesi da −1,62 a 0 e da −1,95 a 0 considerando undici varianti. Le condizioni puntuali con nessuna singola perdita tengono in 71 panieri TR su 90, che condividono date e strumenti. Con regolarità estesa i falsi salgono da 26 a 27. In USA ed EU RiskPR non interviene su A2. Il pareggio non conferma la trasferibilità. [Bande aggiuntive](riskbands.csv)

Su 10.000 estrazioni con stesso mese, segno iniziale e numero di interventi, il 2,43% dei sottoinsiemi di StopV3 e l'11,76% di quelli di PR uguagliano o migliorano RiskPR insieme su falsi, danni, esatte e perse. Fra le occasioni PR si possono scambiare solo sei delle nove decisioni. Queste percentuali sono confronti descrittivi dopo la selezione. [Controllo casuale](matched.csv)

## 4. Qualità delle stime e controlli

| A2 attivo con esito noto | Casi | Brier base | Brier con P e R | Differenza e banda a 6 mesi |
|---|---:|---:|---:|---:|
| TR | 2.128 | 0,6953 | 0,6970 | +0,0017 [−0,0003, +0,0040] |
| USA | 172 | 0,6796 | 0,6895 | +0,0099 [+0,0047, +0,0158] |
| EU | 245 | 0,6585 | 0,6551 | −0,0034 [−0,0102, +0,0038] |

Un Brier più basso indica un errore minore. L'aggiunta non migliora in modo robusto la stima a tre classi. In USA la peggiora. In TR A2 il modello completo stima in media 43,35% di movimenti piccoli contro 31,02% osservati, 30,38% di prosecuzioni contro 39,66% e 26,27% di inversioni contro 29,32%. Il catalogo usato per stimare ha una composizione diversa dal decile ad alta ampiezza prevista. [Brier](brier.csv) · [Calibrazione](calibration.csv)

- **Catalogo completo.** Da S a PR, TR passa da 1.624 a 1.605 falsi e da 436 a 423 esatte. USA da 102 a 93 e da 47 a 38. EU da 151 a 152 e da 90 a 85. RiskPR sul catalogo TR scende a 1.618 falsi e 435 esatte, perdendone due e aggiungendone una. Solo 5 panieri TR a catalogo su 90 rispettano la condizione rigorosa con RiskPR. F7 offre appena cinque coppie estreme in TR.
- **Rettifiche EQ17 a segnali fermi.** TR A2 passa da 3.961 a 4.199 esiti noti su 4.661. S conta 367 falsi e 188 esatte. PR 356 e 180, RiskPR 363 e 189. Sul catalogo TR rettificato RiskPR perde tre inversioni e ne guadagna una. Nessun riaddestramento sulle rettifiche.
- **Controlli temporali.** 55.088 previsioni per metodo e 13.255 casi attivi su 102 rinnovi. Dieci rinnovi con esito precedente aperto conservano S. Le stime usano esclusivamente esempi già chiusi. I prezzi rivisti e le selezioni storiche rimangono limiti. Nessuna conferma su date nuove, né prova di causalità economica.

**Decisione.** S resta il riferimento. Conservare RiskPR come ipotesi e congelare la soglia per nuove date. Per riaprire servono interventi distribuiti fra periodi e strumenti, riduzione dei falsi e dei danni anche tra gruppi regolari e nessuna perdita delle inversioni di S. Valutare separatamente la calibrazione del rischio di estremo sul decile A2 prima di modificare il filtro.
