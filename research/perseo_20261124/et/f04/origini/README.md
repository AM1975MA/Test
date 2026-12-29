# F04 · Recupero degli esperimenti iniziali

29 dicembre 2026. Sulle 27 lacune iniziali abbiamo recuperato **22 riscontri numerici**, un riferimento documentale e quattro casi privi di evidenza individuale. Le altre 14 schede esaminate in questo modulo avevano già un riferimento documentale. [Aggiornamenti per ciascuna sigla](aggiornamenti.csv).

| Situazione F03 | Riesecuzione da input congelati | Ricalcolo parziale | Solo documentale | Lacuna |
|---|---:|---:|---:|---:|
| 27 lacune | 14 | 8 | 1 | 4 |
| 14 schede documentate | 2 | 12 | 0 | 0 |
| Totale del modulo | 16 | 20 | 1 | 4 |

La corrispondenza con gli archivi conferma la riproducibilità delle parti esaminate. Restano da provare la disponibilità degli input alle date originarie e la realizzabilità degli ordini. I dati erano già stati esaminati. Nessun risultato è una nuova verifica prospettica.

## I cinque casi privi di un risultato attribuibile

| Sigla | Riscontro |
|---|---|
| ET01 | Le 12 occorrenze Git riguardano il gruppo ET01–04 e segnalano l'assenza dei verbali. |
| ET02 | I due richiami in OLC09 sono una variabile Python di un secondo modello ExtraTrees. |
| ET03 | Nessun richiamo autonomo nelle fonti testuali esaminate. |
| ET04 | Nessun richiamo autonomo nelle fonti testuali esaminate. |
| OLC49 | La cella B2 del foglio NOTE del workbook OLC50 indica la cartella ETF_OLC49_EU_RISK_20261105 e un checkpoint OLC19. Mancano protocollo, variante ed esiti propri. Il rapporto MR21 dello stesso archivio riguarda OLC32. |

La ricerca nella Libreria per sigla, nei materiali dell'epoca e nei fascicoli contigui non ha identificato ulteriori prove individuali per questi cinque casi. Per ciascuna delle quattro sigle ET sono stati controllati anche [97 documenti e sorgenti](indagine_et.csv) negli originali ET05–09, ammettendo separatori e zero facoltativo. Nessuna corrispondenza. Non è accertato che i quattro numeri siano stati assegnati. La provenienza utile per riaprire ciascun caso è un verbale nominativo oppure una corrispondenza verificabile tra l'ID e il pacchetto di test datato.

Per le 27 sigle, [rinvii.csv](rinvii.csv) conserva i riferimenti puntuali trovati nel repository pubblico AM1975MA/Test. La ricerca ha esaminato gli oggetti di 5.880 commit, i percorsi nelle 499 revisioni distinte in testa ai rami e 5.357 file testuali distinti nei percorsi di ricerca selezionati. Le intestazioni di commit sono state cercate su tutta la cronologia raggiungibile. Il contenuto dei file è stato cercato nelle revisioni di testa con i filtri di [cerca_git.py](cerca_git.py). Sono escluse le aree ritirate. Le nuove revisioni possono cambiare il conteggio. Le mancate corrispondenze hanno valore entro questi limiti.

## Riscontri numerici

[Repliche](repliche.csv) riporta 971 tabelle effettivamente rigenerate da 17 pacchetti o moduli. Confrontati 4.641.259 valori numerici e logici presenti negli originali. Nessun valore fuori tolleranza e nessuna divergenza nelle altre colonne. Scarto assoluto massimo 4,55 × 10⁻¹¹. Il confronto verifica dimensioni, nomi, ordine, valori mancanti e dati letti dai CSV, con tolleranze assoluta e relativa di 10⁻⁸. Le tabelle con zero valori numerici sono state confrontate come testo. Non si verifica l'identità binaria della compressione.

