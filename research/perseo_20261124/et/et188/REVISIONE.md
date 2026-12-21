# ET188 · Evidenza e verifiche

## Sequenza

- [Protocollo prima dei risultati](https://github.com/AM1975MA/Test/commit/8dc1d52def69ef3968bfa6e8a1158c8a85d55efc). Sedici basi e 21 modalità incluse le tre ricalcolate. Gli esiti delle strategie di partenza erano già noti per altre prove.
- [Motore e segnali](https://github.com/AM1975MA/Test/commit/1ee763bd6faa8e244005efc132be1065847e057d) e [misure](https://github.com/AM1975MA/Test/commit/1613aac9eafd6e0f2785d73b26998c199513a862). Usiamo il broker D2 di ET186 e le 18 modalità di ET187. La strategia mantiene i parametri originari. F7 usa il proprio tetto g7. Per i modelli con scambio il segnale positivo segue l'identità dell'ETF. Nessun ritorno a due investimenti quando la concentrazione ne esclude uno.
- [Risultati TR](https://github.com/AM1975MA/Test/commit/82525cf08c09dc60ca097df2d917bf9919cfdf54) e [ipotesi supplementare di omissione](https://github.com/AM1975MA/Test/commit/66462d3601be6a9a887d00e15fca331ee3e4f2db). Il controllo di ogni singola settimana è esplorativo. Risultati insieme al [controllo USA](https://github.com/AM1975MA/Test/commit/0377a285dcfb8c5eb7e38e5cea1fa7c9d24f0c65).
- [Controllo EU e inferenza simultanea](https://github.com/AM1975MA/Test/commit/63aff51a6065f329b9b645c67beb5d9531dc1c0a). Nessuna nuova ottimizzazione. Nessun cambiamento a V01.

## Integrità del confronto

I dati coprono i calendari locali dei tre mercati. Panieri stratificati, 210 di sviluppo e 90 di verifica per area. Il catalogo è escluso dall'apprendimento. I segnali nativi usano il calendario di ET186 per il rischio e le opportunità e le sole aperture extra per la persistenza. Le 3.570 stime mensili usano dati conclusi prima della prima apertura locale del mese. La data di stima non implica che l'idoneità storica del catalogo sia stata certificata dal broker. Prima dell'uso su dati nuovi restano da verificare idoneità, titoli cessati, ISIN, distribuzioni, spread, cambio, convenzioni di esecuzione e qualità dei dati integrati D2.

In ogni mercato abbiamo confrontato le componenti originarie disponibili con ET184 ed ET185, e replicato integralmente le 18 modalità del genitore DIN di ET187 sui 91 conti, in quattro scenari. Sulle tre modalità con calendario, la ristima di DIN riproduce gli avvisi e le attivazioni di origine. Stesso capitale preesistente per la stessa ricetta, rivalutato all'apertura iniziale del periodo. I costi di esecuzione sono simulati al 15 o 30 per diecimila per lato più una unità per ordine. La variante con ritardo sposta di una seduta gli ordini. La prova combinata impiega insieme costo doppio, ritardo e 10 punti base supplementari sugli stop.

| Area | Percorsi nei quattro scenari | Eseguiti simulati compresa la storia iniziale | Massimo errore assoluto di patrimonio |
|:---|---:|---:|---:|
| [TR](out/audit_TR.csv) | 122.304 | 54.417.868 | 3,21 × 10⁻¹⁰ |
| [USA](out/audit_USA.csv) | 122.304 | 51.203.844 | 4,66 × 10⁻¹⁰ |
| [EU](out/audit_EU.csv) | 122.304 | 42.611.352 | 1,17 × 10⁻¹⁰ |

Gli errori sono limiti arrotondati per eccesso. Si controllano disponibilità dei prezzi, appartenenza al paniere, costo di ogni ordine, prezzi degli stop, quote e liquidità, patrimonio e azioni. Per sequenze identiche si verifica l'identità del patrimonio e si riusa la riconciliazione. Le 366.912 simulazioni includono duplicati economici. Le omissioni aggiungono 3.374 ricalcoli effettivi. Le attività generate sullo stesso conto a seguito di cambiamenti di un avviso non si sommano fra loro.

Una controprova indipendente ha verificato il ramo TR dai 54.417.868 eseguiti, con 67.292 sequenze ricontate entro conto, tipo di stop e scenario. Errori inferiori a 4,1 × 10⁻¹⁵ su CAGR, perdita massima e logaritmi mensili. Ha riscontrato le soglie economiche sulle 1.680 righe aggregate TR e le finestre e omissioni contabili su 672 righe. Le verifiche indipendenti riguardano il motore e i confronti TR. Le omissioni di singole azioni e le bande di ET188 sono controlli interni. La replicabilità tecnica non fornisce nuove date di mercato.

## Incertezza

Le 336 combinazioni si confrontano con UNICA, con la propria base e, per le basi, con DIN. Si aggiungono confronti diretti di componente, rimuovendo le coppie già presenti nello stesso ordine. Sono 658 confronti per popolazione, in un'unica famiglia da 1.316. Le due popolazioni sono TR e il gruppo dei 270, senza portafoglio misto. I 4.000 ricampionamenti circolari da 6 mesi, ripetuti a 3 e 12, usano lo stesso calendario per tutti i conti e le stesse estrazioni di ET187. Si ricalcolano i CAGR e le mediane di ogni campione. Le bande al 95% usano il massimo scarto standardizzato di famiglia rispetto all'osservato. La correzione è severa, il campione temporale breve e le correlazioni alte. Non si rifanno apprendimento e selezione delle idee nei ricampionamenti.

La soglia di un punto riguarda il singolo conto. Gli intervalli sulle differenze fra mediane rispondono a una domanda distinta. Il superamento dei filtri sui cataloghi non dimostra superiorità sulle altre composizioni. Le prove a 58 mesi riusano tutti i 34 mesi principali. I prezzi alle aperture non misurano il massimo rischio intragiornaliero. E0013, UNICA con O_7 ed E14 restano ipotesi e controlli di ricerca. Per una promozione occorre una decisione ulteriore dopo un campione nuovo.
