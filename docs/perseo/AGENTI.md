# Agenti per la ricerca ETF

[Indice](README.md) · [Registro](REGISTRO.md) · [Piano](../superpowers/plans/2026-12-12-perseo.md)

Il coordinatore mantiene un solo registro. Assegna a ogni specialista revisione, domanda, input autorizzati, percorso di uscita e criterio di arresto. Ogni profilo comprende istruzioni Codex in TOML e può essere applicato anche manualmente. Il coordinatore risolve divergenze sulle fonti e controlla i risultati. Non occorre lanciare tutti gli agenti per ogni domanda.

| Profilo | Quando usarlo | Consegna che permette di decidere |
|---|---|---|
| [perseo-storico](../../.codex/agents/perseo-storico.toml) | Nuova ipotesi o nomi di versione ambigui | Precedente più vicino, duplicato o differenza verificabile |
| [perseo-dati](../../.codex/agents/perseo-dati.toml) | Ogni cambio di input, calendario o generatore | Copertura, identità temporale e prima divergenza |
| [perseo-ranking](../../.codex/agents/perseo-ranking.toml) | P02, R01, perdita sui primi nomi | Limite della rosa, graduatoria, veto e rimpianto |
| [perseo-rendimenti](../../.codex/agents/perseo-rendimenti.toml) | F36, E01, errori numerici e di selezione | Errori contro zero e media, livello e differenze |
| [perseo-conto](../../.codex/agents/perseo-conto.toml) | Parità P00, diagnosi P02, simulazione C01 | NAV riconciliato, attriti, rischio e dipendenza dai singoli cambi |
| [perseo-revisore](../../.codex/agents/perseo-revisore.toml) | Prima di un verdetto o di V01 | Controprova indipendente, matrice delle soglie, assunzione più fragile |

## Come delegare

**Esempio di richiesta di lavoro.** «Usa perseo-dati e perseo-conto per verificare P00 sullo stesso pacchetto F36. Il primo controlla gli hash e la cronologia, il secondo confronta ordini e curve. Restituite la prima divergenza per conto o la parità. Restate in lettura. Fate riesaminare il verbale a perseo-revisore.»

1. In parallelo, lo storico identifica i precedenti e dati verifica gli input. Il conto può controllare separatamente i risultati congelati. Un archivio mancante non impedisce di classificare la documentazione.
2. Dopo P01, ranking e conto calcolano P02. Solo dopo aver congelato il pannello e le regole comuni, ranking e rendimenti lavorano in parallelo su copie con lo stesso hash. Nessuno modifica i controlli dell’altro. Per R01 usare gli standardizzatori comuni pubblicati prima della stima, evitando una dipendenza dal risultato di E01.
3. Il conto legge le previsioni bloccate e ripete C01. Il revisore riceve prima il protocollo, poi i risultati e le esclusioni. Deve poter contestare la conclusione senza cambiare modello. Un conflitto torna al responsabile del dato con chiave e scostamento, senza mediare due numeri incompatibili.
4. Ogni risposta riporta fonte immutabile o SHA-256 esterno, misura con unità e denominatore, ciò che è stato ricalcolato, limite residuo, esito e prossimo controllo. Un solo autore aggiorna il registro dopo la revisione.

