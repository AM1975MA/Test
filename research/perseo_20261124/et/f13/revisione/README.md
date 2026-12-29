# F13 · Riscontro indipendente delle previsioni

Il verificatore ricostruisce le date da calendario civile e settimane ISO sui saldi congelati di H, T e I. Non importa lo stimatore principale. A ogni revisione ricava i 14 stati da prefissi terminanti all'apertura precedente. Una coda rende disponibile ogni etichetta soltanto cinque sedute dopo la scadenza. La classe di mese ordinario viene determinata quando questa etichetta esce dalla coda. La stima relativa ai mesi ordinari e il confronto degli errori delle relative memorie utilizzano esclusivamente gli esempi ordinari già maturi. Il riscontro confronta anche dimensioni dei campioni, ultima seduta ammessa, errori, disponibilità e scelta finale di memoria.

Dalla radice della replica, mantenendo le asserzioni attive, eseguire il comando seguente con DEST impostato sulla cartella di uscita.

```bash
python3 -B f13/revisione/verifica.py sim3 sim11 sim13 "$DEST"
```

- **Calendario.** 7.316 revisioni mensili e 31.899 settimanali nelle 93 composizioni. Il margine minimo osservato tra fine dell'ultima etichetta ammessa e decisione è rispettivamente di 18 e 5 sedute.
- **Previsioni.** 32.566 stime mensili sui cinque obiettivi e 29.202 settimanali. Delle 61.768 stime, 56.770 hanno abbastanza errori passati per confrontare le memorie. In 37.505 casi viene scelta una memoria diversa da quella uniforme. Nessuna discrepanza nelle scelte. Scarto assoluto massimo sulle previsioni inferiore a 6 × 10⁻¹⁶.
- **Attesa.** Il ramo condizionato parte da sei ordinari maturi, il ramo generale e la stima di regime da nove mesi maturi. In 215 revisioni mensili è pronto soltanto il ramo condizionato. In quei casi il segnale R può già essere calcolato, mentre il filtro sul regime resta inattivo.

I conteggi riguardano verifiche tecniche su universi sovrapposti. La controprova è condizionata ai saldi in ingresso. Non dimostra che rettifiche, prezzi o composizioni a monte fossero noti in tempo reale. Le azioni e la contabilità sono trattate separatamente.
