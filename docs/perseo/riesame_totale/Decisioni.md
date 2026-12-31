# ETF-RD-02 · Valutazioni motivate

113 confronti e decisioni, anche su più esperimenti per voce. I risultati restano associati alle finestre originali. I collegamenti finali di ogni scheda aprono rapporti, codice o dati alla revisione esaminata. Le ipotesi chiuse sono le configurazioni indicate. [Lettura e metodi](README.md) · [Tabella](Valutazioni.csv)

### 01 · Titanium · riferimento

**Quanto vale la replica storica?**

Media dei panieri ufficiali 21,6541% di CAGR. Nuovo addestramento sugli stessi panieri 18,8389%. MaxDD medio da −33,9351% a −41,2835%.

**Controllo** · Spostati insieme acquisizione e fit. Il divario non identifica la causa e impedisce di assumere il numero più alto come base ripetibile.

[Fonte 1](https://github.com/AM1975MA/Test/blob/ea7b9de5e8862d7e9dae63bd401c10260e10643b/titanium_v2_recovery_20260817/official/RECOVERY_REPORT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/ea7b9de5e8862d7e9dae63bd401c10260e10643b/titanium_v2_recovery_20260817/retrain_only_official_baskets_20260818/RETRAIN_ONLY_RESULT.md)

### 02 · Titanium · consenso

**Combinare le proposte limita la fragilità?**

Consenso multi 20,4636% contro 18,8389%, MaxDD −34,9159%. Nei 18 stress il vantaggio medio di CAGR è 1,26 pp, nel peggiore −2,94.

**Condizionato** · Stabilizzatore da documentare. Gli stress riusano lo storico e il miglioramento medio non è una garanzia per ciascun paniere.

[Fonte 1](https://github.com/AM1975MA/Test/blob/ea7b9de5e8862d7e9dae63bd401c10260e10643b/titanium_v2_recovery_20260817/target_redesign_20260818/TARGET_REDESIGN_REPORT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/ea7b9de5e8862d7e9dae63bd401c10260e10643b/titanium_v2_recovery_20260817/target_robustness_20260818/TARGET_ROBUSTNESS_REPORT.md)

### 03 · V2 · acquisizioni

**Quale parte della variabilità si crea dopo la decisione?**

A scelte bloccate la resa delle tre serie di esecuzione quasi coincide. Dispersione nativa di circa 4,92 pp.

**Controllo** · Per ogni replica salvare anzitutto input grezzi, trasformazioni, fit e prime divergenze della lista. Una riconciliazione dei saldi da sola non basta.

[Fonte 1](https://github.com/AM1975MA/Test/blob/bdb5b277e999e7fb7a066f858b8b9c51d0e334a4/forensics_v1/results/EXECUTION_ABLATION.json)

### 04 · V2 · downvol

**Il trattamento delle sole sedute negative crea un segnale spurio?**

Sul campione 2020 le quote mancanti riportate raggiungono 51,23%, 71,98%, 86,97% a seconda della finestra. La disponibilità dipende dal numero di ribassi.

**Integrità** · L’assenza di un valore incorpora la storia del segno. Esplicitarne la causa e separare il calcolo corretto dalla replica storica.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d40bcdbfeb0a174ba4ce27a0a0a2511b6ffebed4/regeneration/V2_DOWNVOL_MISSINGNESS_AUDIT_20261021.md)

### 05 · V2 · correzione

**Una formula più coerente ripristina la resa?**

Media CAGR XGB su nove anni, legacy 13,297%, sola modifica downvol 11,021%, versione corretta 12,057%, aggiunta frequenza negativa 10,688%.

**Chiudere** · Non ripristinare il difetto. La frequenza negativa non sostituisce il comportamento del vecchio albero sui mancanti.

[Fonte 1](https://github.com/AM1975MA/Test/blob/51d54bd575838c4d0ae0c95a004229925ea10350/regeneration/V2_FORMULA_RETRAIN_RESULTS_20261021.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/bdae7bb8a0f1b992316758d41b1551ddde31e9a1/regeneration/V2_NEGATIVE_FREQUENCY_RESULTS_20261021.md)

### 06 · V2 · potatura

**Le versioni K16, K32 e K46 preservano la copertura del vincitore?**

Perdita Top3 rispettivamente 7,08, 5,89 e 5,94 pp nel pilota a 127 foglie.

**Chiudere** · Escludere questi tagli come sostituzioni equivalenti. Separare risparmio computazionale da qualità della lista.

[Fonte 1](https://github.com/AM1975MA/Test/blob/eb449115bf1bce48455f3fb8e192f0ae70bb2333/regeneration/V2_FEATURE_PRUNING_PILOT_20261021.md)

### 07 · V2 · momentum

**Quante volte il miglior ETF futuro è nei primi tre?**

37,839% completo e 31,478% senza il blocco di 49 colonne. Δ −6,361 pp, intervallo nominale [−8,044, −4,733]. IC da 0,076193 a 0,057564.

**Conservare** · È il blocco più convincente per generare una rosa in questo esperimento. Non prova quale finestra contribuisca né che cambiando l’ETF si guadagni.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d40bcdbfeb0a174ba4ce27a0a0a2511b6ffebed4/regeneration/V2_FEATURE_CHANNEL_ABLATION_RESULTS_20261021.md)

### 08 · V2 · rappresentazioni

**Quanto contribuiscono livelli, ranghi e scarti?**

Senza RAW −4,122 pp Top3, senza PCT −2,794. Senza DEV +1,106 [0,061, 2,161] ma regret +0,161 pp.

**Condizionato** · Livelli e ranghi agiscono insieme. Eliminare gli scarti migliora una frequenza e peggiora la distanza economica dal migliore. Evitare una nuova potatura ex post.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d40bcdbfeb0a174ba4ce27a0a0a2511b6ffebed4/regeneration/V2_FEATURE_CHANNEL_ABLATION_RESULTS_20261021.md)

### 09 · V2 · rischio

**Una correlazione migliore implica scelte migliori?**

Senza VOLRISK IC 0,095507, ma Top3 −2,878 pp e distanza dal vincitore +0,599 pp. Le 61 colonne includono tre trasformazioni del volume.

**Integrità** · Il prefisso vol intercetta anche volume_surprise21. Il test copre volatilità, coda, percorso e volume insieme. Non separa la volatilità pura.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d40bcdbfeb0a174ba4ce27a0a0a2511b6ffebed4/regeneration/V2_FEATURE_CHANNEL_ABLATION_RESULTS_20261021.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/eb449115bf1bce48455f3fb8e192f0ae70bb2333/regeneration/v2_feature_channel_ablation.py)

### 10 · V2 · liquidità e mercato

**Sono predittivi oltre il resto?**

Top3 senza LIQUIDITY −0,361 [−1,833, 1,072] pp, senza MARKET +1,500 [−0,650, 3,617].

**Controllo** · Conservare liquidità per capienza ed esecuzione e beta per rischio. Nessuna giustificazione di un premio autonomo. I due tagli su rischio e liquidità si sovrappongono.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d40bcdbfeb0a174ba4ce27a0a0a2511b6ffebed4/regeneration/V2_FEATURE_CHANNEL_ABLATION_RESULTS_20261021.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/eb449115bf1bce48455f3fb8e192f0ae70bb2333/regeneration/v2_feature_channel_ablation.py)

### 11 · Compact21 · selezione

**Stabilità, significatività e importanza concordano?**

125 ingressi, 46 famiglie. 17.592 esempi comuni maturi di scoperta, 16.986 per stabilità senza etichette. Nessuna colonna passa insieme FDR, Boruta e stabilità.

**Limite** · Rifiutare la lista di variabili “dimostrate”. Colonne correlate si sostituiscono, quindi il fallimento congiunto non dimostra l’inutilità di un blocco.

