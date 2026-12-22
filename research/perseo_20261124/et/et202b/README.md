# Perseo · ET202B · Selezione tra gli ETF ammessi

22 dicembre 2026 · [Piano antecedente](PIANO.md) · [Liste](LISTA.md) · [Verifiche indipendenti](REVISIONE.md) · [Replica e strumento](RIPRISTINO.md) · [ET202A](../et202/README.md)

**Decisione.** Tenere A come configurazione di riferimento senza restrizioni aggiuntive. La lista B è interessante per le prime posizioni della graduatoria TR e va osservata insieme a X. Nessuno dei 30 confronti supera tutti i criteri economici. UNICA resta il riferimento di strategia, X candidata di ricerca, UO separa il contributo di O_7. Nessun aggiornamento operativo.

## 1. Quali ETF vengono valutati?

Segnali e basi di sviluppo restano globali. Come in ET201 le scelte sono ricostruite a partire da stime archiviate. Gli esclusi continuano a produrre osservazioni. A replica la base di ET202A e di ET201, con gli stessi 500.770 eseguiti L e P. D indica la prova di solo veto già svolta. R usa la stessa lista di D scegliendo i titolari fra gli ammessi prima dei pesi. B applica la stessa riselezione con una diversa lista. B rispetto a R cambia insieme la misura di ammissibilità e il controllo della copertura. Il confronto B con la sola Q corretta isola il punteggio soltanto sulla graduatoria.

## 2. La lista migliora il segnale?

B richiede serie adeguate, almeno 12 esiti conclusi e accordo positivo fra rango previsto e osservato a 20 sedute per singolo ticker. Un rango basso seguito da un rendimento relativo basso può contribuire positivamente. Il punteggio non predice da solo un rialzo. Le verifiche settimanali utilizzano le informazioni fino alla vigilia. Un dato assente non viene recuperato dal futuro. [Flussi](out/lista_settimane.csv) · [Consistenza](out/lista_consistenza.csv)

In 148 settimane B ammette in media 679 dei 1.848 ETF TR. I 4.040 ingressi includono 3.233 rientri. Delle 3.499 uscite, 2.082 dipendono da Q. La correzione delle date influisce su 36 letture TR valide. In due settimane è sospeso ogni acquisto. L’ultima lista storica del 26 ottobre 2026 comprende 968 ETF. [Graduatoria](out/lista_primi10.csv) · [Qualità](out/lista_qualita.csv)

- TR, primi dieci ORIG a pesi uguali sui 24 mesi con dati completi. Rendimento medio lordo a 20 sedute 2,295% con A e 3,945% con B. Differenza +1,650 punti medi, +0,178 mediani. 14 mesi migliori, 3 pari e 7 peggiori. Senza i tre mesi più favorevoli +0,640 punti medi. Nei 34 mesi con gli esiti disponibili +1,164 punti. Il controllo nominale Xetra conferma +1,647 punti. Contro Q corretta +1,383 punti nei 32 mesi completi comuni.
- EU +0,359 punti e USA −0,116 su 34 mesi. La verifica aggiuntiva a blocchi di sei mesi su TR dà un intervallo percentile esplorativo da +0,50 a +2,91 punti. Si ricampionano 34 mesi con i vuoti conservati e si calcola la media dei mesi completi. Nessuna correzione per la ricerca su più ipotesi o per la selezione degli esiti osservabili. [Sensibilità](out/intervalli10.csv)
- Nell’intero gruppo Q gli ammessi B perdono in media 0,204 punti rispetto agli esclusi e prevalgono in 13 mesi su 34. La correlazione di rango sale da 0,121 a 0,138, il rapporto con la deviazione standard scende da 0,332 a 0,317. Il miglioramento riguarda la testa della graduatoria.

## 3. Come vengono riassegnati i pesi?

Al piano ordinario si applicano le priorità U109, le equivalenze e le conferme F7 ai candidati consentiti. Le coppie passano alle procedure di pesatura, agli avvisi settimanali e alle protezioni. Si controllano gli acquisti alla seduta effettiva. Una lettura della lista in sé non genera operazioni. B cambia 18 piani TR su 43, R ne cambia 25. Nella verifica aggiuntiva di B solo 14 piani includono entrambi i titolari fra i primi dieci ammessi a inizio mese. Il portafoglio non replica quei dieci. [Sostituzioni](out/sostituzioni.csv) · [Intersezione](out/incrocio.csv)

