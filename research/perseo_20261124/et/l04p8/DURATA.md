# L04P8-E · Estensione esplorativa della durata

24 dicembre 2026. Dopo il congelamento [L04P8](https://github.com/AM1975MA/Test/commit/15135b23a5b9dd671f6f229fb7bc0fed5804327f) il modello principale G seleziona il limite di 64 epoch in tutti i 34 rinnovi TR. I risultati principali sono stati osservati. Lo storico e i criteri originari rimangono invariati. Questa estensione non fornisce conferma indipendente.

**1.** Solo G, stesse tre aree e stessi due semi. Prolungare a 96, 128, 192 e 256 epoch mantenendo il tasso 0,00075 oltre la 64ª, controllare identità dei percorsi fino a 64, riselezionare internamente sugli stessi mesi con la medesima regola. Verificare Brier, BA3, richiamo e precisione per classe. Nessun aggiornamento basato sugli esiti esterni.

**2.** Per distinguere l'abilità di ordinare i casi dalla scelta della soglia, stimare AUC per estremo contro centro usando la somma delle due probabilità estreme e per positivo contro negativo sui soli estremi usando P(+) / (P(+) + P(−)). Confrontare anche AUC considerando soltanto coppie entro il medesimo mese. Medie con peso uguale alle date. Distinguere le due domande da BA3. Diagnosi esplorativa senza scelta di nuove soglie.