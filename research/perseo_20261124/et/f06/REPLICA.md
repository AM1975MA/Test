# Replica delle prove F06

Il fascicolo privato Perseo_F06.zip conserva codice, dati intermedi, ordini simulati e verifiche. La radice estratta contiene f06, run, work/W31/privato/distanze, tmp06, il PDF e CONTENUTI.sha256. I prezzi e le posizioni restano nella copia privata. Nessuna credenziale richiesta. I programmi non inviano ordini.

## Ripetere le correzioni dal solo fascicolo

Linux, Python 3.12.16, NumPy 2.3.5 e pandas 2.2.3. Mantenere attive le asserzioni. La prima esecuzione ripete 30 percorsi sui tre cataloghi interi a una seduta, a 82 e 34 mesi. La seconda ripete 1.920 percorsi H, comprendendo anche scenari, durate e gruppi. Le cinque politiche per queste repliche sono G, E, EJ, EK ed EX. Vengono confrontati i saldi e gli ordini per intero. I 1.920 sono un sottoinsieme dei 6.924 conti.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
Z=$PWD
P="$Z/f06"
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f06/privati.sha256
python3 -B f06/sintetici.py
python3 -B f06/strategia.py .
python3 -B f06/strategia.py . --tutto
D=$(mktemp -d)
python3 -B f06/analisi.py run "$D/aggregati"
diff -qr --exclude='*controprove.csv' f06/risultati "$D/aggregati"
python3 -B f06/verifica/totali.py f06/verifica
```

Per ricreare il PDF usare `mkdir -p consegna06` e `python3 -B tmp06/rapporto.py` con ReportLab, PyMuPDF e font Lato 400 e 700. Adattare eventualmente la directory dei font in una copia. Le date interne del PDF possono cambiare.

## Riprodurre il calcolo dagli archivi precedenti

Occorre anche l'ambiente di [F05](https://github.com/AM1975MA/Test/blob/b00ed830475866fdd208f74c12218728b552421f/research/perseo_20261124/et/f05/REPLICA.md). W è la radice completa dei conti di F03, con attribuzione.py, dati e moduli compilabili, in ambiente isolato e con sorgenti verificati. La directory work del solo fascicolo F06 contiene le distanze e serve per la replica rapida. J indica la radice estratta di Perseo_F05.zip. Definire W e J come percorsi assoluti. I segnali storici conservano le limitazioni di F04 e F05. Per gli ingressi principali consultare [fonti.sha256](fonti.sha256), con i prefissi tmp04 e tmp05 relativi a J. L'archivio F05 è identificato dall'impronta nell'elenco.

```bash
(cd "$J" && sha256sum --quiet -c CONTENUTI.sha256)
(cd "$W" && sed -n 's|  work/|  |p' "$J/f05/fonti.sha256" | sha256sum --quiet -c -)
R="$J/tmp05/run"
U="$D/run"
mkdir -p "$U" "$D/revisione" "$D/diagnosi"
cd "$W"
for m in TR USA EU
do
  python3 -B "$P/prepara.py" "$J/tmp04" "$U" "$m"
  for script in prova extra rischio riscontro
  do
    python3 -B "$P/$script.py" "$U" "$R" "$m"
  done
  for parte in test extra rischio
  do
    python3 -B "$P/verifica/verifica.py" "$W" "$U" "$R" "$D/revisione" "$m" "$parte"
    diff "$P/verifica/verifica_${m}_${parte}.csv" "$D/revisione/verifica_${m}_${parte}.csv"
  done
  diff "$P/risultati/${m}_controprove.csv" "$U/${m}_controprove.csv"
