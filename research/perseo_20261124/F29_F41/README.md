# PERSEO | Ricerca sui tre panieri

Ricerca del 12 dicembre 2026 su dati fino al 2 novembre. Il riferimento storico resta F7. UNICA è la candidata di ricerca e ACCORDO resta in verifica parallela. Nessun aggiornamento automatico e nessun ordine reale.

## Archivio F29–F36

Le cartelle contengono i sorgenti, gli input, i protocolli, i rapporti PDF, i risultati numerici e la storia locale della ricerca. I rapporti sono leggibili direttamente. Per riprodurre le simulazioni, dalla presente cartella eseguire i comandi seguenti con Python 3.12 a 64 bit.

```bash
python restore.py
python -m pip install -r Perseo_F36/requirements.txt
python Perseo_F36/reproduce.py --check
python Perseo_F36/reproduce.py
```

Il primo comando riunisce i file grandi conservati in parti binarie e verifica gli SHA-256. I singoli manifesti consentono la verifica dei contenuti dopo la ricostruzione. Usare il programma di replica di ciascuna versione per rieseguire anche i passaggi precedenti.

- [F29 e sintesi dei pesi](Perseo_F29/README.md)
- [F30–F32 e selezione delle coppie](Perseo_F32/README.md)
- [F33–F36 e curvatura](Perseo_F36/README.md)

La denominazione di archivio privato e le indicazioni sui rami contenute nelle relazioni originali si riferiscono alla fase locale precedente al salvataggio su Test. La cartella è una copia di ricerca. La storia già analizzata e i risultati retrospettivi non forniscono una conferma prospettica.
