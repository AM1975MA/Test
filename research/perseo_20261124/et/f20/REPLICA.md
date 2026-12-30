# Replica di Perseo F20

30 dicembre 2026. Si usano Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, Matplotlib 3.10.8, unzip e sha256sum su Linux. Avviare da una cartella vuota con spazio libero sufficiente. I dieci archivi di origine sono privati nella cartella ETF. I nomi e le impronte sono in [archivi.sha256](archivi.sha256). Non pubblicare gli ingressi o le tracce dei conti.

## Ispezione della consegna

Estrarre Perseo_F20.zip e controllare nella cartella di estrazione.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f20/privati.sha256
```

Perseo_F20.html è autonomo. Aprirlo in un browser con JavaScript per esplorare i 84 confronti. Perseo_F20_log.png riporta il caso TR c1. I CSV sono in f20/risultati. I percorsi sim20 includono la traccia riservata dei conti, omessa dalla copia su Test. La valutazione annuale si ferma a ottobre nel 2026. Le curve del file HTML sono mensili, la prima del PNG è giornaliera.

## Ricalcolo completo

Copiare solo la cartella f20 in una seconda cartella vuota. Posizionarsi nella seconda cartella e assegnare ad A il percorso degli archivi privati. Il ripristino estrae F06, H da F07, il generatore F08, gli universi W17, le barre F29 ed EQ17, il piano Z di F13 e il riferimento g di F17. Riprende da F19 le opportunità di rotazione e i cinque oggetti di stima essenziali, oltre ai conti A e P congelati. Controlla gli ingressi già usati da F18, esclusi i filtri F14 che qui non servono.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A=/percorso/assoluto/ETF
bash f20/ripristina.sh "$A"
mkdir -p out
for m in TR USA EU
do
  python3 -B f20/conto.py orig sim3 sim8 sim13r sim20 "$m"
done
python3 -B f20/audit/collaudo.py
python3 -B f20/audit/verifica.py orig sim8 sim13r sim17r sim20 f20/audit TR USA EU
python3 -B f20/audit/rami.py f20/audit TR USA EU
python3 -B f20/revisione/riesame.py
python3 -B f20/calibrazione.py
python3 -B f20/confronto.py
python3 -B f20/revisione/casuale.py --riscontro
python3 -B f20/ampiezza.py
python3 -B f20/attribuzione.py
python3 -B f20/analisi.py
python3 -B f20/grafico.py
python3 -B f20/esplora.py
sha256sum --quiet -c f20/privati.sha256
```

Tenere attive le asserzioni. Le impronte verificano i byte depositati. Se cambiano librerie o piattaforma, confrontare anche valori e scelte con gli script indipendenti in [audit](audit/README.md) e [revisione](revisione/README.md).

## Lettura dei dati

