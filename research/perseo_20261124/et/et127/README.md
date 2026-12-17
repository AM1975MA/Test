# Perseo ET127 · Il valore della rosa dipende da chi sceglie i due ETF

17 dicembre 2026 · [Protocollo](../../../../docs/perseo/esperimenti/2026-12-17_ET127_v1.md) · [Decisioni congelate](out/plans.csv) · [216 conti](out/all.csv) · [Interazioni](out/bands.csv) · [ET126](../et126/README.md)

**Verdetto sul componente.** Conservare ET90 come ipotesi per formare la rosa su Trade Republic. In Europa il suo contributo cambia segno con il selettore finale, in direzione opposta a TR. Nessun vantaggio sistematico del filtro negli USA. Le bande sulle interazioni includono lo zero. Le sei configurazioni di ogni confronto condividono la stessa storia e non sono sei conferme indipendenti.

**Verdetto sulla strategia.** Il primo orchestratore non supera il controllo economico. Il candidato prefissato presenta crescita inferiore e calo massimo peggiore di UNICA in tutti i panieri. Nessun cambiamento a UNICA, E14, V01 o alle raccolte.

## Il confronto che separa le due decisioni

La prima lettera costruisce la rosa di dieci. La seconda sceglie i due titoli. O usa la graduatoria ORIG, P la probabilità di forte rialzo ET90, V la volatilità, S il segno condizionato all’estremo. Le nove combinazioni sono le stesse di [ET121B](../et121b/README.md). OO e UNICA scelgono spesso coppie diverse e svolgono ruoli diversi nel test.

Si cambia solo la rosa da O a P, mantenendo lo stesso selettore, gli stessi criteri di peso e la stessa politica di stop. Gli intervalli sotto sono minimi e massimi osservati su tre ripartizioni e due politiche di stop, in punti di CAGR.

| Selettore finale | USA | EU | TR |
|---|---:|---:|---:|
| ORIG, PO meno OO | −16,45 … −9,51 | −3,30 … −1,53 | **+12,92 … +35,54** |
| ET90, PP meno OP | −8,04 … −3,96 | **+4,58 … +6,87** | **−24,93 … −7,13** |
| Segno, PS meno OS | −5,23 … +0,67 | +2,95 … +5,85 | +20,46 … +26,11 |

Per capire il merito del filtro serve il confronto con la stessa regola a valle. Per decidere se adottare l’intera strategia serve poi UNICA. Su TR, con minima varianza e stop nativi, passare da OO a PO porta il CAGR dal 28,27% al 41,19%. Passare da OP a PP lo porta dal 44,24% al 24,43%. L’interazione media è +203 punti base logaritmici mensili, con banda simultanea al 95% da −246 a +652. Il segno osservato potrebbe cambiare su un altro periodo.

## Dove passa il vantaggio locale

| PO, ordine USA / EU / TR | USA | EU | TR |
|---|---:|---:|---:|
| Coppie diverse da OO su 58 piani | 34 | 31 | 51 |
| Coppie diverse da UNICA su 58 | 53 | 55 | 57 |
| Saldo forti rialzi meno ribassi, 50 mesi a pesi uguali | +6,00 | +6,00 | +19,00 |
| Stesso saldo ponderato con minima varianza | −0,34 | +5,97 | +18,54 |
| Piani su 50 con un solo peso positivo a minima varianza | 5 | 12 | 24 |
| Presenze effettive all’apertura su posizioni richieste, 58 piani | 106/110 | 103/103 | 86/87 |

Saldo in punti percentuali di frequenza sulla quota destinata ai due ETF. Gli estremi sono scarti di almeno cinque punti dalla mediana dei rappresentanti. Il saldo non misura l’importo dei guadagni o delle perdite. I pesi effettivi dipendono anche dai limiti e dallo stato precedente. Si conservano tutti i mesi nei conti, anche quando mancano etichette per la prova locale. [Saldi](out/weighted.csv) · [Effetti del filtro](out/effects.csv)

## Conti completi e rischio

Il candidato principale è PO, minima varianza su 63 sedute e gestione nativa con stop rapidi e rientro SHOCK_DEPTH. Valori percentuali annualizzati per rendimento composto e volatilità. Il calo massimo è la perdita dal massimo precedente. La volatilità è quella dei rendimenti giornalieri moltiplicata per la radice di 252.

| Paniere | CAGR UNICA | CAGR candidato | Calo UNICA | Calo candidato | Volatilità UNICA | Volatilità candidato |
|---|---:|---:|---:|---:|---:|---:|
| USA | 50,30 | −3,85 | −24,84 | −45,24 | 25,57 | 26,76 |
| EU | 24,36 | 9,34 | −18,83 | −22,39 | 18,91 | 19,80 |
| TR | 43,69 | 41,19 | −26,31 | −41,36 | 25,85 | 37,14 |

Il confronto USA con UNICA è sfavorevole anche nelle bande simultanee per tutte le lunghezze dei blocchi. Le altre differenze economiche della famiglia primaria restano incerte. Dal 2024 il CAGR del candidato è 2,70% / 9,27% / 34,33% contro 67,57% / 28,08% / 65,43% di UNICA. Il sottoperiodo è parte dello storico già esaminato.

| Scarto di CAGR rispetto a UNICA nello stesso scenario, punti | USA | EU | TR |
|---|---:|---:|---:|
| Base | −54,15 | −15,02 | −2,49 |
| Costo doppio | −52,11 | −14,51 | −4,95 |
| Ritardo di una seduta | −52,87 | −9,24 | +3,44 |
| Costo e ritardo, più 10 pb sugli stop | −50,81 | −8,87 | +0,27 |

