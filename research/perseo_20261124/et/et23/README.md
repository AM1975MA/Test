# Perseo ET23 · Quando la discesa rallenta

**14 dicembre 2026 · Ricerca storica.** La regola generale di rialzo in O8 non supera la verifica. Sui due titolari di Perseo c'è un indizio più circoscritto. Dopo il passaggio da O7 a O8, il vantaggio medio sul compagno è positivo fino al piano seguente, negativo a 21 sedute. Le bande comprendono zero. Nessuna modifica di UNICA, Q2, Q3, E14, D o V01.

[36 casi O8](risultati/casi.csv) · [87 confronti fra piani](risultati/D_comuni.csv) · [Bande primarie](risultati/bande.csv) · [Coppie](risultati/C_gruppi.csv) · [Previsioni](risultati/C_previsioni.csv.gz) · [Verifiche](risultati/verifiche.csv)

## Come leggere la geometria

Si usano gli assi di ET18. V è la pendenza su 21 log chiusure. R è lo squilibrio fra i quadrati degli scarti positivi e negativi degli ultimi dieci rendimenti rispetto alla pendenza nota alla vigilia di ciascuno. A è la variazione di V in cinque sedute divisa per cinque. R positivo può anche indicare una perdita inferiore a quella suggerita dal trend. Gli assi sono normalizzati come in ET18. I segni stretti escludono gli zeri e i dati insufficienti. Il controllo con la fascia ±0,15 richiede tre assi fuori dalla fascia.

| Stato | V | R | A | USA | Europa | TR |
|---|---|---|---|---:|---:|---:|
| 1 | + | + | + | 12/23 | 13/29 | 7/16 |
| 2 | + | + | − | 4/7 | 3/4 | 6/6 |
| 3 | + | − | + | 2/4 | 3/6 | 3/9 |
| 4 | + | − | − | 14/22 | 24/35 | 13/23 |
| 5 | − | − | − | 22/35 | 20/26 | 15/27 |
| 6 | − | − | + | 1/2 | 3/4 | — |
| 7 | − | + | − | 4/9 | 3/4 | 5/10 |
| **8** | **−** | **+** | **+** | **10/12** | **6/7** | **11/17** |

Rialzi su esiti osservabili dei titolari, da apertura a successiva apertura di piano M, gennaio 2022–ottobre 2026. Un titolare europeo e sei TR con assi incompleti non compaiono negli otto stati. M termina al successivo piano T00, anche se intermedio. In 18 dei 58 mesi TR è prevista una revisione nello stesso mese. Cinque dei 17 casi O8 di TR terminano così. Le ultime origini prive di un termine non vengono convertite in perdite. [Tutti gli orizzonti e i campioni](risultati/ottanti.csv).

### Correzione del conteggio iniziale

A 21 sedute i conteggi sono **10/12, 6/7, 10/17**. Il precedente 11/18 per TR non è riproducibile con i tre segni stretti dei dati ET18. Non è stato identificato un diciottesimo caso valido. IE00BF16M727, il 3 maggio 2024, guadagna lo 0,59% fino al 10 maggio e perde l'1,79% a 21 sedute. È l'unico cambio di segno fra M e 21 nei 17 casi TR. La fascia neutra restringe i risultati M a 8/10, 3/4 e 8/12. Se si richiede l'intera rosa osservabile, su TR rimangono 6/12 a M. Sulle precedenti date 2020–21 i rialzi O8 a M sono 3/5, 2/5 e 1/3.

## ET23 · Verifica fuori dalla rosa

Le 36 osservazioni su titolari corrispondono a soli 20 mesi di calendario distinti fra i tre panieri. Sui titolari, il confronto descrittivo di O8 con O5–7 a M è 83,3% contro 58,7% negli USA, 85,7% contro 76,5% in Europa e 64,7% contro 54,1% su TR. Le date non coincidono. Invece il test principale confronta nella stessa data gli ETF D2 esterni all'intera rosa e al gruppo dei titolari. Ogni data con entrambi i gruppi osservati pesa uguale. La colonna Δ è la differenza in punti percentuali fra le quote di rialzi. La media è per data anche quando la numerosità cambia.

