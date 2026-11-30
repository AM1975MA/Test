# Perseo U62

Il [rapporto](RAPPORTO_PERSEO_U62.md) presenta il ranking mensile, l'attribuzione di portafoglio e la prova della permanenza entro i primi quattro. Il [protocollo](PROTOCOLLO.md) precede il calcolo del candidato. Il confronto della composizione delle repliche europee è diagnostico e successivo alla lettura dei rendimenti. Il checkpoint U61 è 878897b2170d46ce6c43006116216d846f812d67.

## Riproduzione

Occorrono Python con NumPy e pandas, una copia di questo repository con U56, U59, U60 e U61, e gli nove archivi elencati in [INPUT_SHA256.txt](INPUT_SHA256.txt). Per gli archivi OLC100 e U44 sono ammesse sottocartelle. Gli archivi U19 e U31 forniscono gli stessi pannelli e il raccordo utilizzati nella serie di studi. I file di origine sono necessari anche per una riproduzione offline. Gli output della review sono autonomamente leggibili e il controllo delle tabelle usa solo i checkpoint Git.

In una directory di lavoro agire come segue, con percorsi assoluti al checkout e agli archivi.

```bash
export PERSEO_REPO=/percorso/Test
export PERSEO_INPUT=/percorso/archivi
mkdir -p review_src
python - <<'PY'
import os, shutil
from pathlib import Path
from zipfile import ZipFile

inputs = Path(os.environ["PERSEO_INPUT"])
root = Path("review_src")
groups = [
    ("PERSEO_U19_DATI_COMPLETI.zip", ["TR1846_OHLCV.npz", "TR1846_CLASSIFICATION.csv"]),
    ("PERSEO_U19_CODICE_RISULTATI.zip", ["USA149_ORIGINAL_STATE.npz", "EU165_ORIGINAL_STATE.npz"]),
    ("PERSEO_U31_VERIFICA_U30_POST_LUGLIO_20261126.zip", ["forward.py"]),
]
for archive, files in groups:
    path, = inputs.rglob(archive)
    with ZipFile(path) as bundle:
        for name in files:
            member, = (key for key in bundle.namelist() if key.endswith("/" + name))
            target = root / ("perseo_u31" if name == "forward.py" else "u19_raw/data") / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(member) as source, target.open("wb") as output:
                shutil.copyfileobj(source, output)
PY
python "$PERSEO_REPO/research/perseo_20261124/u62/review62.py" --inputs "$PERSEO_INPUT"
python "$PERSEO_REPO/research/perseo_20261124/u62/scelta_locale.py" --inputs "$PERSEO_INPUT"
python "$PERSEO_REPO/research/perseo_20261124/u62/verify62.py"
```

## Dizionario dei risultati

| File | Contenuto |
|---|---|
| MESI.csv | 82 decisioni per paniere con due convenzioni di esecuzione. Nomi A/B e log-rendimenti lordi decimali della coppia riequilibrata alla partenza del ciclo. Un prezzo mancante rende indisponibile l'esito che lo richiede. |
| SINTESI_RANKING.csv | Media per mese, mediana, intervalli percentile su 5.000 ricampionamenti circolari a blocchi di sei mesi, prove di omissione e mesi di disaccordo. Incertezza descrittiva per singolo mercato, non corretta per tutti i test antecedenti. |
| MESI_COMUNI.csv, TITOLARI_STORICI.csv | Verifica sulle stesse mensilità e confronto con le identità dei titolari U44 effettivi quando presenti entrambi. |
| LIVELLI_U44.csv, U44_E_BENCHMARK.csv | Scenari originali U60 e dati annuali, in valuta locale. USA usa SPY. Europa e TR usano SXR8.DE e IE00B5BMR087. Le annualità marginali sono parziali. Le lievi differenze tra CAGR ricalcolato e archiviato sotto il centesimo di punto derivano dalla convenzione di anno. |
| CONFRONTO_LUGLIO.csv, ATTRIBUZIONE_REPLICA.csv | Quattro cicli a data comune e ultima osservazione disponibile per il conto U44. Nella scomposizione EU/TR, membership è la differenza fra i log-rendimenti dei componenti U44 equiponderati e della coppia nativa. Portfolio è il residuo dovuto all'implementazione completa, compresi pesi, rischio, timing, capitale già investito, costi e interazioni. I due contributi sono additivi in unità logaritmiche. |
| CONTI_OMBRA.csv, NAV_OMBRA.csv.gz | Trentasei conti mensili eseguiti su aperture osservate, 36 storie divise a luglio senza reset e al lordo della liquidazione finale. Costi percentuali per lato più un'unità monetaria per ordine, con scenario interamente gratuito a zero pb. Colonne pre e post prima e dopo gli ordini del giorno. La data di fine è valorizzata immediatamente prima dei nuovi ordini. Per il CAGR si usa 365,25 giorni. |
| SCELTA_LOCALE_MESI.csv, SINTESI_SCELTA_LOCALE.csv | Scelte e fonti di addestramento del [controllo supplementare](PROTOCOLLO_SCELTA_LOCALE.md). I due titolari di inizio mese vengono congelati per la misura della scelta anche quando il conto completo prevede una tenuta temporanea. |
| QA.json, VERIFICA.json | Parità dei rendimenti nativi con U61, controllo sui prefissi di ogni graduatoria, controllo indipendente dei target, delle curve e della scomposizione. |

I pesi del confronto lordo sono uguali soltanto a inizio ciclo. NAV e benchmark sono valutati alle aperture. L'intervallo di ritardo è una seduta del calendario locale. I prezzi su TR provengono da Xetra, la disponibilità a catalogo non certifica spread o liquidità effettivamente accessibili al singolo investitore. U62 usa i ranking nativi archiviati, comprese le graduatorie europee rigenerate in U55 e U59. U44 europeo e TR possono usare proiezioni dal mercato USA e ripieghi. Le verifiche temporali riguardano le nuove decisioni, non costituiscono una certificazione della composizione storica degli universi o di ogni fit antecedente.
