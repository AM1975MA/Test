# U73 · Gruppi locali e conferma internazionale

[Rapporto in PDF](RAPPORTO_PERSEO_U73.pdf) · [Versione testuale](RAPPORTO_PERSEO_U73.md) · [Confronti predittivi](results/SINTESI.csv) · [Confronti economici](results/ECONOMIA_U44.csv). La [diagnosi U72](../u72/diagnosi_cluster/README.md) motiva il test. Il [protocollo primario](PROTOCOLLO.md) e il [controllo successivo](PERIODI.md) precedono la rispettiva esecuzione nella cronologia del ramo.

Il [confronto U73–U44 sul periodo completo](confronto_completo/README.md) riporta i risultati sui tre cataloghi originari di U44 dal 2 gennaio 2020 al 2 novembre 2026, con 82 rotazioni e curve giornaliere.

## Riproduzione

Usare la directory di replay, cache_tr, review_src, i prezzi TR U64 e gli input U69 descritti nel [README U72](../u72/README.md), incluse le graduatorie U72 e l’archivio OLC108 contenente mapping/USA149_EUR_CROSSWALK.csv. Non occorre LSEG. Python richiede NumPy, pandas, SciPy e scikit-learn. Dalla directory di replay:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python "$U73/studio.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U73/statistica.py"
python "$U73/economia.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U73/verifica.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
```

Per controllare un download, eseguire `sha256sum -c RESULTS.sha256` dalla directory U73. Con ReportLab e DejaVu Sans/Serif, `python render_pdf.py` rigenera il PDF. I dati originali sono identificati in [U69/INPUTS.sha256](../u69/INPUTS.sha256).

## Come leggere i risultati

U72 riprende la coppia FINALE100. DIM stima la probabilità del gruppo usando dimensione e presenza di due candidati, con la medesima componente di priorità U72 degli altri modelli. LOCALE ed ESTERO cambiano soltanto i gruppi. LOCALE2 ed ESTERO2 permettono al modello di scegliere anche il secondo candidato di ciascuno dei due gruppi selezionati dal primo stadio corrispondente. ANALOGHI riaddestra le stime ESTERO2 pesando maggiormente i precedenti esteri più simili. RIF_U69 è il riferimento di progetto pubblicato. Restano distinti i risultati del primo o secondo assoluto futuro, del quartile superiore, della graduatoria intera e del conto economico.

SINTESI riporta risultati per periodo e ritardo. strict2 e hit sono successi accertati; i campi optimistic includono fra i successi i posti ignoti. group_contains_top2 conta, fra i due gruppi selezionati, quelli con almeno un candidato nominato che entrerà nel Top 2. È un limite superiore conoscendo gli esiti e tenendo i gruppi fissi. Le probabilità sono stimate sul solo storico locale disponibile prima del segnale. Per gli intervalli appaiati dei confronti predefiniti usare sim_lo / sim_hi. Tutti gli intervalli per gli altri confronti sono marginali ed esplorativi. I ranghi U73 e il confronto U72 di Spearman usano gli ordini completi con spareggio, mentre RIF_U69 riprende lo Spearman pubblicato. Le due posizioni vengono tenute fino alla rotazione successiva. Le quote sono valutate all’apertura USA/Europa e alla chiusura TR. L’esecuzione alternativa sposta entrambi gli estremi di una seduta.

GRUPPI per paniere conserva i candidati, la loro copertura, le probabilità dei diversi fit e, in colonne separate, gli esiti successivamente osservati del gruppo. Per un gruppo con un solo ETF i campi a e b coincidono internamente; quel titolo conta una sola volta. MESI registra i due acquisti effettivi di cluster differenti. RANK conserva l’intera classifica previsionale. PESI registra coefficienti standardizzati, centri e scale per data di stima. FIT documenta la maturità e la copertura. MAPPATURA conserva gli identificativi economici esternamente associabili, anche quando a una certa data non esiste una conferma valida. VOTI conserva soltanto le osservazioni effettivamente ammesse con ISIN/identificativi e ultimo prezzo di fonte. Gli strumenti USA con ISIN non presente nell’archivio usano l’identificativo del ticker USA, e sono ammessi per la conferma solo attraverso corrispondenze verificate. Per la stessa quota europea identificata in più cataloghi è escluso il voto a sé stessa. Le corrispondenze univoche sono ricavate dall’indice/copertura e dall’ISIN, senza fare abbinamenti per somiglianza dei rendimenti. Le disponibilità nulle sono rappresentate da forza estera neutra e indicatori di copertura. Per la lista di voti per famiglia e mese usare VOTI. I file COPERTURA e il totale ESITI_PER_COPERTURA riportano anche i gruppi privi di conferma e distinguono uno o due candidati. PROBABILITA riporta Brier e precisione media delle probabilità per gruppo, separando coorti con uno e due candidati. La precisione media è vuota nei mesi senza successi in quella coorte.

PRECEDENTI documenta ciascuno degli otto mesi storici associati a ciascuna fonte, inclusa la chiusura degli esiti di addestramento. L'analogia riguarda lo stato precedente del mercato estero; per quella data si pesa l’esito storico del paniere locale. Negli ultimi quattro cicli si riutilizzano i pesi di luglio. Per le date successive che riutilizzano il fit di luglio il campo local_state in PRECEDENTI appartiene al segnale di luglio. Fonte e mercato obiettivo sono sempre distinti.

VERIFICA controlla entrambi i ritardi, prezzi, ranghi, appartenenza ai cluster, capofila e voti esteri. PREFISSI riproduce le regressioni di aprile 2022 e luglio 2026 per ciascun mercato dopo aver troncato fisicamente prezzi e calendari di tutti e tre i panieri al rispettivo segnale. I cataloghi, i rappresentanti e i ranghi U72 già congelati sono input comuni al replay. Il conto economico riconcilia la curva U72 e il riferimento U69 con i risultati pubblicati. Il calendario è storico di sviluppo e il catalogo successivo introduce un possibile effetto di sopravvivenza. [Metodo della verifica temporale a origine mobile](https://otexts.com/fpptr/tscv.html)