done
python3 -B "$P/diagnosi/scomponi.py" "$U" "$R" "$D/diagnosi"
diff -qr -x '*.py' -x '*.md' "$P/diagnosi" "$D/diagnosi"
python3 -B "$P/analisi.py" "$U" "$D/nuovo"
diff -qr --exclude='*controprove.csv' "$P/risultati" "$D/nuovo"
```

Differenze nelle versioni delle librerie o del compilatore possono influire sugli ultimi decimali. L'identità dei file non garantisce la disponibilità dei dati prima dell'apertura di mercato.

## Interpretazione

- I piani cronologici vengono ricostruiti dallo stesso insieme di segnali di F05. In run i nomi cominciano con l'area. Le righe di test, extra e rischio collegano tramite chiave le curve nav e i giornali ordini alle varianti F06, F06B e F06C. Il campo id dei movimenti usa gli indici globali, ix dei piani collega le colonne locali a quelli globali. I file eventi registrano i cataloghi interi. Per i dieci casi singoli TR vedere dettagli, isolati e singoli. I risultati numerati delle controprove si riferiscono agli stessi casi. Il controfattuale esclude il solo abbinamento giorno e titolo per gli acquisti. Non impedisce di riprovare l'indomani.
- In strategia.py la funzione simula_h usa dati del mercato locale e restituisce curva, movimenti, limiti e indicatori. Per le varianti con stop corretto usare E o EJ, EK, EX. motore_c.py distingue i nuovi acquisti dagli incrementi. Gestisce un prezzo di vigilia mancante rinviando il ribilanciamento e riprovando con dati validi. Questa difesa è verificata con dati artificiali. Non ha modificato gli esiti storici. Le versioni diagnostiche iniziali restano in motore.py.
- H combina le quattro proposte storiche dopo l'avvio comune. BP include anche nove proposte Ridge. In ponte, LIB usa le selezioni storiche W11. Nelle prove A e T cambiano i pesi a valle del piano. In lungo si parte a gennaio 2020, in breve e ponte a gennaio 2024. Valorizzazione finale all'apertura del 2 novembre 2026 senza liquidazione forzata. Ogni conto parte con 10.000 unità, EUR per TR ed EU e USD per USA. Niente imposte. Prove a calendario congelato, senza adattamento dei parametri né nuova stima di un modello sui rendimenti successivi.
- Una o due sedute di ritardo addizionale, quota investibile 95%, quote intere, limite per gli acquisti al 102% della chiusura precedente e cassa prima delle vendite. La prova centrale c usa tetto del 10% sia sulla mediana delle 20 sedute precedenti sia sul volume finale, 1 per movimento più 15 punti base per lato e 10 aggiuntivi sugli stop. Lo stress s usa 1%, 30 e 50 punti base. Il volume finale limita l'eseguito a consuntivo. Titoli sospesi e coda vendite possono lasciare posizioni aperte. Prezzi nominali e dividendi separati per TR, prezzi rettificati per USA ed EU.
- CAGR su giorni effettivi divisi per 365,2425. MaxDD dal massimo del saldo alle aperture. Il calo intragiornaliero può essere maggiore. Calmar pari al CAGR diviso per la profondità del massimo calo. Sortino a soglia zero su 252 sedute. Nel 2026 il rendimento è cumulato su dieci mesi. In confronti, delta è l'effetto sul catalogo completo e med la mediana delle differenze fra le 30 metà per area. Lo scarto positivo sul MaxDD indica un calo meno profondo.
- In mesi_log e differenze_log i valori sono punti logaritmici cumulati nelle rispettive finestre. Per le bande si annualizza la media dei log mensili moltiplicandola per dodici. Ricampionamento circolare di mesi appaiati per tutte le aree e varianti, 10.000 estrazioni, blocchi 6 con sensibilità 3 e 12. Il quantile al 95% del massimo scarto assoluto standardizzato agisce entro ciascuna famiglia per scenario e finestra. Le medie dei rendimenti logaritmici delle metà sono separate dalle mediane degli effetti. I casi a varianza nulla hanno intervallo non stimato. Le 90 metà si sovrappongono. La correzione non assorbe la selezione delle domande nello storico.