Con la lista di rialzi invariata, sostituire gli esclusi ai piani ordinari rispetto al veto D migliora UNICA e UO su L di 4,10 e 3,95 punti e su P di 3,50 e 2,95. Su X perde 6,59 punti su L e 11,63 su P. [Isolamento della riallocazione](out/riallocazione.csv)

## 4. Come cambia il portafoglio?

TR, 2 gennaio 2024 – 2 novembre 2026. Catalogo, CAGR dopo attriti simulati e prima delle imposte. Conti da 10.000 euro con quote intere e distribuzioni lorde separate. L limita gli acquisti al 5% del volume mediano precedente, P all’1% con maggiorazione sulle vendite grandi. Ordine da 1 euro e 15 punti base per lato nello scenario base. [Metriche](out/metriche.csv) · [Confronti](out/confronti.csv) · [Scenari](out/audit_soglie.csv)

| Modello | CAGR A L / P | CAGR R L / P | CAGR B L / P | B migliore su 90 L / P | Mediana differenze B−A in punti L / P |
|---|---:|---:|---:|---:|---:|
| UNICA | 64,52 / 49,71% | 28,95 / 25,49% | 48,95 / 41,53% | 41 / 52 | −1,00 / +1,32 |
| UO | 68,00 / 51,49% | 28,68 / 25,42% | 51,58 / 43,90% | 39 / 53 | −1,94 / +1,40 |
| X | 72,99 / 57,63% | 34,38 / 30,20% | 70,67 / 62,74% | 63 / 77 | +6,07 / +7,26 |

Su X con P l’esposizione media passa da 67,8% a 74,2%. Il calo massimo base passa da 17,13% a 17,11%, Sharpe da 1,738 a 1,706 e Sortino da 5,561 a 4,943. A esposizione giornaliera comparabile rimangono +3,66 punti di CAGR. A rischio stimato comparabile −1,28 punti, contro +5,23 nelle stesse 700 sedute senza riscalatura. Su L i due confronti danno −2,62 e −5,44 punti. [Attività](out/attivita.csv) · [Parità](out/parita.csv) · [Stesse date](out/stesse_date.csv)

Le due diagnosi scalano in modo separato i rendimenti netti giornalieri dei conti al minimo comune di esposizione immediatamente dopo gli ordini di apertura oppure al minimo di volatilità stimata sui rendimenti precedenti, finestra 63 e avvio dopo 20 sedute. Nessuna leva e nessuna commissione di riscalatura. Il rischio realizzato può differire. Sono confronti statistici, senza nuovi ordini simulati.

## 5. Che cosa impedisce la promozione?

Su L il catalogo X con B perde 2,32 punti di CAGR. Su P guadagna 5,10 punti, ma il calo massimo aggiuntivo arriva a 2,40 punti nello scenario ritardato e supera il limite di un punto. Togliendo novembre 2025 dal confronto mensile il saldo relativo cumulato di +9,45% scende a −1,09%. Togliendo fino a tre mesi favorevoli scende a −14,51% su P e a −29,49% su L. Solo 8 e 9 panieri superano individualmente i criteri rispettivamente su P e L. Le bande simultanee al 95% di X con B includono zero. I panieri condividono periodi e strumenti. Nei conti D2 frazionari X con B migliora in 73/90 panieri TR, 16/90 EU e 10/90 USA. [Mesi](out/omissioni.csv) · [Bande](out/bande.csv)

**Correzione tecnica.** Il primo estratto nominale ereditato da ET201 ometteva 45 nuovi codici sui 291 selezionati. I primi conti TR sono invalidati. Estratto OLC108 rigenerato da tutti i piani e verifica obbligatoria di copertura prima di simulare. Le metriche pubblicate usano solo le simulazioni corrette. Dati Xetra, catalogo retrospettivo e vendite considerate eseguibili anche in condizioni di scarsa liquidità. Nessuna prova su eseguiti TR reali.

**Possibile seguito.** Isolare l’uso della prevedibilità per scegliere il sostituto quando una posizione è già da cambiare, preservando il titolare finché valido. Separare i benefici di disponibilità e punteggio con un controllo Q sul conto. Riesaminare su nuove date, anche contro la stessa esposizione e lo stesso rischio.
