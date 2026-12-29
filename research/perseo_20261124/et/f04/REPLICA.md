# Ripetere i controlli di F04

Il fascicolo privato Perseo_F04.zip conserva esiti e strumenti. Per ricostruire gli ingressi servono anche gli archivi originari citati nelle singole procedure. Le copie di F03 e di F04 sono affiancate nel fascicolo. Le voci esterne come w21n sono nel ramo Test. Usare Linux, Python 3.12.16 con asserzioni attive, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++, bash, unzip e sha256sum. I controlli F02 richiedono anche LightGBM 4.6.0. Verificare prima gli archivi e le sorgenti. Usare copie isolate per il codice storico, i moduli compilati e i pickle.

## Controlli possibili dal solo fascicolo

Dalla radice estratta, indicata di seguito con Z, si verificano l'integrità dei file, i 219 esiti della catena W, il registro, i totali dei conti e le prove sintetiche sulle ricevute. La verifica delle impronte confronta i byte con i riferimenti conservati. La provenienza temporale resta da dimostrare. Il registro viene rigenerato in una copia di lavoro perché registro.py riscrive copertura.csv accanto al proprio sorgente.

```bash
set -euo pipefail
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
Z=$PWD
P="$Z/f04"
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f04/privati.sha256
(cd tmp04/r
 for i in 10 11 12 13 14 15
 do
   sha256sum --quiet -c "W$i/esiti.sha256"
 done)
(cd tmp04/prova32 && sha256sum --quiet -c ../check32.sha256)
(cd tmp04/prova35 && sha256sum --quiet -c W35/stime_originali.sha256)
T=$(mktemp -d)
cp -r f03 f04 "$T/"
python3 -B "$T/f04/registro.py" audit/out/registro.csv tmp04/nomi.json "$T/registro.csv"
cmp tmp04/registro_685.csv "$T/registro.csv"
python3 -B "$T/f04/sintesi.py" tmp04 "$T/f04"
for n in copertura sintesi controlli impatto
do
  cmp "$P/$n.csv" "$T/f04/$n.csv"
done
python3 -B "$P/revisione/ricevute.py"
```

Per esaminare i conti aprire tmp04/base ed esiti per il calendario archiviato a una seduta, tmp04/conti per due, tmp04/rev1 e tmp04/rev2 per il calendario esteso. Ogni cartella esiti contiene ordini, saldi e riepiloghi. Nelle matrici TR_nav.npz e TR_ordini.npz si può leggere FULL_cap_rit_prenotata_H, sostituendo BP o ETF a H per i confronti. La chiave days della prima matrice contiene le date. Il codice cap_rit indica lo scenario centrale, vol1 lo stress. Le tabelle in revisione riguardano il calendario originario. Le cartelle esteso1 ed esteso2 presentano la variante. I controlli indipendenti della variante sono in tmp04/vcal.

Per rifare il rapporto in una copia estratta creare la cartella consegna04 e usare python3 tmp04/rapporto.py con ReportLab, PyMuPDF e i caratteri Lato indicati in testa allo script. Il PDF dipende anche dalle informazioni di creazione. Il file pacchetto.py documenta la selezione dalla postazione di lavoro originaria.

## Ricostruzione dalle fonti

Seguire la [procedura F03](../f03/REPLICA.md) fino a ottenere R, radice dei conti, e D, directory del calcolo dati con W19, W23, D2 e inputs, di norma R/origine. N è la radice con W21N e W17 del collaudo originario. A contiene gli archivi privati ETF. DON contiene la cartella ETF dei donatori W09 nelle posizioni relative a private del manifesto W09/fonti.sha256. Usare percorsi assoluti. Per le rigenerazioni scegliere cartelle vuote, senza sovrascrivere gli archivi estratti.

1. Per i due ingressi alternativi seguire [Versioni](versioni/README.md). Il fascicolo conserva le quattro copie, intere e troncate, in nuovi. Per le verifiche di provenienza seguire [Tempi](tempi/README.md). Il file ricalibrato atteso è privato/piani_ricalibrati.csv. La seconda esecuzione dei controlli temporali ha riprodotto le 33 tabelle generate e l'impronta di questo file.
2. Per [W10–W15](catena.sh) includere anche ET184–188, W06, W09 e le dipendenze del manifesto W09. La procedura sposta le uscite originali in attesi e confronta quelle prodotte dai programmi. Per W13 verifica i sostituti registrati esplicitamente. Per [i conti](conti.sh) la procedura ricalcola D, NO_CLUSTER e S11, usa le distanze conservate, varia il ritardo, controlla ordini e bande e confronta i tre riepiloghi. Questi due script riuniscono i passaggi provati per sezioni.

```bash
T=$(mktemp -d)
mkdir -p "$T/inputs" "$T/r" "$T/conti"
ln -s "$A" "$T/inputs/ETF"
(cd "$T/r" && bash "$P/catena.sh" "$R" "$Z/nuovi" "$DON" "$D")
(cd "$T/conti" && bash "$P/conti.sh" "$R" "$D" "$Z/privato/piani_ricalibrati.csv" "$N")
```

3. Per W32 e W35 creare una copia di calcolo con D2, W10, rebuild e conto_TR da R. Estrarre dal pacchetto W31 i file seg_*, test_* e b_* in W31/privato. Creare W32/privato con soli collegamenti ai seg_* di W31, e W35/privato vuota. Copiare nelle rispettive posizioni W32/previsioni.py da tmp04/prova32 e W35/stima35.py da tmp04/prova35. Eseguire JOBS=3 python3 W32/previsioni.py e poi JOBS=3 python3 W35/stima35.py. Verificare i manifesti usati sopra e confrontare anche W35/fit.csv. Le impronte individuali sono in [ripetuti.csv](provenienza/ripetuti.csv). Per usare riscontri.py occorre ripristinare anche una seconda copia delle sei stime W10 in tmp04/ridge/W10, oltre agli esiti e ai manifesti in tmp04/r, prova32 e prova35. I suoi argomenti sono tmp04, cartella di uscita e A.
4. Per F02 ricreare la cartella SOLO_R indicata nella [verifica degli spareggi](../f03/ranking/README.md). F02 è lo ZIP originale e OUT una nuova directory assoluta. Eseguire i comandi seguenti.

```bash
export PYTHONPATH="$Z/f03/ranking"
C="$R/D2/inputs/Perseo_F29/frozen/corrette"
python3 "$P/regola/precedenza.py" "$F02" "$C" "$OUT" "$SOLO_R"
python3 "$P/regola/conti.py" "$F02" "$C" "$OUT" "$R"
python3 "$P/regola/conti.py" "$F02" "$C" "$OUT" "$R" --prenota
```

5. Per le lacune storiche usare [Origini](origini/README.md). Per le metriche W17, W20, W23, W26, W28 e W29 eseguire riconti.py con A, cartella contenente Perseo_W26.zip e il PDF separato, e cartella di uscita. Serve PyMuPDF. Per manifesti.py predisporre sotto un'unica radice audit/out/impronte_locali.csv, tutti gli ZIP, priv04/ETF/Perseo_W26.zip e gli alberi rigenerati tmp04/r e tmp04/prova35, con i due ingressi di W13. Passare radice e nome del CSV di uscita. I soli nomi degli ZIP nel registro aiutano la ricerca e non certificano la corrispondenza.
6. Per W21-N seguire [il verbale di verifica](revisione/LEGGIMI.md). Eventuali dati prospettici vanno depositati separatamente. Conservare orari, ricevute e versioni originarie senza retrodatazione.
