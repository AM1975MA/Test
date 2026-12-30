# Replica di Perseo F22

30 dicembre 2026 · [Risultati](README.md) · [Piano](PIANO.md) · [Verifiche dei conti](audit/README.md) · [Verifiche delle decisioni](revisione/README.md)

## Leggere la consegna

Il file privato Perseo_F22.zip contiene i programmi, i risultati aggregati, le tracce di calcolo e il manifesto di integrità. Dopo l'estrazione in una cartella dedicata eseguire da quella cartella

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f22/privati.sha256
sha256sum --quiet -c f22/privati_i.sha256
```

Perseo_F22.html funziona localmente con JavaScript. Le 528 combinazioni di area, scenario, regola e finestra mostrano il controllo Z e il precedente p accanto alla variante. Il grafico mensile parte dagli 82 mesi e si può restringere ai 36, ai 23 prima di dicembre 2023 e al 2024. Il PNG riporta la serie giornaliera di TR c1 su scala logaritmica e due ingrandimenti. Il 2026 copre dieci mesi. L'HTML e il PNG non richiedono gli archivi di origine.

## Ricalcolo completo da fonti private

Ambiente Linux con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, Matplotlib 3.10.8, Node 24, unzip e sha256sum. Copiare solo f22 in un'altra cartella vuota con spazio sufficiente e posizionarsi in questa seconda cartella. Mantenere le asserzioni attive. Assegnare ad A il percorso assoluto dei dodici archivi originali indicati in [archivi.sha256](archivi.sha256). Sono gli ingressi privati di Perseo e non sono duplicati in questa consegna.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A=/percorso/assoluto/ETF
bash f22/ripristina.sh "$A"
mkdir -p out f22/contrasto f22/audit/distanza
for m in TR USA EU
do
  python3 -B f22/conto.py orig sim3 sim8 sim13r sim22 "$m"
  python3 -B f22/distanza.py orig sim3 sim8 sim13r sim22d "$m"
  python3 -B f22/indice.py orig sim3 sim8 sim13r sim22i "$m"
done
python3 -B f22/audit/collaudo.py
python3 -B f22/audit/verifica.py orig sim8 sim13r sim17r sim22 f22/audit TR USA EU
python3 -B f22/audit/verifica.py orig sim8 sim13r sim17r sim22d f22/audit/distanza TR USA EU
python3 -B f22/audit/origini.py
python3 -B f22/controllo_i.py
python3 -B f22/stallo.py
python3 -B f22/decisioni.py
python3 -B f22/attribuzione.py
python3 -B f22/diagnosi.py
python3 -B f22/analisi.py
python3 -B f22/propagazione.py
python3 -B f22/contrasto_i.py
python3 -B f22/revisione/riesame.py
python3 -B f22/revisione/stallo.py
python3 -B f22/revisione/riesame.py --distanza
python3 -B f22/revisione/stallo.py --distanza
python3 -B f22/contrasto/revisione_i.py
python3 -B f22/esplora.py
python3 -B f22/grafico.py
node f22/test.cjs finale
sha256sum --quiet -c f22/privati.sha256
sha256sum --quiet -c f22/privati_i.sha256
```

Il ripristino ricostruisce calendari, prezzi, H, Z, g e le verifiche di origine da F06 a F21. I due ultimi comandi confrontano i byte generati con la consegna. A parità di metrica, differenze di piattaforma, compressione o aritmetica numerica possono cambiare le impronte. Verificare sempre anche i controlli economici. Le prove del rapporto eseguono il JavaScript con un'interfaccia simulata.

## Conti e stime