- I conti primari sono Z di F13 e g di F17 più le regole F20 B, E, L, V e P. Per ogni regola sono presenti 31 composizioni lunghe in quattro scenari e quattro avvii del catalogo a gennaio 2024 con memoria conservata. Le lettere a e p in minuscolo nei riepiloghi richiamano A e P di F19 solo per confronto. I capitali sono in euro per TR ed EU e in dollari per USA. L’ultima apertura del 2 novembre 2026 serve per la valutazione prima degli ordini.
- Le date sono indici di seduta locali. I file *_fit.npz sono per area, gruppo e ritardo. z, x e y sono congelati da [F19](../f19/REPLICA.md). In z le prime nove colonne sono data segnale h, data asta k, ETF in riduzione, ETF in incremento, patrimonio precedente, due controvalori, cassa, rendimento dalla prima entrata. In y la prima colonna è il vecchio confronto lordo, qui inutilizzato come obiettivo, seguita dalle differenze nette di patrimonio per 1, 3 e 5 sedute di rinvio e poi dalle tre misure asimmetriche. Gli esiti sono frazioni del patrimonio e si osservano all’apertura k+10.
- Le nuove tracce nelle stime sono pred con sei previsioni per ciascuno dei modelli F19, 252 e 63, coef con le due matrici Ridge, count con conteggi maturi, validati e ultimo indice di esito, mean con tre medie storiche nette, rmse e bias con gli errori recenti e la correzione già contratta, loss con errore di selezione e choice con indice del modello scelto. step contiene le decisioni di B, E, L, V e P sull’identica occasione del conto Z, le due accelerazioni, il modello e la proposta prima dei filtri. V e P coincidono a parità di stato prima di applicare g. Nella storia effettiva di P gli eventi possono cambiare.
- *_azioni.npz aggiunge a z la durata richiesta e *_attese.npz elenca le sedute effettive. *_rami.npz ha le chiavi del conto lungo P. Per ogni evento sono salvati terminale, spesa e durata effettiva con 0, 1, 3 e 5 sedute usando g e con azione immediata senza g. Tutti i rami mantengono gli stop. Gli ultimi dieci giorni possono contenere eventi senza esito a dieci aperture, distinti dai rinvii nulli. Gli eventi che seguono non generano ulteriori rinvii durante la valutazione isolata.
- Nei CSV, ord22 e ord47 si riferiscono agli ordinari nelle finestre di 23 e 47 mesi. La seconda finestra è chiamata ord44 nelle tabelle per periodo. Le numerosità locali dipendono da H e sono n22 e n44 in quadro.csv. Per il rapporto dei mesi forti si calcola cento volte il quoziente dei due fattori composti. Il costo normalizzato è la somma dei rapporti mensili fra spesa e capitale iniziale del mese. Le differenze di rendimento sono punti percentuali, i contributi all’attribuzione sostituiscono da sinistra a destra i fattori mensili del riferimento con quelli del candidato. La somma restituisce la differenza composta, la ripartizione dipende dall’ordine.
- In decisioni.csv il percorso comune usa gli eventi Z con previsioni disponibili e i percorsi interni congelati. Il percorso conto considera le occasioni effettive di P comprese quelle di avvio, con confronto contro g immediato. vs_immediato_Z è il confronto a parità di stato contro cambio immediato senza g. Esiti e differenze sono punti base per occasione. La colonna per_rinvio esclude le decisioni senza attesa. I campi cambi_utili e max_inutile distinguono le azioni immediate per cui almeno una durata sarebbe stata migliore e le altre. La colonna distanti uguale a 1 seleziona cronologicamente la prima origine utile e poi la successiva ad almeno dieci aperture, prima di distinguere le finestre.
- Nel confronto casuale le durate sono permutate tra date dello stesso anno con stima disponibile. Le date anteriori alla disponibilità restano ferme. La media è calcolata esattamente sullo stesso insieme di stati a ogni data. Gli estremi descrittivi q025 e q975 derivano da 10.000 permutazioni con seme 20261230. In revisione/casuale.csv si ripete la media con una formula separata e si consente anche il rimescolamento degli zeri iniziali. Le probabilità di permutazione sono esplorative. Non rappresentano l’esito di conti continui randomizzati.
- Nei file di calibrazione i rendimenti stimati e osservati si riferiscono ai cambi interni con almeno otto previsioni mature, limitatamente ai casi accettati. Per le proposte scartate si usa la durata di massima utilità prevista se positiva. La verifica di importo in dimensione.csv distingue le riduzioni proposte sopra il 50% del patrimonio. È una lettura retrospettiva dopo l’esame di giugno 2026. Non entra nell’apprendimento. I file privati sim20/rinvii_comuni.csv e sim20/rinvii_effettivi.csv espongono solo mese e grandezze relative di simulazione, senza strumenti, prezzi, quantità o ordini.
- Il controllo della cronologia ripete i prefissi ai mesi 36, 48 e 72. Le bande usano seme 31122026, 10.000 campioni, blocchi circolari di 3, 6 e 12 mesi, 60 confronti per famiglia nelle quattro finestre e nei quattro scenari. Le misure usano le stesse estrazioni mensili per tutti i confronti della famiglia. Le medie delle metà sono calcolate a ogni data sui panieri disponibili. Una serie costante non riceve un intervallo. Il riuso dello storico fra cicli resta fuori dal controllo statistico.
