# ET119–121 · Prevedere i forti rialzi e localizzare le esclusioni

17 dicembre 2026 · [Perseo_ET119-121.pdf](https://chatgpt.com/library?file_id=libfile_fde3_f-9bbeafe58fbc8191a8b4fe5f940e8066_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Perseo_ET119-121_vincitori.csv](https://chatgpt.com/library?file_id=libfile_fde3_f-d77f5c82d3b881918999e9118241ac56_549d1bce98388191a0aeb13709c4eff9&account_id=personal)

[Scheda](https://github.com/AM1975MA/Test/blob/3736a24c950acaea25dd181df4a50bbaea551ccb/docs/perseo/esperimenti/2026-12-17_ET119-121_v1.md) · [Previsioni](https://github.com/AM1975MA/Test/commit/7a2d4568ddc76fa58c3157ba1c29c51a40d324d4) · [Misure](https://github.com/AM1975MA/Test/commit/0223f282c084a64f26ecc2626fba7410d45e8eaf) · [ET114–117](../et114/README.md) · [ET90](../et90/README.md)

**Verdetto per componente.** Il modello esteso individua grandi movimenti. Su TR migliora l'ordinamento dei rialzi rispetto a ORIG. Il margine sulla volatilità resta incerto. L'informazione sul segno non è dimostrata e i ribassi fra i primi nomi aumentano. Conservare il risultato locale sulla graduatoria e lasciare invariati UNICA, E14 e V01. Nessun test di CAGR candidato.

## ET119 · Dati e stima

Primi piani mensili gennaio 2022 – ottobre 2026. Catalogo U91, linee locali D2, 76 USA in USD, 159 EU e 1.848 TR in EUR. Include linee diverse della stessa famiglia e prodotti su materie prime. I cataloghi storici non sono certificati punto per punto per data di ammissione, rettifiche, cessazioni o investibilità. Gli esiti mancanti restano esclusi. La validità dei prezzi agli estremi non dimostra l'eseguibilità di un acquisto al prezzo di apertura.

| Paniere | Mesi con esito / 58 | Righe previste su 58 mesi | Esiti validi | Esiti con previsione | Forti senza previsione |
|---|---:|---:|---:|---:|---:|
| USA | 57 | 4.408 | 4.332 | 4.332 | 0 |
| EU | 58 | 8.265 | 8.641 | 8.255 | 29 |
| TR | 55 | 71.605 | 74.487 | 65.953 | 429 |

La differenza fra 120.814 coppie linea-mese teoriche e 84.278 stime include storie insufficienti e date precedenti alla presenza nel paniere osservabile. Copertura ET79 di almeno 20 rappresentanti e 80% validi. Manca il rinnovo di ottobre 2026 USA e TR. TR non supera la copertura di novembre e dicembre 2023. EU usa il ripiego su graduatoria archiviata in tre mesi. [Calendario](out/clock.csv) · [Copertura](out/coverage.csv).

Evento ET90. Rendimento semplice fra aperture di piani mensili con prezzi e volumi positivi, almeno 5 punti percentuali sopra la mediana dei rappresentanti P01 validi. Soglia negativa speculare. Uno stesso ETF può essere contato più volte. Dei 495 / 420 / 4.896 rialzi relativi, 417 / 341 / 4.422 salgono anche di almeno il 5% assoluto. Con mediana di tutte le linee diventano 490 / 388 / 4.788. Le etichette boolean false con valid=false non rappresentano esiti negativi e vanno escluse.

ET90 grezzo riprodotto esattamente sui 348 titolari. Lo stesso modello esteso e gli stessi riferimenti relativi dei rappresentanti si applicano alle altre linee. Due stadi, probabilità di movimento estremo per probabilità di segno positivo dato l'estremo. Stime locali dal 2020 con date di esito anteriori al trimestre. I dati di prezzo delle caratteristiche terminano alla seduta precedente, minimo 42 differenze valide su 63 e 14 su 21. Senza massimo annuale si applica il ripiego ET90. Sensibilità con ultima chiusura disponibile nella seduta precedente. Calibrazione aggiuntiva sul nuovo universo con rapporto fra frequenze osservate e stimate e attenuazione n/(n+12) su mesi maturi dal 2022. Nessuna calibrazione condizionata alla futura scelta come titolare.

## ET120 · Informazione predittiva a monte della selezione

Medie trasversali mensili a pari peso per mese. AUC calcolata sui soli mesi con entrambe le classi, rispettivamente 56, 53 e 55 per il rialzo. AUC del segno sui soli movimenti estremi, 55, 48 e 55 mesi. AP indica precisione media lungo la graduatoria. Il Brier confronta la probabilità con l'esito binario e migliora scendendo. [Risultati locali e dal 2024](out/scores.csv) · [Dati mensili](out/predictive_months.csv).

| Linee valutabili | AUC rialzo / volatilità | AUC segno | AP / frequenza | Brier modello / storico / sola volatilità |
|---|---:|---:|---:|---:|
| USA | 0,754 / 0,753 | 0,546 | 0,345 / 0,114 | 0,0954 / 0,1014 / 0,0955 |
| EU | 0,791 / 0,811 | 0,485 | 0,241 / 0,047 | 0,0440 / 0,0456 / 0,0440 |
| TR | 0,815 / 0,812 | 0,539 | 0,264 / 0,066 | 0,0592 / 0,0620 / 0,0593 |

Il controllo di graduatoria ordina per volatilità relativa a 63 sedute. Il controllo probabilistico usa entrambe le regressioni ET90 con sola volatilità. L'AUC del punteggio di rialzo per riconoscere ribassi è 0,805 / 0,779 / 0,841. L'AUC per +5% assoluto è 0,711 / 0,717 / 0,785. Dal 2024 la previsione del segno raggiunge 0,620 / 0,547 / 0,577, descrittiva. Nessun adattamento per mercato.

Sui 50 mesi informativi comuni delle linee il modello supera il caso e migliora il Brier rispetto alla frequenza storica. Nessun vantaggio simultaneo dimostrato sulla volatilità per AUC, Brier o precisione a dieci posti. Sui 49 mesi comuni dei rappresentanti il guadagno AUC rispetto a ORIG è +0,0446 USA, −0,0095 EU e +0,0730 TR. Solo TR ha intervallo interamente positivo [0,0171, 0,1290]. Per la precisione TR nei primi dieci +10,0 punti [−0,16, +20,16] e nei primi due +8,16 [−15,00, +31,32]. La stima fra gli estremi in 45 mesi comuni [controllo aggiuntivo](out/direction.csv) è compatibile con 0,50 in tutti i panieri.

[Intervalli](out/intervals.csv) simultanei al 95% con massimo standardizzato per famiglia, su 12.000 campioni di blocchi circolari sincronizzati, seme 20261212, 6 mesi informativi, sensibilità 3 e 12. Il calendario comune di ciascuna famiglia elimina i mesi con metriche indefinite. Le medie locali usano tutti i mesi disponibili per ciascuna metrica. Il riuso dello storico rende le prove esplorative.

## ET121 · Perdita di copertura e selezione

| Eventi forti | USA | EU | TR |
|---|---:|---:|---:|
| Catalogo osservabile | 495 | 420 | 4.896 |
| Mancano chiusura precedente o 100 differenze su 126 | 0 | 36 | 665 |
| Fuori ORIG ma altra linea della stessa famiglia presente, dopo requisito storico | 14 | 54 | 872 |
| Restanti assenze dalla lista dopo requisito storico | 21 | 20 | 48 |
| Rappresentanti ORIG | 460 | 310 | 3.311 |
| Fuori dai primi dieci fra i rappresentanti | 322 | 217 | 3.177 |
| Posizioni 6–10 | 63 | 29 | 61 |
| Posizioni 3–5 | 42 | 36 | 41 |
| Posizioni 1–2 | 33 | 28 | 32 |
| Coppia U109 | 35 | 27 | 35 |
| Coppia F7 | 35 | 27 | 36 |
| Peso UNICA positivo | 35 | 27 | 35 |
| Quantità positiva dopo la prima apertura di piano | 33 | 27 | 34 |

Lo stato di presenza P01 è osservato. I filtri preliminari sono una scomposizione diagnostica. Fra le restanti assenze, 21 / 20 / 20 riguardano linee con origine AGGIUNTO. Non attribuiamo automaticamente ogni assenza al veto di correlazione. Sui tre conti si osservano 481 / 365 / 3.917 famiglie-mese con almeno una linea forte. [Famiglie](out/families.csv) · [Fasce](out/rank_bands.csv) · [Stadi](out/stages.csv).

La coppia U109 può uscire dai primi due o dai primi dieci. Rispetto ai primi due perde 11 / 14 / 18 vincitori e ne recupera 13 / 13 / 21. F7 aggiunge un vincitore TR. Il peso ne elimina uno TR e l'esecuzione ne lascia fuori due USA e uno TR. Fra i primi dieci, UNICA conserva 26 / 26 / 14 vincitori, perde 112 / 67 / 120 e recupera 7 / 1 / 20 da fuori. I migliori assoluti del mese sono nei primi dieci ORIG 22 / 20 / 3 volte e nella posizione effettiva 10 / 4 / 0 volte. [Entrate e uscite](out/moves.csv) · [Riconciliazione](out/controls.csv).

**Limite di capienza, diagnosi a posteriori.** Due posti permettono al massimo 112 / 104 / 110 eventi forti dall'intero universo e 77 / 60 / 59 se si sceglie solo fra i primi dieci ORIG. Somma dei minimi mensili fra due e numero di vincitori nel gruppo, senza vincoli aggiuntivi. Fra i rappresentanti un'estrazione uniforme di dieci posti darebbe in media 64,8 / 30,3 / 39,6 forti a copertura completa degli esiti osservabili. [Capienza](out/capacity.csv).

| Primi 10, rialzi / ribassi | USA | EU | TR |
|---|---:|---:|---:|
| ORIG | 138 / 104 | 93 / 81 | 134 / 101 |
| Volatilità sui rappresentanti | 166 / 138 | 86 / 88 | 192 / 175 |
| ET90 sui rappresentanti | 172 / 131 | 105 / 83 | 200 / 172 |
| ET90 su tutte le linee | 170 / 133 | 102 / 86 | 200 / 174 |

Nei dieci rappresentanti ET90 recupera 74 / 44 / 157 forti da fuori e ne perde 40 / 32 / 91 rispetto a ORIG. Nei due rappresentanti ET90 trova 34 / 22 / 45 rialzi e 40 / 19 / 43 ribassi. [Confronti a posti fissi](out/top.csv). Le liste sono determinate prima degli esiti e non rimpiazzano i casi mancanti. La precisione usa i posti misurabili. Nessuna stima di profitto da queste liste.

## Replica e lettura

Da research/perseo_20261124/et sul ramo di ricerca. Per il ricalcolo ripristinare in inputs/ETF gli archivi privati Q e M5 con i nomi e le [impronte ET55](../et55/inputs.sha256). Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. ReportLab 4.4.10 con Inter 400Regular e 700Bold in INTER_DIR per il PDF.

```bash
bash et119/replica.sh
bash et119/replica.sh full
python3 et119/report.py et119/Perseo_ET119-121.pdf
```

[Elenco dei vincitori](out/vincitori.csv) separato da punto e virgola, decimale con virgola, probabilità in percentuale. Rango vuoto se escluso o non stimato. Famiglia numerata localmente al paniere. Per tutte le linee concatenare separatamente i file forecast_*.csv.gz e outcome_*.csv.gz per prefisso e unirli su market, date, ticker. Posizione zero indica assenza dalla graduatoria. Le previsioni con pari punteggio conservano l'ordine d'ingresso. Il CSV dei vincitori contiene solo casi positivi, non usarlo come campione di addestramento.

Secondo calcolo in cartella separata con le stesse dipendenze congelate. Impronte identiche per 30 file di previsioni e calendario e 25 uscite, incluse quattro diagnostiche successive. Verifiche interne contro scikit-learn, i 340 esiti ET99 misurabili dei titolari, e parità dei NAV e dei 1.518 eseguiti UNICA base rispetto a ET114. Nessuna validazione indipendente o su nuovi mesi.
