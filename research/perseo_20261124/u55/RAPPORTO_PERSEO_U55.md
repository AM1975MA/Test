# Perseo U55 · U53 Europa fuori campione

29 novembre 2026

**U53 resta candidata. U44 resta il riferimento.** Dal 1º luglio al 12 novembre 2026, U44 ha effettuato due rientri su `VVSM.DE` e U53 ha mantenuto la stessa destinazione in entrambi. I 96 intervalli tra aperture producono curve identiche in tutti e quattro gli scenari. La prova misura la copertura della regola sulla finestra. Il valore di uno scambio U53 resta senza nuovi esiti osservati.

## Punteggi locali riprodotti

Ho usato i modelli U19 EU2026 e il fit contestuale LOCAL congelati al 1º gennaio 2026. La ricostruzione applica le formule Return125 e Hybrid42 del calendario OLC07, l'RSI U19, i cluster persistenti e il ricalcolo dei tre punteggi di memoria. Le statistiche di contesto usano le chiusure disponibili entro il segnale. I cluster persistenti del modello U19 sono distinti dai cluster U46 usati da U53 per cercare un sostituto dopo lo stop.

La ricostruzione riporta 164 punteggi di giugno, con l'intera graduatoria identica e un errore massimo di 1,11 × 10⁻¹⁶. Le predizioni grezze degli ensemble a giugno coincidono con quelle archiviate. Il controllo causale ha riprodotto esattamente 984 righe fino al 30 settembre, dopo avere eliminato le sedute successive al 1º ottobre e perturbato le quotazioni del 1º ottobre.

| Segnale | ETF con punteggio | Primo | Secondo |
|---|---:|---|---|
| 30 giugno, controllo | 164 | LBRE.DE | EXV6.DE |
| 31 luglio | 164 | VVSM.DE | IBCJ.DE |
| 31 agosto | 164 | VVSM.DE | LTUG.DE |
| 30 settembre | 164 | VVSM.DE | XDWT.DE |
| 30 ottobre | 165 | EXV6.DE | LBRE.DE |

Il [file dei punteggi](results/SCORES_LOCAL_EU.csv) contiene 657 nuove valutazioni, con posizione, componenti e pesi contestuali. Nel replay, sette degli otto slot di trasferimento dopo il primo luglio non trovano una replica USA qualificata e usano la graduatoria LOCAL U19. Il secondo slot del 2 novembre usa la replica qualificata `IS3N.DE`. Il modello del veto U44 mantiene il cutoff del 1º luglio e usa esiti maturati al più tardi il 4 maggio. La tabella [MAPPING_U20.csv](results/MAPPING_U20.csv) conserva ogni scelta prima del veto.

## Conti U44 e U53

| Esecuzione | Rendimento cumulato, entrambi | MaxDD alle aperture, entrambi | Stop / rientri U44 / cambi U53 |
|---|---:|---:|---:|
| 15 pb per lato | +2,93% | −10,26% | 3 / 2 / 0 |
| 30 pb per lato | +1,40% | −10,69% | 3 / 2 / 0 |
| 15 pb, ritardo di una seduta | −0,27% | −10,31% | 3 / 2 / 0 |
| 30 pb, ritardo, slippage stop e ritardo di conferma | −2,50% | −10,94% | 3 / 2 / 0 |

Ogni scenario applica anche una unità fissa per ordine. Lo stress aggiunge 100 pb di slippage agli stop e una seduta di ritardo informativo. Il conto U44 coincide esattamente con l'archivio U52 fino all'apertura del 1º luglio in tutti e quattro gli scenari. I dati di apertura e chiusura della finestra sono raccordati allo storico usando le quotazioni sovrapposte OLC100. Il prezzo minimo di 50 barre europee con flag di anomalia è escluso dagli stop. Le graduatorie mantengono il filtro di positività della pipeline originale e le colonne di copertura conservano i flag. Una barra europea è senza apertura o chiusura utilizzabile.

## Perché U53 non ha cambiato ETF

| Rientro U44 | Stop originario | ETF del cluster con 63 sedute utili | Correlazione in scenario ordinario | Volatilità relativa a VVSM.DE |
|---|---|---|---|---|
| 24 agosto | 18 agosto | QDVE.DE, SXRV.DE, XDWT.DE | 0,83–0,86 | 0,40–0,52 |
| 18 settembre | 14 settembre | IS3N.DE | 0,88 | 0,49 |

U53 richiede correlazione almeno 0,70 e volatilità tra il 67% e il 150% di quella dell'ETF riacquistato. Tutti i sostituti superano la correlazione, ma restano sotto il minimo di volatilità in tutti gli scenari. Il terzo stop, il 15 ottobre, non è seguito da un nuovo acquisto di `VVSM.DE` nella finestra. Il [dettaglio per ETF](results/PEER.csv) conserva rapporti di volatilità e numero di osservazioni. Gli [esiti appaiati](results/EVENTI.csv) non hanno righe mature a 5 o 21 sedute. Il delta di patrimonio zero è il risultato sul conto, mentre il rendimento di un cambio U53 resta non stimato.

## Decisione

**Non promuovere U53.** Nello sviluppo europeo U53 migliorava il CAGR di 2,49 pp e il MaxDD di 0,89 pp nello scenario ordinario. Il vantaggio di CAGR diventava −0,12 pp azzerando i tre differenziali mensili più favorevoli. In questa finestra fuori campione si sono presentati due rientri ed entrambi hanno escluso l'intervento. La soglia di volatilità resta quella registrata prima della prova. Modificarla usando questi due episodi creerebbe una variante da validare su dati successivi.

Il 12 novembre è l'ultima apertura europea verificata per il catalogo originale con lo stesso raccordo di fonte. I tentativi di estendere con la fonte originaria non hanno fornito un nuovo snapshot utilizzabile. Novembre è ancora incompleto alla data dell'analisi. Il vintage OLC100 era disponibile per altri test Perseo, quindi il confronto è retrospettivo fuori dal campione di sviluppo U53. [Protocollo](PROTOCOLLO.md) · [Codice e riproduzione](README.md) · [Esito di sviluppo U53](../u53/RAPPORTO_PERSEO_U53.md)
