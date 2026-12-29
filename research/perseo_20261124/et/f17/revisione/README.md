# F17 · Replica della sequenza delle previsioni

Eseguire con Python e NumPy, mantenendo le asserzioni attive. DEST è la cartella di uscita. Lo script non importa il codice della strategia.

```bash
OPENBLAS_NUM_THREADS=1 python3 -B f17/revisione/verifica.py sim3 sim8 sim13r sim17 "$DEST"
```

- A partire dalle variazioni di quantità richieste da Z, la verifica ricostruisce le 15 variabili, il capitale spendibile di vigilia, i costi attesi e le due etichette a cinque sedute. I movimenti di mercato dei singoli ETF arrivano a h−1. Il preventivo usa prezzi e mediane di volume di vigilia del giorno di esecuzione k. Sulla linea c1 vale k = h+1.
- Ogni esempio utilizzabile entra nella coda di apprendimento solo da k+10. Le previsioni iniziano dopo 24 esempi maturi. La replica centra i dati prima di stimare i tre modelli Ridge, affianca la media e verifica le scelte sulla base di un massimo di 60 previsioni interne già valutabili. Con meno di 12 usa la media dei coefficienti.
- La selezione mensile ricostruisce costi c1 e utilità dalle serie conservate, ammette un mese dopo almeno cinque sedute dalla chiusura, ricontrolla i veti sui risparmi e sui rialzi a entrambi i ritardi e confronta N, C e P, inclusi i ripieghi iniziali su Z.
- Si richiedono scelte e conteggi identici, con tolleranza assoluta di 2 × 10⁻¹¹ sulle grandezze continue. La tabella aggregata verifica.csv si scrive solo al completamento delle 93 composizioni. Le previsioni contate per proposta comprendono anche quelle ancora prive di consuntivo.

La verifica assume le variazioni di quantità richieste da Z, i saldi e la datazione degli input come forniti. Non certifica la scelta dei vettori, l'esecuzione delle regole o la disponibilità storica delle barre. L'etichetta descrive il beneficio ipotetico di eseguire il vettore intero e tenerlo cinque sedute. L'esito reale del simulatore include invece limiti di cassa e di volume, stop e modifiche del piano. Le osservazioni a cinque sedute possono sovrapporsi.
