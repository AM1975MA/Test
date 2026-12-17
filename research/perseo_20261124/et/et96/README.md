# ET96–98 · Quando spostare capitale fra i due ETF di Perseo

**17 dicembre 2026 · Studio retrospettivo.** Lasciare invariati i pesi di UNICA sui tre conti. Beneficio storico negli USA, con eccesso di rischio. Perdita in Europa e Trade Republic (TR). Nessuna modifica a F7, E14, V01, alle raccolte prospettiche o alla produzione.

[Rapporto in tre pagine](Perseo_ET96-98.pdf) · [174 decisioni e due alternative per data](out/trasferimenti.csv) · [Protocollo registrato](https://github.com/AM1975MA/Test/blob/143621ab34f8b0080401ffff7ea067bac299fa13/docs/perseo/esperimenti/2026-12-17_ET96-98_v1.md) · [Stime bloccate](https://github.com/AM1975MA/Test/commit/3d93990a9af965cb648a72a0617c7467a83e46de) · [Misure e replica](https://github.com/AM1975MA/Test/commit/358f0e50cf2eae01d6bb9dd8c0f29bc56c00e534)

## ET96 · Confronto fra mantenimento e due direzioni

Al primo piano mensile F7, spostare il 10% del capitale congiunto dei due fondi in una direzione oppure nell'altra, o mantenere. Non prelevare dalla riserva. Solo con entrambi i fondi attivi, quote relative iniziali fra 25 e 75%, dati disponibili e riacquisto consentito. Limite finale 85%. Modifica fino al rinnovo nativo successivo, con stop e rientri invariati. Ogni direzione isolata parte dal conto UNICA prima degli ordini. La differenza di patrimonio alla successiva apertura di rinnovo, prima dei nuovi ordini, è divisa per il patrimonio iniziale. Si sottrae la differenza di costo rispetto a mantenere. Il confronto secondario estende la valorizzazione al primo piano del mese seguente.

Il periodo di stima parte a gennaio 2020. In EU il primo piano coincide con l'avvio del conto e manca lo stato precedente, quindi è escluso dalla stima. Sviluppo da gennaio 2022 a ottobre 2026, 58 mesi per mercato, saldo finale al 2 novembre 2026. Dei 174 piani, 4 bloccati, 3 con quote o storia inadeguate, 49 astensioni volontarie e 118 trasferimenti proposti. Manca il rinnovo di ottobre 2026 per due proposte, USA e TR. Restano nel conto, escluse dai punteggi. Per ciascuna delle 49 astensioni una direzione risulta utile a posteriori. Una strategia attuabile avrebbe dovuto prevedere quale.

| Paniere | Utili / valutati | Rialzo | Perdita | Evitata | Sacrificato | Effetto costi | Netto medio | Occasioni su astensioni |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 30/47 | +84,83 | −21,46 | +14,77 | −32,59 | −2,12 | +43,43 | 6 |
| EU | 18/40 | +30,02 | −17,63 | +12,04 | −33,22 | +0,01 | −8,77 | 17 |
| TR | 11/29 | +39,74 | −22,95 | +15,71 | −55,41 | −0,30 | −23,19 | 26 |

Medie per intervento in punti base (pb) sul conto. Le prime due componenti riguardano il ricevente, le altre due il cedente. Differenze di arrotondamento possibili. Il netto sul secondo orizzonte è rispettivamente +43,43, −8,77 e −23,13 pb. Fra i 57 insuccessi, in 17 casi il fondo aumentato apporta un guadagno inferiore al rialzo sacrificato sul cedente. Su TR il 4 dicembre 2023 il trasferimento da IE000XAGSCY5 a IE000I8KRLL9 stimava +9,43 pb netti. Al 3 gennaio il contributo è +61,67 pb, la rinuncia vale 339,56 pb e il risparmio di costi 4,75 pb. Risultato −273,14 pb.

## ET97 · Previsione trimestrale del margine

Cinque differenze tra fondi, quota, log volatilità, momentum normalizzati a 21 e 63 sedute e massimo arretramento. Un modello Ridge per paniere, campione crescente con scadenze anteriori al trimestre, almeno 12 date. Le quattro componenti lorde per unità trasferita hanno regressioni separate con penalità unitaria sulla perdita media. Stimare il margine netto sottraendo il costo differenziale preventivato alle chiusure precedenti. Per agire si richiede che il beneficio lordo superi la sola parte positiva di questo costo più 30 pb sulla quota trasferita e due ticket sul capitale. Preferire il residuo positivo maggiore. Parità o dati mancanti impongono mantenimento. Il conto paga solo gli eseguiti.

| Paniere | Date valutabili | Δ MSE su zero | Δ MSE sul solo preventivo | RMSE nullo → modello (pb) | Netto previsto → osservato sulle scelte (pb) |
|---|---:|---:|---:|---:|---:|
| USA | 53 | +949 | +962 | 136,1 → 132,6 | +19,94 → +43,43 |
| EU | 57 | −341 | −347 | 55,9 → 58,8 | +10,47 → −8,77 |
| TR | 55 | −218 | −230 | 96,4 → 97,5 | +9,05 → −23,19 |

Δ MSE in pb² = errore quadratico medio del controllo meno quello della previsione, con pari peso per data e direzione. La riduzione è positiva solo negli USA, anche dal 2024 e sui 50 mesi comuni. Nessun limite inferiore simultaneo positivo. Il modello si aspetta in media un beneficio anche dove la scelta perde.

## ET98 · Conti con reinvestimento

Il preventivo e l'ammissibilità seguono la storia di ciascuna politica. In base le decisioni differiscono da quelle a stato comune in 0, 2 e 1 date rispettivamente. In tutte le 117 modifiche sul conto continuo cambia almeno un eseguito rispetto alla corrispondente omissione. Gli ordini in base sono 418, 261 e 399, come in UNICA. I costi totali dipendono anche dal diverso patrimonio accumulato.

| Paniere | Cambi | CAGR UNICA → test | Δ base | Δ 30 pb | Δ ritardo | Δ combinato | Δ base su F7 | Massimo calo UNICA → test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| USA | 48 | 50,30 → 55,02% | +4,72 | +4,31 | +4,33 | +3,81 | +8,30 | −24,84 → −27,33% |
| EU | 40 | 24,36 → 23,37% | −0,99 | −0,97 | −0,77 | −0,75 | −0,41 | −18,83 → −17,65% |
| TR | 29 | 43,69 → 41,59% | −2,10 | −2,03 | −2,44 | −2,34 | −0,74 | −26,31 → −27,15% |

Δ in punti di CAGR rispetto a UNICA nello stesso scenario salvo colonna F7. D2, 15 pb per lato più 1 USD o EUR a ordine. Stress di 30 pb, ritardo di una seduta, combinazione con ulteriori 10 pb sugli stop. Calo misurato alle aperture. Il deterioramento USA di 2,48 punti supera il massimo di un punto. Soglia di +0,50 punti di CAGR per ciascun mercato mancata in EU e TR.

| Variazione base su UNICA in punti di CAGR | USA | EU | TR |
|---|---:|---:|---:|
| Solo ricevente | +4,83 | −0,66 | −2,13 |
| Nessuna soglia di costo o riserva nella scelta, costi pagati | +5,58 | −1,03 | −1,26 |
| Verso il fondo meno pesato | −5,47 | −1,20 | −0,22 |
| Modello completo senza le tre scelte migliori | +1,81 | −1,52 | −3,35 |
| Senza gli interventi sul fondo più frequente | +5,43 | −1,22 | −2,02 |

Le omissioni sono simulazioni integrali. I fondi più frequenti sono PALL, EXV3.DE e IE00BMC38736. Escludere le date senza esito dà +5,17 punti USA e −1,80 TR. Eliminando invece i tre mesi più favorevoli dallo scarto logaritmico, il vantaggio annualizzato è +1,61, −1,34 e −2,60 punti log. Nessun controllo è selezionato come nuova variante.

Intervalli simultanei al 95% su due famiglie di sei confronti, con 12.000 ricampionamenti circolari sincronizzati a blocchi di 6 mesi, sensibilità 3 e 12. Sui 58 mesi economici gli scarti log annualizzati rispetto a UNICA sono +3,09 [−1,46, +7,64], −0,80 [−2,92, +1,33] e −1,47 [−4,68, +1,74] punti log. Questi intervalli riguardano gli scarti logaritmici. Ogni intervallo principale include zero. Non correggono il riuso dello storico nelle precedenti ricerche.

**Lettura esplorativa successiva.** Sulle scelte isolate, rinforzando il fondo già più pesato si ottengono 22/26 successi USA (+76,0 pb in media), 8/14 EU (+0,9), 5/10 TR (+2,3). Verso quello minore, 8/21 (+3,1), 10/26 (−14,0), 6/19 (−36,6). Prima di cambiare regola, confrontare su date nuove il valore aggiunto della previsione con l'aumento meccanico della quota dominante, a pari rischio. Nessun nuovo filtro ricavato da questi sottogruppi. Dati di prezzo, classificazioni, disponibilità storica, FX e distribuzioni non interamente certificati. Verifiche interne, nessuna validazione indipendente o su nuovi prezzi.

## Dati e replica

Lavorare da `research/perseo_20261124/et`. Usare Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Per il PDF servono ReportLab 4.4.10 e Inter 400Regular e 700Bold, cartella configurabile con `INTER_DIR`. Per la replica integrale ripristinare dal deposito privato in `inputs/ETF/` i due archivi `Perseo_Q_Ricerca_20261213.zip` e `Perseo_M5_Listwise_Top2_20261211.zip`. [Impronte](../et55/inputs.sha256) controllate da ET79 prima dell'estrazione in una directory temporanea. Mantenerli fuori dal repository.

```bash
bash et96/replica.sh
bash et96/replica.sh full
python3 et96/report.py Perseo_ET96-98.pdf
```

La prima modalità controlla le impronte. La seconda rigenera tutte le uscite. Una replica in cartella separata partendo dagli archivi ha riprodotto i 26 file byte per byte. Controllati i 60 adattamenti anche con Ridge via SVD, le date, le scelte, 197 simulazioni comprese le omissioni e i 24 confronti con ordini e patrimonio ET93. La contaminazione artificiale delle etichette immature lascia invariati i coefficienti.

- [Trasferimenti](out/trasferimenti.csv) contiene pesi iniziali sul capitale, alternative e risultati isolati. Il costo incrementale positivo si sottrae. Il guadagno sacrificato e la perdita sul ricevente sono importi positivi da sottrarre. Le celle vuote identificano quantità non disponibili o non applicabili. Per il conto continuo leggere `choices_*.csv.gz`.
- [Input](out/inputs.csv), [esiti](out/targets.csv), [coefficienti](out/models.json) e [previsioni](out/predictions.csv) sono congelati. I campi di rendimento sono frazioni salvo suffisso `_bp` o `_pb`. Il segno +1 aumenta il primo fondo. [Decisioni](out/decisions.csv) e [attribuzione](out/attribution.csv) includono mantenimento e controlli. Le somme di contributi isolati non sono rendimenti composti.
- [Errori](out/scores.csv), [calibrazione](out/calibration.csv), [mesi predittivi](out/predictive.csv), [intervalli](out/bands.csv) e [sensibilità](out/sensitivity.csv) distinguono i campioni. [Conti](out/accounts.csv), [omissioni](out/episodes.csv), [mesi](out/months.csv), [anni](out/annual.csv), [controlli](out/controls.csv), ordini e patrimoni compressi per paniere consentono di ricostruire il percorso. In `accounts.csv` filtrare `why` vuoto per i conti principali.
