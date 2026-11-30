# Perseo U60 · La regolarità del rialzo aiuta a scegliere A e B?

30 novembre 2026. **U44 resta il riferimento. La sola ipotesi che conserverei per una verifica su decisioni future è la scelta di B negli USA.** Il ranking USA migliora sullo storico. Nei cambi effettivamente proposti per A, invece, il rendimento medio del nuovo ETF è inferiore a quello del titolare. Il CAGR di A diventa positivo rispetto a U44 soltanto reintroducendo uscite in stop e rientri. In Europa e su Trade Republic i cambi proposti peggiorano il conto.

## Capacità predittiva all'interno del Top 10

Per ciascuna coppia simile per punteggio nativo, rendimento passato e volatilità, U60 preferisce il titolo con la maggiore frazione di sedute positive nelle 63 precedenti. Ogni ETF viene acquistato virtualmente alla stessa apertura con uguale capitale e tenuto fino all'apertura del ribilanciamento successivo. Il vantaggio incrementale è il rendimento logaritmico del titolo preferito da U60 meno quello preferito dalla graduatoria nativa. Vale zero quando le due scelte concordano. Si fa la media prima entro il mese, poi tra i mesi con confronti osservabili e una preferenza espressa. Il disegno, incluse le soglie, precede il calcolo. [Protocollo](PROTOCOLLO.md)

| Paniere | Confronti utili / mesi | Vittorie U60 / native¹ | Vantaggio sul nativo | Con una seduta di ritardo | Esclusi i 3 mesi migliori | IC simultaneo 95% |
|---|---:|---:|---:|---:|---:|---:|
| USA149 | 123 / 56 | 58,7% / 50,2% | **+47,5 pb** | +32,3 pb | +22,8 pb | −8,2 a +103,2 pb |
| EU165 | 135 / 42 | 47,2% / 48,9% | +5,5 pb | +16,7 pb | −24,5 pb | −60,9 a +71,9 pb |
| TR1846 | 180 / 41 | 42,5% / 52,8% | −30,7 pb | −18,6 pb | −41,0 pb | −74,8 a +13,4 pb |

¹ Quota media mensile di confronti in cui il titolo preferito batte l'altro. A parità di rendimento osservato si attribuisce metà vittoria. I punti base misurano log-rendimento per mese coperto e non sono annualizzati. Le 78 decisioni mensili vanno da gennaio 2020 a giugno 2026. I confronti condividono date e titoli. Gli intervalli usano 8.000 ricampionamenti sincronizzati dei mesi in blocchi circolari di sei e coprono insieme tre mercati e due ritardi. Tutti includono lo zero. In Europa cinque confronti nominali privi di parità di segnale mancavano di un'apertura osservata. Con il ritardo la copertura passa da 135 a 140, su TR da 180 a 177.

Nei soli disaccordi tra i due criteri il vantaggio medio mensile USA è +127,1 pb su 60 confronti distribuiti in 37 mesi. Nei mesi coperti, ritardando l'ordine e omettendo contemporaneamente i tre mesi migliori restano +6,2 pb di vantaggio sul nativo nella metrica primaria USA. [Misure per mercato](results/SINTESI_RANK.csv) · [Risultati mensili](results/RANK_MESE.csv) · [Intervalli](results/INTERVALLI_RANK.csv)

## Che cosa cambia sui titoli realmente scelti

A è la prima posizione U44, B la seconda. Si modifica una posizione alla volta. Il concorrente viene individuato per vicinanza al punteggio del titolare, prima di confrontare la regolarità. La seconda colonna misura il pronostico sul singolo ETF fino alla revisione successiva. Le ultime colonne usano l'intero conto continuo, costi nominali di 15 pb per lato più un'unità monetaria per ordine, e riportano punti percentuali annui di CAGR rispetto al controllo con lo stesso motore.

| Paniere e ruolo | Cambi vinti / eseguiti | Vantaggio lordo medio per cambio | Δ CAGR senza stop individuali | Δ CAGR completo |
|---|---:|---:|---:|---:|
| USA A | 1 / 4 | −0,17 pp log | −0,08 pp | **+0,30 pp** |
| USA B | 5 / 7 | **+1,15 pp log** | **+0,79 pp** | **+1,04 pp** |
| Europa A | 0 / 3 | −3,77 pp log | −1,09 pp | −1,11 pp |
| Europa B | 0 / 1 | −6,84 pp log | −0,64 pp | −0,64 pp |
| TR A | 0 cambi | — | 0,00 pp | 0,00 pp |
| TR B | 0 / 1 | −0,59 pp log | −0,06 pp | −0,06 pp |

