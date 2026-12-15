# ETF · Perseo | Guida alla prossima ricerca

**Regola permanente di Perseo · 16 dicembre 2026.** A ogni sessione di ricerca o modifica salvare sempre tutto il lavoro del progetto su [AM1975MA/Test](https://github.com/AM1975MA/Test), senza attendere promemoria. Ripartire dall'ultimo commit verificato del ramo di ricerca indicato nel registro. Prima di calcolare i nuovi esiti depositare la scheda della prova. Salvare progressivamente codice, configurazioni, ipotesi, input redistribuibili, previsioni, ordini simulati, risultati anche negativi o parziali, controlli, rapporti e istruzioni di replica. Aggiornare registro e stato di ripresa. Per dati riservati o con diritti di redistribuzione incerti salvare in Test fonte, versione, impronta SHA-256 e procedura di ripristino, mantenendo gli originali nell'archivio privato autorizzato. Verificare sul remoto ramo, commit e file prima di dichiarare concluso il lavoro. Comunicare il collegamento al commit e ogni eventuale elemento ancora da sincronizzare. Se il deposito fallisce, conservare un pacchetto recuperabile e riprendere la sincronizzazione alla prima occasione.

**14 dicembre 2026 · [ET25 e ET25B](../../research/perseo_20261124/et/et25/README.md).** La traiettoria tridimensionale non supera il controllo sugli stessi tre punti. Nessuna serie supera tutti i criteri. [Indice](../../research/perseo_20261124/et/et25/risultati/indice21.csv). UNICA invariata e [phase1](phase1.md) sospesa. Per replicare usare il ricalcolo a precisione estesa.

**14 dicembre 2026 · [ET24, singoli ETF](../../research/perseo_20261124/et/et24/README.md).** [phase1](phase1.md) sospesa a ET23D. Nessun filtro di UNICA su dati e fit. Su 1.134 serie con almeno 36 mesi, 271 migliorano nel Brier e 240 nell'errore sul rendimento. Nessun vantaggio robusto a 21 sedute dopo la correzione congiunta. Nessuna integrazione nella strategia. [Indice dei 2.083 strumenti](../../research/perseo_20261124/et/et24/risultati/indice21.csv).

**14 dicembre 2026 · [ET23, ottanti](../../research/perseo_20261124/et/et23/README.md).** UNICA invariata. L'ottante 8 da solo non supera il controllo a parità di data. Approfondimento esplorativo su 87 casi tra piani. Dopo 7→8 il rendimento medio rispetto al compagno è positivo al rinnovo del piano nei tre mercati, negativo dopo 21 sedute, con bande che comprendono zero. Nessuna modifica di Q2, Q3, E14, D e V01. [Ricerca e replica](https://github.com/AM1975MA/Test/tree/5e74ffbcacd9241291948c922f2abd76fb1f7fef/research/perseo_20261124/et/et23).

**14 dicembre 2026 · [ET22 ed ET22B](../../research/perseo_20261124/et/et22/README.md).** UNICA resta il riferimento. Il secondo modello di affidabilità con fase e residuo intercetta 31, 26 e 26 errori mensili su 62 avvisi rispettivamente negli USA, in Europa e su Trade Republic. La sola incertezza di Q2 ne segnala 34, 29 e 32. Candidatura respinta. [Studi ET10–ET22, procedure e risultati](../../research/perseo_20261124/et/README.md) · [Calcoli congelati](https://github.com/AM1975MA/Test/tree/8624784daa7dd77f4fd0e07046b49f56bf1a9e0a/research/perseo_20261124/et/et22).

**12 dicembre 2026 · USA, Europa e Trade Republic (TR)**

**Prima decisione.** Tenere F7 come riferimento storico e F29 UNICA come candidata parallela. Prima di addestrare un altro modello, ricostruire gli ordini e misurare quanto rendimento può recuperare una diversa scelta tra i primi dieci nomi a parità di pesi. Oggi nessuna delle 16 alternative dello schermo F36 supera tutte le condizioni.

| Cosa vuoi fare | Leggi per primo | Poi |
|---|---|---|
| Riprendere il lavoro | [Stato, risultati e dipendenze](STATO.md) | [Registro delle prove](REGISTRO.md) |
| Capire perché cambiare metodo | [Analisi numerica dei 56.622 esiti F36](F36.md) | [Decisioni e calibrazione F7–F27](DECISIONI.md) |
| Pianificare i test | [Disegno e misura del margine recuperabile](../superpowers/specs/2026-12-12-perseo-design.md) | [Piano passo per passo](../superpowers/plans/2026-12-12-perseo.md) |
| Migliorare i primi nomi | [Ranking R01](RANKING.md) | [Regressione E01](RENDIMENTI.md) |
| Verificare la strategia | [Protocollo, costi e conferma](PROTOCOLLO.md) | [Agenti e prove di accettazione](AGENTI.md) |
| Evitare di ripetere una prova | [Storia fino a OLC](STORIA.md) · [Modelli U e M](MODELLI.md) | [Dati e segnali, inclusi FFT, curvatura e Longbridge](SEGNALI.md) |
| Ritrovare un rapporto | [Catalogo di rami e documenti](indice/README.md) | [Base storica](https://github.com/AM1975MA/Test/blob/74b4f3a4ecb0163cfce430b401d76ca930db5509/research/perseo_20261124/BASE_PROGETTO_ETF.md) |

## Il risultato che cambia la priorità

A 21 sedute, aggiungere la curvatura geometrica gm21 a LINEARE migliora la correlazione di rango dei primi dieci ETF nei tre conti. La riduzione dell’errore quadratico medio sull’intero universo è +0,59%, mentre nella rosa dei dieci è −0,56%. Entrambi i modelli perdono rispetto alla previsione logaritmica zero. Sono controlli retrospettivi sui coefficienti già stimati. Non autorizzano un cambio della strategia.

## Prima consegna utile

Completare P00 e P01 su una copia verificata dei dati. Consegnare la prima divergenza fra repliche o la tabella di parità e le eventuali differenze tra calendario storico e corretto. Per P02 consegnare quanto valore si perde escludendo i candidati oltre il ventesimo e il decimo posto, poi quanto si perde ordinando male la rosa. Tenere separati esiti calcolati sui dati congelati e test futuri ancora da eseguire.

Nessun ordine reale. Le soglie dei nuovi esperimenti sono proposte di ricerca. Non costituiscono una previsione dei risultati futuri.
