# Perseo · ET161 A–E · 19 dicembre 2026

**Il modello a cinque sedute non mostra una durata del vantaggio comune ai tre mercati.** Negli USA il decimo superiore supera mediamente il controllo nelle prime tre finestre, ma il segno individuale è debole. In TR il vantaggio del test mensile non si conferma sulle origini giornaliere. Nessuna modifica a UNICA o agli altri layer.

[Protocollo](https://github.com/AM1975MA/Test/blob/20507fcb78bcae4569f744831c72e2f119583cd7/docs/perseo/esperimenti/2026-12-19_ET161ABCDE_v1.md) · [Impronte prima della misura](https://github.com/AM1975MA/Test/blob/0daaae5c2848c40cf1341aeb269f18c5d7b77f5e/research/perseo_20261124/et/et161/locked.sha256)

## A · Dati e obiettivi

Per ogni apertura, ogni ETF del piano P01 attivo e ciascuna durata h, la variabile da prevedere è la media dei logaritmi dei rapporti fra le prime h chiusure e la stessa apertura di ingresso. Previsione emessa con dati fino alla chiusura precedente. La direzione positiva richiede una stima sopra zero. Nessuna coppia di ticker. Un ETF può comparire in più panieri. P01 si applica dall’apertura del piano fino al rinnovo escluso, con ultimo piano fino a ottobre 2026.

| Mercato | Date | Ticker | Segnali | Validi a 5 | Validi a 20 |
|---|---:|---:|---:|---:|---:|
| USA | 689 | 72 | 48.919 | 48.919 | 48.919 |
| EU | 697 | 124 | 72.634 | 71.123 | 68.093 |
| TR | 698 | 1.302 | 644.080 | 609.391 | 541.843 |

Gennaio 2024–settembre 2026, 765.633 segnali per modello. Acquisiti tutti gli idonei. Per la misura si richiedono apertura, chiusure e volumi finiti positivi fino all'orizzonte. I 106.778 esiti mancanti a 20 sedute possono distorcere il campione, soprattutto in TR. Ottobre separato aggiunge 27.941 previsioni, con 26.938 esiti a 5 e 13.805 a 20. Storico già usato. Investibilità e rendimenti totali da verificare.

## B · Memoria cumulativa

Dati e modello di ET160. Rendimenti passati a 5, 21 e 63 sedute, volatilità delle variazioni logaritmiche a 21, drawdown a 63 e area passata a 21. Media, imputazione e scala dal training, limite a 5 deviazioni standard. Boosting a istogrammi, 40 iterazioni, 7 foglie, minimo 40, tasso 0,06, L2 pari a 1. Primo ingresso di ogni mese, tutte le origini dal 2022 con ultima chiusura già maturata. Ogni giorno si emette una nuova previsione. Il controllo usa solo le origini di rinnovo in training e prevede sulle stesse giornate. Le 918 finestre (34 mesi per 3 mercati per 9 modelli) sono state ricontate dai prezzi e dai piani, senza scarti di memoria.

A 5 sedute l'errore quadratico medio in radice, in punti di log rendimento, scende dal controllo mensile al modello giornaliero da 1,702 a 1,658 USA, da 1,382 a 1,274 EU e da 1,521 a 1,457 TR. Il modello giornaliero resta sopra l'errore della propria media storica cumulativa in tutti e tre i mercati. Il controllo mensile ha la stessa maturazione di ET161 e non replica la scadenza del piano usata in ET160.

## C · Previsione del segno

Accuratezza bilanciata in percentuale, media di sensibilità e specificità, su tutti i 658.855 percorsi comuni a 20 sedute. Ogni riga cambia l'obiettivo di addestramento. L'ultima riga cambia solo la frequenza dei dati di addestramento.

| Sedute | USA | EU | TR |
|---|---:|---:|---:|
| 1 | 50,90 | 50,01 | 50,11 |
| 2 | 49,49 | 49,76 | 50,05 |
| 3 | 47,84 | 49,85 | 50,00 |
| 5 | 47,32 | 50,86 | 48,53 |
| 7 | 46,73 | 51,21 | 47,79 |
| 10 | 46,35 | 50,98 | 48,24 |
| 15 | 44,62 | 49,41 | 46,81 |
| 20 | 45,16 | 48,54 | 47,28 |
| 5 · mensile | 48,39 | 50,46 | 49,33 |

Sugli esiti disponibili a 5 senza richiedere 20 sedute valide, le accuratezze sono 47,32%, 50,82%, 48,44%. I falsi positivi sono rispettivamente 12.096, 5.050 e 63.764 e i falsi negativi 13.500, 31.724 e 265.452. Le percentuali vicine o inferiori al 50% non giustificano una regola di inversione scelta dopo aver visto i risultati.

## D · Quanto resta del segnale iniziale?

Ogni giorno selezioniamo prima degli esiti il 10% superiore, arrotondato in alto, senza sostituire i percorsi mancanti. A parità di data iniziale il gruppo resta lo stesso nei quattro periodi. Ogni colonna misura il rendimento semplice incrementale oltre la media degli idonei riponderata secondo le fasce di volatilità dei selezionati validi. Decili giornalieri determinati prima degli esiti, volatilità mancante in classe distinta. Peso uguale per data, valori in punti percentuali lordi.

| Mercato | 1–5 | 6–10 | 11–15 | 16–20 | Cumulato 1–20 |
|---|---:|---:|---:|---:|---:|
| USA | +0,092 | +0,098 | +0,104 | −0,044 | +0,237 |
| EU | −0,055 | +0,005 | −0,022 | −0,004 | −0,077 |
| TR | −0,007 | −0,054 | −0,040 | −0,028 | −0,139 |

I cumulati sono misurati dall'apertura. La somma dei differenziali non equivale al rendimento composto. Il profilo USA non è monotono. Nessuna emivita stimabile con affidabilità. Sulle origini distanziate di 20 sedute il secondo blocco è positivo in 16 sfasamenti su 20 USA, 11 EU e 5 TR. Gli sfasamenti condividono dati.

Nel confronto esplorativo su 641.355 percorsi validi a 25 sedute, il vantaggio USA nelle cinque sedute dopo l'orizzonte è massimo a h=3 (+0,158 punti), a h=15 scende a −0,001 e a h=20 a −0,047. I massimi EU (+0,027 a 10) e TR (+0,089 a 20) non coincidono con quello USA.

## E · Robustezza

Intervalli al 95% complessivo, 5.000 bootstrap circolari di 42 sedute intere, correzione Bonferroni su sei confronti. Decadimento positivo significa che il primo blocco supera il secondo.

| Mercato | Scarto 6–10 | Decadimento da 1–5 a 6–10 |
|---|---|---|
| USA | +0,098 [−0,095 a +0,324] | −0,006 [−0,179 a +0,165] |
| EU | +0,005 [−0,097 a +0,104] | −0,060 [−0,159 a +0,037] |
| TR | −0,054 [−0,209 a +0,113] | +0,047 [−0,071 a +0,181] |

Tutti gli intervalli includono zero. Con la sola volatilità nota gli scarti 6–10 sono +0,098, +0,015 e −0,075. Il controllo addestrato sui soli rinnovi ottiene +0,127, +0,001 e +0,024 sulle stesse giornate. Le differenze fra training giornaliero e mensile sono incerte. Sui soli 33 ingressi di rinnovo il modello giornaliero ottiene −0,010, −0,028 e −0,057. In USA la selezione può distinguere in parte i risultati relativi pur sbagliando il segno assoluto. La correlazione media giornaliera fra previsioni e area a cinque sedute è solo 0,021 USA, −0,002 EU, −0,005 TR.

**Ripresa proposta.** Separare l'effetto del calendario da quello del training fissando modello e target a cinque giorni. Confrontare rinnovi e altre sedute su date nuove, con stessa copertura e controllo per volatilità. Nessuna promozione o simulazione del conto.

## Replica e lettura

Dalla directory superiore eseguire bash et161/replica.sh per rigenerare tabelle e HTML dai tre NPZ congelati. La variante full riaddestra e controlla i dati con gli input privati elencati in inputs.sha256. Nei file NPZ day[i] e tick[j] identificano il segnale. H elenca gli orizzonti di p e base. 0 indica il controllo mensile a cinque sedute. y segue le prime otto colonne e R contiene i 25 rendimenti cumulati. quality.csv distingue full (esiti disponibili a h), common (validi a 20), renew (soli rinnovi) e oct. skill è uno meno il rapporto fra errori quadratici medi rispetto alla media storica. segments.csv contiene gli scarti successivi a h, con next5_common sul campione a 25. intervals.csv distingue i confronti primari. calendar, curve, uncertainty e decomposition sono diagnostiche esplorative. I CSV riportano frazioni. Le stime sono simulate su storico e non costituiscono rendimenti operativi.
