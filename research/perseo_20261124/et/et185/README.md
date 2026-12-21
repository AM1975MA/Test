# Perseo · ET185 · Pesi dinamici su Trade Republic

**21 dicembre 2026 · Verifica completata, superiorità inconclusiva.** Chat ETF «Verifica a che punto è arrivato l'ultimo test», seguito del mandato dopo ET184. UNICA resta il riferimento operativo di ricerca ed E14 la candidata precedente. Sullo storico disponibile non si cambia strategia. [Rapporto interattivo](https://chatgpt.com/library?file_id=libfile_fde3_f-55207459956c8191a66546d796811ca5_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Piano](PIANO.md) · [Scelte fissate prima della verifica](https://github.com/AM1975MA/Test/commit/54ba400ec048ce54c5f8a8cab819fe02f7112f02) · [Precisazioni](DETTAGLI.md) · [Revisione](REVISIONE.md) · [Replica](DATI.md).

La prova primaria DIN parte da R3, che divide in parti uguali il capitale investibile tra i due ETF selezionati prima delle protezioni. Si passa a due terzi e, se sostenuto dai dati, a tre quarti. Le regole e i dati sono rimasti fissi. Selezione su 630 panieri e verifica su 270, di cui 90 TR. Tutti usano mesi già esplorati e molti titoli in comune. USA ed EU sono controlli separati. Destinazione futura solo TR. La verifica principale va dal 2 gennaio 2024 all'apertura del 2 novembre 2026. CAGR al netto dei costi simulati e prima delle imposte. Le perdite sono misurate alle aperture.

## 1. P e V migliorano le previsioni?

Su TR si osservano 3.791 coppie di previsione ed esito confrontabili sulle 3.870 occasioni, ma solo 718 combinazioni distinte di data e coppia orientata. P indica la probabilità di vittoria del secondo ETF. V misura il beneficio logaritmico netto dello scambio dei pesi di E14 sullo stesso selettore. Il Brier scende da 0,254769 a 0,250773 passando dall'origine alla versione ricalibrata K, contro 0,250000 al 50%. Per V l'errore quadratico medio scende da 0,00184335 a 0,00182961, contro 0,00182882 prevedendo zero. Gli errori di H, prima della ricalibrazione, sono rispettivamente 0,248762 e 0,001823 circa. Nessuno dei 44 scarti è significativo a sei mesi. Solo a dodici mesi V del modello comune B migliora rispetto all'origine sul totale, senza conferma su TR o contro zero.

P di K indica sempre il secondo ETF su TR. L'accuratezza ponderata del segno è 51,72%. La pendenza di calibrazione è zero in 11 trimestri su 12. Il segno di P da solo produce un CAGR del 48,96%, sotto il 50,87% di R3. Sulle righe appaiate il guadagno logaritmico medio ponderato di un'inversione isolata con P di K è −19,28 punti base. Usando la concordanza di P e V diventa +3,84 punti base per intervento. In questo campione la condizione su P è sempre verificata. Non si può attribuire la differenza a una capacità di P di scegliere il lato.

[Copertura](out/copertura.csv) · [Errori e segno](out/accuratezza.csv) · [Calibrazione](out/calibrazione.csv.gz) · [Interventi isolati](out/inversioni.csv.gz) · [Intervalli](out/bande_previsioni.csv).

## 2. Quando è utile concentrare?

| Modello | CAGR mediano 34 mesi | Scarto da R3 in punti | Perdita P90 | Batte R3 | Entro limite UNICA nei 4 scenari |
|---|---:|---:|---:|---:|---:|
| R3 | 50,87% | 0,00 | 29,70% | — | 59/90 |
| DIN e G1 | 52,29% | +1,43 | 29,70% | 81/90 | 58/90 |
| DIRETTO | 52,45% | +1,58 | 29,70% | 75/90 | 56/90 |
| S11 | 55,84% | +4,97 | 37,27% | 65/90 | 16/90 |
| R2 | 51,58% | +0,72 | 30,83% | 59/90 | 56/90 |
| E14 | 46,58% | −4,28 | 30,64% | 29/90 | 44/90 |
| UNICA | 42,29% | −8,58 | 32,11% | 12/90 | 90/90 |

La soglia pratica fissata è un punto di differenza fra mediane. Il limite di rischio è al massimo un punto di perdita aggiuntiva rispetto a UNICA in ogni scenario per lo stesso conto. Si calcola prima di aggregare. Su 58 mesi lo rispettano 42 panieri DIN, 41 DIRETTO e 8 S11. Nel periodo primario, sostituendo UNICA con R3 nel limite, passano rispettivamente 80, 66 e 9 panieri.

