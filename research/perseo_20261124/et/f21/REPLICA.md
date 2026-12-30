# Replica di Perseo F21

30 dicembre 2026. Si usano Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, Matplotlib 3.10.8, unzip e sha256sum su Linux. Avviare da una cartella vuota con spazio libero sufficiente. I undici archivi di origine sono privati nella cartella ETF. I nomi e le impronte sono in [archivi.sha256](archivi.sha256). Non pubblicare gli ingressi o le tracce dei conti.

## Ispezione della consegna

Estrarre Perseo_F21.zip e controllare nella cartella di estrazione.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f21/privati.sha256
```

Perseo_F21.html è autonomo. Aprirlo in un browser con JavaScript per esplorare 432 combinazioni di area, scenario, regola e finestra. Perseo_F21_log.png riporta il caso TR c1. I CSV sono in f21/risultati. I percorsi sim21 includono la traccia riservata dei conti, omessa dalla copia su Test. La valutazione annuale si ferma a ottobre nel 2026. Le curve del file HTML sono mensili, la prima del PNG è giornaliera.

## Ricalcolo completo

Copiare solo la cartella f21 in una seconda cartella vuota. Posizionarsi nella seconda cartella e assegnare ad A il percorso degli archivi privati. Il ripristino estrae F06, H da F07, il generatore F08, gli universi W17, le barre F29 ed EQ17, il piano Z di F13 e il riferimento g di F17. Riprende F19 per la catena di impronte e F20 per i riferimenti e i risultati del precedente P. Controlla gli ingressi già usati da F18, esclusi i filtri F14 che qui non servono.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A=/percorso/assoluto/ETF
bash f21/ripristina.sh "$A"
mkdir -p out
for m in TR USA EU
do
  python3 -B f21/conto.py orig sim3 sim8 sim13r sim21 "$m"
done
python3 -B f21/audit/collaudo.py
python3 -B f21/audit/verifica.py orig sim8 sim13r sim17r sim21 f21/audit TR USA EU
python3 -B f21/revisione/riesame.py
python3 -B f21/revisione/dissenso.py
python3 -B f21/stallo.py
python3 -B f21/attribuzione.py
python3 -B f21/diagnosi.py
python3 -B f21/costi.py
python3 -B f21/analisi.py
python3 -B f21/esplora.py
python3 -B f21/grafico.py
node f21/test.cjs finale
sha256sum --quiet -c f21/privati.sha256
```

Tenere attive le asserzioni. Il controllo JavaScript usa Node 24, con una rappresentazione minima del documento. Verifica le combinazioni, le serie e le tabelle. Per confrontare esecuzioni su piattaforme diverse, verificare gli array numerici e le decisioni anche se la serializzazione non produce le stesse impronte. I 26 file in sim21 e gli undici archivi di origine sono riservati. I file dei conti, con prezzi e movimenti simulati, rimangono nella copia privata.

## Tracce

- Le chiavi dei conti seguono il formato lungo_FULL_c1_P. Le metà sostituiscono FULL con 01A, 01B, fino a 15B. Il prefisso breve usa l’apertura iniziale del 2024 come avvio, conservando la storia delle scelte. I prezzi di controllo finali al 2 novembre 2026 servono solo alla valutazione.
- Gli archivi nav e ordini contengono Z, g e le otto varianti. Il confronto p minuscolo è P di F20, letto dal suo archivio. Per ogni regola si calcolano 31 composizioni lunghe per quattro scenari e quattro avvii brevi sul catalogo. I tagli di controllo riguardano il catalogo base. Per ciascuno si ripetono gli ordini e i saldi fino al limite, poi si rifanno le stime interne con serie troncate.
- Nei piani, il prefisso FULL_c1_P identifica la composizione, lo scenario di stima e la regola. Gli stress usano le scelte del caso base con lo stesso ritardo. Il suffisso w riguarda i pesi di piano prima della quota, cap il moltiplicatore selezionato prima delle esenzioni e stile la gestione giornaliera. I codici da 0 a 4 indicano g, S, riduzione M/F/C, T e V. Nelle scelte, pick indicizza da zero SMF o gSCTV, nobs conta i mesi maturi usati fino a 30 e score conserva i punteggi. Quelli non stimati sono mancanti.
- I registri parziali contengono giorno del segnale, asta, componente in riduzione, componente in aumento, quantità detenuta, obiettivo integrale, quantità da trattenere e capitale di vigilia. I registri stop riportano per le barriere rialzate che scattano, nell’ordine, segnale, asta, identificativo, entrata, picco, distanza dopo le deroghe, barriera originale, barriera finale e indicatore di attivazione esclusivamente cumulativa. La quantità eseguita può essere nulla. Il motore mantiene gli stop preesistenti anche durante una vendita parziale.

