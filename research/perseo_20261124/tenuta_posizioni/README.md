# Perseo · Tenere l’ETF, passare al riferimento del cluster o uscire in liquidità

U109 resta il riferimento. La nuova regola genera una sola uscita nel test primario. Il 7 novembre 2022 sposta in liquidità la posizione TR nell’iShares Dow Jones Industrial Average UCITS ETF (Acc), ISIN IE00B53L4350. La decisione scade il 14 novembre. Fino all’apertura del 15 novembre, che include l’effetto dell’esecuzione di rientro, il portafoglio passa da 9.331,39 a 9.625,68 euro, contro 9.660,54 per U109. Il benchmark di cluster non viene scelto in alcun paniere.

[Protocollo congelato](PROTOCOLLO.md) · [Diagnosi da cui nasce il test](../switch_economico/README.md) · [Metriche primarie](confronto.csv) · [Episodi, ordini, NAV e previsioni](risultati.zip)

## Confronto principale

Dal 2 gennaio 2020 al 2 novembre 2026, 82 rotazioni, 10.000 unità iniziali, 15 punti base per lato più 1 per ordine, prima delle imposte. Le verifiche settimanali usano soltanto informazioni disponibili prima dell’apertura. La liquidità ha rendimento zero come nel controllo. È un backtest sul campione già studiato dal progetto.

| Paniere | CAGR U109 | CAGR con scelta mantenimento / cassa / riferimento | Max DD U109 | Max DD con la regola | Decisioni di uscita |
|---|---:|---:|---:|---:|---:|
| USA | 44,53% | 44,53% | −27,79% | −27,79% | 0 |
| Europa | 19,85% | 19,85% | −27,12% | −27,12% | 0 |
| Trade Republic | 25,57% | 25,50% | −25,96% | −26,05% | 1 |

La prova con sola cassa riproduce il risultato combinato. Quella con il solo riferimento riproduce U109. Su TR il capitale finale scende da 47.395,11 a 47.223,79 euro. Gli ordini passano da 623 a 626 e gli oneri d’esecuzione totali da 6.421,57 a 6.425,83 euro. La differenza terminale include la capitalizzazione successiva dell’uscita.

La scomposizione delle variazioni logaritmiche giornaliere su TR misura **1,27 punti log cumulati di perdite evitate e 1,63 di rialzi persi**, per un saldo di −0,36. Per ogni sessione vengono confrontate la parte negativa e quella positiva dei rendimenti dei due conti. La differenza fra i due totali riconcilia esattamente il logaritmo del rapporto fra le NAV terminali. Negli altri panieri entrambi i contributi sono zero.

| Scenario TR · CAGR netto | U109 | Nuova regola |
|---|---:|---:|
| Prima del 2024 | 5,63% | 5,53% |
| Dal 2024 | 60,29% | 60,29% |
| Escluso il 2025 | 20,98% | 20,91% |
| Costi variabili raddoppiati | 19,74% | 19,64% |
| Ritardo aggiuntivo di una seduta | 27,34% | 27,43% |

Il cambio di segno con il ritardo deriva da una sola decisione. L’intervallo simultaneo al 95% della differenza logaritmica media mensile TR comprende zero (12.000 bootstrap sincroni in blocchi di sei mesi). Le leggere differenze nei rendimenti mensili successivi possono riflettere il ticket fisso applicato a capitali già differenti.

## Quanto margine c’era e quanto ne riconosce il modello

Si contano 2.934 alternative su 1.764 osservazioni di ETF detenuti alle revisioni settimanali, di cui 2.922 con un esito interamente osservabile entro la scadenza dello studio. Sono osservazioni ripetute e correlate. Dopo la formazione iniziale del modello, 2.066 confronti hanno contemporaneamente una previsione e un esito. La tabella usa questi ultimi. Il vantaggio medio è il logaritmo del rapporto fra i valori finali delle due alternative, in percentuale sul portafoglio, per singolo episodio.

| Paniere | Destinazione | Esiti | Favorevoli al netto | Vantaggio medio senza costi nell’episodio | Vantaggio medio con costi | Correlazione di rango previsione/esito per unità di peso |
|---|---|---:|---:|---:|---:|---:|
| USA | Cassa | 438 | 173 | −0,44% | −0,56% | −0,046 |
| USA | Riferimento | 238 | 65 | −0,04% | −0,33% | 0,013 |
| Europa | Cassa | 405 | 152 | −0,26% | −0,39% | 0,044 |
| Europa | Riferimento | 242 | 56 | −0,10% | −0,39% | 0,006 |
| TR | Cassa | 406 | 168 | −0,17% | −0,30% | −0,013 |
| TR | Riferimento | 337 | 72 | −0,05% | −0,34% | 0,027 |