| Mercato | Date M | O8 M | O5–7 M | Δ M e banda simultanea 95% | Δ 21 e banda simultanea 95% |
|---|---:|---:|---:|---:|---:|
| USA | 46 | 50,1% | 54,4% | −4,29 [−16,84 / +8,26] | −3,38 [−17,09 / +10,32] |
| Europa | 41 | 55,0% | 57,9% | −2,88 [−17,34 / +11,58] | +0,72 [−12,43 / +13,87] |
| TR | 49 | 45,4% | 53,1% | −7,73 [−19,39 / +3,94] | −2,05 [−11,86 / +7,77] |

Fallisce già il criterio di segno. Sono 4.257 osservazioni O8 confrontabili a M, con esposizioni e date correlate. Il vicino per pendenza e volatilità modifica i differenziali a −9,14, +1,66 e +0,30 punti. Correzione simultanea su sei confronti con massimo standardizzato e 12.000 bootstrap sincronizzati a blocchi circolari di sei mesi. Controlli a tre e dodici. Nessuna banda primaria a sei mesi esclude lo zero. Le differenze negative non provano un segnale ribassista.

**Memoria della finestra.** Fra gli esterni in O8 osservabili, la pendenza torna positiva dopo cinque chiusure nel 61,1%, 61,4% e 63,0% dei casi. Anche imponendo il prezzo fermo lo farebbe nel 56,7%, 51,8% e 56,0%. I vecchi prezzi escono dalla regressione. Una svolta del filtro da sola non dimostra l'inversione economica. [Memoria](risultati/memoria.csv) · [Sensibilità e controlli](risultati/confronti.csv) · [Dinamica](risultati/dinamica.csv).

## ET23B e C · Che cosa aggiunge O8 ai titolari

La correzione di Q2 si impara all'inizio di ogni trimestre dagli errori firmati già maturi, divisi per la numerosità più 20. Si parte sempre dalle probabilità Q2 di ET18. Nel confronto sui due titolari, il guadagno medio di Brier è espresso in millesimi a parità di date. Positivo indica minore errore di probabilità.

| Mercato | Solo O8 contro Q2 a M | O5–8 contro Q2 a M | Separare O8 da O5–7 rispetto a O5–8 a M | Stessa separazione a 21 |
|---|---:|---:|---:|---:|
| USA | +3,76 | +5,29 | −0,40 | +0,42 |
| Europa | +0,38 | +8,33 | −3,77 | −3,11 |
| TR | +3,21 | +0,79 | +0,79 | −1,85 |

Il vantaggio di isolare O8 sul gruppo ribassista è negativo in quattro celle su sei. Correggere solo O8 cambia dieci previsioni direzionali a M, con due risposte corrette in più negli USA e saldo nullo altrove. A 21 il saldo TR peggiora di due. Su M, omettendo il 2025 da stima e verifica, la correzione rispetto a Q2 sui soli O8 europei passa da +6,24 a −11,88 millesimi. [Taratura](risultati/B_taratura.csv) · [Omissioni](risultati/B_omissioni.csv) · [Confronti su tutti i titolari](risultati/C_modelli.csv).

**Confronto fra titolari.** Nei 22 piani con un solo O8, esso supera il compagno a M in 5/10 negli USA, 2/5 in Europa e 2/7 su TR. Scarti medi rispettivamente −3,63, −0,46 e −4,99 punti. Ad esempio il 2 dicembre 2025 IWM sale dell'1,32% ma il compagno guadagna il 37,48%. Prevedere un rialzo non basta a decidere i pesi.

**Entrambi in O8.** La coppia equiponderata sale in 1/1, 1/1 e 4/5 piani a M e a 21. Sono sei mesi di calendario distinti e sette piani, tutti senza previsione comune di D. Il 2 febbraio 2022 su TR entrambi scendono, con un saldo medio del −2,87%. I sei guadagni su sette resistono a un giorno di ritardo a M. Quando entrambi hanno V negativa e almeno uno è fuori da O8, i rialzi della coppia sono già 15/17, 9/10 e 6/11 a M. Su tutte le possibili coppie esterne osservate alle stesse date confrontabili, il vantaggio di frequenza del doppio O8 è −7,55, +2,10 e −8,26 punti. [Casi della coppia](risultati/C_piani.csv) · [Coppie esterne](risultati/C_esterni.csv).

## ET23D · Le tre sedute precedenti

