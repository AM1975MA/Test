# EQ19 · Quanto vale la graduatoria USA su TR?

**EQ20 non avviato.** Superata una delle quattro condizioni economiche del [piano](https://github.com/AM1975MA/Test/blob/6603592937ca840f1efdff0b5a1171b58ca62196/research/perseo_20261124/equity/eq19/PIANO.md). Lo storico non basta per stabilire una superiorità statistica. UNICA e F7 storico restano invariati. 24 dicembre 2026 · Chat ETF «Cosa suggerisci ora?».

## 1. La graduatoria si ricostruisce?

Sì, con esiti diversi dall'archivio. I 12.218 punteggi per 149 ETF e 82 rinnovi sono ricalcolati dagli indicatori senza previsioni USA importate. Gli intervalli di addestramento sono progressivi con ristima annuale e soli esiti maturi. [Metodo e diagnosi](rank.md) · [Confronto mensile](rank_confronto.csv) · [Controllo temporale](audit_fit.csv).

La correlazione mediana di Spearman è 0,953 ma entrambe le identità USA coincidono solo in 32 mesi, 23 nello stesso ordine. Nel catalogo TR finale coincidono entrambe in 36 mesi, una in 39 e nessuna in 7. Le previsioni ExtraTrees di controllo coincidono. Le differenze emergono già in XGBoost, con software 3.5.0 rispetto al 3.1.3 archiviato. Per separare versione, dati e modalità di stima serve una replica a parità di ambiente, matrici, semi e impostazioni. Nessun ritocco sui risultati di portafoglio.

## 2. Cosa conta nella traduzione?

Il metodo usa la rosa locale e il ripiego EQ14. Su TR i 149 ricalcolati trovano due equivalenti in 41 mesi, uno in 32 e nessuno in 9. R76 esprime la stessa graduatoria ristretta ai 74 nomi comuni con i 76 regionali, senza nuovo addestramento. Trova due equivalenti in 25 mesi. In 22 mesi entrambe le fonti ne trovano due. Il vantaggio di R149 su R76 al netto degli attriti passa da +10,25 punti annui a +0,40 imponendo a entrambe il medesimo ripiego locale negli altri 60 mesi. La mediana dei differenziali passa da +7,80 a +0,23. Il cambio di copertura modifica anche il percorso del conto, perciò l'effetto non si può attribuire interamente alla previsione.

**Sensibilità all'ordine.** In 2 dei 9 mesi con gli stessi nomi USA invertiti cambiano gli ETF sul conto TR. A febbraio 2026 sia H149 che R149 scelgono GDX e PALL, con ordine inverso. Solo GDX trova un equivalente. Il secondo titolo dipende dal posto rimasto libero. Anche a parità di selezione USA le due catene possono quindi divergere. I rendimenti mensili tra aperture includono anche posizioni precedenti. [Ordine e scelte](ordine.csv) · [Copertura](copertura.csv) · [Verifica indipendente](audit.md).

**Diagnosi estera.** Prima della traduzione, su 82 intervalli da apertura ad apertura, coppia 50/50 lorda senza costi, 32,40% annualizzato su 12 mesi per la fonte ampia e 11,97% per quella ristretta. Nei conti regionali frazionari EQ17, EU R149 9,21% contro U109 17,53%. Negli USA su 76 negoziabili nel simulatore si può verificare solo la graduatoria ristretta, 12,97% contro U109 35,14%. Il rendimento diretto della fonte 149 non rappresenta un conto TR. [Diagnosi della fonte USA](fonte_usa.csv) · [Conti regionali](conto_estero.csv.gz).

## 3. Il vantaggio resta sul conto prudente?

Dal 2 gennaio 2020 all'apertura del 2 novembre 2026. CAGR del catalogo, perdita massima quotidiana in valore assoluto, mediana dei CAGR di 90 panieri e mediana degli scarti appaiati contro U109. Tutte le selezioni usano due posizioni al 50% senza difese.

| Selezione | CAGR | Calo | Mediana | Scarto in punti | Vittorie | CAGR stress |
|---|---:|---:|---:|---:|---:|---:|
| U109 | 15,39% | 30,85% | 10,74% | — | — | 13,28% |
| H149 archiviata | 16,86% | 36,86% | 16,81% | +5,69 | 84 | 13,61% |
| R149 ricostruita | 12,60% | 49,09% | 11,71% | +1,38 | 55 | 8,51% |
| R76 ristretta | 2,35% | 50,17% | 3,89% | −6,21 | 11 | 0,16% |
| HL locale | 6,51% | 49,96% | 5,67% | −5,04 | 14 | 5,66% |

Con costo e ritardo insieme, 45 vittorie e 45 sconfitte, mediana appaiata −0,0011 punti. In base, la differenza di CAGR a catalogo è −2,78 punti, banda simultanea al 95% da −15,46 a +9,90. Mediana appaiata +1,38, banda da −9,02 a +11,78. Nessuna delle quattro bande esclude zero. Sul catalogo lo scarto resta negativo togliendo uno alla volta tutti gli 82 mesi. Sui panieri, togliendo i tre mesi più favorevoli per mediana degli scarti logaritmici, la differenza appaiata annualizzata scende a −2,48 punti. Il 2025 del catalogo è +13,52% contro +57,30%, gennaio–ottobre 2026 +104,89% contro +71,67%.

**Metodo statistico.** 5.000 ricampionamenti circolari di 6 mesi, seme 19261224, date sincronizzate su tutti i conti. Massimo degli scarti assoluti standardizzati sui quattro contrasti primari, banda estesa separata sui 28 contrasti riportati. Gli intervalli non coprono l'intera ricerca passata. Panieri sovrapposti, storico di sviluppo. Le omissioni e i sottoperiodi ricompongono rendimenti residui annualizzati su 12 mesi senza rieseguire la strategia. [Contrasti](contrasti.csv) · [Conti](sintesi.csv) · [Anni](annuali.csv).

**Esecuzione.** Aperture nominali Xetra, conto EQ17. L'acquisto del 4 novembre 2025 di sei quote CUIK.DE per 101,52 € ha volume giornaliero nullo. Con il controllo ex post di validità e volume, R149 12,37% contro 15,39%. I 364 percorsi storici U109 sono stati replicati prima del confronto. Verificati 1.459.574 eseguiti simulati sui 5.096 percorsi aggiornati incluse le sensibilità. Scarto massimo sui saldi inferiore a 0,000001 €. Il controllo volume ha evidenziato un possibile stop implicito su titoli usciti dalla coppia con vendita rinviata. Disattivato su tutto l'universo e ricontrollati i percorsi. Sui soli 90 panieri R149 base, 98 eseguiti su 25.408 hanno una barra incompleta e 7 ricadono su date e codici controversi. Con filtro di volume rimangono 19 vendite oltre il volume riportato. Nessuna prova di ammissione mensile sul broker. I primi 24 mesi precedono il lancio italiano documentato in EQ14. [Costi, limiti e verifica](conto.md).

## Replica

Dal pacchetto privato, entrare in work. Per il ricalcolo statistico bastano python eq19/stat.py, python eq19/lettura.py, python eq19/ordini_coppia.py e python eq19/rapporto.py con i file già inclusi. Per la rigenerazione completa usare una copia pulita dell'ambiente EQ14 ed EQ17 con gli input U19, F29, OLC, esecuzione e tmp12 come nelle rispettive istruzioni. Usare Python 3.12, g++ e le versioni in ambiente.txt. Eseguire bash eq19/replica.sh con tmp19 inizialmente vuota. Esiti in frazioni, date ISO. Punteggi, stime intermedie, scelte per maschera ed eseguiti individuali restano nel pacchetto privato. Verificare le impronte dalla cartella work con sha256sum -c eq19/esiti.sha256 e sha256sum -c eq19/privati.sha256. I programmi di diagnosi sulla versione storica e di confezionamento sono separati dalla replica.