**A USA.** I quattro cambi sono KRE→KBE, SOXX→SMH, XLK→VUG e IAU→GLD. Vince solo XLK→VUG a gennaio 2025, di +3,09 pp log sullo strumento. Nello stesso ciclo il vantaggio relativo del conto passa da +1,53 pp log senza stop a +4,39 pp con stop e rientri. Su tutto il periodo il CAGR completo sale dal 47,16% al 47,46%, con MaxDD −22,35% per entrambi. Azzerando i tre migliori differenziali mensili del conto, il vantaggio di CAGR passa da +0,30 a −0,73 pp.

**B USA.** Il CAGR passa dal 47,16% al 48,19% con drawdown arrotondato invariato a −22,35%. Il vantaggio è positivo in tutti i quattro scenari, da +0,98 a +1,15 pp. Azzerando i tre migliori mesi di conto restano +0,21 pp nominali. Escludendo invece i tre migliori singoli cambi, il vantaggio lordo medio sugli altri quattro è +0,14 pp log. Tre dei sette cambi hanno riguardato la coppia USO/USL e due la coppia SOXX/SMH. La frequenza di successo dipende quindi anche da esposizioni ripetute. [Esiti di ogni sostituzione](results/CAMBI_E_ESITI.csv) · [Attribuzione](results/ATTRIBUZIONE.csv) · [Robustezza del conto](results/ROBUSTEZZA_CONTO.csv)

## Quanto pesa ciascun livello negli USA

Dopo il cambio di segno su A si sono aggiunti due controlli diagnostici a costi zero. Tutte le colonne confrontano la proposta con il corrispondente U44 mantenendo la stessa sequenza dei segnali e dei pesi-obiettivo. Nell'ordine si riabilitano difesa del conto, costi, stop e rientri. Il rischio già incorporato nella proposta U44 rimane nel primo passaggio. Le differenze tra colonne dipendono dall'ordine della scomposizione e comprendono gli effetti sulle operazioni successive. [Disegno del controllo aggiuntivo](NOTA_ATTRIBUZIONE.md)

| Δ CAGR contro U44 | Target ai pesi U44, lordo | Con difesa macro, lordo | Con difesa e costi | Con stop e rientro |
|---|---:|---:|---:|---:|
| A | −0,076 pp | −0,078 pp | −0,078 pp | +0,299 pp |
| B | +0,934 pp | +0,886 pp | +0,793 pp | +1,036 pp |

L'interazione dovuta a stop e rientri vale +0,377 pp di differenza di CAGR su A e +0,243 pp su B. Per A cambia il segno. Per B rafforza un vantaggio già presente sui titoli. Il confronto riguarda la risposta dei livelli di portafoglio a queste sostituzioni. Una revisione generale degli stop di U44 richiederebbe un esperimento dedicato.

## Quattro cicli completi dopo giugno

Si è ripetuta la sola prova predittiva sulle aperture da luglio a ottobre 2026, con esito all'apertura mensile successiva, fino al 2 novembre. Le quotazioni provengono dagli archivi OLC100 e OLC108. Le graduatorie USA seguono OLC99/OLC100 e le locali U19 sono quelle rigenerate in U55 e U59.

| Paniere | Coppie con preferenza / mesi rappresentati | Vantaggio sul nativo | Con una seduta di ritardo |
|---|---:|---:|---:|
| USA | 0 / 0 | Non stimabile | Non stimabile |
| Europa | 9 / 3 | −14,1 pb | +16,2 pb |
| Trade Republic | 7 / 2 | −12,0 pb | −7,0 pb |

Negli USA una sola coppia superava i vincoli e i due ETF avevano la stessa regolarità. Il periodo non può confermare né smentire il risultato storico USA. È un'estensione retrospettiva già osservata durante altre ricerche. **Lascerei congelata soltanto B USA per un confronto prospettico con B U44**, annotando i due titoli alla decisione, il rendimento a pari capitale prima e dopo i costi e l'esito del conto con gli stessi pesi. La scelta di focalizzarsi su B USA deriva da questi risultati e necessita di conferma su dati successivi. U60 non giustifica la promozione o una modifica del motore operativo.

## Controlli

Il calcolo indipendente ha ricostruito 2.460 posizioni nelle rose, i confronti ammissibili e 1.104 osservazioni coppia–ritardo complessive sui due ritardi e tre mercati, inclusi pareggi ed esiti mancanti. I 63 conti includono i controlli di U44. Tutte le 19.800 valorizzazioni giornaliere del riferimento nei quattro scenari coincidono con U57. L'errore massimo di riconciliazione è inferiore a 1,4 × 10⁻¹⁴. Le revisioni seguono il calendario effettivo U44, compresi i tre mesi in cui la rotazione europea e TR cade alla seconda apertura locale. Le serie storiche USA provengono dallo stato verificato originario privo di maschera separata delle osservazioni. In Europa e su TR si usano le maschere archiviate. I cataloghi storici e le quotazioni Xetra usate come proxy TR conservano i limiti delle ricerche precedenti. [Verifiche](results/QA.json) · [Riproduzione](README.md)