- Tre aree, catalogo integrale e 15 coppie di metà per area. Per ogni regola e area si hanno 31 composizioni per quattro scenari più quattro ripartenze del solo catalogo nel 2024. Le otto varianti con Z e g producono 3.840 conti. D e I aggiungono 384 conti ciascuna dopo aver escluso i duplicati di Z e g. Il riferimento p viene dal ciclo F20. L'unità economica è 10.000 € su TR ed EU e 10.000 $ su USA.
- Gli scenari c1 e c2 differiscono per il ritardo di una o due sedute. Capienza 10%, fisso 1 e 15 punti base per lato, altri 10 per gli stop. Gli stress s1 e s2 usano 1%, 30 e 50 punti base rispettivamente per costo proporzionale e maggiorazione stop. Budget 95%, quote intere e fondi di vigilia. La prima apertura del mese successivo chiude il precedente.
- Ogni mese g genera il campione storico comune. Dieci aperture di esito più almeno cinque sedute di separazione prima dell'uso. Prima di 12 episodi maturi la decisione appresa replica g. Con almeno otto errori passati utilizzabili, il confronto interno sulle ultime 48 previsioni mature seleziona per ciascun obiettivo la media o una di tre regressioni Ridge. Ogni conto esterno evolve secondo le proprie esecuzioni. Le stime sono separate per area, paniere e ritardo. Gli stress mantengono le stime del ritardo corrispondente. Si verificano i prefissi fino ai mesi 24, 36, 47, 48, 60 e 72.
- L'audit principale riconcilia 6.536.600 saldi e 4.023.978 eseguiti. Le verifiche sulle scelte comprendono 15.169 episodi interni, 15.160 con esito a dieci aperture, e 238.561 decisioni esterne. D e I aggiungono rispettivamente 29.535 e 29.431 decisioni. Il collaudo usa difetti costruiti per verificare la capacità di rilevare errori.

## Tracce e convenzioni

- In sim22, sim22d, sim22i la chiave interna P indica rispettivamente P, D, I. Le tabelle comparative ripristinano i nomi distinti. La chiave lungo_FULL_c1_P individua il catalogo con ritardo uno e storico intero. I file nav, ordini, esiti e tagli riportano percorsi, esecuzioni, indicatori e controlli dei prefissi.
- Nei file fit, z contiene data di piano, data d'asta, identificativi uscente ed entrante, saldo precedente, importi delle due componenti, cassa e rivalutazione. x contiene 26 indicatori. st comprende calma, stallo, accelerazione, validità, costo stimato, differenziale a cinque sedute e le due componenti di calma. rami ha forma (episodi, 3, 11) con quote 100%, 0% e 50%, dal saldo comune al decimo successivo. y riporta per ciascuna coppia di alternative i differenziali contro il cambio intero, prima netti, poi con la penalità R e infine con quella di P o D.
- azioni affianca a z la quota, le prime sei colonne di st, le sei previsioni e le ultime due colonne di st. limiti conserva l'origine, la seduta, lo strumento, le quote iniziali, l'obiettivo e il limite originari, le quote di vigilia, il piano odierno e l'obiettivo modulato. Gli eseguiti dipendono anche da stop, disponibilità e limiti di mercato.
- [risultati](risultati/) riporta le prove originali e D, [contrasto](contrasto/) contiene I. Per i CSV di eventi, distanti pari a uno restringe il campione a osservazioni separate. Le alternative a dieci aperture cambiano la scelta iniziale e riprendono il piano ordinario. La [propagazione](PROPAGAZIONE.md) riprende invece la politica reattiva fino alla fine. Le simulazioni degli eventi si sovrappongono.
- Il rendimento di un insieme di mesi è il prodotto dei fattori meno uno. Gli ordinari e i forti sono definiti a posteriori su H locale. Gli esiti con omissioni escludono gli stessi mesi per entrambe le regole, ordinati per differenziale logaritmico. L'attribuzione sostituisce i fattori di Z con quelli della variante da sinistra a destra, distinguendo proventi e posizioni, prezzo di esecuzione rispetto all'apertura e commissioni. I contributi dipendono dall'ordine.
- I nove criteri chiedono 21 sedute in meno nel triennio, due punti in più negli ordinari brevi, calo e rendimento triennali almeno pari a Z, conservazione del fattore composto e del numero di mesi forti, stallo, calo massimo e CAGR non peggiori sullo storico. I dieci storici chiedono miglioramento di entrambi gli ordinari, conservazione dei due indicatori dei forti, del CAGR e del calo massimo, stallo pre-2024 e pausa massima non superiori e costi normalizzati inferiori nelle due finestre. I costi normalizzati sommano i rapporti mensili fra spesa e saldo di inizio mese.
- Ricampionamento appaiato di blocchi circolari di 3, 6 e 12 mesi, 12.000 estrazioni, seme 20261212. Bande simultanee al 95% su 96 confronti per finestra e scenario, con otto varianti, tre aree, catalogo e media delle metà, due riferimenti. Sotto 24 mesi i confronti sono descrittivi. D e I sono esclusi dalla famiglia originaria. Le 90 metà sono prove di sensibilità correlate. Nessuna indipendenza dal ciclo di ricerca precedente.