## Convenzioni di analisi

- Le finestre usano la prima apertura di ciascun mese. Lo stallo riguarda le variazioni dal saldo iniziale escluso al saldo finale incluso, con massimo dal 2020. L’età torna a zero anche in caso di pareggio. I giorni fra massimo e recupero sono di calendario. In stallo.csv la pausa si riferisce al punto con la massima età osservata nella finestra, con ricerca di recupero estesa al saldo finale disponibile. Il calo principale include eventuali picchi precedenti, calo_locale e DD36 nell’audit ripartono nel 2022.
- Ord22 e ord47 significano mesi sotto la soglia del riferimento H nelle finestre di 23 e 47 mesi, rispettivamente dal 2022 e dal 2020 fino a novembre 2023. Su TR sono 22 e 44. Le maschere sono locali a ciascuna composizione e sono solo descrittive. I periodi con mesi esclusi si ottengono moltiplicando i fattori ammessi. Le omissioni non simulano strategie investibili. I mesi migliori del differenziale vengono ordinati per differenza logaritmica.
- Il quadro usa i dieci criteri storici. Gli ordinari brevi e lunghi devono migliorare, il fattore e il numero di rialzi, il CAGR e il massimo calo devono conservarsi, lo stallo prima del 2024 e la pausa massima non devono crescere, i costi sulle due finestre di 22 e 82 devono diminuire. Le spese normalizzate sono la somma dei rapporti mensili fra costi e patrimonio iniziale del mese. Il controllo di stagnazione F21 aggiunge i sei criteri del piano. Le medie delle metà nel ricampionamento sono calcolate a ciascuna data fra le sole osservazioni presenti. Seme 31122026, 10.000 estrazioni, bande comuni su 96 confronti per finestra e scenario. Le serie costanti hanno intervalli mancanti.
- Nell’attribuzione si sostituiscono da sinistra a destra i fattori di Z o di un altro controllo con quelli del candidato. Le variazioni si scompongono in posizioni e proventi, effetto di esecuzione rispetto all’apertura e commissioni. La somma riproduce il differenziale composto. I contributi dipendono dall’ordine. Le esecuzioni in stop possono risultare sotto l’apertura anche per l’andamento dei prezzi nella seduta.
- In diagnosi.csv il lordo_mensile riaggiunge la spesa diretta al rendimento di ciascun mese prima di comporre i mesi ammessi. Invece in sensibilita.csv, rimborso.csv e pareggi.csv si riaccreditano in cassa da gennaio 2022 le frazioni indicate delle commissioni sugli stessi ordini, incluse quelle nei mesi omessi. Non si reinvestono, perciò cambiano i denominatori dei mesi successivi. Per il pareggio si cerca la frazione di rimborso che azzera gli ordinari brevi, con 0 se già positivi e valore mancante se impossibile. Le due misure rispondono a domande diverse.
- In uscite_c1.csv l’effetto alla prima apertura successiva confronta il ricavo netto dello stop con il valore delle quote alla successiva apertura più proventi. Le differenze sono sommate in punti di capitale di inizio mese. Nessun movimento alternativo dopo l’uscita è ricostruito. Le misure di rimborsi e di singola uscita sono approfondimenti descrittivi successivi all’esame di TR e non sono usate per la selezione.
