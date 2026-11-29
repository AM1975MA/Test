# Perseo U54 · Attendere prima di rientrare sullo stesso ETF

29 novembre 2026

**U44 locale resta il riferimento di ricerca.** Nessuna delle tre attese migliora contemporaneamente CAGR e MaxDD in alcuna delle dodici combinazioni di paniere e scenario. La conferma del rimbalzo guadagna 2,40 punti di CAGR negli USA nell'esecuzione ordinaria, con MaxDD più profondo di 0,73 punti. Con una seduta di ritardo il vantaggio di CAGR diventa −1,56 punti. Nello stress combinato perde 5,13 punti di CAGR e 5,19 punti di MaxDD.

## Conto con attese dopo lo stop

Lo studio congela i target U44. Dopo uno stop, rinvia il riacquisto del medesimo ETF e lascia in liquidità la quota inizialmente destinata all'ordine. Alla nuova apertura l'ordine usa il peso previsto dal motore. L'attesa adattiva dura da una a tre sedute e può rientrare prima della scadenza quando l'ETF sale e batte il riferimento di mercato nell'ultima variazione giornaliera osservabile. Il cambio di piano mensile interrompe l'attesa. Il [protocollo](PROTOCOLLO.md) è stato fissato prima di eseguire i replay.

| Paniere | U44 CAGR / MaxDD | Attesa 1 · Δ CAGR / Δ MaxDD | Attesa 3 · Δ CAGR / Δ MaxDD | Conferma · Δ CAGR / Δ MaxDD |
|---|---:|---:|---:|---:|
| USA149 | 47,16% / −22,35% | +0,99 / −2,22 pp | −2,87 / −2,04 pp | +2,40 / −0,73 pp |
| Europa165 | 26,52% / −25,64% | +0,30 / −2,27 pp | −1,33 / +0,88 pp | −1,06 / −0,96 pp |
| Trade Republic1846 | 28,71% / −26,95% | −1,39 / +0,10 pp | −4,69 / +0,73 pp | −1,83 / +0,88 pp |

Conti dal 2 gennaio 2020 all'apertura del 1º luglio 2026. Lo scenario ordinario usa 15 punti base per lato e un'unità monetaria per ordine. Un delta positivo di MaxDD indica una perdita dal picco meno profonda. Gli altri scenari applicano 30 pb, una seduta di ritardo oppure 30 pb, una seduta di ritardo, 100 pb aggiuntivi sugli stop e una seduta di ritardo informativo.

- **USA.** Con la conferma il CAGR sale da 47,16% a 49,56% nei costi ordinari e da 40,33% a 43,05% a 30 pb. Il drawdown peggiora in tutti e quattro gli scenari. L'intervallo simultaneo al 95% sul vantaggio logaritmico annualizzato ordinario è da −6,39 a +9,63 pp. Azzerando i differenziali dei tre mesi più favorevoli il Δ CAGR ordinario scende a −2,87 pp.
- **Europa.** Tre sedute di attesa riducono il drawdown di 0,88–3,69 pp nei quattro scenari e cedono 0,66–2,02 pp di CAGR. Il rientro U53 su un ETF simile aveva migliorato entrambe le metriche sul conto europeo. U53 e U54 hanno criteri di ammissibilità diversi e costituiscono due confronti con U44.
- **Trade Republic.** Tutte le attese perdono CAGR in tutti gli scenari. La conferma guadagna 0,55–1,01 pp di MaxDD e cede 1,07–1,83 pp di CAGR.

Tutti i 36 intervalli simultanei del conto comprendono zero. In tutti i 36 confronti il Δ CAGR è negativo dopo avere azzerato i tre differenziali mensili positivi più grandi. L'azzeramento è una diagnostica sulle curve prodotte, senza rieseguire gli ordini.

## Esito a parità di conto prima dell'ordine

Differenze medie a 21 sedute in pp di log-patrimonio, con esecuzione ordinaria e gli stessi costi. Ogni replay parte dallo stato U44 e applica un solo rinvio.

| Paniere | Rientri | Attesa 1 | Attesa 3 | Conferma | Conferma senza i tre episodi migliori |
|---|---:|---:|---:|---:|---:|
| USA149 | 72 | +0,06 | −0,11 | +0,15 | −0,19 |
| Europa165 | 25 | +0,19 | +0,49 | +0,20 | −0,14 |
| Trade Republic1846 | 42 | −0,47 | −0,53 | −0,28 | −0,72 |

La conferma supera entrambe le attese fisse nella media USA. Il margine sul ritardo di una seduta è +0,09 pp e scende a −0,13 pp senza i tre episodi migliori di quel confronto. In Europa la conferma perde 0,29 pp rispetto all'attesa di tre sedute. In Trade Republic recupera parte della perdita dei ritardi fissi. Gli intervalli appaiati a blocchi comprendono zero. Gli orizzonti si sovrappongono e gli stop profondi rappresentano 10 dei 139 rientri. Su questi ultimi il campione è troppo piccolo per una decisione distinta.

Verificati 48 conti, 12 curve U44 identiche a U52, 139 stati appaiati e 556 traiettorie, inclusi i riferimenti isolati. Sono stati verificati 205 segnali perturbando la chiusura ancora indisponibile. L'errore contabile massimo è inferiore a 1,34 × 10⁻¹⁴ sul patrimonio normalizzato. Le quotazioni e lo storico di selezione sono gli stessi della campagna precedente. I costi sono simulati.

## Copertura dopo luglio e decisione

Il file `LOCAL_SCORES.csv.gz` del motore U44 termina al 30 giugno 2026 sia in Europa sia per Trade Republic. U43 documenta le quotazioni europee fino al 12 novembre sul catalogo originale e usa un ranking di ripiego della propria verifica su U38. La tabella di U31 riporta sette slot europei dopo luglio senza una replica USA qualificata, quindi il fallback può cambiare la traiettoria. Il controllo Trade Republic di U43 usa 29 candidabili OLC105. Per la prova esatta U53 servono i punteggi locali U19 rigenerati con la stessa pipeline e verificati su giugno, lo stato U44 e il flusso delle aperture e dei minimi osservati. I prezzi d'archivio successivi a luglio possono poi sostenere un replay fuori finestra di sviluppo. La verifica prospettica richiede eventi registrati prima che maturino gli esiti.

**Decisione.** Conservare il rientro U44 e lasciare il cambio di destinazione U53 in Europa come candidato prospettico. U54 chiude il confronto con le tre regole di ritardo provate. Il ramo U53 conserva la specifica del candidato europeo. [U53](../u53/RAPPORTO_PERSEO_U53.md) · [U43](https://chatgpt.com/library?file_id=libfile_fde3_f-0e94d4a55e5881919c88a20d55d1adb2_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Codice e riproduzione](README.md)