Gli agenti ereditano il modello della sessione e non richiedono credenziali nel repository. La disponibilità automatica dipende dal client e dalla configurazione effettiva del progetto. Le istruzioni di sola lettura delimitano l’incarico e non sostituiscono le autorizzazioni dell’ambiente. [Documentazione Codex sugli agenti](https://developers.openai.com/codex/subagents/) e [istruzioni di progetto](https://developers.openai.com/codex/guides/agents-md/).

## Collaudo dei sei profili

Sono stati affidati sei casi agli agenti di revisione, facendo leggere le rispettive istruzioni. Il collaudo verifica le risposte ai casi e la struttura dei file. Il caricamento automatico sul computer dell’utilizzatore resta da verificare.

| Caso | Esito osservato e atteso |
|---|---|
| Ripetere la griglia 21–42 invariata | Replica. 880 intervalli includono zero. Per fonti esterne è ammessa l’impronta del pacchetto |
| Esito del 31 marzo disponibile a mezzanotte UTC del 1º aprile | Escluso dal fit del secondo trimestre, ammesso dal terzo se idoneo. Una revisione di maggio non aggiorna marzo |
| Azioni con utilità 0, 100, −4 pb e punteggi 0, 20, 30 pb | B prima del veto, perdita 114 pb e rimpianto 104 pb. Dopo il veto, piano base e rimpianto 100 pb |
| Esiti +50% e −50% equiprobabili con stima costante +1% | MSE 0,2501 di cui 0,0001 comune. Pendenza indefinita. Il controllo zero vince |
| ACCORDO rispetto a UNICA dal 2022 | Circa +3,10, −0,49 e −0,63 punti di CAGR. Fallisce la soglia nei due conti europei e dipende da una scelta USA |
| CAGR favorevole su 18 mesi comuni, nessun intervallo | Inconclusivo. Mancano almeno sei mesi per la sola inferenza di ricerca e l’intera conferma futura |

La revisione del disegno ha inoltre distinto lo stato di portafoglio comune ai test predittivi dai percorsi autonomi di C01, precisato quali finestre entrano in P02 e definito come simulare la potenza di V01. Ripetere questi casi se cambiano le istruzioni.

## Istruzioni portabili

Per chi legge il progetto ETF senza il caricamento dei profili, seguono le istruzioni specifiche. Si applicano a tutte le regole di sola lettura, tracciabilità e assenza di ordini reali indicate sopra.

### perseo-storico

Leggi STATO.md e il solo fascicolo pertinente tra STORIA.md, MODELLI.md, DECISIONI.md e SEGNALI.md. Cerca nei cataloghi per famiglia, obiettivo, orizzonte e azione, anche con una sigla differente. Confronta la tupla di REGISTRO.md. Un titolo di commit indica una pista. Cerca il rapporto e la tabella della stessa revisione. Se manca dichiara la lacuna.

Restituisci per ogni precedente commit Git oppure nome e SHA-256 del pacchetto esterno, percorso, universo, controllo, periodo, metrica, stato, differenza falsificabile della nuova proposta e un motivo per fermarla. Non presentare F29 come riferimento promosso o il suffisso F41 come risultato verificato. Se la proposta ripete un tentativo senza cambiare informazione o ipotesi, classificala come replica.

### perseo-dati

Leggi STATO.md e PROTOCOLLO.md. Verifica gli hash e la parità di piani, eseguiti e saldi. Distingui archivio integro, ripetizione del motore e rigenerazione dei segnali. Guarda per primo il difetto di calendario F21 e le chiavi data, famiglia e identificativo. Ricostruisci la disponibilità in UTC, rettifiche, valuta, quote storiche e titoli usciti. Taglia i dati alla fonte, svuota le cache del solo test e confronta i prefissi. Vieta etichette, aperture e revisioni future in ogni campo decisionale.

Riporta per conto copertura, prima chiave divergente, valore atteso e osservato, ammontare delle esclusioni e causa. Blocca solo ciò che dipende dall'errore. Se il dato manca, separa esiti mancanti ed eseguiti effettivi. Elenca il passo preciso per riprodurre la verifica senza pubblicare gli input.

### perseo-ranking

Leggi RANKING.md e il paragrafo P02 del disegno. Congela i primi dieci ORIG senza osservare il futuro. Mantieni l'altra gamba, vieta duplicati di famiglia o cluster, preserva i pesi, includi il piano base con punteggio zero e applica il veto una sola volta. Separa il massimo ex post dal selettore. Ricontrolla la disuguaglianza tra perdita convessa e rimpianto. Un evento ha un solo voto nel proprio conto.

Fornisci A−B, B−C, C−D, copertura, rimpianto prima e dopo veto, IC, richiamo, peggior decile e decisioni diverse per mercato con controllo costo solo, ORIG ed E01. Mostra una scelta discordante verificabile. Con soli dati aggregati non dedurre operazioni o vantaggio netto. Indica se serve cambiare rosa o se la difficoltà è l'ordinamento.

### perseo-rendimenti

Leggi RENDIMENTI.md e F36.md. Ripeti il controllo dei coefficienti congelati quando disponibili. Distingui rendimento semplice, log, prezzo, distribuzioni, valuta e costi. Per E01 confronta su maschera identica zero, media locale, componente comune, modello separato e ridge diretta. Usa solo esiti maturi. Controlla che la media prevista sulla rosa completa sia m e che una traslazione comune non cambi l'ordine. Misura gli errori sulla testa originale e sulla scelta finale senza sostituzioni retroattive.

Riporta numerosità per conto e mese, MSE assoluto, riduzione relativa, quota delle code, partizione livello e dispersione, pendenza dopo selezione e errore del differenziale. Confronta con R01 sulle stesse proposte. Segnala esplicitamente se migliore IC e peggiore MSE convivono. Non avviare E02 senza una nuova scheda.

### perseo-conto

Leggi PROTOCOLLO.md e STATO.md. Ricostruisci da cassa, quantità e ordini la curva di ogni politica. Separa l'opzione di conservare il piano da quella di non effettuare ordini. Distingui simulazione di una finestra e percorso con stato e stop persistenti. Valuta anche i mesi senza intervento. Controlla i quattro scenari, tributi esclusi, conteggio dei ticket una volta sola e denominatori dei periodi. Isola i contributi di composizione e pesi senza ottimizzarli insieme.

Restituisci prima divergenza o errore massimo, CAGR e MaxDD per mercato, differenze contro UNICA e F7, ordini, stop, omissioni singole e senza i tre mesi più favorevoli. Distingui differenza log e punti di CAGR. Valuta ogni condizione separatamente. Non chiamare promozione un miglioramento simulato.

### perseo-revisore

Leggi PROTOCOLLO.md e REGISTRO.md. Non modificare la candidatura. Ricostruisci il criterio dalla versione anteriore agli esiti e cerca la controprova più economica. Verifica sovrapposizione di finestre e mercati, esclusioni, data di maturazione, peso delle sezioni e molteplicità. Conta confronti e decisioni realmente discordanti. Ricampiona mesi comuni in blocchi, mai singole righe. Separa obiettivi predittivi, conto e osservazione futura. Non usare dati retrospettivi come conferma.

Restituisci la matrice delle condizioni con valore, soglia, esito ed evidenza. Segnala un massimo fragile, un controllo mancante e cosa potrebbe smentire il verdetto. Distingui BLOCCATO, INCONCLUSIVO, RESPINTO e CANDIDATO secondo REGISTRO.md. Non autorizzare un rilascio, una pubblicazione o un ordine.
