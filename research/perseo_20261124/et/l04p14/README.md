# L04P14 · Quanto aggiunge la forza relativa del cluster?

24 dicembre 2026 · Perseo ETF · [Piano preregistrato](https://github.com/AM1975MA/Test/blob/3a37250e8cca57c448a3371a0a93b7c6c1c3fdb7/research/perseo_20261124/et/l04p14/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/blob/e9ca7cb1d45ec1f6a181bdb2f7b1e249cbe803e2/research/perseo_20261124/et/l04p14/locked.sha256)

**Mantenere invariato L04.** Su TR il segnale più interessante riguarda il mercato a due sedute. Aggiungere una previsione distinta della forza del cluster peggiora la probabilità del segno a due sedute in tutte e tre le aree. A cinque sedute la somma migliora sul modello diretto, ma su TR basta sostituire la previsione relativa con la sua media storica per ottenere un risultato migliore. Nessuno dei cinque orizzonti supera i criteri del piano.

## 1. Il mercato è prevedibile?

Il mercato è un indice interno a ogni catalogo, con lo stesso peso per ciascuna famiglia di ETF correlati. Ogni settimana produce una sola osservazione per area. La forza relativa è il rendimento logaritmico del gruppo meno quello del mercato. Un gruppo che guadagna l'1% quando il mercato guadagna il 2% sale in assoluto e perde terreno in termini relativi.

| Due sedute | BA mercato | BA relativa | BA diretta del gruppo | BA somma | Δ Brier della somma |
|:---|---:|---:|---:|---:|---:|
| TR | 59,26% | 52,19% | 54,83% | 54,36% | −0,001570 |
| USA | 46,06% | 51,39% | 50,55% | 49,26% | −0,003293 |
| EU | 54,07% | 52,54% | 53,65% | 54,04% | −0,001682 |

BA indica la media tra la quota di rialzi riconosciuti e quella di ribassi riconosciuti, con soglia 0,50. Le prime due colonne misurano obiettivi diversi. Le ultime due BA si riferiscono allo stesso segno assoluto del gruppo. Il Brier misura l'errore quadratico delle probabilità, più basso è meglio. Δ è l'errore del diretto meno quello della somma. Un valore positivo favorisce la separazione.

**Mercato TR a due sedute.** Su 147 settimane mature riconosce 42 rialzi su 81 e 44 ribassi su 66. Brier 0,24150 contro 0,25456 della media storica dei rendimenti convertita in probabilità. Guadagno +0,013057, con bande al 99% da +0,001681 a +0,025532 a tre mesi e da +0,004748 a +0,022310 a sei. Il vantaggio resta positivo escludendo un anno per volta. In EU è +0,009080 con bande che includono zero, negli USA −0,003281.

Due verifiche ridimensionano il risultato. Escludendo dall'indice tutti i gruppi candidati, la BA del mercato TR scende al 53,86% e il guadagno +0,008416 ha entrambe le bande a cavallo dello zero. Nel controllo aggiunto dopo il piano, contro la frequenza storica dei rialzi il vantaggio è +0,007506 e contro la probabilità fissa del 50% è +0,008499. Entrambe le bande a tre mesi includono zero. Il segnale merita una verifica su nuove date.

## 2. Il modello identifica i gruppi più forti?

**A due sedute la graduatoria mostra un indizio debole.** Sul TR la correlazione media di Spearman tra forza prevista e realizzata è +0,044 contro −0,059 del momentum relativo a 20 sedute. La banda al 99% a sei mesi del modello va da −0,011 a +0,102. Il divario medio fra il quinto superiore e quello inferiore è +0,260 punti percentuali di rendimento logaritmico lordo. La banda a tre mesi include zero, da −0,032 a +0,564 punti. USA ed EU hanno correlazioni medie di +0,034 e +0,037. La graduatoria confronta solo gruppi con esito disponibile e non simula un portafoglio.

Su TR il Brier del segno relativo è peggiore del riferimento storico a tutte le scadenze. A due sedute la previsione relativa porta la BA del segno assoluto dal 54,83% con il solo mercato dinamico al 54,36%. Il richiamo dei rialzi passa dal 36,53% al 41,38%, quello dei ribassi dal 73,14% al 67,35%. Su 984 casi di perdita assoluta con sovraperformance relativa, la somma riconosce il ribasso nel 67,04% ponderato contro il 72,97% del diretto. Su 1.254 rialzi sotto il mercato riconosce il 42,22% contro il 39,39%.

## 3. La somma batte la previsione diretta?

| Sedute TR | Esiti validi | BA diretta | BA somma | Δ Brier | Banda 99% a 6 mesi |
|---:|---:|---:|---:|---:|:---|
| 1 | 9.461 | 49,24% | 49,11% | −0,000143 | −0,000569 … +0,000196 |
| 2 | 9.127 | 54,83% | 54,36% | −0,001570 | −0,003547 … +0,000449 |
| 5 | 8.485 | 51,74% | 52,50% | +0,000882 | −0,000562 … +0,002419 |
| 10 | 7.672 | 49,09% | 49,99% | +0,000815 | −0,000306 … +0,002013 |
| 20 | 6.557 | 50,35% | 50,36% | +0,000514 | −0,001871 … +0,003028 |

Tutte le bande TR del confronto principale includono zero con entrambi i blocchi temporali. A cinque sedute il guadagno è positivo anche negli USA (+0,000233) e in EU (+0,000040). Su TR il modello con il solo mercato dinamico ottiene BA 52,97% e Brier 0,247662, migliore dello 0,248556 della somma. Anche il classificatore diretto ottiene un Brier leggermente migliore, 0,248480.

**A venti sedute il costo sono i falsi allarmi.** Su 2.564 ribassi TR, la somma ne riconosce 420 contro 326 del diretto. I falsi allarmi salgono da 497 a 651. Sono 94 ribassi in più a fronte di 154 falsi allarmi aggiuntivi. Il richiamo ponderato dei ribassi passa dal 15,63% al 19,75% mentre quello dei rialzi scende dall'85,07% all'80,97%. La BA rimane vicina al 50%. Il classificatore diretto sul segno ha Brier 0,238489 ma segnala solo cinque ribassi, due corretti.

### Sensibilità alle rose storiche

| Sedute | Δ Brier USA | Δ Brier EU | Positivi TR | Positivi USA | Positivi EU |
|---:|---:|---:|---:|---:|---:|
| 1 | −0,000134 | −0,001986 | 0/90 | 0/90 | 0/90 |
| 2 | −0,003293 | −0,001682 | 0/90 | 0/90 | 0/90 |
| 5 | +0,000233 | +0,000040 | 90/90 | 82/90 | 82/90 |
| 10 | −0,000827 | −0,000347 | 90/90 | 0/90 | 0/90 |
| 20 | −0,000443 | +0,000147 | 90/90 | 0/90 | 70/90 |

I Δ si riferiscono al catalogo. I conteggi misurano quante rose P10 favoriscono la somma sul diretto, riponderando ciascun gruppo per la frazione di linee presenti all'ultimo rinnovo noto. Previsioni ed esiti restano quelli del catalogo. Le rose si sovrappongono, quindi 90 risultati concordi possono dipendere dalle stesse settimane.

## Metodo e limiti

- Pannelli EQ17, origini esterne settimanali dal 5 gennaio 2024 al 30 ottobre 2026, 34 rinnovi mensili e 148 origini per area. 9.672 gruppi-settimana TR, 712 USA e 1.359 EU prima degli scarti. Nessun leader richiesto. Il campione differisce da P13. Le famiglie sono statistiche e non certificano la coincidenza dei sottostanti.
- Cluster a legame completo sui 126 rendimenti giornalieri precedenti il mese, almeno 110 disponibili. Soglie 0,80 e 0,995 per gruppi e famiglie. Si richiedono 30 rendimenti recenti disponibili e almeno quattro famiglie per gruppo. Il mercato esterno esclude i candidati prima del filtro settimanale. Per ciascuna linea, log del rapporto fra chiusura a H e apertura successiva. Pesi uguali per famiglia, suddivisi entro la famiglia. Indice con almeno 80% del peso osservato e pesi rinormalizzati. Il gruppo richiede prezzi e volumi validi per tutte le linee. Gli scarti possono favorire i titoli liquidi, soprattutto a 20 sedute.
- Ridge espansivo dal 2020, TR da marzo. Ogni mese dal 2022 si producono previsioni interne per quattro penalità. Dal 2024 ciascun modello sceglie la penalità con errore interno minimo. Per addestramento, taratura e validazione si usano solo esiti conclusi prima della prima origine del mese. Le previsioni di ogni settimana impiegano dati disponibili alla chiusura. La calibrazione stima la probabilità di rialzo dalla distribuzione degli errori interni maturi, anche per la somma. Esiti nulli esclusi dalle metriche del segno. Il classificatore stima direttamente la probabilità con Ridge limitato a [0, 1].
- Il modello M usa rendimenti a 1, 5, 10 e 20 sedute, volatilità e quota di linee in rialzo a 5 e 20 con pesi per famiglia. R usa differenze rispetto a M, volatilità dello scarto, dispersione interna e numero di famiglie in log. D stima il rendimento assoluto con tutte le variabili. La somma S combina le due previsioni di rendimento. S in questi CSV indica solo la somma locale. Rimane distinto il riferimento storico S del progetto.
- Ogni settimana pesa allo stesso modo. Conteggi grezzi, richiami ponderati. Bootstrap circolare appaiato di 10.000 campioni a blocchi di tre e sei mesi. Livello 99% per i cinque orizzonti primari, senza correzione per tutte le ricerche precedenti. Il controllo per anno esclude le relative osservazioni dal punteggio. I modelli restano quelli storici.
- Audit locale sui limiti temporali di 6.960 combinazioni di rinnovo, modello, indice e orizzonte, compresa la fase interna. Ricalcolati 55.478 rendimenti validi dai prezzi e replicate 4.440 previsioni di mercato con una seconda implementazione Ridge. Nessuna revisione esterna o conferma su dati nuovi. Nessuna simulazione di costo, ordine o CAGR.

**Decisione.** Conservare il mercato TR a due sedute per una replica su date nuove, contro frequenza storica e indice esterno. Valutare la forza relativa come graduatoria separata solo se il vantaggio sul ranking regge alle due lunghezze di blocco. UNICA, S, F7 e ORIG invariati.

## Come replicare

Nell'archivio privato sono inclusi i file di lavoro p14, le previsioni congelate, le metriche e i controlli. I dati originali restano negli archivi privati Perseo_EQ17_dati.zip e Perseo_L04P10.zip. Estrarre pannelli nella cartella di lavoro e le tre maschere P10 in priv2. Posizionare il secondo archivio in input/ETF. Eseguire i comandi dalla cartella che contiene p14, con le versioni indicate in versions.txt.

```bash
sha256sum -c p14/input.sha256
sha256sum -c p14/prior.sha256
for area in TR USA EU
do
  python p14/build.py "$area"
  python p14/fit.py "$area"
done
sha256sum -c p14/locked.sha256
python p14/score.py
python p14/audit.py
python p14/summary.py
```

In metrics.csv e bands.csv, all indica il mercato completo ed ex quello esterno. M0 e R0 usano le medie storiche, onlyM e onlyR rendono dinamica la sola componente indicata. C classifica il segno. Le differenze di Brier sono primo modello meno secondo. In ranking.csv i valori sono per data, su almeno tre gruppi validi. I file baseline e baseline_bands contengono i controlli aggiuntivi. In gates.csv ogni colonna indica se il relativo requisito è soddisfatto.