[Fonte 1](https://github.com/AM1975MA/Test/blob/05016c23706983f0680e04b2d72ea37821285c8b/feature_ablation_v1/results/FROZEN_RESULT.md)

### 12 · Compact21 · K12

**Ridurre gli ingressi rende equivalente l’ordine?**

RankMAD migliora del 26,19%, ma il primo cambia nel 40,28% e la conservazione Top5 è 80,99%.

**Chiudere** · Una classifica più ripetibile nel complesso può perdere proprio il titolo negoziato.

[Fonte 1](https://github.com/AM1975MA/Test/blob/05016c23706983f0680e04b2d72ea37821285c8b/feature_ablation_v1/results/TRAINING_RESULTS_V1.md)

### 13 · Compact21 · K13A

**Il ritardo di autocorrelazione a 63 giorni risolve il compromesso?**

Aggiungendo autocorr1_63 la ritenzione Top5 sale a 95,03%, il miglioramento RankMAD scende a 20,72% e la divergenza del primo arriva a 47,50%.

**Condizionato** · Recupera candidati, fallisce l’obiettivo congiunto. Nessun premio individuale assegnato all’autocorrelazione.

[Fonte 1](https://github.com/AM1975MA/Test/blob/8e77395753a7658cfd16e2e0d76a26f1ead3fbaa/feature_ablation_v1/k12_forward_v1/results/K13A_ORIGINAL149_CONFIRMATION.md)

### 14 · Stage19

**Innesto isolato del Compact a 127 foglie sul sistema reale di ricerca**

Tre acquisizioni dei 149 ETF. Media CAGR del BASE autentico 31,7581%, con sostituzione 25,0448%.

**Chiudere** · Il modello che aiuta a studiare i canali non migliora necessariamente il portafoglio. Le tre acquisizioni non sono tre mercati.

[Fonte 1](https://github.com/AM1975MA/Test/blob/f40c16966ebe3be30d8e9bb64626b89725c9f681/STAGE19_BASE_VS_127_CONTROLLED_RESULTS_20261021.md)

### 15 · 149 · apprendimento della lista

**ListNet e ListMLE battono un criterio semplice?**

CAGR −3,93% e −5,20%, contro +13,41% per momentum 21. Il controllo alta volatilità arriva a −6,46%.

**Chiudere** · Scartare queste implementazioni come rimpiazzo. Verificare sempre se il modello recupera volatilità invece di rendimento.

[Fonte 1](https://github.com/AM1975MA/Test/blob/db45679be01f6faa3356404dc35d9c2b51a9b278/tensor149_tcn5d/RESULTS_FULL_20261020.md)

### 16 · 149 · macro e settori

**Ampliare la lista con contesto esterno aumenta il beneficio?**

Su 114 date la copertura Top10 passa da 47 a 53 con macro e 55 con settori. CAGR del proxy Top1 da 22,063% a 13,848% e 12,211%.

**Chiudere** · Informazione sulla rosa diversa dalla scelta del primo. Escludere l’uso diretto sul primo ETF.

[Fonte 1](https://github.com/AM1975MA/Test/blob/e706e52bc236cfc6bab08202a0a943879e54bf83/evidence_v2/RESULTS_REGISTRY.md)

### 17 · 149 · OASIS

**Il portafoglio mensile originale regge sul paniere corretto?**

Top2 +1,10% CAGR e −60,40% MaxDD. Isteresi e crisi +4,77% e −63,55%. Top6 libero +8,52% e −39,67%.

**Chiudere** · Separare la maggiore diversificazione dal merito dello score. Archiviare il portafoglio originale.

[Fonte 1](https://github.com/AM1975MA/Test/blob/9b8553f01357e0f2a6daad5a498f948275b4b73e/oasis149/SCIENTIFIC_DECISION_AND_NEXT_GATES.md)

### 18 · 149 · T149-M

**Il controllo di perdita identifica il rischio del paniere?**

Tre eventi su 43 origini. Brier 0,06915425 sia per modello sia per prior.

**Limite** · Fallisce il criterio. Campione di coda insufficiente per sostenere un modello di allarme autonomo.

[Fonte 1](https://github.com/AM1975MA/Test/blob/e5f1497fae2bae1ded20ac52777f2410430c25bb/research_reset/predict149/selected_nominal_tail/SCIENTIFIC_DECISION_20261019.md)

### 19 · 149 · F3/H1

**Pesi per fattori o volatilità, trend e buffer di permanenza**

CAGR / MaxDD iniziali 23,215 / −24,844%. Fattori 21,988 / −27,132. Volatilità 21,874 / −23,504. Trend 19,292 / −21,990. Buffer 23,489 / −25,083.

**Controllo** · Il controllo di volatilità riduce l’esposizione. Il buffer aggiunge solo 0,274 pp di CAGR e peggiora il calo. Non attribuire alfa ai vincoli.

[Fonte 1](https://github.com/AM1975MA/Test/blob/54240b4a05f897adc43e4e105631b5d4c376f481/research_reset/risk_four/SCIENTIFIC_DECISION_20261019.md)

### 20 · 149 · TCN e Ridge

**L’IC globale ordina le strategie per crescita?**

A 5 sedute TCN SmoothL1 IC +0,05609 e CAGR +5,19%, Ridge 125 +0,05434 e +5,13%, momentum 21 −0,00565 e +13,41%.

**Controllo** · Il rendimento dipende dall’estremo selezionato. Il confronto non autorizza a rimuovere il controllo del segnale fissato per Alfy.

[Fonte 1](https://github.com/AM1975MA/Test/blob/db45679be01f6faa3356404dc35d9c2b51a9b278/tensor149_tcn5d/RESULTS_FULL_20261020.md)

### 21 · 149 · calendario

**Aggiungere il calendario al recupero dei candidati**

Nel registro il Top10 sale da 47 a 55/114. Top1 scende da 10 a 8/114. CAGR proxy 22,0631→17,5129%.

**Chiudere** · Escludere il bonus calendario nella configurazione provata. Conservare il giorno di campionamento come controllo di stabilità.

[Fonte 1](https://github.com/AM1975MA/Test/blob/e706e52bc236cfc6bab08202a0a943879e54bf83/evidence_v2/RESULTS_REGISTRY.md)

### 22 · STEP08 · difese

**I controlli di crisi superano la fase di sviluppo?**

G, H, I, J e K respinti prima del periodo 2023+. I contro FUSION1 migliora p10 di 0,907 pp ma il calo medio di soli 0,118 e perde 0,496 pp di CAGR.

**Chiudere** · Non aprire il periodo riservato per scegliere un’eccezione. Beneficio sulle code incompleto rispetto ai criteri originari.

[Fonte 1](https://github.com/AM1975MA/Test/blob/7f57544b235fafafb69e22e4399204d8584589f4/research/dd_guard/step_08g_treatment_veto/STEP08G_FINAL_CHECKPOINT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/31f66fe4ba22cef807ef863f66fcb7cdcb5fcec1/research/dd_guard/step_08h_shock_resilience/STEP08H_FINAL_CHECKPOINT.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/bb5a3c4f7ab71122e31402bb5a200c399cf3bc86/research/dd_guard/step_08i_smallset_selector/STEP08I_POSTMORTEM.md) · [Fonte 4](https://github.com/AM1975MA/Test/blob/482063dcfb54fcab11ddfdb98bcb792bf256d315/research/dd_guard/step_08j/STEP08J_FINAL_CHECKPOINT.md) · [Fonte 5](https://github.com/AM1975MA/Test/blob/29bc57e691db6479109211b3175a8945542f8064/research/dd_guard/step_08k/STEP08K_FINAL_CHECKPOINT.md)

### 23 · STEP09 · fonti

**Funding o posizionamento CFTC identificano le vie di uscita?**

A3 e A4 respinti per evidenza insufficiente. Per CFTC la differenza di accuratezza bilanciata è −0,032742.

**Chiudere** · Non trasferire le configurazioni di fuga. I risultati si riferiscono alle specifiche serie e ai ritardi utilizzati.

[Fonte 1](https://github.com/AM1975MA/Test/blob/cfe3ec950ee8ad3bfb23fa9000066b0261d058d1/research/dd_guard/step_09a3_funding_topology/STEP09A3_FINAL_CHECKPOINT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/b7651060ee1c0a0de18d540f89d178841225a12c/research/dd_guard/step_09a4_cftc_positioning/RESULT.md)

### 24 · V3 · L08 e L10

**Allineamento del target, costo degli errori Top5 e rischio di coda**

Le varianti L10 recuperano candidati, ma non passano come graduatorie autonome. L08 non sostiene una politica tarata. Il registro conserva anche prove non avviate.

**Chiudere** · Mantenere controllo di recupero Top5 e di perdita grave separati dalla funzione di portafoglio. Non conteggiare un preflight tra i successi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/etf-trader-v3%20corrected/reports/L10/20261022_PAIRWISE_RISK_RESULTS.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/etf-trader-v3%20corrected/reports/L08/20261022_SCORE_POLICY_ATTRIBUTION.md)

### 25 · V4 · contro V3

**L’aggiornamento aggiunge rendimento?**

Differenza di rendimento log annualizzata +1,12 pp. Intervallo nominale in blocchi di sei mesi [−4,21, +7,04].

**Limite** · L’ordine puntuale non risolve la scelta. Conservare la versione congelata senza promozione.

[Fonte 1](https://github.com/AM1975MA/Test/blob/a3d77a37670ac3820ad46e51fa87d85fadbe3a75/etf-trader-v3%20corrected/experiments/etf_trader_clean_v4_eu165_20261031/README.md)

### 26 · V5 · TRACK4

**Quanto resta rispetto a un’imitazione fattoriale?**

V5 CAGR 22,03%, MaxDD −20,73%, Sharpe 1,350. TRACK4 condizionato alle posizioni 17,99%, −9,67%, 1,683.

**Controllo** · Il rendimento più alto convive con più rischio. Il confronto dipende dalle posizioni di V5. Non certifica un’alternativa indipendente.

[Fonte 1](https://github.com/AM1975MA/Test/blob/952f13fd0eb6c9f36f223202d83fc24f194600a0/etf-trader-v3%20corrected/experiments/v5_factor_shadow_falsification_20261031/README.md)

### 27 · V6 · Ridge residua

**La rosa UE dimostra un premio oltre beta?**

101 decisioni mensili comuni. Verifica delle varianti e dei risultati elevati, senza evidenza conclusiva di alfa oltre le esposizioni.

**Controllo** · Conservare il riferimento EU155. Vietato trasferire i livelli di performance fra universi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/10b0b34113c02b53fa33cf1e1db3eb851b93b67e/etf-trader-v3%20corrected/experiments/europe148_2012/V6_PAPERS_RESIDUAL_MOMENTUM_EU155_USA149_56_SCENARIOS_20261027.md)

### 28 · OLC08-F · percorso

**Aggiungere PATH, SESSION e LEADERSHIP al Return125?**

A ritardo tre nella finestra principale 2021–24 il CAGR passa da 20,61% a 11,28% EU e da 38,72% a 24,82% USA. Senza le sei colonne di liquidità 21,91% e 35,83%.

**Chiudere** · Chiudere l’espansione congiunta da 125 a 143. L’esito opposto di rimozione della liquidità nei due mercati non sostiene un’esclusione generale.

[Fonte 1](https://github.com/AM1975MA/Test/blob/9f17ba1cb10215f4f87fc992a532e426e83c8f1c/research/olc08_systematic_20261101/feature_lab/RESULTS_IT.md)

### 29 · OLC08-F · equivalenze

**Perché togliere tre copie modifica Hybrid?**

42→39 colonne, CAGR EU 17,31→15,93% e USA 35,52→15,60%. Con sei PATH 20,15% e 37,47%. Due controlli rimescolati su tre vincono in EU.

**Integrità** · Copie uguali possono aumentare la probabilità di campionare un attributo. La differenza fra modelli non misura nuova informazione. Conservare alias solo in replica.

[Fonte 1](https://github.com/AM1975MA/Test/blob/9f17ba1cb10215f4f87fc992a532e426e83c8f1c/research/olc08_systematic_20261101/feature_lab/RESULTS_IT.md)

### 30 · OLC25

**Aggiunta esplicita di leadership persistente ad AUTH**

La sottoselezione storica di un vincitore europeo motiva il test. Le varianti non giustificano il bonus.

**Chiudere** · Il momentum è utile come blocco di base, ma duplicare il premio sui leader già selezionati non mostra valore.

[Fonte 1](https://github.com/AM1975MA/Test/blob/6957249c82516843ca2b215ded648679f3a5de6a/research/olc25_leadership_persistence_20261102/RESULTS_IT.md)

### 31 · OLC26–27

**Supervisore condizionale e classe di coda su orizzonti lunghi**

IC di lungo periodo e rendimento mensile dei primi due divergono. Anche la stratificazione della coda non migliora in modo sufficiente l’azione.

**Chiudere** · Non trasferire uno score a 63 sedute a una scelta mensile senza prova diretta sulla decisione.

[Fonte 1](https://github.com/AM1975MA/Test/blob/0b61c9b4c1a1dd10c53451f20551a2315ea3681c/research/olc26_conditional_leadership_20261102/RESULTS_IT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/914fc42769be9a173e438279bbe44a112e981e22/research/olc27_top_tail_20261102/RESULTS_IT.md)

### 32 · OLC33 e 37

**Valutare il vantaggio, separare i fattori**

Il classificatore P1 ha Brier 0,17682 EU e 0,17116 USA e non passa. Le cinque proxy successive presentano forte sovrapposizione delle esposizioni.

**Controllo** · Non scambiare la decomposizione in campione fra proxy collineari per capacità allocativa.

[Fonte 1](https://github.com/AM1975MA/Test/blob/8cf230bb2e09ea12a666851aef59057449524400/research/olc33_tail_condition_20261103/RESULTS_IT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/545686dbaf3d43646f7f0654cecfa52822511041/research/olc37_eu_factor_audit_20261103/RESULTS_IT.md)

### 33 · OLC41 e 46

**Classi ad accumulo e distribuzione, rettifiche OHLC**

Il censimento dei titoli europei e i controlli delle barre mostrano che linea, distribuzioni e anomalie di range incidono sull’input.

**Integrità** · Verificare classe, valuta, borsa ed eventi prima di ATR, sessione e spread. Un ISIN da solo non identifica l’esecuzione.

[Fonte 1](https://github.com/AM1975MA/Test/blob/c229aa89f24d97a6ca438803d0b0c805b586da34/research/olc41_eu165_acc_census_20261103/RESULTS_IT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/a3fb25416bdc18329f2b57d6dee6826428b09f26/research/olc46_price_integrity/REPORT_OLC46_IT.md)

### 34 · OLC62

**La traiettoria delle 42 variabili e 84 differenze aiuta?**

Rendimento lordo medio Top2 a 21 sedute, 0,41% contro 2,13% EU, 0,45% contro 3,50% USA.

**Chiudere** · Escludere la sostituzione con questa rappresentazione dinamica. Più informazione temporale in ingresso non basta.

[Fonte 1](https://github.com/AM1975MA/Test/blob/3bfa0b6798ac13ed58e80217d83d9a861c7663aa/research/olc62_feature_trajectories_20261107/REPORT_OLC62_IT.md)

### 35 · OLC63 · Extra Trees

**Quanto perde la fusione rimuovendo un solo componente?**

Contributo lordo 21 sedute EU +1,016 pp [0,295, 1,719], USA +0,543 [−0,846, 1,989], 48 mesi. Cambiano 31 e 29 mesi.

**Condizionato** · Evidenza locale più utile in Europa. Intervallo nominale e selezione multipla, nessun rendimento netto autonomo stabilito.

[Fonte 1](https://github.com/AM1975MA/Test/blob/7560fff4cb9fa436e14f57ea5794b8bbb5e867d6/research/olc63_native_fusion_attribution_20261107/REPORT_OLC63_IT.md)

### 36 · OLC63 · Return

**Lo stesso componente guida i due mercati?**

USA +1,868 pp [0,002, 3,737] su 21 sedute, concentrato nel 2022. EU +0,389 [−0,500, 1,387].

**Condizionato** · Conservare la dipendenza dal periodo come rischio di concentrazione. Non assegnare modelli diversi per Paese sulla base di questa tabella.

[Fonte 1](https://github.com/AM1975MA/Test/blob/7560fff4cb9fa436e14f57ea5794b8bbb5e867d6/research/olc63_native_fusion_attribution_20261107/REPORT_OLC63_IT.md)

### 37 · OLC63 · memoria e XGB

**Rendimento marginale nella fusione**

Memoria +1,094 pp EU e +0,404 USA. XGBoost +0,016 e +0,194. Tutti e quattro gli intervalli includono zero.

**Limite** · Nessuna necessità dimostrata di aggiungere complessità. I contributi dipendono dagli altri componenti e non sono additivi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/7560fff4cb9fa436e14f57ea5794b8bbb5e867d6/research/olc63_native_fusion_attribution_20261107/REPORT_OLC63_IT.md)

### 38 · OLC67

**Minima varianza a 63 sedute con limiti 25–75%**

Nel contesto DELAY3 e protezioni, CAGR EU 19,76→22,61%, USA 39,48→42,10%. Negli USA MaxDD −26,12→−27,60%. Entrambi gli intervalli completi includono zero.

**Condizionato** · Effetto plausibile di ripartizione sulla coppia, da distinguere dalla selezione. Non adottare i pesi come standard.

[Fonte 1](https://github.com/AM1975MA/Test/blob/2e173ecd7b9f0e396241cb54c62a3a8a9e80bf94/research/olc67_native_policy_factorial_20261107/RESULTS_IT.md)

### 39 · OLC71D

**Quali famiglie resistono nel tempo?**

19 su 46 cambiano segno in EU fra 2021–24 e 2025. Accelerazione 21/63 +0,454→−0,416 pp, vol21 +0,437→+0,415 su due semi mediati.

**Condizionato** · Una perturbazione della famiglia può rompere anche relazioni con altre colonne. La stabilità descrittiva di vol21 merita di restare annotata.

[Fonte 1](https://github.com/AM1975MA/Test/blob/ab8dc2fb297a51eac13fc805eee9aa17fcca1207/research/olc71_return125_residual_20261107/REPORT_OLC71_IT.md)

### 40 · OLC72

**Controllo mediante permutazione abbinata e nuovo fit**

Tutti i 12 intervalli delle sei famiglie per due mercati includono zero. Il riaddestramento bilanciato porta il lordo EU da 2,131 a 1,941% e USA da 3,501 a 2,867%.

**Limite** · Nessuna famiglia isolata da promuovere. Il riscontro indebolisce una lettura causale delle classifiche di importanza.

[Fonte 1](https://github.com/AM1975MA/Test/blob/4e0b0a86ffceeb4f020f6e282730cf077f72055f/research/olc72_family_aware_20261108/REPORT_OLC72_IT.md)

### 41 · OLC73

**Dare il 75% al leader?**

USA 2024 da 78,61% a 115,91%, nel 2025 da 13,57% a 1,92%.

**Chiudere** · Il vantaggio di concentrazione dipende da quale anno si osserva. Non inseguire la percentuale migliore.

[Fonte 1](https://github.com/AM1975MA/Test/blob/3594bf27fac06ef2ad7ba437472776f125e52937/research/olc73_top2_allocation_20261108/REPORT_OLC73_IT.md)

### 42 · OLC103

**Persistenza della coppia come segnale o istruzione di esposizione**

Gli episodi di stabilità completa sono rari. Il test non sostiene l’impiego né predittivo né per l’esposizione.

**Chiudere** · Separare la costanza dei nomi dal valore di tenere la posizione già posseduta.

[Fonte 1](https://github.com/AM1975MA/Test/blob/26f962502db9fa3eb527423720fdea65f7698ee2/research/olc111/research/history/sources/OLC103_REPORT_IT.md)

### 43 · OLC105–106

**Quanto resta trasferendo il modello?**

Nell’esperimento di trasferimento 50/50 immediato CAGR 5,20%, ML ritardato 2,45%, ML minvar 1,47%. Un successivo ponte USA si arresta sul controllo di scala.

**Integrità** · Comparare soltanto a parità di fonte e unità. Non produrre un rendimento per la fase interrotta.

[Fonte 1](https://github.com/AM1975MA/Test/blob/26f962502db9fa3eb527423720fdea65f7698ee2/research/olc111/research/history/sources/OLC105_REPORT_IT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/f46670a473b9d9ce325593634bc802c7bdfdb505/research/olc106/SOURCE_SCALE_ADDENDUM.md)

### 44 · OLC109–110

**Estensione Xetra e controllo di trasferibilità**

Su 2.096 ISIN EUR Xetra il confronto di OLC109 passa da 22,38 a 25,75%. OLC110 riporta 6,61% in una diversa configurazione.

**Limite** · Non costruire un’unica curva unendo cataloghi, istanti e regole diversi. Le variazioni richiedono un ponte a condizioni uguali.

[Fonte 1](https://github.com/AM1975MA/Test/blob/12908133d98dba91d09cdb1a5266a64421d9d075/research/olc109/RAPPORTO_OLC109_IT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/5752452e565037b790a4099c9d5f8de9d5788509/research/olc110/RAPPORTO_OLC110_IT.md)

### 45 · OLC111–112

**La protezione informata da prezzi, VIX o curva aggiunge valore?**

A chiusura successiva, base 22,57%, PRICE 18,56%, VIX 17,18%, TERM 15,95%. Rotazione 15,90%.

**Chiudere** · Scartare gli overlay come fonte di rendimento in questo conto. La prova non elimina il ruolo della volatilità nella stima del rischio.

[Fonte 1](https://github.com/AM1975MA/Test/blob/26f962502db9fa3eb527423720fdea65f7698ee2/research/olc111/research/design/RESULT_ANALYSIS_NOTES.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/26f962502db9fa3eb527423720fdea65f7698ee2/research/olc112/research/design/RESULT_ANALYSIS_NOTES.md)

### 46 · OLC113–114

**Conta la previsione o il tempo in cassa?**

PRICE_RESET riduce le sedute in liquidità da 215 a 29. CAGR 15,90→24,16%. Con protezione completa 23,49% contro base 22,57%.

**Controllo** · Attribuire prima il recupero a tempi e rientro. Per misurare la protezione usare come confronto anche il reset più semplice.

[Fonte 1](https://github.com/AM1975MA/Test/blob/3fb4b44141bfe18cf8dde771a63e0686d400bdec/research/olc113/RAPPORTO_OLC113_IT.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/1f212eaa061a01278137b1caeb1313e2da85e060/research/olc114/RAPPORTO_OLC114_IT.md)

### 47 · U44–45

**Veto economico sulla seconda posizione**

Rispetto a U38 Δ CAGR USA +5,72 pp, EU +1,77, TR +0,19. Il MaxDD migliora solo negli USA. Il fit congiunto riduce il CAGR in tutte le aree.

**Condizionato** · Conferma locale della rilevanza della seconda scelta. Scartare il veto universale e il pooling.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u44/RAPPORTO_PERSEO_U44.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u45/RAPPORTO_PERSEO_U45.md)

### 48 · U48

**Riaddestramento più frequente o vittoria fra coppie?**

L’aggiornamento più frequente peggiora il ranking nei tre panieri. Nel Top10 il confronto a coppie migliora modestamente il Brier aggregato, senza vantaggio comune sull’azione.

**Chiudere** · Non aumentare la frequenza e non sostituire il ranking con la probabilità di vittoria nel solo Top10.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u48/RAPPORTO_PERSEO_U48.md)

### 49 · U60–67

**Regolarità, veto di cluster e replicabilità della coppia**

Nella finestra USA di U60 un solo caso ammissibile e regolarità in parità. U67 rettifica il confronto Top2 di U66 per le strategie coinvolte.

**Integrità** · Zero disaccordi informativi non equivale a zero effetto. Usare il selettore comune corretto prima di attribuire valore ai cluster.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u60/RAPPORTO_PERSEO_U60.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u67/README.md)

### 50 · U89

**Flussi, selezione internazionale e pesatura**

Il correttivo mensile ai flussi peggiora il rendimento USA. Il selettore libero perde gran parte della resa. Il caso più interessante conserva la coppia originale e agisce sui pesi.

**Condizionato** · La stessa variabile può servire alla dimensione della posizione pur fallendo la scelta dei nomi. Vietato confondere i due controlli.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u89/RAPPORTO.md)

### 51 · U90–91

**Momentum nei pesi, perimetro di quotazione ed esposizione**

Nel vecchio TR1846 incremento di 3,38 pp di CAGR. U91 ridefinisce i mercati in base all’esposizione geografica e separa la disponibilità TR.

**Integrità** · Archiviare i risultati come condizionati all’universo originario. Nessuna validazione del medesimo beneficio sui nuovi mercati.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u90/RAPPORTO.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u91/README.md)

### 52 · U92 · ridondanza

**Sono davvero 42 informazioni distinte?**

Sei colonne condivise col controllo, tre copie di rango, 33 da verificare. Energia ricostruibile da somma e varianza. L’errore numerico massimo riportato è sotto 6×10⁻¹⁷.

**Integrità** · Una trasformazione può semplificare il fit. Non va contabilizzata come una nuova fonte informativa.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u92/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u92/RIDONDANZA.md)

### 53 · U92 · residui

**Quanto resta controllando otto variabili e rango Perseo?**

Una sola cella su 99 esclude zero nelle bande simultanee riportate. Efficienza relativa al cluster 63 USA +0,06038 [0,00369, 0,11707], EU +0,01271 e TR −0,01141.

**Condizionato** · Riscontro locale da conservare. Non era una delle tre finaliste congelate. Nessun vantaggio monetario isolato verificato.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u92/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u92/results/partial_base_perseo.csv)

### 54 · U92 · ATR

**ATR 14/63 da solo o a parità di jerk e pendenza?**

TR migliore decile +2,94 pp con la sola aggiunta. Con le altre due presenti +7,35 [−3,07, 17,77]. USA ed EU +1,47 pp ciascuno nel secondo confronto.

**Limite** · Il punto stimato è sensibile al contesto del fit. La banda simultanea non sostiene un incremento certo. Non è rendimento.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u92/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u92/results/contributo_singole.csv)

### 55 · U92 · jerk e slope

**Valore marginale nel miglior decile a 34 mesi**

TR jerk da solo +1,47 pp, nel modello completo +5,88. Pendenza 63 da sola −1,47, nel completo +1,47. Intervalli simultanei compatibili con zero.

**Limite** · Non selezionare la versione che cambia segno dopo avere osservato i dati. Manca una prova economica marginale stabile.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u92/SINGOLE.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u92/results/contributo_singole.csv)

### 56 · U92 · conto

**Le tre variabili cambiano la conclusione economica?**

CAGR netto base → base+tre → U91, 34 cicli. USA 12,25→10,17→31,41%, EU 7,39→15,44→14,34%, TR 13,79→15,78→32,59%.

**Chiudere** · Nessuna sostituzione di U91. Guadagno locale rispetto alla base diverso dal beneficio rispetto al riferimento effettivo. Pesi fissi 50/50 con libertà di cambiare i nomi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u92/README.md)

### 57 · U103–105

**Intercettare il vincitore migliora il conto?**

USA vincitori da 14,63% a 23,63%, CAGR 10,74→8,17%. Altri due vincitori in U105 e CAGR 8,15%. U104 TR 20,51% di vincitori e 9,00% CAGR.

**Chiudere** · Abbandonare il numero di successi come obiettivo economico. Contano l’entità di vincite e perdite, la seconda gamba e i costi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u103/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u104/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u105/README.md)

### 58 · U107

**Soglia di sostituzione legata alle commissioni**

USA da 10,74 a 11,87% di CAGR e MaxDD da −33,77 a −32,58%. Il passivo batte il migliore fra gli attivi confrontati nelle tre aree.

**Controllo** · Il costo del cambio è un confronto necessario. L’incremento non batte il costo opportunità del capitale.

[Fonte 1](https://github.com/AM1975MA/Test/blob/348d1d547ef5617b8df15bf1262dc945d34ac157/research/perseo_20261124/u107/README.md)

### 59 · U108–109

**Traduzione locale di posizioni storiche**

CAGR U108 verificato 35,92, 15,05, 20,76%. Migliori configurazioni U109 per area 44,53, 19,85, 25,57% USA, EU, TR.

**Controllo** · Il trasferimento eredita ingressi e storia delle posizioni. Le migliori configurazioni per area non formano un unico algoritmo autonomo.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u108/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/u109/README.md)

### 60 · F7–F8 · primo ciclo

**Cosa si può rifare con osservazioni disponibili?**

Ricostruzione delle proposte storiche contro scelte locali. F8 abbina 76, 77 e 65 date USA, EU, TR rispettivamente. Il confronto lordo a 21 sedute non riproduce da solo il conto.

**Controllo** · Mantenere distinta la ricostruzione dalla previsione autonoma e le sedute abbinate dai dati mancanti.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/forensic_sintesi_f7/CHECKPOINT_COMPLETATO.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/forensic_sorgente_f8/CHECKPOINT_COMPLETATO.md)

### 61 · F16–19 · primo ciclo

**Ridge condizionata allo stato e durata degli esperti**

F16–17 separano esposizione e scelta. F18 misura impegni a 5, 21 o 63 sedute partendo dallo stesso stato F7 e rientrando in F7. Nessuna promozione generale.

**Controllo** · Riusare il confronto a stato iniziale uguale. Non trasferire al percorso continuo una differenza locale.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/PERSEO_F16_F17_DECISORE_STATO_20261211.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/PERSEO_F18_F19_DURATA_INCERTEZZA_20261211.md)

### 62 · F21–27 · primo ciclo

**Quali cambi nascono dai prezzi e dalla disponibilità?**

F21 ritrova 11.309 punteggi originali su 11.309 e recupera 663 osservazioni. F27 riapre il controllo delle barre NGAS.MI.

**Integrità** · Separare la parità del punteggio sulle righe osservate dalla completezza del calendario o dei prezzi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/PERSEO_F21_F23_EU_20261212.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/PERSEO_F24_F27_EU_20261212.md)

### 63 · F36 · geometria

**La curvatura gm21 aggiunge capacità predittiva?**

Nei primi dieci IC 0,012219→0,036824. MSE 0,00769123→0,00773451. Previsione zero 0,00731704.

**Condizionato** · Guadagno di ordinamento, peggioramento della previsione numerica. Non stimare la dimensione dell’ordine da questa previsione.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/docs/perseo/F36.md)

### 64 · T1 · BOCPD

**Il cambio di regime migliora la decisione?**

Tutti i nove intervalli simultanei in blocchi da sei mesi includono zero. Nessun nuovo conto nativo.

**Chiudere** · Non utilizzare il rilevatore di rotture come comando di cambio. Conservare il metodo di confronto sincronizzato.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/bocpd_t1/CHECKPOINT_20261209.md)

### 65 · H1–H3

**Disponibilità e riconciliazione di fonti esterne**

Controlli su serie e proxy con perimetri e ritardi differenti. Le estensioni non stabiliscono la validità dei flussi giornalieri sul conto completo.

**Limite** · Non equiparare una fonte non osservata all’epoca a un segnale misurato e sconfitto. Conservare le date di disponibilità.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/constituents_h2/CHECKPOINT_20261210.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/constituents_h2/CHECKPOINT_RECONCILIAZIONE.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/bottomup_h3/CHECKPOINT_COMPLETATO.md)

### 66 · H4

**Dati societari e sostituto macro**

Prova societaria non eseguita. Il sostituto macro su rischio elevato perde Brier relativo in tutte le aree per LEVEL.

**Limite** · Chiudere il proxy nelle condizioni provate. Il contenuto originario dei dati societari resta non identificato.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/fondamentali_h4/CHECKPOINT_COMPLETATO.md)

### 67 · H5–H6

**Flussi e quote in circolazione**

Per FLOW a sette sedute guadagno relativo sul Brier +0,374% USA, +0,436% EU, −0,160% TR. H6 giornaliero bloccato, esercizio sul flusso monetario più breve.

**Limite** · Nessun supporto al flusso come motore generale. Evitare che variazioni del patrimonio imputabili al prezzo diventino afflussi presunti.

[Fonte 1](https://github.com/AM1975MA/Test/blob/ef5098615702f4c3ab40f4e734538457ca9ef79e/research/perseo_20261124/flussi_h5/CHECKPOINT_COMPLETATO.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/flussi_h6/CHECKPOINT_COMPLETATO.md)

### 68 · H7

**Volatilità implicita, skew e rischio**

H7-M IV ritardato di una seduta, variazione relativa favorevole del Brier −0,421%, +0,282%, −0,426% USA, EU, TR. Entrambe le prove non superano i criteri.

**Chiudere** · Non usare l’overlay testato. La misura del rischio da prezzi mantiene un confronto distinto.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/opzioni_h7/CHECKPOINT_COMPLETATO.md)

### 69 · HF01–03

**Reti e modelli temporali preaddestrati**

Toto su TR dipende da due cambi per +1,74 pp. Nessuno dei 18 innesti diretti su T2 migliora il rendimento relativo in tutte le aree.

**Chiudere** · Accantonare la sostituzione del previsore. Distinguere utilità delle fasce di ampiezza dalla capacità di ordinare.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/hf_mensile/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/hf_incremento/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/hf_affidabilita/README.md)

### 70 · HF06–10

**Stabilità, premio fisso e cambi**

Premio fisso inattivo in Prezzo. A 64 sedute complete su TR si passa da 19 a 17 cambi. In HF10 le candidate divergono raramente l’una dall’altra.

**Limite** · Contare le decisioni in disaccordo e quante sopravvivono ai controlli. La rarità dell’azione domina l’incertezza.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/hf_percorso/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/hf07_unica/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/hf10_dinamica/README.md)

### 71 · ET22–25

**Errore di segno, rallentamento, ottanti e traiettoria tridimensionale**

ET22 respinta. Il rialzo generale in O8 non supera la verifica. Fase e ottanti peggiorano segno e rendimento. La geometria non supera il controllo con le coordinate dei medesimi tre punti.

**Chiudere** · Quando si usano velocità e accelerazione, confrontare con gli stessi livelli già osservabili. Non chiamare informazione aggiuntiva un cambio di coordinate.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et22/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et23/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et24/README.md) · [Fonte 4](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et25/README.md)

### 72 · ET26–27B

**Esiste un anticipo stabile fra assi e fra ETF?**

Il ritardo apparente ricompare con segni casuali. L’aggiunta congiunta non supera il controllo.

**Chiudere** · Abbandonare questa lettura dei picchi. Conservare la distribuzione nulla che ripete anche la ricerca del massimo.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et26/README.md)

### 73 · ET28–39

**Uno, due o più ETF e quanto spostare sul secondo?**

La concentrazione aumenta crescita e profondità delle perdite. ET32–34 inconclusivi sulla prevedibilità. ET35–39 non superano le soglie economiche.

**Controllo** · Usare la coppia semplice e l’esposizione equivalente per attribuire il contributo della seconda gamba. Non passare automaticamente al favorito.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et28/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et32/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et35/README.md)

### 74 · ET40–45

**Uguale numerosità significa uguale peso nel fit?**

Ogni mercato ha un terzo degli esempi. In 58 stime le quote medie della somma D² sono 57,31% USA, 13,19% EU e 29,49% TR.

**Integrità** · La scala della variabile risposta sbilancia la perdita quadratica. Misurare il contributo alla funzione obiettivo separatamente dai conteggi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et40/README.md)

### 75 · ET46–62

**Quanto dipende dall’architettura e dal catalogo EU?**

F7 vincola uno dei titoli U109. La calibrazione locale EU evita una sostituzione in giugno 2023, unico episodio favorevole che spiega lo scarto sui 58 mesi.

**Limite** · Riallineare prima il generatore delle alternative e la disponibilità dello score. Un solo miglioramento non valida una calibrazione per area.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et46/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et55/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et59/README.md)

### 76 · ET63–66

**Selezione contro 1.000 alternative casuali e scelta del vincitore nella coppia**

L’esito più convincente riguarda la coppia europea. L’evidenza per assegnare il peso maggiore è diversa. ET64–66 separano direzione, margine e stabilità del vincitore.

**Condizionato** · Controllo casuale utile alla formazione della coppia. Non trasferire al sovrappeso la prova relativa ai due titoli congiunti.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et63/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et64/README.md)

### 77 · ET67–75B

**Il vantaggio dura fino al primo cambio o anche oltre?**

ET67–69 rettificano l’orizzonte del vantaggio e restano fragili. Filtro di durata ET70–72 respinto, scomposizione DUE ET73–75 respinta.

**Chiudere** · Conservare il valore netto fino alla decisione realmente successiva. Le finestre di osservazione successive vanno lasciate separate.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et67/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et70/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et73/README.md)

### 78 · ET79 · LASSO

**L’assenza di differenza equivale a una conferma del ranking?**

Tutti i 60 vettori di coefficienti sono nulli. A pari punteggio si eredita ORIG. Correggendo la scala si attivano tre trimestri su venti in EU, errore −0,11% contro zero e coppia −0,29 pp mensili.

**Integrità** · Il rendimento identico è una conseguenza dello spareggio. Non conta come conferma da un secondo modello. Delle 92 inversioni d’ordine di Ridge solo 44 favoriscono il nuovo primo.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et79/README.md)

### 79 · ET80B

**La Ridge seleziona davvero una nuova coppia?**

Piani completi 166. La coppia integrale coincide sempre con ORIG, pur variando l’ordine. Tolto il flag Top2 cambiano 55/58 EU, 49/51 TR e 55/57 USA. Δ lordo medio del confronto −0,78, −0,21, −2,16 pp.

**Integrità** · Ridge eredita una selezione molto informativa. Il flag noto a t non costituisce di per sé dato futuro. Serve il confronto con ORIG per misurare autonomia.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et79/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/docs/perseo/esperimenti/2026-12-16_ET80B-82B_v1.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et79/out/ablation_summary.csv)

### 80 · ET84–89

**Fondi simili e dimezzamento preventivo**

La variante sui simili non è ammessa. Il filtro dei casi gravi intercetta 7 su 39 e segnala anche dieci forti vincitori.

**Chiudere** · La perdita evitata va confrontata con il rialzo ceduto. Eliminare il dimezzamento automatico.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et84/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et87/README.md)