O7 e O8 condividono pendenza negativa e residuo positivo. Fra le due letture l'accelerazione passa da negativa a positiva. Le due letture sono distanti tre sedute. Dei sei casi sui piani dal 2022 solo uno ha il passaggio diretto nell'ultima seduta. I sei casi coprono appena quattro mesi di calendario distinti. I sei esiti sono tutti positivi a 5, 21 e M, tre su sei a 10. Tre casi sono concentrati nel luglio 2022. Nel 2020–21 la proporzione a M è 3/4, con EXV9.DE a −4,35% nel giugno 2021.

**Controllo tra piani.** Mantenendo fermi i due nomi iniziali, si prende la prima corrispondenza per ETF e piano nelle sole sedute interne. Si escludono i segnali simultanei del compagno. Le 87 coppie di esiti hanno osservazioni sia a M sia a 21. Lo scarto è il rendimento del titolo meno quello del compagno, a uguale peso per episodio, in punti percentuali. La colonna senza massimo esclude il migliore scarto a M in ciascun mercato.

| Mercato | Piani / episodi | Vittorie M | Scarto M | Mediana M | Senza massimo M | Vittorie 21 | Scarto 21 |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 31 / 34 | 20/34 | +2,50 | +0,97 | +1,74 | 16/34 | −1,11 |
| Europa | 28 / 30 | 18/30 | +0,69 | +1,29 | +0,43 | 14/30 | −0,17 |
| TR | 20 / 23 | 12/23 | +1,13 | +0,98 | +0,42 | 11/23 | −0,21 |

Restano in mediana 19, 15,5 e 22 giorni di calendario al piano successivo. La seconda misura segue gli stessi strumenti per 21 sedute, anche oltre il rinnovo della coppia. Non si può attribuire l'effetto alla sola durata. Le bande esplorative simultanee al 95% per M sono [−0,82 / +5,82], [−0,96 / +2,34] e [−2,81 / +5,07] punti. Blocchi sincronizzati di sei mesi sui 58 mesi, sei scarti, con aggregazione per mese di origine del piano. Sono controlli aggiuntivi successivi alla lettura. Su TR, con la fascia neutra il vantaggio a M diventa −0,17 punti e ponderando i piani anziché gli episodi quello a 21 diventa +0,22. Negli USA UNG il 9 giugno 2025 perde 14,41 punti relativi a M. Si contano più osservazioni correlate e le date dei piani non sono mai state spostate.

[Prospetto completo](risultati/D_passaggi.csv) · [Bande supplementari](risultati/D_sensibilita.csv) · [Prima osservazione per piano](risultati/D_episodi.csv)

## Replica e limiti

Python 3.12.16 con [dipendenze](requirements.txt). Nella cartella et23 eseguire `sh replica.sh`. Le 41 impronte di dati e risultati sono in [CALCOLI.sha256](CALCOLI.sha256). I file dati/esterni usano identificativi numerici locali, assi e rendimenti arrotondati a dieci decimali con verifica del segno. Nessuna serie di quotazioni originali. Per la ricostruzione facoltativa con le directory private et18 ed et20 nella stessa radice, eseguire prima `python codice/estrai.py /percorso/radice` e `python codice/eventi.py /percorso/radice`. D.csv riprende il registro ET20. [Impronte originali](INPUT.sha256).

La replica da dati privati restituisce gli stessi 41 file. Ricalcolati 2.651 stati ET18 e 10.604 etichette su 247 piani, inclusa l'ultima data europea non valutata. Verifiche a prefisso, controllo con una seconda formulazione di 3.480 probabilità e confronto con enumerazione esplicita su 291 gruppi di coppie. Nessun revisore esterno. Il segnale storico era già stato osservato. ET23B, C e D sono approfondimenti post hoc. Anche la prova estesa condivide le date col campione di scoperta. Dati D2 ricostruiti, disponibilità iniziale, composizione e rettifiche storiche non certificate. Valute locali, rendimenti semplici lordi tra aperture senza costi, fiscalità o difese. Nessun CAGR simulato o ordine.

**Prossima ipotesi da congelare su dati nuovi.** Osservare il primo 7→8 di un solo titolare rispetto al compagno, confrontando la scadenza del piano con un orizzonte fisso di durata analoga. Registrare anche i giorni residui, le astensioni, O7 persistente e O8 persistente. Distinguere il valore predittivo dall'eventuale costo di cambiare i pesi. Nessuna automazione avviata.