- OLC38 ripete F1–F3 sullo snapshot originale europeo, compreso il verificatore. La mappa economica compilata a parte resta un dato di riferimento.
- OLC40 è contato tra i ricalcoli parziali. Il [codice pubblico alla riga 60](https://github.com/AM1975MA/Test/blob/c229aa89f24d97a6ca438803d0b0c805b586da34/research/olc39_eu_holdings_identity_20261103/migration_acc_guarded_20261103/build_eu_acc_guarded.py#L60) cita esplicitamente i criteri OLC40 ed è identico al sorgente nel pacchetto EU_ACC_STORICITA_CHECK. Ripetendo il filtro con lo snapshot OLC38 si ottengono gli stessi due CSV e lo stesso riepilogo. Dei nove casi a distribuzione, cinque hanno storia insufficiente, tre sono privi di equivalente verificato e uno supera il controllo della storia dei prezzi. Il candidato era già compreso nell'universo. Resta incerto se il filtro esaurisse il mandato OLC40.
- OLC77–79 e OLC81–90 ripetono i programmi principali usando gli input preparati originari. Per OLC87 è adattata la sola radice dei percorsi di OLC81 e OLC86. Sono esclusi due confronti accessori OLC84, un intervallo supplementare OLC86, registro, permutazioni e riepilogo di coda OLC87 e catalogo OLC90. Per OLC88 resta ipotetico il ritardo di pubblicazione.
- OLC106 riguarda i 20 percorsi della diagnosi e OLC107 i 200 percorsi del test principale. Per OLC107 nessuno dei 200 supera le soglie originali. Restano esclusi rispettivamente sei e otto prospetti accessori o verifiche aggiuntive.

[Ricalcoli](ricalcoli.csv) documenta 14.843 confronti su 34 gruppi di misure. Scarto massimo 1,46 × 10⁻¹¹, entro la tolleranza assoluta di 10⁻⁸. OLC47–48 usano gli archivi interni del consolidato OLC47–52. Il rapporto OLC48 coincide con la copia autonoma. OLC50–52 e OLC54 usano i workbook, inclusi i risultati OLC52 conservati separatamente dal precedente protocollo. Le annualizzazioni utilizzano 252 sedute e i conteggi delle sedute native ripresi da OLC80. OLC59 misura la copertura di 183 richieste, con 15 corrispondenze potenziali su proxy e nessuna quotazione di sede attestata.

Per OLC80, 93, 97 e 100–103 sono stati ricalcolati indicatori dai rendimenti o dai saldi. OLC101 usa la convenzione originale di valorizzazione che allinea il primo rendimento alla seconda data ed esclude il saldo finale dal calcolo dei rendimenti. Per ET05–09 si ripercorrono 1.764.831 osservazioni di saldo su 1.536 percorsi, con capitale, CAGR e perdita massima oltre a 7.185 rendimenti per anno o frazione. Le due righe di ciascuna scheda ET riutilizzano le stesse osservazioni. I segnali e le esecuzioni a monte rimangono congelati.

## Riproduzione

Le [impronte degli originali](impronte.csv) consentono il riscontro locale dei pacchetti riservati. Tenere OLC81 e OLC86 nella stessa cartella. Usare un ambiente isolato e una directory di lavoro vuota separata dai dati e dai sorgenti. I registri di esecuzione restano privati. Versioni usate Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, openpyxl 3.1.5, matplotlib 3.10.8 e threadpoolctl 3.6.0.

```bash
MODULO=/percorso/origini
DATI=/percorso/archivi
python3 "$MODULO/origini.py" "$DATI"
python3 "$MODULO/riesegui.py" "$DATI" 77 78 79 81 82 83 84 85 86 87 88 89 90 106 107
python3 "$MODULO/metriche.py" "$DATI"
python3 "$MODULO/primi_et.py" "$DATI"
python3 "$MODULO/cerca_et.py" "$DATI"
python3 "$MODULO/sintesi.py"
```

Per ripetere la sola ricerca pubblica, usare `python3 "$MODULO/cerca_git.py" > rinvii_correnti.csv` in un ambiente con Git e accesso al repository. Non occorrono gli archivi riservati per questa ricerca.