### 81 · ET90 e 126

**Probabilità di estremi e intervalli all’80%**

55 mesi comuni. Riduzione relativa Brier contro frequenza storica 14,9% USA, 8,3% EU, 11,8% TR. Copertura delle fasce adattate 81,6%, 82,7%, 81,6%. Perdita media inferiore alla fissa in tutte le aree.

**Conservare** · La replica più coerente riguarda l’ampiezza. Rimane il confronto con modelli semplici concorrenti e va misurato se il rischio evitato paga i mancati rialzi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et90/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et126/README.md)

### 82 · ET93–101

**Concentrare sui vincitori o tenere il titolare?**

Nei 42 piani modificati 14 forti vincitori ricevono più peso, altri 12 meno. ET96–98 aggiungono rischio negli USA e perdono in EU e TR. ET99–101 non qualificano il cambio.

**Chiudere** · Non correggere l’entità della posizione dalla sola probabilità di coda né da un miglioramento di calibrazione aggregata.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et93/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et96/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et99/README.md)

### 83 · ET102–104

**Quanto aggiunge il segnale oltre l’azione meccanica?**

USA +4,75 pp di CAGR sul riferimento, ma una regola meccanica ne produce già +3,60. Rimangono 1,15 pp puntuali da attribuire.

**Controllo** · Confrontare con l’azione senza segnale e con la stessa esposizione. Scartare l’attribuzione integrale di 4,75 pp alla previsione.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et102/README.md)