La concordanza K porta a 2.329 sovrappesi. Il filtro G positivo ne lascia 2.082. Richiedere anche il superamento di un errore standard ne lascia 803 su 28 date e 131 combinazioni di coppia e data. Il CAGR passa dal 51,39% al 51,28% e al 52,29%. Lo scarto G1 meno G0 vale +1,01 punti, con banda da −8,45 a +10,47. Il 75% non interviene mai su TR. DIN e G1 hanno gli stessi conti, con due terzi al secondo ETF nei casi selezionati. Dei 781 cambi misurabili, il guadagno isolato ponderato medio è +41,44 punti base logaritmici. Il 71,03% ponderato è favorevole. L'ultimo piano è escluso da questo controllo locale perché manca la riapertura di verifica.

DIRETTO aggiunge 322 sovrappesi sul primo ETF su 18 date. La sua mediana supera quella di DIN di 0,15 punti. Confrontando i conti uno a uno, però, DIRETTO batte DIN solo 40 volte su 90 e la mediana delle differenze è −0,16 punti. Su TR la prova primaria è il confronto più utile da mantenere per il controllo futuro del rischio.

[Conti a parità di paniere](out/appaiati.csv) · [Soglie](out/limiti.csv) · [Pesi](out/azioni.csv) · [Date](out/piani_TR.csv) · [Prove su G](out/guadagno.csv) · [Bande economiche](out/bande_conto.csv).

## 3. Il vantaggio persiste?

Su TR le bande simultanee a blocchi di sei mesi dello scarto di CAGR rispetto a R3 sono da −4,78 a +7,63 punti per DIN, da −6,71 a +9,87 per DIRETTO e da −40,54 a +50,48 per S11. Tutti i 52 contrasti economici variabili su 54 includono zero con blocchi di 3, 6 e 12 mesi. I confronti FAV/R3 e DIN/G1 su TR sono identici.

- **DIN** vince 19 finestre su 23 a 12 mesi e 11 su 11 a 24. Omettendo settembre e giugno 2024 e aprile 2025 resta +0,74 punti.
- **DIRETTO** vince tutte e 23 e tutte e 11. Omettendo gennaio e febbraio 2026 e settembre 2024 passa a −0,86 punti.
- **S11** vince 14 e 10 finestre. Omettendo aprile, febbraio e giugno 2026 passa a −2,67 punti. Queste omissioni sono specifiche per modello e mantengono le decisioni già prese. Le finestre si sovrappongono.

In condizioni di stress combinato R3 scende a 33,04%, DIN a 34,42% e DIRETTO a 34,88%. Senza le 91 aperture TR aggiunte in D2, con coppie e stime fissate, le mediane diventano 49,10%, 50,70% e 50,88%. A 58 mesi dal 3 gennaio 2022, con i nuovi pesi attivi solo dal 2024, sono 31,75%, 32,42% e 32,15% con D2. Su tutti i 300 panieri TR a 34 mesi sono 50,20%, 52,06% e 52,41%.

**Unico conto sul catalogo TR intero.** A 34 mesi R3 ottiene 69,88%, DIN 72,75%, DIRETTO 74,85%, E14 81,01%, S11 92,10% e UNICA 65,43%. Fra le alternative in questo elenco E14 è l'unica a rispettare il limite rispetto a UNICA in tutti gli scenari. Sui 58 mesi gli stessi modelli ottengono 49,91%, 51,39%, 52,47%, 54,44%, 60,89% e 43,69%.

**Trasferibilità.** Sui 270 panieri la mediana di DIN è 34,56% contro 32,62% di R3. Lo scarto su USA è +0,82 punti e su EU −0,95. La scelta tra regole dinamiche sui 630 per CAGR è G1, per stabilità annuale CH. Su TR ed esteri è DIRETTO, con spareggio alfabetico fra DIRETTO e G1 sugli esteri. Per i tratti 2025 e 2026 la scelta TR è DIN a parità con G1. Sul TR di verifica il suo margine in rendimento effettivo è +1,88 punti nel 2025 e +0,61 nei primi dieci mesi del 2026. I tratti non sono concatenati.

[Finestre](out/stabilita.csv) · [Scenari](out/attriti.csv.gz) · [Calendari](out/temporali.csv) · [Senza D2](out/senza_D2.csv) · [Omissioni](out/mesi_esclusi.csv.gz) · [Dettaglio](out/economia.csv.gz).

**Ripresa.** Nessuna promozione. Mantenere R3, DIN, DIRETTO, E14 e UNICA a regole fisse e S11 per il rischio. Verificare su nuove date, ricostruendo disponibilità dei fondi, prezzi, distribuzioni e costi effettivi. Per isolare il contributo di P resta aperto il confronto con una regola che favorisce sempre il secondo ETF con lo stesso filtro sul guadagno. Lo storico già letto non può fornire conferma temporale indipendente.
