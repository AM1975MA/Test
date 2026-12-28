# W30B · Vanno evitate le protezioni simultanee?

28 dicembre 2026 · Approfondimento esplorativo avviato dopo i primi risultati sui tre cataloghi di [W30](PIANO.md). La primaria rimane DIRETTA. Tutti i risultati sono storici e le ipotesi seguenti riflettono anche ciò che si è già osservato. Nessuna selezione di un vincitore per mercato.

DIRETTA riduce il calo di 2,72, 2,53 e 1,71 punti rispettivamente in TR, USA ed EU, con scarti annui di −0,94, −0,89 e +2,54. Il tetto C e il segnale di stop R si sovrappongono per 66 sedute in TR, 49 in USA e 8 in EU. Il costo di R in TR e di C negli USA è concentrato in parte nei giorni con altri interventi. Sia G che C riducono la quantità richiesta sui nuovi ingressi. I contributi giornalieri comprendono gli effetti pregressi e non dimostrano causalità economica.

## Dieci interventi fissati prima di provarli
Si usa DIRETTA con le sole modifiche indicate. Stessa griglia di 93 universi, orologio, controlli, esecuzione e criteri di W30. Nessun nuovo selettore né ritaratura sui giorni esterni. Regole dirette entro il walk-forward annidato di BP. Aggiungere i confronti alla famiglia simultanea.

1. **SOLO_C** se C e R sono entrambi attivi, conservare solo C dei due.
2. **SOLO_R** in sovrapposizione conservare solo R dei due.
3. **NEUTRA** in sovrapposizione sospendere entrambi. Restano G e F.
4. **INGRESSO** saltare G nei giorni in cui il tetto C è già vincolante.
5. **SINGOLA** priorità al segnale C, saltare sia R sia G quando il tetto C è vincolante.
6. **CONFERMA** C richiede sia la coppia in ribasso sia la debolezza diffusa, lasciando invariata la soglia di rischio. R, G e F invariati.
7. **RIPRESA** togliere il taglio C per la singola seduta se i due ultimi rendimenti giornalieri della coppia obiettivo corrente sono entrambi positivi. Usare solo osservazioni complete anteriori all’ordine.
8. **DOPPIA** limitare G ai casi in cui sia la gamba sia la partecipazione sono deboli. C, R e F invariati.
9. **SOLO_STOP** dove si attiva R modificare solo lo stop, rientro BP.
10. **SOLO_TEMPO** dove si attiva R modificare solo i termini di rientro, stop BP.

Il codice identifica l’attivazione di C quando il tetto riduce effettivamente il limite BP prima della simulazione. La valutazione resta separata dalla prova primaria e dai criteri iniziali. Qualunque esito favorevole richiede verifica su date successive.