### 84 · ET105–110

**Filtro prudente o confronto simmetrico dei candidati?**

ET105 esclude 33/34 sfidanti forti e rinuncia a 27 cambi convenienti. La simmetria ne recupera 17 ma genera 38 cambi sfavorevoli in 60 nuovi tentativi.

**Chiudere** · Scartare entrambe le configurazioni. Valutare insieme i falsi rifiuti e le nuove sostituzioni in perdita.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et105/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et108/README.md)

### 85 · ET111–117

**È meglio cambiare solo in parte?**

La quota variabile batte il cambio integrale nel conto base su date comuni nelle tre aree. Solo USA supera UNICA. ET114–117 sui pesi fra titolari conferma il riferimento.

**Condizionato** · Un miglioramento rispetto a una regola debole non basta per rimpiazzare la strategia corrente.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et111/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et114/README.md)

### 86 · ET141

**La distanza di Wasserstein è informazione aggiuntiva?**

Migliora nelle tre aree se manca la velocità. Nessun vantaggio robusto nel modello completo. Cinque contrasti su 39 inattivi, per gli altri 34 bande simultanee comprendenti zero.

**Chiudere** · Informazione sostitutiva. Nessun motivo di mantenere il calcolo più complesso accanto alla velocità già disponibile.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et141/README.md)