### Il caso TR

| Stessi due ETF proposti da PO | CAGR | Calo massimo | Volatilità | Investito medio | Stop | Costi mensili in pb |
|---|---:|---:|---:|---:|---:|---:|
| Pesi UNICA per posizione, stop nativi | 51,29% | −39,02% | 38,99% | 78,35% | 120 | 69,08 |
| Parità, stop nativi | 52,45% | −38,99% | 37,74% | 78,56% | 120 | 66,42 |
| Parità, stop rapidi disattivati | 77,73% | −36,95% | 46,20% | 95,91% | 0 | 40,16 |
| Minima varianza, stop nativi | 41,19% | −41,36% | 37,14% | 83,29% | 79 | 60,48 |
| Minima varianza, stop e LOCK1 | 37,19% | −37,24% | 37,42% | 84,78% | 90 | 62,20 |
| Minima varianza, stop rapidi disattivati | 59,70% | −35,33% | 42,56% | 96,10% | 0 | 42,61 |
| UNICA con i propri ETF | 43,69% | −26,31% | 25,85% | 92,64% | 37 | 44,79 |

Con pesi uguali e stop attivi il vantaggio rispetto a UNICA scompare togliendo i tre mesi più favorevoli alla differenza logaritmica. Con gli stop rapidi disattivati sopravvive contro UNICA, ma si inverte rispetto a VO con gli stessi pesi e stop. In questa variante anche la sola volatilità come filtro arriva al 71,47%. La frequenza e il rischio delle operazioni cambiano insieme. [Concentrazione temporale](out/tails.csv)

**Controllo aggiuntivo dopo l’analisi.** Per confrontare a pari volatilità realizzata ho ridotto proporzionalmente i rendimenti giornalieri netti della serie più volatile, lasciando la parte residua in liquidità a rendimento zero. Su TR il 77,73% diventa 41,64% contro 43,69% di UNICA. Il 52,45% diventa 35,55%. Questo calcolo usa la volatilità dell’intero campione, presuppone ripartizione giornaliera senza nuovi attriti e non è una strategia eseguibile. [Confronti a rischio equivalente](out/matched.csv)

## Costi e passaggio al rendimento composto

La media mensile aritmetica netta in TR è 381,96 pb per il candidato principale e 352,97 pb per UNICA. Le commissioni medie sono 60,48 e 44,79 pb. Aggiungendole ai rendimenti sulle stesse operazioni si ottengono 442,44 e 397,76 pb. Questa è una scomposizione contabile a quantità invariate. I percorsi senza costi potrebbero cambiare. Il vantaggio aritmetico residuo coesiste con uno scarto logaritmico negativo di 14,57 pb al mese. Perdite e guadagni si compongono in modo diverso nelle due serie.

## Come riprodurre il lavoro

[Registrazione](https://github.com/AM1975MA/Test/commit/be7daa40392c70a3364e8830a71a97427c5eeeb8) · [Congelamento](https://github.com/AM1975MA/Test/commit/46fdd641cbfa93ce4550731791ed9f99247363dc) · [Conti](https://github.com/AM1975MA/Test/commit/e6ce8dd48f01ca9ca815674ab49ee3024e06023c). Archivio storico Q corretto D2 e M5 nelle posizioni di [inputs.sha256](inputs.sha256), mantenuti privati. Usare le versioni di [ET126](../et126/environment.txt) dalla cartella research/perseo_20261124/et.

```bash
bash et127/replica.sh
python3 et127/diagnostics.py
sha256sum --quiet -c et127/diagnostics.sha256
python3 et127/report.py
```

Per conto si simulano 54 incroci tra nove coppie di criteri, tre pesi e due modalità di stop, due controlli UNICA, una prova di rientro LOCK1 e 15 prove di stress. Il motore mantiene la quota aggregata destinata ai due ETF dal piano di controllo prima dei vincoli. Per 13 coppie su 1.566 si usa il ripiego a pesi uguali. Il conteggio delle posizioni richieste usa la data di piano, che può differire dalla prima seduta del mese. Ogni variazione vale fino al successivo evento nativo. Il conto conserva lo stato accumulato. I prezzi mancanti possono ritardare un ordine o richiedere la valutazione di una posizione all’ultima chiusura. La colonna stale conta posizioni per seduta con apertura assente. I limiti dei prezzi, dell’universo e dei dati storici restano quelli del progetto. Le commissioni sono 15 pb per lato più un’unità monetaria per ordine nello scenario base.

Lo stato è ereditato dal 2020 con capitale originario di 10.000 USD in USA o EUR in EU e TR. I risultati vanno dalla prima apertura del 2022 alla prima di novembre 2026. Due esecuzioni hanno dato gli stessi file di ordini, NAV e conti. Dopo l’ampliamento delle colonne disponibili lo scarto massimo del controllo rispetto agli archivi è sotto 6 × 10⁻¹¹ in valuta. Prezzi di esecuzione, costi, quantità, date e saldi sono simulati. Nessun acquisto a una quotazione mancante. La liquidità reale, il costo dello spread e la data di effettiva ammissione di ciascuna linea non sono convalidati.

Bande al 95% simultanee sulle 21 differenze prespecificate con 12.000 ricampionamenti mensili circolari di 6 osservazioni, sensibilità 3 e 12. Differenze in punti base di rendimento logaritmico mensile. Il periodo è già noto. Nessuna prova su mesi nuovi. I componenti sui titolari come ET99 e il preventivo ET96 per il trasferimento del 10% restano fuori dal selettore universale. La copertura delle fasce di rischio non è una regola di esposizione. La verifica riguarda l’orchestrazione dei moduli compatibili con le nove scelte congelate.
