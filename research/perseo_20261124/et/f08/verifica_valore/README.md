# Riscontro indipendente di F08B

Usare Python 3.12 con NumPy e asserzioni attive. Il primo percorso indica la replica F06, con i piani e i risultati EJ in `run/` e le distanze per gruppo in `work/`. Il secondo è la cartella definitiva `sim8c/` di F08B. Il terzo indica dove scrivere i prospetti aggregati. Il quarto indica la cartella `sim3/` con le serie dei saldi di F07.

```sh
python verifica_b.py RADICE_F06 sim8c CARTELLA_CSV sim3 TR USA EU
```

Per ciascuna area e per ciascuna composizione il controllo confronta H con la serie EJ di F06 e ricava L da 64 aperture e 63 intervalli, incluse le distribuzioni successive alla prima apertura e fino all'ultima. Ricostruisce le date mature con un intervallo minimo di cinque sedute dopo la valorizzazione. Ricalcola i pesi temporali e il numero effettivo di esempi con i tre indicatori di regime registrati e la condizione L verificata. I tre indicatori di regime sono assunti come dati di ingresso.

Per V calcola il logaritmo del rapporto tra i fattori di crescita mensile di F e H usando soltanto i saldi già maturi. Per K usa i segni e calcola il numeratore con pesi interi da 1 a 16. Così un pareggio produce esattamente zero. Si confrontano le due stime e le quote mensili registrate. Prima dei dodici esempi maturi V e K devono coincidere con L. La colonna `pari_K` conta le parità effettive nei mesi in cui L interverrebbe e sono disponibili almeno dodici esempi.

I conti di V e K sono ricostruiti separatamente per gli scenari a una e due sedute, centrali e sotto stress, e anche ripartendo da 10.000 a gennaio 2024 per i cataloghi. Le quantità dopo ogni operazione, la cassa e i dividendi accantonati determinano il saldo all'apertura seguente. Si verificano l'assenza di vendite allo scoperto, la copertura degli acquisti eseguiti al prezzo limite prima delle vendite, i limiti di volume, i prezzi, le commissioni, le soglie di stop, le uscite urgenti e la compatibilità con il piano. I prospetti riportano soltanto i due nuovi conti per gruppo, periodo e scenario.

La verifica parte dai piani H e dai prezzi di F06 e dalle serie storiche H e F di F07. Non importa il simulatore e non certifica la negoziabilità storica degli ETF. Le composizioni, le ripartenze e gli scenari condividono osservazioni.