### 87 · ET144 e 156

**Perché il previsore si indebolisce in testa alla graduatoria?**

La graduatoria R concentra gli estremi. Già nella rosa dei primi 50 il discriminante di ampiezza ha meno capacità residua. I percentili semplici restano il riferimento.

**Controllo** · Misurare la predizione entro la lista effettiva oltre che sull’intero catalogo. Non confondere selezione del campione ed efficacia incrementale.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et144/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et156/README.md)

### 88 · ET165 · partecipazione

**Quante famiglie del gruppo battono il mercato a cinque sedute?**

Ricalcolo da aggregati salvati. AUC tra gruppi EU 0,5011→0,5221, USA 0,4672→0,4874, TR 0,50035→0,50487. Δ EU +0,0211 [0,0049, 0,0384] nominale.

**Condizionato** · Indizio europeo di rotazione. USA migliora ma resta sotto 0,5 e TR è incerto. Confronti aggiuntivi multipli, nessuna posizione autorizzata.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et165/README.md)

### 89 · ET165 · PCA

**Componenti comuni al livello o in variazione oltre la diffusione?**

Nessun vantaggio robusto nel confronto primario corretto sui sei casi. Il dettaglio dei singoli ingressi confronta ciascuno con la base a tre variabili.

**Chiudere** · Escludere questi innesti predittivi. Resta utilizzabile la PCA di controllo delle esposizioni con caricamenti stimati nel solo passato.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et165/README.md)

