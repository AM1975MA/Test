# Riprodurre HF02 e HF02B

[Rapporto](README.md) · [Scheda iniziale](../../../docs/perseo/esperimenti/HF02_20261213.md) · [Scheda successiva](../../../docs/perseo/esperimenti/HF02B_20261213.md) · [Manifesto dei risultati](results/SHA256SUMS)

## Ambiente e input

Il calcolo parte da [HF01 congelato](https://github.com/AM1975MA/Test/tree/5220093440981828b09c007b229d7e349337de32/research/perseo_20261124/hf_mensile). Lasciare la cartella hf_mensile e tutti i suoi risultati accanto a questa. Per evitare qualsiasi sovrapposizione usare cartelle tmp e results nuove. Il codice richiede anche gli archivi di ricerca autorizzati del progetto, non inclusi nel repository. Le impronte dei due pacchetti sono nella [scheda HF01](../../../docs/perseo/esperimenti/HF01_20261213.md). Non occorrono i pesi delle reti, né un nuovo collegamento ai fornitori.

Usare Linux con Python 3.12 e l'ambiente di calcolo [HF01](../hf_mensile/REPLICA.md). In questa fase servono le dipendenze degli archivi Perseo, incluse NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, exchange-calendars 4.13.1 e joblib 1.5.3. Il calcolo non richiama Torch. Per l'inferenza originaria restano i limiti di versione e le condizioni d'uso descritti in HF01.

~~~bash
export PERSEO_Q=/dati/Q
export PERSEO_ARC=/dati/archivio
test -e "$PERSEO_ARC/inputs" || ln -s "$PERSEO_Q/inputs" "$PERSEO_ARC/inputs"
cd research/perseo_20261124/hf_incremento
bash run.sh
git diff -- results/SHA256SUMS
~~~

Il manifesto di riferimento ha SHA-256 `3676de15bf94b5e605d0dcc26dfba0f991f212918b43c5366df4edffe07ef7f7`. Il programma genera un manifesto per la nuova esecuzione. Confrontarlo con la revisione salvata per distinguere una riproduzione integrale dalla sola coerenza interna. Un cambio di piattaforma può produrre minimi scarti numerici o di compressione. Una seconda esecuzione con tmp e results vuote ha riprodotto i 69 file di dati identici byte per byte.

## Dalle previsioni all'errore incrementale

1. Il codice di controllo HF01 esegue F7 e UNICA nei quattro scenari e verifica il ritorno a UNICA senza interventi. [fit02.py](fit02.py) ricostruisce le 2.640 finestre di prezzi e controlla le impronte delle 10.560 previsioni di partenza. Ogni previsione usa al massimo 256 chiusure finite e positive antecedenti all'origine. Una serie discontinua può saltare sedute. In USA e TR i dati più recenti possono essere successivi alla formazione del rango. Il controllo di prezzo arriva alla medesima vigilia delle reti. Le 112 rettifiche D2 inciderebbero su 33 ingressi EU e 51 TR. [Elenco per riga](results/ingressi_D2.csv)
2. Il training inizia nel 2020. Ogni trimestre dal 2022 si utilizzano solo esiti conclusi prima della mezzanotte UTC iniziale. Disponibilità convenzionale a fine giornata, minimo dodici mesi maturi per conto, un terzo del peso per conto, poi pesi uguali per data e per linea. Le informazioni del giorno di esecuzione restano fuori dai segnali. Il calendario realizzato degli esiti serve per le etichette. L'ultima origine USA e TR entra nel conto e non nell'errore per mancanza di termine. Tre classifiche EU di ripiego da agosto a ottobre 2026.
3. Per il confronto relativo, i campi originali T2 rimangono sulla scala nativa. I campi aggiuntivi usano la deviazione standard ponderata calcolata prima della centratura per rosa. Per ogni gruppo di segnali si rimuove la proiezione lineare sul controllo mediante minimi quadrati ponderati, stimati sul solo training. Una ridge con penalità 0,10 predice l'errore residuo del controllo. La previsione complessiva è la somma del controllo e della correzione. La proiezione rimuove la dipendenza lineare nel training, senza garantire indipendenza statistica o causalità. Per stimare il livello e il rischio si usano intercetta non penalizzata e indicatrici di conto USA e EU, con TR come riferimento.
4. Si prova separatamente mediana, differenza fra quantili 90 e 10, somma di quegli stessi quantili meno due mediane, quindi i tre insieme, per ognuna delle quattro reti. Le ultime due alternative sono dispersione delle mediane e blocco completo. La dispersione usa il divisore tre e il blocco comprende dieci variabili. I nomi exa, chr, large e toto corrispondono a EXAONE, Chronos, Toto 2,5B e Toto 313M. [Scoring](scoring.py) usa MSE sul rendimento centrato dei dieci per le differenze, MSE sulla loro media per il livello, MSE sul valore assoluto per la dimensione, Brier per l'evento NAV finale inferiore a quella iniziale. Le probabilità sono limitate a [0,1] e la dimensione a valori non negativi. I segnali per il rischio del conto sono aggregati secondo i pesi obiettivo dei due titolari. L'esito incorpora difese e costi.
5. [HF02B](risk02.py) aggiunge deviazioni standard a 5, 10 e 42, movimenti giornalieri assoluti medi a 21 e 63, radice quadratica media esponenziale a 63 con decadimento 0,94 e deviazione standard su tutta la finestra. Per la prova sui pesi, entrambi i modelli stimano il movimento assoluto delle due linee separatamente. La [regola simulata](tilt02.py) aggiunge al peso relativo del primo un decimo di (B − A) / (A + B), limitato a ±0,05, dove A e B sono i due movimenti previsti. La quota dell'altro varia in senso opposto. Con una sola posizione attiva il piano resta invariato. È una prova diagnostica successiva a HF02.

## Intervalli e contabilità

Il [calcolo degli intervalli](../hf_mensile/prediction.py) ricampiona in modo sincronizzato 12.000 blocchi circolari di mesi, senza contrarre la griglia quando mancano dati. Seme 20261212, blocco principale di sei mesi e controlli a tre e dodici. Quantile 95% del massimo assoluto standardizzato. Sotto 24 mesi o con dispersione nulla, il limite non è disponibile. Il guadagno è la differenza di punteggi se più alto è meglio, o la differenza delle perdite nel verso opposto. Le bande sul MSE e sul Brier sono in unità di errore, la riduzione percentuale divide il guadagno per la perdita media del controllo. Il confronto a 12 mesi ha tre limiti superiori sotto zero, relativi a Toto 313M, due sul Brier e uno sulla combinazione dei ranghi. Non emerge un limite inferiore positivo su nessuna delle tre lunghezze principali di HF02.

| Tabella | Come leggerla |
|---|---|
| principali_pred, criteri_pred, bande_pred | 18 specifiche × 8 confronti × 3 conti. Principale su 51 mesi comuni. In sintesi_pred, own usa le date disponibili per ogni conto e misura. D2 ha 53 mesi comuni, dal 2023 sono 40. |
| pred_rel, pred_direct, pred_abs | Punteggi centrati o movimenti assoluti per riga. La chiave row rinvia a origini di HF01. Per ricostruire il rendimento di T2 aggiungere il livello agli scarti. |
| pred_mean, pred_loss | Livelli dei dieci e probabilità di perdita per origine. I fit e i risultati per data sono separati. |
| mesi_utilita, bande_conto_comune | Famiglia congiunta di 45 confronti di scelta sul medesimo stato e di conto autonomo su 51 mesi. Quattro serie costanti. Il saldo di scelta usa il preventivo incrementale una volta. |
| bande_conto_58, bande_economiche | Tutti i 27 confronti dei percorsi su 58 mesi e sottoinsieme del motore nativo. Il differenziale è 12 volte la media dello scarto log mensile. Non equivale alla differenza di CAGR. |
| B_principali, B_risultati | 90 confronti distinti. La metrica sign indica punti percentuali di classificazioni corrette nelle colonne pct e omit. Altrove le colonne indicano riduzioni percentuali del MSE. Gli scenari di omissione escludono le date più favorevoli per ogni singolo confronto. |
| B_ammissibilita, B_disaccordi, B_confronti_pesi | Proposte, possibilità di correggere entrambe le posizioni, confronto dei pronostici, effetto marginale sui pesi e sul conto. I valori economici sono frazioni, da moltiplicare per cento per esprimerli in punti. |

[Accounts](accounts.py) applica il motore C01. Capitale iniziale 10.000 nel 2020, USD negli USA ed EUR in Europa e TR. Stato ereditato a gennaio 2022. Costi di 15 o 30 punti base per lato più una unità per ordine, con e senza una seduta di ritardo. Nello scenario congiunto si aggiungono 10 punti base agli stop. Si sottraggono soltanto i costi effettivi nei saldi. I dati pubblicati sono elaborazioni, con codici sostitutivi locali a ciascuna prova e importi giornalieri arrotondati dopo i controlli.

Il criterio economico richiede almeno +0,50 punti di CAGR rispetto a UNICA in ogni mercato, nessun regresso rispetto a F7, negli stress e dal 2023, peggioramento del calo massimo entro un punto per scenario, tenuta alle omissioni e inferenza favorevole. L'impiego del rischio nei pesi è esclusivamente diagnostico. I criteri non sono soddisfatti.

## Verifiche e riproducibilità

- Riprodotti 1.869 punteggi T2 entro 2,10 × 10⁻¹⁶, 2.619 azioni, 24 controlli e 12 ripieghi. Concordano anche 62.424 righe giornaliere dei tre riferimenti HF01 pubblicate a sei decimali. [Prefissi di stima](prefix02.py) e [controlli finali](verify02.py).
- Su piani e previsioni di rete congelati, 70 controlli delle stime con prefissi e perturbazioni, oltre a 63 verifiche sui percorsi HF02. Il controllo diretto delle serie storiche ricostruisce gli ingressi. I modelli neurali non sono stati riaddestrati né rieseguiti. La disponibilità originaria di tutte le barre e del preaddestramento non è certificata.
- HF02 comprende 60 percorsi e 134 omissioni di singole scelte. HF02B aggiunge 24 percorsi. In tutto 43.870 eseguiti ipotetici, nessuno fuori sessione. Restano 88 segnalazioni di volume, 88 minimi mancanti e 16 minimi superiori all'apertura, incluse le ripetizioni fra percorsi. Scarto massimo di riconciliazione del patrimonio inferiore a 6 × 10⁻¹¹ prima dell'arrotondamento.
- La verifica indipendente ha replicato le 1.296 bande principali delle tre lunghezze di blocco e le 270 supplementari con scarto inferiore a 3 × 10⁻¹⁵. Per i pesi sono state confrontate tutte le 41.616 righe giornaliere e i 12.196 eseguiti, con concordanza entro l'arrotondamento. La replica usa lo stesso archivio storico e non costituisce una conferma prospettica.
