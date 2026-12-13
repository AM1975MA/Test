# Perseo HF03 · Quando possiamo fidarci meno della previsione?

13 dicembre 2026 · USA, Europa e Trade Republic (TR) · Ricerca retrospettiva

**Userei Toto 2,5B per mostrare quanto è incerto il rendimento previsto, ancora in osservazione. Lascerei invariati la scelta degli ETF, i pesi e l’esposizione di UNICA.** La larghezza delle previsioni di Toto aiuta in parte a dimensionare le fasce di errore, soprattutto sui due titolari europei. La prova che anticipi un deterioramento della selezione di Perseo rimane inconclusiva. Dimezzare il capitale investito quando prevediamo un errore grande penalizza tutti e tre i conti.

[Esplora i 52 mesi](Perseo_HF03.html) · [Protocollo HF03](https://github.com/AM1975MA/Test/blob/d7d239c9aa05aa5b73075d407c72437aa6641d2d/docs/perseo/esperimenti/HF03_20261213.md) · [Controprove successive HF03B](https://github.com/AM1975MA/Test/blob/116af5d2cd5bc60e87da112707bc8dab124349fc/docs/perseo/esperimenti/HF03B_20261213.md) · [Revisione dei calcoli e 51 tabelle](https://github.com/AM1975MA/Test/tree/1ed0de98e0c234638fead6a2a4abb5bbb47dd583/research/perseo_20261124/hf_affidabilita) · [Replica e verifiche](REPLICA.md)

Per usare il lettore scaricare il file HTML e aprirlo nel browser, anche senza rete. Si può scegliere un mese, confrontare le stime e solo dopo scoprire gli esiti. Il lettore si apre sul caso seguente.

## Il caso che distingue un errore da una perdita

Il 4 luglio 2023 su TR il modello basato sui prezzi stimava per i dieci candidati un errore assoluto medio di 5,75 punti di rendimento. Con Toto la previsione scendeva a 5,38, sotto la soglia storica di 5,47. L’11 luglio, alla successiva decisione F7, l’errore osservato era 3,73. Toto aveva eliminato correttamente l’allarme. La classifica ORIG aveva anche ordinato piuttosto bene gli ETF, con correlazione di rango +0,64. Eppure UNICA aveva perso l’1,36%.

Su TR si ripete la stessa distinzione nei 45 mesi confrontabili. Quando scatta l’allarme sull’errore, UNICA perde in 7 casi su 16 e la classifica ORIG fallisce in 6 su 16. In assenza di allarme le frequenze salgono a 16 su 29 e 14 su 29. Un forte movimento nella stessa direzione di tutti gli ETF può aumentare l’errore sul rendimento lasciando intatta la capacità di ordinarli.

## 1. Quanto aggiunge Toto alle informazioni già disponibili?

T2 stima il rendimento, ORIG ordina i candidati, F7 definisce la coppia e le decisioni, UNICA fornisce i pesi di riferimento. Abbiamo ricostruito le previsioni trimestrali di T2 e usato solo errori già maturati per addestrare un secondo modello che anticipa le sue difficoltà. Il segnale esterno è la distanza fra i quantili 90 e 10 di Toto 2,5B a 21 sedute. Su ogni periodo di addestramento abbiamo rimosso la componente lineare già spiegata da rendimenti, volatilità, previsioni T2 e dati del piano.

La tabella indica la **riduzione percentuale della perdita di previsione** aggiungendo Toto alla stessa regressione di controllo. Valori positivi indicano maggiore precisione. Usiamo l’errore quadratico medio per quantità continue e il punteggio di Brier per eventi. La previsione di un errore migliore del 4% non riduce automaticamente del 4% l’errore originario di T2.

| Cosa proviamo ad anticipare | USA | Europa | TR |
|---|---:|---:|---:|
| Errore assoluto medio di T2 sui dieci | +0,50% | +4,60% | −0,09% |
| Stesso errore, rimosso il movimento comune dei dieci | −2,58% | −1,72% | −4,17% |
| Eccesso di errore di T2 rispetto a prevedere rendimento zero | −1,05% | +0,40% | −12,42% |
| Errore assoluto del singolo ETF | −0,07% | +0,14% | −0,04% |
| Classifica ORIG con correlazione di rango ≤ 0 | **+8,60%** | **+2,05%** | **+3,83%** |
| Classifica dei rendimenti T2 con correlazione ≤ 0 | −1,65% | −1,03% | +0,23% |
| Coppia del piano sotto la media dei dieci | +6,06% | −3,49% | −2,19% |
| Titolo sovrappesato peggiore dell’altro | +3,23% | −2,48% | +1,13% |
| Perdita del conto UNICA con difese e costi | −2,24% | −2,70% | −1,42% |

**Il caso ORIG richiede un secondo controllo.** Se il riferimento è la semplice frequenza storica locale di fallimento, la variazione del Brier diventa +3,59% USA, −1,35% Europa e −2,59% TR. Contro il modello di prezzo, le bande simultanee al 95% sul guadagno assoluto di Brier sono [−0,0136, +0,0560], [−0,0160, +0,0262] e [−0,0126, +0,0334]. Sulle sole date europee valide dal 2023 il vantaggio contro i prezzi diventa −0,29%. Con soglia di probabilità 50%, sui 45 mesi comuni cambiano in meglio 3, 0 e 5 classificazioni ORIG, in peggio 3, 1 e 1.

Delle 84 differenze principali due hanno un limite inferiore simultaneo positivo, entrambe negli USA, per errori del singolo ETF rispetto alla media storica locale. Nessuna supera così il confronto con il modello di prezzo o con la volatilità. Nessun obiettivo supera l’intero criterio prestabilito con entrambi i riferimenti.

[84 confronti](results/principale.csv) · [Criteri](results/criteri.csv) · [Calibrazione](results/calibrazione.csv) · [Correzioni ed errori per evento](results/B_allarmi.csv)

## 2. Quando è davvero grande l’errore?

L’allarme scatta quando l’errore medio previsto per i dieci supera il 75° percentile degli errori mensili precedenti del paniere, calcolato a inizio trimestre. Un allarme è corretto se anche l’errore osservato supera quella soglia. Confronto sui medesimi 45 mesi.

| Paniere | Grandi errori trovati con i prezzi | Con Toto | Falsi allarmi, prezzi → con Toto | Errore medio con allarme / senza, in punti |
|---|---:|---:|---:|---:|
| USA | 1 su 10 | 4 su 10 | 3 → 3 | 8,77 / 5,73 |
| Europa | 5 su 14 | 5 su 14 | 1 → 1 | 7,72 / 4,46 |
| TR | 9 su 19 | 9 su 19 | 10 → 7 | 8,17 / 4,41 |

Negli USA le tre nuove rilevazioni corrette si concentrano fra gennaio e marzo 2023. In Europa le decisioni coincidono. Su TR i falsi allarmi eliminati riguardano dicembre 2022, luglio e ottobre 2023. Il conto perde in tutte e tre le finestre. Con il solo segnale grezzo (ampiezza media dei dieci sopra il 75° percentile storico locale) dal gennaio 2022, sui 51 mesi comuni si hanno 7, 1 e 12 allarmi. In Europa un solo episodio offre pochissima informazione. Su TR l’errore sale da 4,78 a 9,50 punti durante gli allarmi grezzi, mentre il rendimento medio di UNICA sale da +0,71% a +5,59%.

[Date discordanti e risultati](results/B_allarmi_date.csv) · [Esiti per gruppo](results/allarmi.csv) · [Previsioni archiviate](results/stime_mensili.csv)

## 3. L’impiego più promettente nei tre panieri

Mantenere come centro la previsione T2 di ciascun ETF. Affiancare una fascia di rendimento con copertura obiettivo dell’80%, calibrata sugli errori precedenti del paniere. Il punteggio penalizza sia la larghezza sia i rendimenti che finiscono fuori dalla fascia. Una riduzione è favorevole. La copertura riguarda ogni singola linea, senza garanzia congiunta per la coppia o il conto.

Nel test iniziale sui dieci candidati, sostituire la volatilità a 63 osservazioni con l’ampiezza Toto riduce il punteggio dell’1,00% USA, 3,16% Europa e 2,12% TR. Tutte le bande simultanee del vantaggio comprendono zero. Senza i tre mesi più favorevoli gli scarti diventano −0,40%, +1,33% e −1,77%.

**Controprova HF03B, definita dopo i primi risultati.** Abbiamo rafforzato il confronto usando sette misure di volatilità. Per combinare le due fonti usiamo la media geometrica tra la loro scala quadratica aggregata e l’ampiezza Toto. Gli errori dei due titolari calibrano le fasce dei titolari, separatamente dalla rosa dei dieci.

| Fasce sui due titolari | USA | Europa | TR |
|---|---:|---:|---:|
| Riduzione del punteggio con la combinazione | +2,13% | **+3,17%** | +1,03% |
| Mesi migliori del controllo | 31/45 | 29/45 | 12/45 |
| Riduzione senza il mese migliore | +1,57% | +2,32% | +0,05% |
| Riduzione senza i tre migliori | +0,57% | +1,77% | −1,66% |
| Copertura storica → combinata | 80,0 → 78,9% | 82,2 → 81,1% | 75,6 → 77,8% |
| Larghezza media in punti di rendimento | 24,11 → 22,94 | 16,29 → 15,72 | 14,37 → 15,70 |
| Guadagno assoluto, banda simultanea 95% | [−0,0061, +0,0223] | **[+0,0016, +0,0114]** | [−0,0069, +0,0134] |

Sui dieci, la combinazione migliora il punteggio del 2,09%, 1,54% e 0,83%. Nella famiglia esplorativa di 12 confronti, con blocchi di sei mesi, il limite inferiore è positivo sui dieci USA e sui due titolari europei. Solo quest’ultimo risultato resta positivo anche a tre e dodici mesi sul campione principale. La versione europea con sola ampiezza Toto offre un miglioramento puntuale maggiore sui titolari (+4,21%) ma il limite inferiore a sei mesi scende sotto zero. La scelta di HF03B risente della lettura precedente dello stesso storico.

**Integrazione proposta per la ricerca.** Visualizzare entrambe le fasce accanto al pronostico dei due ETF e archiviare prima dell’esito lo scarto fra i due modelli. Usare l’identica procedura nei tre panieri. Al piano F7 successivo registrare copertura, aperture sopra e sotto le fasce e punteggio, distinguendo gli scostamenti dal rendimento del conto. Tenere separata la valutazione della classifica. Il [lettore mensile](Perseo_HF03.html) implementa questa vista sulle stime già archiviate. Per validarla servono nuove date con dati e versione della rete fissati all’origine.

[Prima calibrazione](results/intervalli.csv) · [12 confronti HF03B](results/B_principale.csv) · [Sensibilità](results/B_fasce.csv) · [Bande per blocco](results/B_bande.csv)

## 4. Che cosa succede se prendiamo decisioni?

I conti simulati seguono tutte le 58 decisioni mensili da gennaio 2022 a ottobre 2026, con patrimonio misurato fino al 2 novembre. Il confronto comprende anche le finestre con esito predittivo incompleto. Manteniamo nomi, difese e calendario. Le regole durano fino al piano F7 successivo e vengono applicate separatamente. Le variazioni sono in **punti percentuali di CAGR al netto degli attriti simulati**.

| Regola con Toto | Riferimento | USA | Europa | TR |
|---|---|---:|---:|---:|
| Dimezzare l’esposizione per ampiezza elevata | UNICA | +0,27 | −0,34 | −7,47 |
| Stessa regola | Allarme da volatilità 63 | +6,21 | +0,80 | −0,53 |
| Dimezzare per errore medio previsto elevato | UNICA | −1,23 | −2,51 | −8,23 |
| Stessa regola | Errore previsto senza Toto | +1,86 | 0,00 | +1,92 |
| Passare a 50/50 se il rischio di sbagliare sovrappeso supera il 50% | UNICA | +2,12 | +0,33 | −1,32 |
| Stessa regola | Previsione senza Toto | +2,78 | +1,00 | +0,40 |

Il dimezzamento sull’errore previsto riduce la profondità del massimo ribasso di 4,32 punti USA e 3,98 TR, con variazione trascurabile in Europa. L’esposizione media scende rispettivamente di 5,47, 5,32 e 11,30 punti in USA, Europa e TR. I CAGR peggiorano in tutti e tre anche sotto stress congiunto. Le riduzioni di esposizione possono quindi costare molto in fasi favorevoli.

### Perché il 50/50 sembra promettente

Il confronto corretto isola le decisioni che cambiano effettivamente grazie a Toto. Il metodo completo modifica solo 13 scelte della regola basata sui prezzi. Abbiamo rieseguito tutti i sottoinsiemi dei cambiamenti per ciascun mercato, 64 + 32 + 4 percorsi. I contributi di Shapley ripartiscono anche le interazioni tra date.

| Decisioni differenti | USA | Europa | TR |
|---|---:|---:|---:|
| Passaggi al 50/50 annullati / aggiunti | 3 / 3 | 5 / 0 | 2 / 0 |
| Con sole cancellazioni rispetto alla regola prezzi, punti | +3,30 | +1,00 | +0,40 |
| Con sole cancellazioni rispetto a UNICA, punti | +2,64 | +0,33 | −1,32 |
| Vantaggio completo sulla regola prezzi senza il cambiamento migliore, punti | +0,79 | +0,27 | −0,27 |
| Data di quel cambiamento | 04/01/2023 | 01/04/2025 | 02/03/2023 |

Otto delle dieci cancellazioni hanno contributo favorevole. Le tre aggiunte, tutte statunitensi, hanno contributo negativo. Il risultato suggerisce di monitorare i casi in cui Toto sconsiglia una modifica dei pesi. Su TR persino la migliore fra le quattro combinazioni scelte a posteriori arriva al 41,59% di CAGR contro il 42,65% di UNICA. La prova riguarda esclusivamente queste decisioni discordanti.

Considerando invece il confronto con UNICA, togliendo il solo 2 maggio 2024 il margine USA passa da +2,12 a −0,13 punti. Quel giorno anche il controllo senza Toto proponeva il 50/50. In Europa basta omettere il 1° luglio 2024 per passare da +0,33 a −0,10. Togliendo i tre mesi di maggior contributo alla crescita logaritmica, il saldo del 50/50 con Toto diventa negativo in tutti i panieri sia contro UNICA sia contro la regola senza rete. Dei 45 confronti economici principali, 44 hanno bande che includono zero e uno ha percorsi identici.

[Conto, costi e stress](results/conto_confronti.csv) · [Criteri di ammissione](results/conto_criteri.csv) · [Omissioni](results/conto_omissioni.csv) · [100 combinazioni](results/B_sottoinsiemi.csv) · [13 contributi](results/B_contributi.csv) · [Sintesi sui pesi](results/B_sintesi_pesi.csv)

## 5. Che cosa resta da dimostrare

I 45 mesi comuni da luglio 2022 offrono poche osservazioni indipendenti. Le 90 osservazioni dei due titolari per paniere condividono le date. Le prove sono retrospettive anche se le stime dei due stadi rispettano l’ordine temporale. Le finestre fino al nuovo piano possono essere più brevi delle 21 sedute di Toto. L’archivio non certifica che la rete, il suo preaddestramento e ogni revisione dei dati fossero disponibili a ciascuna data storica. Restano i limiti di negoziabilità, valuta e copertura descritti nella [guida](REPLICA.md). La correzione per confronti multipli riguarda ciascuna famiglia dichiarata, senza azzerare il rischio di scelta dopo HF01 e HF02.

**Verdetto del progetto.** Indicazione esplorativa favorevole sulle fasce, soprattutto in Europa. Capacità incrementale di individuare la perdita di affidabilità della selezione ancora inconclusiva. Nessuna regola sui pesi o sull’esposizione supera i criteri. Restano ORIG, F7 e UNICA. Nessun ordine reale o aggiornamento di produzione.