### 90 · ET165 · controverifica RD-02

**La partecipazione a cinque sedute dipende da un solo mese o dalla ricerca fra ingressi?**

In EU Δ AUC +0,02105. Omettendo a turno uno dei 34 rinnovi la stima varia da +0,01713 a +0,02592. Intervallo con correzione per 27 confronti e blocchi di tre mesi [−0,00407, +0,04883].

**Limite** · Il punto stimato sopravvive alle singole omissioni, la precisione è insufficiente dopo molteplicità. Sensibilità post hoc su risultati già osservati. Script e tabella ET165_sensibilita in questa cartella.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et165/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et165/ablation_EU.csv)

### 91 · ET184

**Quale modello vince dopo aver confrontato tutti i candidati?**

24 modelli, 552 confronti direzionali dipendenti, 58 mesi e blocchi di sei nella verifica originaria. Nessuna separazione statistica conclusiva.

**Limite** · Tenere i benchmark semplici. L’assenza di evidenza non dimostra equivalenza. Evitare di scegliere il miglior CAGR osservato.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et184/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/docs/perseo/DIREZIONE_ETF_20261231.md)

### 92 · ET198–199

**Un veto di liquidità migliora la selezione?**

L resta il confronto di capienza. Sostituzione automatica e veto adattivo non superano il riesame.

