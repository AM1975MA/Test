# Perseo U72 · Riaddestramento locale e primi due assoluti

[Rapporto in PDF](RAPPORTO_PERSEO_U72.pdf) · [Rapporto leggibile su GitHub](RAPPORTO_PERSEO_U72.md) · [Copertura dei vincitori nella rosa](results/COPERTURA_PRIMI_DUE.csv) · [Precisione del secondo stadio](results/FINALE100_SINTESI.csv) · [Conto economico separato](results/ECONOMIA_U44.csv).

## Riprodurre il test

Si parte dagli input congelati di [U69](../u69/README.md), dagli ordini e dalle decisioni archiviati in [U71](../u71/README.md) e dal conto storico [U70](../u70/README.md). Occorrono la directory di replay con cache_tr e review_src, i prezzi USA/Europa e l’archivio TR prices.npz, le cui impronte sono in [U69/INPUTS.sha256](../u69/INPUTS.sha256). U72 non richiede una connessione a LSEG. Il codice di ricerca usa Python, NumPy, pandas, SciPy e le dipendenze di U71. Dalla directory di replay, assegnare alle variabili i percorsi effettivi.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python "$U72/studio72.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U72/ricombina.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U72/primi_due.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U72/finale100.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U72/sintesi72.py"
python "$U72/copertura.py"
python "$U72/economia.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U72/verifica72.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
```

Per controllare un download, eseguire `sha256sum -c RESULTS.sha256` dalla directory U72. Per rigenerare il PDF dal testo italiano, eseguire `python render_pdf.py` con ReportLab e DejaVu Sans/Serif installati.

## Risultati e denominatori

[SINTESI](results/SINTESI.csv) riporta i centri accertati nel quartile, i posti comprati e osservabili, la misura prudente su tutto il calendario, il limite ottimista e il tasso sui soli esiti osservati. Riporta anche quanti mesi hanno almeno un vincitore e quanti ne hanno due, Spearman e la precisione nei primi dieci. I denominatori principali sono 164 posizioni per mercato e 82 mesi. Un posto in contanti vale zero. Un vincitore assoluto occupa il primo o il secondo posto fra tutti i rendimenti locali osservabili in quella rotazione, compresi gli ex aequo. Le coppie escludono cloni della stessa famiglia e due membri dello stesso cluster. Per misurare gli esiti, i rendimenti di confronto comprendono anche le famiglie ammissibili prive di punteggio. Il ritardo alternativo sposta di una seduta entrambi gli estremi del rendimento.

[LIMITI](results/LIMITI.csv) misura il guadagno ammissibile conoscendo il segno del regime, la migliore coppia fra sei o la migliore ricombinazione dei loro titoli. Le soglie in [AMPIEZZA_SINTESI](results/AMPIEZZA_SINTESI.csv) indicano il minimo numero fisso di nomi da tenere a ogni data per rendere possibile la precisione richiesta con una decisione perfetta ex post. Un campo vuoto indica una soglia irraggiungibile. Le larghezze si riferiscono alla graduatoria delle famiglie con punteggio. Per le misure di copertura si richiede che esistano due titoli di cluster distinti entro la rosa. [COPERTURA_PRIMI_DUE](results/COPERTURA_PRIMI_DUE.csv) misura il limite per le rose di 10, 20 e 50 nei singoli anni e sottoperiodi. I confronti di [INTERVALLI](results/INTERVALLI.csv), [TOP2_DELTA](results/TOP2_DELTA.csv) e [INTERVALLI_COPERTURA](results/INTERVALLI_COPERTURA.csv) usano intervalli appaiati per blocchi temporali. Il secondo stadio finale ha propri risultati e intervalli marginali in [FINALE100_SINTESI](results/FINALE100_SINTESI.csv).

I file MESI, RICOMBINA, PRIMI e FINALE per mercato contengono le singole scelte e i relativi esiti a entrambi i ritardi. I quattro gruppi di file RANK conservano gli ordini completi (zero per una famiglia priva di punteggio). FIT, PESI, FIT_ROSA, PESI_PRIMI e PESI_FINALE documentano le date, il campione e i coefficienti; i nomi delle variabili seguono l’ordine dei costruttori nel codice. FIT_ROSA corrisponde a RICOMBINA; i pesi di ROSA sono in PESI. ANALOGHI contiene le date di tutti i precedenti usati per ogni stima della probabilità di regime. Nel primo test alcune settimane storiche possono sovrapporsi perché iniziano ogni cinque sedute con orizzonte di 21. La ricerca di periodi simili è locale ai tre panieri. I risultati contabili a 34 mesi di ECONOMIA_U44 e CONTO_MENSILE usano il motore 50/50 di U70 e ne riproducono il riferimento. Per un eventuale piano con esiti mancanti il conto viene segnalato come incompleto.

## Ordine delle prove

[Protocollo iniziale](PROTOCOLLO.md) · [Ricombinazione delle coppie](PROTOCOLLO_RICOMBINAZIONE.md) · [Obiettivo sui due primi assoluti](PROTOCOLLO_PRIMI_DUE.md) · [Riordino dei primi cento](PROTOCOLLO_FINALE100.md). I protocolli sono stati salvati in commit successivi prima della rispettiva prova. La seconda e le seguenti sfruttano quanto osservato negli esperimenti precedenti, anche nella scelta della larghezza di cento. La graduatoria PRIMI_DUE e la verifica dei prefissi risalgono a dati conosciuti al segnale, mentre le larghezze minime e i limiti basati sulla scelta perfetta usano gli esiti successivi. La cronologia del segnale impedisce di usare esiti futuri per il fit; lo storico di sviluppo già rivisto e il possibile bias di sopravvivenza dei cataloghi limitano la generalizzazione. [Controlli sui prezzi e sui segnali](results/VERIFICA.csv) · [Fit ripetuti su serie fisicamente troncate](results/VERIFICA_PREFISSI.csv).
