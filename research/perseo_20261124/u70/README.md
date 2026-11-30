# Perseo U70 · Rendimento e drawdown delle selezioni U69

[Rapporto in italiano](RAPPORTO_PERSEO_U70.md) · [PDF](RAPPORTO_PERSEO_U70.pdf) · [Studio predittivo di origine](../u69/README.md). L'esperimento congela tutti i ticker già scelti da U69. Comprende BASE, i due modelli GEN, le due ulteriori classifiche FIN e ADATTIVO, ognuno nei tre mercati.

Dalla directory di replay U62 con review_src allestita come descritto in [U62](../u62/README.md), il prices.npz di U64 e gli archivi previsti nel progetto, eseguire:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python "$U70/conti.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$U70/riscontro.py" --inputs "$INPUTS"
```

Per ogni mese si portano i due titoli U69 al 50% ciascuno dopo i costi e si mantengono le quantità fra i ribilanciamenti. Gli ordini incrociati sul medesimo titolo sono compensati, il costo percentuale si applica al controvalore effettivamente movimentato e il costo fisso a ogni ordine. Si parte da 10.000 in contanti. La valorizzazione finale precede un'ipotetica nuova rotazione o liquidazione. Sono ammesse quote frazionarie. Gli esiti non comprendono tassazione personale, ulteriore spread specifico di ogni strumento o impatto dipendente dal volume.

Il CAGR usa i giorni effettivi divisi per 365,25. Il MaxDD principale usa la sequenza capitale iniziale, chiusure giornaliere, valore all'ultima esecuzione U69 del periodo. Il MaxDD alternativo usa pre e post commissioni alle singole aperture USA/EU e alle chiusure TR, nello stile del conto ombra U62. Per il segmento luglio–ottobre l'ingresso è valorizzato prima degli ordini di luglio, con capitale e posizioni della storia completa. Per i quattro mesi si riporta solo il rendimento cumulato. In SINTESI.csv delta_maxdd positivo identifica un calo meno profondo.

[conti.py](conti.py) riconcilia ogni rendimento lordo con U69 e il conto giornaliero ai prezzi di esecuzione con il motore U62. In output tutti i costi e i valori monetari sono in valuta locale. [SINTESI](results/SINTESI.csv) comprende 0 pb e 15/30 pb, con uno o entrambi i ritardi specificati in SCENARIOS. [MESI](results/MESI.csv.gz) registra singoli rendimenti e ordini. [NAV giornaliero](results/NAV_GIORNALIERO.csv.gz) include tutti i 18 conti dello scenario a 15 pb senza ritardo.

[riscontro.py](riscontro.py) riporta i conteggi mensili e ricalcola il CAGR assegnando al candidato il rendimento della base nei tre mesi di maggior vantaggio logaritmico. Tiene fissi i rendimenti netti degli altri mesi. I 10.000 ricampionamenti circolari appaiati di sei mesi descrivono l'incertezza della differenza di CAGR sul periodo di 34 mesi; riutilizzano i rendimenti netti osservati. Gli intervalli marginali non correggono per la selezione dei candidati nella ricerca precedente. [U44 storico](results/U44_STORICO.csv) collega il conto originale U60/U44 fino al 1º luglio alle estensioni verificate U44 USA, U56 Europa e U59 TR. La giunzione conserva il livello del capitale e controlla il rendimento dell'estensione contro U62. Il confronto con il nuovo universo TR e con le selezioni a pesi uguali rimane descrittivo.

## Confronto diretto con U44

[Confronto diretto](CONFRONTO_DIRETTO_U44.md) · [PDF](CONFRONTO_DIRETTO_U44.pdf). Dopo aver riprodotto i conti, eseguire il comando seguente dalla medesima directory.

```bash
python "$U70/confronto_u44.py" --inputs "$INPUTS"
```

CONFRONTO_U44.csv include sei metodi in ciascun mercato, il periodo completo, i primi trenta mesi e l'estensione da luglio. Per USA ed Europa la colonna dd_native_pre è calcolata sui valori giornalieri alle aperture prima degli ordini, come per U44. Su TR i prezzi del candidato rimangono le chiusure. dd_close conserva il MaxDD della convenzione U70 e dd_u44_open quello del conto U44 alle aperture. Gli scarti sono candidato meno U44. Nella verifica sulle 35 date che delimitano i 34 cicli tutti i punti sono presenti su entrambi i conti. La prova dei tre mesi usa le tre maggiori differenze di log-rendimento rispetto a U44 e assegna al candidato i rendimenti di U44 in tali mesi. Questa diagnostica è distinta dalla precedente sensibilità contro la base locale. La colonna candidato_U69 indica il metodo già evidenziato in ciascun paniere. La copia congelata di prices.npz per TR è anche conservata nel pacchetto Perseo_U64_Prezzi_TR.zip, verificabile con l'impronta in U69/INPUTS.sha256.
