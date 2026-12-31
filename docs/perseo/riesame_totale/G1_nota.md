# ETF-RD-02 · Integrazione sulle dieci famiglie G1

Deposito successivo al censimento. [Piano G1](https://github.com/AM1975MA/Test/blob/f214d5852bc8159aa50abe1fb353e8a08546f147/research/perseo_20261124/et/etf_rd_gruppi/g1/PIANO.md) · [Confronti economici](https://github.com/AM1975MA/Test/blob/f214d5852bc8159aa50abe1fb353e8a08546f147/research/perseo_20261124/et/etf_rd_gruppi/g1/ECONOMIA.md) · [Bande del segnale](https://github.com/AM1975MA/Test/blob/f214d5852bc8159aa50abe1fb353e8a08546f147/research/perseo_20261124/et/etf_rd_gruppi/g1/bande.csv) · [Originali per famiglia](https://github.com/AM1975MA/Test/blob/f214d5852bc8159aa50abe1fb353e8a08546f147/research/perseo_20261124/et/etf_rd_gruppi/g1/famiglie.csv) · [Confronti di cambio](https://github.com/AM1975MA/Test/blob/f214d5852bc8159aa50abe1fb353e8a08546f147/research/perseo_20261124/et/etf_rd_gruppi/g1/bande_cambi.csv)

**Giudizio.** La variante provata non supera i criteri di passaggio. Per TR a cinque sedute con un’apertura di ritardo, a blocchi di 13 origini, la variazione dell’IC di G rispetto a B è +0,00431 [−0,01783, +0,02645]. A 21 sedute, confronto secondario, è −0,02545 [−0,04231, −0,00860]. La rete di rotazione non va inserita nel conto sulla base di queste prove.

### Cosa aggiungono le dieci famiglie

[Tabella con nomi e collegamenti](G1_variabili.csv). La colonna aggiunto confronta base più famiglia contro base. Omesso confronta modello completo con modello privo della famiglia. I campi MSE sono riduzioni dell’errore. Per ogni confronto un numero positivo favorisce la presenza della famiglia. L’esame seguente è una lettura descrittiva successiva al deposito.

Sul periodo intero, per ognuna delle 10 famiglie, 3 aree e 3 combinazioni di orizzonte e ritardo ci sono quattro segni da controllare. Soltanto 8 dei 90 casi hanno tutti i segni favorevoli. Nessuna famiglia li mantiene in tutte le aree. Entro le 30 metà di ciascuna area non si supera 11 su 30 concordi in alcuno dei 90 casi. Le metà sono dipendenti.

| Prova | Famiglie col miglioramento simultaneo di IC e MSE nei due confronti sul catalogo | Quante metà lo replicano |
|---|---|---|
| 5c1 | TR persistenza dei legami, USA entropia e primo autovalore, USA divergenza prezzo e attività | 1, 4 e 4 su 30 |
| 5c2 | EU ritardi in ingresso, TR persistenza, USA ritardi in ingresso | 2, 3 e 4 su 30 |
| 21c1 | EU correlazioni al netto dell’indice, USA persistenza | 6 e 8 su 30 |

Su TR in 5c1 il blocco attività e quota degli scambi migliora l’IC nelle due letture (+0,00225 e +0,01281) ma peggiora l’errore in aggiunta. La sola persistenza supera i quattro segni in entrambi i ritardi a cinque sedute sul catalogo TR. La replica nelle metà resta debole. Queste grandezze descrivono scambi e relazioni di prezzo, non sottoscrizioni nette di quote.

### Il controllo cambia la conclusione

[Delta per origine, in punti base su 10.000](G1.csv). Stessa posizione di partenza. Ogni opportunità riparte indipendentemente dal saldo simulato dell’opportunità precedente. I delta non sono capitalizzabili.

| G contro mantenimento H, periodo intero | c1 | c2 | s1 | s2 |
|---|---:|---:|---:|---:|
| TR, 278 origini | −20,85 | −27,42 | −22,26 | −36,37 |
| USA, 259 | +11,19 | +25,26 | −7,89 | +9,06 |
| EU, 256 | +6,83 | −12,97 | −3,44 | +0,93 |

Nessuna delle dodici bande è interamente positiva. In TR s2 la banda è [−69,52, −3,22]. Contro il controllo V di rischio minimo negli USA tre bande su quattro sono interamente favorevoli. Il beneficio dipende quindi dall’alternativa. Non si dimostra che convenga lasciare il titolare. La stima del rischio con relazioni fra gruppi resta un problema separato.

[Relazione di ingresso](README.md) · [Ricalcolo dei conteggi](g1_verifica.py)
