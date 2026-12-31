# ETF-RD-G · Quando cambia il primo ETF, cambia anche il gruppo?

31 dicembre 2026 · Perseo ETF · [Ipotesi e perimetro scritti prima dei conteggi](https://github.com/AM1975MA/Test/blob/6ea5f98cf10ada6b722793a9af89f0b7c8fe932f/research/perseo_20261124/et/etf_rd_gruppi/PIANO.md) · [Decisione vigente](https://github.com/AM1975MA/Test/blob/8d75b192f3e58870857e906fb8baa32e33deb33c/docs/perseo/DIREZIONE_ETF_20261231.md) · [F26](../f26/README.md)

**Risultato principale.** Nelle coppie TR in cui cambia il primo, il 17,5% condivide almeno un vicino contro l’1,7% del confronto. Un movimento relativo opposto confermato da entrambi i gruppi compare nel 30,3% contro il 33,5%. Prima di studiare chi anticipa chi è utile separare un cambio di nome da un cambio di esposizione.

La domanda della chat ETF riguarda la parte di informazione ancora inutilizzata nelle correlazioni, nelle anticorrelazioni e nei possibili spostamenti di acquisti tra gruppi. Qui rileggo le graduatorie già salvate. La prova misura quanto le alternative siano diverse al momento della scelta. Non utilizza i rendimenti successivi. Non misura la convenienza economica del cambio.

## Evidenze già disponibili

- [Alfy 01J](../alfy/j01/README.md) e [scomposizione](../alfy/j01/results/clusters.csv), cinque sedute, RESEARCH. In USA la correlazione media di rango fra previsione ed esito è +0,03988 su 290 date. Tra gruppi +0,03491, entro i gruppi +0,00497. L’87,5% è una quota della media della correlazione, non della varianza spiegata o del rendimento. Il divario ha p corretto 0,081. Nel campione TR ricostruito da EU, diverso dal catalogo Perseo, +0,02188 tra gruppi su +0,02427 complessivo in 297 date. La prima componente ha p nominale 0,166. In EU +0,02115 su +0,02496. La proporzione può essere grande anche quando la stima complessiva è imprecisa.
- [Alfy 01K](../alfy/k01/README.md). In USA a cinque sedute il confronto con momentum a parità di permanenza passa da +9,88 punti base lordi a −0,42 netti stimati. L’intervallo nominale al 95% va da −25,55 a +24,70. La capacità di ordinare i candidati e il profitto da sostituzione vanno misurati separatamente.
- [F23](../f23/README.md) usava già dispersione, partecipazione, struttura della correlazione e ritardi dai cinque vicini più correlati. La variante C rispetto alla media storica riduce l’errore quadratico medio TR dello 0,04% sull’intero periodo, del 9,81% nei 22 ordinari e dello 0,20% nel 2022–24. Col ritardo di due sedute l’errore complessivo aumenta dello 0,66%. Solo 32 metà su 90 superano sia H sia la media. Queste variazioni riguardano il modello congiunto. Una variante isolata con i tre ingressi di propagazione supera lo stesso stimatore senza di essi dell’1,89% ma resta peggiore della media dello 0,40%.

## Che cosa contiene F26

L’archivio copre 82 intervalli da gennaio 2020 alla chiusura del 2 novembre 2026. Si usano tutte le terne c1 FULL effettivamente archiviate quando l’osservatore libero proponeva una variazione. Modello, stato, quantità e candidati comuni restano fissati. Varia di zero, una o due sedute la finestra degli input di mercato. Sono tre calcoli alla stessa data, non tre ordini consecutivi. Il campione è condizionato alla disponibilità delle graduatorie. Non è limitato agli ordini accettati da B e non rappresenta tutti i mesi di stallo.

| Universo | Terne | Primo identico | Primo diverso | Date diverse con variazione | Coppie con storia | Gruppi separabili |
|---|---:|---:|---:|---:|---:|---:|
| TR | 53 | 12 | 41 | 31 | 40 | 33 su 28 date |
| USA | 40 | 7 | 33 | 27 | 33 | 25 su 22 date |
| EU | 0 | — | — | — | — | — |

Su TR le finestre variabili si concentrano dal 3 febbraio 2022 al 5 novembre 2024, su USA dal 3 marzo 2022 al 5 marzo 2025. EU non offre graduatorie confrontabili. Nessun risultato è imputato ai mesi privi di terne o alle 90 metà. In TR nessuna delle 41 coppie appartiene alla medesima famiglia W17. Il legame economico può sopravvivere al cambio di famiglia.

Il confronto principale accoppia il primo della finestra corrente e il primo della finestra più lontana che dà un nome diverso. Su TR la correlazione mediana delle due serie è +0,264 e scende a +0,143 tolto l’indice. In 7 casi su 40 la correlazione grezza raggiunge 0,80. I cinque vicini di ogni ETF sono calcolati come in [F23](../f23/collettivo.py) e [F26](../f26/segnali26.py). Le due liste non hanno vicini in comune in 33 casi su 40. Nei restanti sette ne condividono almeno tre. Questo descrive la somiglianza storica, senza identificare ufficialmente i settori.

Per studiare i gruppi escludo le famiglie di entrambi i candidati, dell’uscente e dell’indice. Tolgo i vicini condivisi e richiedo almeno tre famiglie distinte per lato. Le 33 coppie di gruppi così ottenute hanno un criterio diverso dalla semplice assenza di vicini in comune. Calcolo la media dei rendimenti logaritmici dei componenti. Nelle prime 60 variazioni su 65 la correlazione mediana di gruppo su TR è +0,457. Diventa +0,253 sui residui delle due regressioni sull’indice. Passano da due a sette le correlazioni negative. Tra le due metà da 30 sedute il segno residuo cambia nove volte su 33. La composizione è stimata su tutte le 60 variazioni, quindi il taglio in due è un controllo descrittivo interno.

Nelle ultime cinque variazioni, escluse dalla scelta delle correlazioni, nove coppie su 33 hanno rendimenti assoluti di segno opposto. Rispetto all’indice diventano 15. In dieci casi la maggioranza dei componenti di ciascun gruppo conferma il rispettivo verso. Il controllo con il primo diverso più vicino dà 11 casi su 34, con sei correlazioni residue negative. Non si può attribuire il movimento dell’intero gruppo a un singolo ETF.

## Che cosa succede con le altre alternative

Dopo la prima lettura ho aggiunto un controllo descrittivo alle misure di gruppo. In ogni occasione tengo fisso il primo attuale e confronto il secondo nome della coppia con tutte le altre famiglie disponibili nella stessa rosa comune. Uso il primo identificativo valido per famiglia, tolgo le due famiglie in esame, l’uscente e l’indice e applico gli stessi requisiti di storia e di separazione. Nel confronto sui gruppi restano in mediana 814 alternative per proposta TR e 62 USA. Calcolo prima la frequenza tra le alternative disponibili per ciascuna proposta, poi la media delle frequenze. Una proposta con molti ETF non pesa di più. Le alternative non sono prove indipendenti né un confronto bilanciato per punteggio, rischio o liquidità.

| Fenomeno | TR, coppia in esame | TR, altre famiglie | USA, coppia in esame | USA, altre famiglie |
|---|---:|---:|---:|---:|
| Almeno un vicino comune | 7/40 · 17,5% | 1,7% | 9/33 · 27,3% | 19,9% |
| Correlazione residua di gruppo negativa | 7/33 · 21,2% | 24,6% | 8/25 · 32,0% | 35,6% |
| Negativa sui 60 giorni e in entrambe le metà | 3/33 · 9,1% | 15,0% | 7/25 · 28,0% | 25,5% |
| Gruppi ai lati opposti dell’indice negli ultimi 5 giorni | 15/33 · 45,5% | 40,6% | 11/25 · 44,0% | 44,5% |
| Anche la maggioranza su entrambi i lati conferma | 10/33 · 30,3% | 33,5% | 8/25 · 32,0% | 35,0% |
| Conferma e attività sopra la propria media in entrambi | 3/33 · 9,1% | 7,8% | 2/25 · 8,0% | 6,3% |
| Conferma, attività in aumento nel forte e in calo nel debole | 3/33 · 9,1% | 11,0% | 1/25 · 4,0% | 5,9% |

Il dato più utile riguarda la somiglianza. Anche se spesso non c’è un vicino comune, per due nomi che si contendono il primo posto su TR averne almeno uno è più frequente che per le altre alternative. La seconda indicazione è un limite. La rotazione diffusa non distingue chiaramente le scelte di F26 dalle altre famiglie. Con pari peso a ciascuna data TR la frequenza è 30,4% contro 34,5%. Il piccolo scarto sull’attività in aumento in entrambi si inverte col peso per data, da 9,1% contro 7,8% a 7,1% contro 7,7%. Non c’è qui una base per un filtro automatico.

Si tratta di pochi casi selezionati, con finestre sovrapposte, medesimo primo classificato e spesso più decisioni nella stessa data. La scelta dei vicini usa informazioni sugli stessi 60 giorni in cui si misura la correlazione. La liquidità minima deriva dalla mediana nota al piano. I cinque giorni finali sono separati dalla stima delle correlazioni ma partecipano alla graduatoria corrente. Anche un confronto favorevole non sarebbe una prova predittiva indipendente.

## Ipotesi da conservare

**La distinzione più utile per Perseo è fra cambiamento dell’esposizione, anticipazione e convenienza a spostarsi.** Un legame negativo fra due gruppi può aiutare a diversificare anche senza dire quale gruppo salirà. Una rotazione già avvenuta può essere già incorporata nel prezzo. Trasformerei in domanda verificabile soltanto la parte ritardata.

1. Definire i gruppi sulle sole informazioni precedenti e identificare sovrapposizioni di esposizione, valute, coperture, leve e orari di Borsa. Scartare cloni e separare i movimenti comuni. Calcolare prima residui rispetto all’indice, poi verificare se resta qualcosa controllando fattori comuni. Sottrarre la media degli stessi due gruppi costruirebbe artificialmente un’anticorrelazione.
2. Misurare se un indebolimento diffuso in A e una partecipazione crescente in B anticipano uno **scarto futuro B meno A**. Confrontare con A e B presi separatamente, con il verso invertito e con tempi disallineati a blocchi. Una semplice differenza di momentum mascherata da rotazione non aggiunge informazione. Per misurare il contributo specifico della relazione verificare se conoscere A aiuta a prevedere B dopo avere già incluso il passato di B e del mercato, e viceversa. Stimare il contributo dell’attività aggiungendola per ultima.
3. Separare intensità degli scambi e capitale netto. In questo archivio il volume giornaliero moltiplicato per l’apertura approssima il controvalore, non è il controvalore degli eseguiti. Per ogni ETF confronto la media degli ultimi cinque giorni con quella dei venti precedenti, poi uso la mediana delle variazioni relative nel gruppo. Due scambiatori possono trasferirsi quote esistenti senza modificare quelle in circolazione. Per i flussi del fondo servono creazioni e rimborsi o stime con quote corrette e NAV datati. Neppure flussi netti opposti identificano lo stesso investitore. [ICI, mercati primario e secondario](https://www.ici.org/system/files/attachments/pdf/20_rpt_covid2.pdf#page=18). [Beber, Brandt e Kavajecz](https://www.nber.org/papers/w16534) distinguono l’informazione degli ordini settoriali da quella dei prezzi in un altro contesto.
4. Solo dopo la replica dei conti, con dati di prima pubblicazione datati e informazione incrementale verificabile, congelare un eventuale confronto. Per la parte economica confrontare mantenimento, solo costo, volatilità e momentum con permanenza. A parità di quantità realizzabili, includere costi, ritardi e rinuncia ai mesi forti. Tenere qualunque selezione nel ciclo interno, esiti maturi prima dell’addestramento, blocchi esterni cronologici e date nuove per la conferma. Valutare tutte le opportunità del periodo, anche quelle scartate, e tenere il 2022–24 come dettaglio. Le varianti osservate oggi non sono regole di selezione.

**Stato.** Diagnosi esplorativa chiusa. Nessuna riapertura di Alfy, nessuna modifica a F26 B o a F13 Z, nessuna nuova strategia. La prima attività rimane la replica F11 T → F12 F → F13 Z. Nel ricostruire il conto è utile distinguere quanto si guadagna o si perde per esposizione di gruppo e quanto per scelta del singolo ETF, a pesi e costi riconciliati.

## Riproduzione

Usare dalla radice privata di lavoro gli ingressi [F26](../f26/REPLICA.md) con le relative dipendenze F08 e W17. In una directory dedicata salvare [diagnosi.py](diagnosi.py), [verifica.py](verifica.py) e [ingressi.sha256](ingressi.sha256). Assumendo che la directory si chiami rdg, con NumPy e pandas installati, eseguire dalla radice

```bash
sha256sum -c rdg/ingressi.sha256
OPENBLAS_NUM_THREADS=1 python3 rdg/diagnosi.py
python3 rdg/verifica.py
```

[Copertura](copertura.csv) · [Misure complete](aggregati.csv) · [Confronti descrittivi](confronto.csv). Dati di mercato, graduatorie, operazioni e posizioni rimangono privati. Il controllo sintetico verifica le correlazioni residue contro i minimi quadrati e l’invarianza perturbando i dati successivi a lista fissa. Non certifica la disponibilità storica presso il broker. I riepiloghi contengono numeratore per gli indicatori, denominatore, numero di date, medie per proposta e medie a uguale peso per data. I casi con aperture mancanti sono esclusi dal relativo calcolo. Le medie per data prima aggregano i casi simultanei. I cinque vicini sono scelti per correlazione decrescente senza imporre segno, tutti i vicini originali osservati nelle coppie principali hanno correlazione positiva. La soglia descrittiva di 0,80 non ha uso operativo.
