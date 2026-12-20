# ET175 A–F · Volatilità, accelerazione e inversione

**20 dicembre 2026 · Conservare UNICA.** La nuova regola di pesi S è respinta per la ricomposizione. Il contributo del segno delle sedute resta inconclusivo. Il rapporto di volatilità V merita una verifica separata come previsore condizionato su TR. Nessun aggiornamento operativo. ET174 L03 resta aperta su nuovi piani P01.

[Rapporto](Perseo_ET175.html) · [Scheda A–E](PIANO.md) · [Calendario](CALENDARIO.md) · [Scheda aggiuntiva F](PIANO_F.md) · [Condizioni di passaggio](gates.csv)

Mandato della chat ETF dopo ET174. Verificare quando una volatilità in aumento preceda un'accelerazione favorevole o un'inversione e se sia utile per il CAGR. ET169 stimava la ripresa futura di volatilità dopo la calma. ET175 parte da un aumento già osservabile prima dell'apertura.

[Base](https://github.com/AM1975MA/Test/commit/d7603765318a0ef2ac86a2a0d31269bb7ea89e72) · [Piano A–E](https://github.com/AM1975MA/Test/commit/24be866d6b3483a19d546ae1804268a2eaabd988) · [Chiarimento sul calendario](https://github.com/AM1975MA/Test/commit/2378dcca0346fde23d780126b1e922b070c24b96) · [Congelamento](https://github.com/AM1975MA/Test/commit/ddd0b6daf4c53f586bbc875c52f324295123d0a7) · [Risultati A–E e piano F](https://github.com/AM1975MA/Test/commit/324e07d3e1cb38b8de47901f00db82881ca41d8a) · [Abbinamenti F](https://github.com/AM1975MA/Test/commit/412e831d9ab6a71666b59872827f85e56ae92080) · [Controlli](https://github.com/AM1975MA/Test/commit/2b7f8e1541de568dc631b5812d3213c8df9be9c7).

## A · Quando si verifica il segnale?

Rendimento log positivo nelle ultime 20 sedute e deviazione standard degli ultimi 10 rendimenti log superiore a quella dei 40 precedenti. 84.278 ETF-piano idonei ET119 dal 2022. Valutazione dal 2024 ai piani di ottobre 2026. Delle 55.088 osservazioni, 35.468 hanno una storia utilizzabile e 34.076 anche l'esito. In TR le caratteristiche sono disponibili per 28.749 su 47.450. La copertura incompleta limita la generalizzazione. [Dettaglio mensile](coverage.csv).

6.755 eventi e 6.591 esiti, di cui 33 sui titolari. Fra apertura del piano e successiva apertura P01, accelerazione se la velocità giornaliera log supera quella precedente, inversione se il rendimento cambia segno, altro negli altri casi. In aggregato 1.709 accelerazioni, 3.084 inversioni e 1.798 esiti intermedi. Nelle percentuali si dà pari peso ai mesi di ogni mercato. Le righe di ETF correlati non valgono come mesi indipendenti.

| Paniere | Esiti | Accelera | Altro | Inverte |
|---|---:|---:|---:|---:|
| USA | 536 | 29,87% | 35,82% | 34,30% |
| EU | 603 | 41,01% | 26,19% | 32,80% |
| TR | 5.452 | 31,93% | 30,00% | 38,08% |

## B · Il lato della volatilità separa le direzioni?

[Stime trimestrali](training.csv) · [Coefficienti](coeff.csv) · [Metriche](local.csv) · [Contrasti](rates.csv) · [Bande](intervals.csv). T usa trend e volatilità di partenza. V aggiunge il rapporto di volatilità e la sua interazione con la forza del trend. S aggiunge lo squilibrio fra i quadrati dei rendimenti giornalieri positivi e negativi e le sue interazioni. Stima logistica a tre classi con eguale peso per mese ed esiti maturi prima dell'inizio del trimestre.

Nel confronto S con V la riduzione del Brier condizionato ad accelerazione o inversione è +0,33 / −4,51 / −0,51% in USA / EU / TR. Nessuna banda simultanea principale di S esclude zero. Restano 32 mesi comuni per i due Brier, 33 per la scelta, 34 per il conto. In USA ed EU si osservano entrambi gli esiti netti in appena 23 e 19 mesi. La quota corretta e quella bilanciata su questi mesi sono descrittive. Escludere le quattro date EU con calendario diverso non recupera il vantaggio di S. Nella stessa tabella il controllo ET174 usa la coda relativa, distinta dall'esito assoluto di ET175.

## C · Quante decisioni cambiano?

[Piani](plans.csv) · [Vittorie e rinunce](choices.csv) · [Interventi effettivi](effective.csv). S incrocia le probabilità di entrambi gli ETF con il trend. Sul favorito in rialzo con volatilità crescente, il sovrappeso rispetto al 50/50 è dimezzato se il punteggio del compagno è maggiore. 21 eventi sul favorito e 20 con dati per entrambi. Su 102 piani S modifica 14 preferenze rispetto a UNICA e una rispetto a V. Il compagno vince 5 confronti su 14. Nei 7 casi in cui il favorito inverte, rimane davanti al compagno 3 volte. Il 2 giugno 2026 XSD perde il 3,15% contro il 20,96% di DBO fra le aperture del piano. Togliendo quell'intervento lo svantaggio di CAGR USA si riduce da 1,56 a 0,07 punti.

## D · Quale effetto sul patrimonio?

[Scenari](gains.csv) · [Anni e frazioni di anno](annual.csv) · [Omissioni](omissions.csv) · [Attributi dei controlli](effects.csv) · [Equivalenze dei pesi](identity.csv).

| Paniere | CAGR UNICA | CAGR S | Δ in punti | Calo max UNICA → S | Segnali / attivi |
|---|---:|---:|---:|---:|---:|
| USA | 67,57% | 66,01% | −1,56 | −24,84% → −23,79% | 6 / 6 |
| EU | 28,08% | 27,36% | −0,71 | −18,83% → −18,83% | 3 / 3 |
| TR | 65,43% | 65,14% | −0,29 | −26,31% → −26,31% | 5 / 4 |

Conto Q D2 dal 2020 con riserve EU del controllo datato come in ET174. Dal 2 gennaio 2024 al 2 novembre 2026, 365,2425 giorni per anno, dopo costi prima delle imposte. Δ su cifre complete. Tutti gli stress restano sfavorevoli nei tre panieri. E dimezza a ogni evento ammesso, T e V con la stessa regola di S, P mette in parità, G richiede anche il conflitto H22 di ET174, B premia le conferme salendo dal peso 2/3 al 75% oltre alle riduzioni di S. Sui piani extra TR scade il segnale. La scelta TR del 3 febbraio 2026 resta senza variazione perché uno slot è inattivo fino al rinnovo.

## E · Quanto è robusto?

[Stabilità](stability.csv) · [Verifiche giornaliere](check.csv) · [Etichette riconciliate](flag_audit.csv) · [Replica delle previsioni](pred_check.csv). Quattro famiglie primarie di sei confronti, 22 stimabili. Le bande usano 12.000 bootstrap circolari sincronizzati sui mesi comuni con lunghezza principale 6 e sensibilità a 3 e 12. Le medie individuali includono i mesi ammessi del singolo paniere. Le bande economiche misurano il differenziale log annualizzato. Le conclusioni non cambiano sui mesi comuni. Non si presume copertura statistica sull'intera storia delle ricerche.

La revisione indipendente di A–E ha riprodotto i punteggi, le decisioni e i controlli. Ha individuato gli indicatori mensili Q non alimentati dalle modifiche esterne dei pesi. Corretti dopo il ricalcolo nel codice di esportazione. Conservati q_action, q_decision, q_intervention originali. decision indica un piano ET175 che prescrive una modifica, intervention un mese con almeno una seduta in cui i pesi obiettivo differiscono da UNICA, anche per trascinamento. action vale 1 per la riduzione e −1 per il rafforzamento. Riconciliate 208.080 righe di patrimonio, 61.042 eseguiti e 6.960 righe mensili prima e dopo la correzione senza differenze finanziarie. [Registro pubblico degli eseguiti simulati senza prezzi](events.csv.gz). Restano aperti disponibilità originaria, rendimenti totali e verifica su data nuova.

## F · Spiegazione esplorativa successiva ad A–E

1. [V rispetto a T](contrast.csv) riduce il Brier condizionato del 3,42 / 1,07 / 2,47%. Solo TR ha bande simultanee favorevoli a tutte e tre le lunghezze. Verso l'inversione contro tutti gli altri casi, in TR l'errore aumenta dello 0,45%. L'esclusione dei rallentamenti è possibile solo a esito noto.
2. [4.042 confronti appaiati](match_summary.csv) a pari data e trend normalizzato e volatilità precedente simili, famiglie distinte. In Europa sui 32 mesi disponibili l'accelerazione è più frequente di 8,73 punti, l'inversione di 3,81. Scarto medio di rendimento −0,10 punti. Su 29 mesi comuni l'aumento della frequenza di accelerazione sale a 13,94 punti e la banda a 3 mesi comprende zero. Il riuso dello stesso fondo di controllo riduce l'informazione effettiva. [Bande F](f_intervals.csv).
3. [G guadagna 1,29 punti negli USA](concentration.csv) con tre soli interventi. Senza il 4 novembre 2024 perde 0,26 punti, senza PALL/XLK perde 1,08 punti. Nessuna modifica in EU e TR. Nessuna scelta di questa variante a posteriori.

## Replica e ripresa

Estrarre l'archivio privato autorizzato ETF, Perseo_ET175.zip, in una cartella di lavoro vuota. Contiene i 41 input di [inputs.sha256](inputs.sha256), inclusi Q D2 e gli input ET119 e ET174, e i registri completi. Su Test sono conservati codice, decisioni, risultati aggregati e impronte delle serie riservate. Usare Python 3.12.16 e [requirements.txt](requirements.txt) dalla radice che contiene et175. Il programma riesegue i modelli, gli ordini e i controlli. Su ambiente identico la replica ha restituito 64 file identici secondo [outputs.sha256](outputs.sha256). Le librerie numeriche e la compressione possono influire sulle impronte fra piattaforme.

```bash
python et175/replica.py
python et175/report.py
python et175/validate_report.py
```

**Prossima domanda proposta.** Sullo stesso piano prevedere il vantaggio relativo netto del compagno sul favorito, distinguendolo dalla perdita assoluta del favorito. Verificare prima le differenze dai precedenti ET114–117 ed ET174 F. Conservare separatamente V su TR e la calibrazione L03 per nuovi P01. E14 resta candidata. Nessuna raccolta avviata.