Per il riferimento di cluster, 384 confronti risultano favorevoli senza costi e 193 dopo i costi. In totale 191 passano da positivi a non positivi. Questa diagnosi riparte dal medesimo stato U109 e cambia soltanto i costi applicati nel singolo episodio, sia per il mantenimento sia per l’alternativa. L’intervento medio sul riferimento perdeva già leggermente prima dei costi. Anche considerando le previsioni positive prima del margine prudenziale, si ottengono solo 32 confronti con esito disponibile: i conteggi per mercato sono 10 USA, 12 Europa e 10 TR. La graduatoria prevista ha scarsa relazione con il vantaggio realizzato.

## Costruzione del test

Alla prima apertura locale di ogni settimana si verifica se una posizione del controllo è già in portafoglio e ha ancora un peso attivo. Le date che coincidono con una decisione ordinaria U109 sono escluse. È ammesso un solo intervento fino alla prossima revisione settimanale o decisione ordinaria U109. La variante può agire soltanto se il titolo è ancora detenuto nel conto della variante oppure se prosegue una sua esclusione appena scaduta. Le quantità sulle altre gambe continuano a seguire i pesi U109.

Il riferimento è l’ETF di un’altra famiglia nel medesimo cluster, selezionato tramite il più alto controvalore mediano negoziato nelle 63 sedute anteriori. Si mantiene il veto con il cluster dell’altra gamba e si applica il controllo U109 sulla correlazione. La cassa resta disponibile anche quando manca un riferimento idoneo. I segnali misurano il rendimento relativo a 21 sedute, il cambiamento della sua pendenza e la diffusione del calo fra le altre famiglie. Per le famiglie isolate si usano l’indice regionale e l’ampiezza del paniere. I pesi-obiettivo delle gambe, la presa di profitto ordinaria sulla quota originaria, il rischio regionale e la modalità degli stop sono quelli di U109. Il motore applica gli stop ai titoli effettivamente detenuti.

Le etichette ripartono da una copia dello stesso stato del motore ordinario prima dell’apertura, comprendente posizioni, disponibilità e blocchi di rientro. Il confronto include l’apertura seguente il ripristino degli obiettivi ordinari. Gli esiti vengono utilizzati solo se questa valutazione è già trascorsa. I modelli ridge sono separati per destinazione, condivisi fra mercati e formati su coppie effettivamente detenute dal controllo. Le altre famiglie del catalogo alimentano i segnali relativi e di diffusione. La prima previsione richiede almeno 24 mesi storici. Ogni mese di formazione pesa uno. La decisione usa la previsione ridotta di un errore standard raggruppato per mese. Il modello non è stato ritarato sui risultati.

Sono stati riconciliati gli ordini e la NAV del controllo. Tutti gli episodi di mantenimento con esito riprodotto dai checkpoint corrispondono alla NAV di controllo. Per ciascun mercato, anno e tipo di azione disponibile è stato controllato un cambio anche dal principio con il motore nativo (42 confronti sul periodo pieno). Un secondo calcolo con finale 14 giugno 2024 riproduce le etichette già concluse, score, azioni, ordini e NAV del tratto comune. Il ritardo aggiuntivo posticipa sia l’intervento sia la sua scadenza di una seduta. Negli stress il segnale resta quello addestrato alle condizioni base.

## Riproduzione

Preparare le barre e i file full/prefix con le istruzioni [U110](../u110/README.md). Esportare PERSEO_WORK alla directory che li contiene. INPUT_PERSEO indica la directory degli archivi storici originali. I comandi seguenti partono dalla directory di questo studio.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for mercato in USA EU TR; do
  python esperimento.py prepare --market "$mercato" --inputs "$INPUT_PERSEO"
done
python esperimento.py fit
for mercato in USA EU TR; do
  python esperimento.py replay --market "$mercato" --inputs "$INPUT_PERSEO"
  python attribuzione.py "$mercato" "$INPUT_PERSEO"
done
python attribuzione.py
```