**Controllo** · Un titolo escluso per qualità del dato va contato. Non attribuire il cambio all’alfa della graduatoria.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et198/README.md)

### 93 · ET206-R e L

**Il conto regge al cambio di simulatore?**

113 su 120 confronti iniziali coincidenti. Sette divergenze su X frazionario. Corretto l’arrotondamento, 66 coppie Q, base e P coincidono. Su TR UNICA base 23,49% CAGR, P 19,69%.

**Integrità** · Il codice concorde non certifica la liquidità. Sette ordini U-A base superano il volume giornaliero Xetra. Verificare quotazione per la quantità.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et206/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et206l/README.md)

### 94 · ET209

**La decorrelazione merita di cambiare il secondo ETF?**

Su TR a 50/50 e rischio iniziale uguale il nuovo secondo ETF perde in 60 panieri su 90. Nessuna delle cinque varianti principali passa.

**Chiudere** · La performance del conto gestito può crescere perché si investe di più. Non accreditarla al nuovo titolo.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et209/README.md)

### 95 · L04P14–15

**Forza di cluster e segno a due sedute**

Componente distinta di forza relativa peggiora la probabilità del segno a due sedute nelle tre aree. Il ritardo di cinque sedute lascia un indizio sull’ampiezza.

**Chiudere** · Escludere il segnale di inversione autonomo. Il ritardo cambia la data di decisione e non si può usare all’apertura precedente.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/l04p14/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/l04p15/README.md)

### 96 · L04P17

**Perché il settimanale sembra migliore?**

TR accuratezza bilanciata 47,05→57,66% con chiusure di fine settimana, a penalità e calibrazione ferme. Settimanale completo 58,50%. Il passo fisso cinque peggiora rispetto a due.

**Controllo** · Il beneficio è legato alle sedute scelte nel fit. Non concludere che un orizzonte di cinque giorni sia intrinsecamente migliore.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/l04p17/README.md)

### 97 · EQ13–18

**Selezione, gestione o rettifica del dato?**

Il ponte fra X e le coppie U109 riconduce buona parte del vantaggio alla selezione di partenza. Rettifiche su prezzi, aperture e volumi cambiano gli ingressi prima delle scelte.

**Integrità** · Separare le azioni dai test ETF. Conservare solo i ponti controllati dove universo e valuta coincidono.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/equity/eq13/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/equity/eq16/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/equity/eq17/README.md) · [Fonte 4](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/equity/eq18/README.md)

