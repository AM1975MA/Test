# Controllo di ridondanza rispetto ai dati di partenza

Lo screening iniziale delle singole variabili ha scelto energy_63, atr_ratio e jerk. Prima di aprire i risultati di conferma si è individuato un problema sostanziale: la componente principale risultava ricostruibile dalle variabili base. Conserviamo il primo screening per rendere misurabile il costo di questo errore e aggiungiamo un braccio finale con un filtro di ridondanza applicato prima del riaddestramento.

Per h rendimenti logaritmici, energy_h = (h−1) vol_h²/252 + log(1+ret_h)²/h. Il rendimento direzionale al quadrato diviso per energy_63 è quindi ricostruibile. I momentum a 21 e 63 giorni che saltano gli ultimi cinque e le accelerazioni 5/21 e 21/63 si ricavano dai rendimenti base. Il rango trasversale di un derivato può risultare utile a un modello limitato anche quando i prezzi sintetizzati sono gli stessi.

A parità dello screening singolo, scartare queste sette colonne e ogni feature con |correlazione di Spearman| mediana oltre 0,95 con una colonna base. Calcolare questa correlazione soltanto nelle rotazioni con dati ed esiti maturi prima del 2024. Lasciare la soglia 0,75 fra le feature mantenute; al massimo tre. Ripetere i due fit con questa lista prima di leggere la conferma. È il braccio principale per la domanda sulla novità.