### 98 · EQ19

**Trasferire il ranking USA su TR?**

Un solo requisito economico su quattro. Con ritardo e costo insieme 45 vittorie e 45 sconfitte. Δ CAGR sul catalogo −2,78 pp [−15,46, 9,90].

**Chiudere** · EQ20 non avviato. Gli stessi titoli ricampionati non forniscono novanta storie indipendenti.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/equity/eq19/README.md)

### 99 · W01

**Quanto vale il 33% riprodotto?**

U-A replica il 33,00% sui piani storici. Non stabilisce un rendimento minimo trasferibile all’operatività.

**Integrità** · Riprodurre la produzione dei piani oltre all’esecuzione. Impedire che una lista storica data in ingresso conti come previsione contemporanea.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/w01/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/et206l/README.md)

### 100 · W21–22

**Quale strato del conto penalizza TR?**

Su D la taratura di capitale e pesi costa 3,32 pp e quella degli stop 5,12. Insieme −7,08. La fascia di ribilanciamento L10 non cambia alcuno dei 1.020 ordini potenziali TR considerati.

**Chiudere** · Non rilanciare la taratura globale. I costi non si sommano linearmente. Una regola inattiva non ha potere valutabile.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/w21/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/w22/README.md)

### 101 · W36–37

**Calibrare il valore di intervento o la dimensione?**

Nessuna delle 19 nuove regole W36 passa. In W37 togliere il contributo di un intervento USA del 18 maggio 2026 riduce il CAGR riportato da 38,70 a 37,45%.

**Controllo** · Conservare la misura per episodio e la dipendenza da un solo ordine. Non promuovere la variante in testa.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/w36/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/w37/README.md)

### 102 · F11–F13 · secondo ciclo

**Che cosa sostiene il riferimento Z?**

Riconciliati i conti F11 e le coppie F12. Nella metrica sui 44 mesi ordinari TR la principale P vale +1,56% contro +3,25% F. Z esplorativa +6,08%. Nessuna delle 26 varianti supera tutti i nove criteri.

**Controllo** · Solo ricostruzione del percorso T → F → Z. Nessun portafoglio qualificato. Il contributo del 2021 e le finestre diverse impediscono di sommare le diagnosi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/f11/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/f12/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/f13/README.md)

### 103 · F23 e F24

**Condizionare allo stallo o scegliere direttamente?**

X recupera cinque delle 21 sedute richieste e nasce dopo l’esame di E. F24 identifica ampiezza ma distingue male il vincitore dal titolare.

**Chiudere** · Non usare la variante aggiunta come conferma. La previsione dell’escursione non decide quale ETF comprare.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/f23/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/f24/README.md)

### 104 · F25

**Una stima del beneficio netto seleziona cambi utili?**

Tutte le 51 alternative valutabili nel caso TR sono negative già prima del margine prudenziale. Il conto completo conserva le scelte di F23. S recupera 87 sedute ma perde settembre 2024.

**Chiudere** · Una sovrapposizione perfetta dei conti dimostra inattività. La variante supplementare non basta per operare.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/f25/README.md)

### 105 · F26 e F26-X

**Fissare prima la lista cambia l’esito?**

TR c1 stallo 2022–24 O 366 sedute e B 279. CAGR 39,10% e 38,92%. In E nei 14 casi di stallo stimabili +113,75 pb previsti e −229,46 realizzati.

**Controllo** · La lista fissata è un controllo del ritardo. Il confronto economico resta condizionato al catalogo, alla data e agli episodi eccezionali.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/f26/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/docs/perseo/DIREZIONE_ETF_20261231.md)

### 106 · Alfy 00–01E

**Storici, anagrafica e soglia di liquidità**

01B separa oltre 4,3 milioni di barre. In 01E, fra fonti, 255 finestre su 1.034.084 cambiano lato della soglia. TR ricostruito va tenuto distinto dalla presenza al broker.

**Integrità** · Conservare anagrafica alla data, rettifiche, calendario e disponibilità del prezzo. Niente riempimento retroattivo della storia del broker.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/b01/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/c01/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/d01/README.md) · [Fonte 4](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/e01/README.md)

### 107 · Alfy · duplicati

**Momentum e reversal sono due sorgenti?**

Nel codice rev5 equivale al negativo di mom5 prima del rango. Con rango simmetrico e pari eleggibilità rimane la stessa informazione, con segno opposto.

**Integrità** · Non è prova di contaminazione temporale. Una duplicazione può modificare penalizzazione o probabilità di selezione. Non accreditare un contributo autonomo.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/src/features.py)

### 108 · Alfy 01F–H

**Allentare ADV21 migliora il segnale?**

Le alternative di liquidità non migliorano in modo affidabile il Rank IC del riferimento. Un t contro zero non confronta le soglie. L’estensione a 500.000 non risolve il problema.

**Controllo** · Mantenere 1 milione di controvalore medio giornaliero locale sulle ultime 21 sedute in TR, USA ed EU. Il filtro non garantisce il prezzo dell’ordine.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/f01/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/g01/README.md) · [Fonte 3](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/h01/README.md)

### 109 · Alfy 01I

**Perché gli USA settimanali sono instabili?**

Nel paniere originario compaiono esposizioni multiple. Le settimane con spread disponibile differiscono da quelle omesse. La finestra alternativa per le coppie valide è successiva all’osservazione.

**Integrità** · Non attribuire il risultato nazionale a una sola causa. Fissare prima date comuni, costi e deduplicazione e pubblicare gli esclusi.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/i01/README.md)

### 110 · Alfy 01J

**Dove risiede il segnale USA a cinque sedute?**

IC 0,03988 su 290 date, di cui 0,03491 fra gruppi e 0,00497 entro. Differenza p corretto 0,081.

**Condizionato** · L’87,5% riguarda una media di correlazioni. Non è varianza spiegata né quota di profitto. La graduatoria interna resta debole.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/j01/README.md)

### 111 · Alfy 01K–L

**La scelta per gruppo paga la sostituzione?**

USA 5 sedute K +9,88 pb lordi contro momentum a pari permanenza, −0,42 netti stimati [−25,55, +24,70]. In L zero su sei principali e zero su sei secondari. Negli USA 43 vittorie su 92 disaccordi.

**Chiudere** · Sospendere l’ottimizzazione di soglie. In EU una singola osservazione supera la somma dei 46 scarti. Nessun beneficio ripetibile del cambio.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/k01/README.md) · [Fonte 2](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/l01/README.md)

### 112 · Alfy 01M

**Il motore supera il controllo negativo?**

IC 5 iniziale p Holm 0,04704, aggregato 1. Sharpe 21 replica p Holm 0,00240 e aggregato 0,00293 su 7.680 cammini. Segno negativo.

**Blocco** · Fermare prima dei dati reali. Il fallimento non localizza una fuga di informazione. Nessun 02 ufficiale o 03, zero certificazioni complete su dodici.

[Fonte 1](https://github.com/AM1975MA/Test/blob/d1fe06c067c8e8dbb8c53f33cb024a30d7b1e1e9/research/perseo_20261124/et/alfy/m01/README.md)

### 113 · ETF-RD-G

**Un cambio di primo equivale a rotazione?**

TR nelle coppie col primo diverso 17,5% con almeno un vicino comune contro 1,7%. Movimento opposto confermato 30,3% contro 33,5%. Nessun rendimento futuro nell’analisi.

**Controllo** · Separare nome, esposizione e rotazione nel rendiconto. Non inferire afflussi, anticipo o profitto dalle sole relazioni contemporanee.

[Fonte 1](https://github.com/AM1975MA/Test/blob/fb4e894ed37dc9fb3ca2ed3b9e340cfae9e5fc6d/research/perseo_20261124/et/etf_rd_gruppi/README.md)
