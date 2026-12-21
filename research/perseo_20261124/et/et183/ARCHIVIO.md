# ET183 · Ripristino dell'archivio privato

21 dicembre 2026. Chat ETF dopo ET182. [Procedura e risultati](README.md) · [Manifesto dei file della directory et183](SHA256SUMS). Il manifesto è quello incluso nello ZIP e comprende anche file conservati solo in Library. La nota ARCHIVIO.md documenta il salvataggio successivo alla produzione dello ZIP.

| File in /ETF, versione iniziale | Byte | SHA-256 |
|---|---|---|
| [Perseo_ET183.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-712aa81b12588191b1c874ae629eb2d0_549d1bce98388191a0aeb13709c4eff9&account_id=personal) | 231177962 | `823cfb8dd1fcb9fb7c3335ba17716d6f28b81636d77ccc65499a30886d62843d` |
| [Perseo_ET183.html](https://chatgpt.com/library?file_id=libfile_fde3_f-18fd8ea94270819183554d8b1cc54f47_549d1bce98388191a0aeb13709c4eff9&account_id=personal) | 3490434 | `1c33ae3ea503d0457013e105be3995cf0d0fc2875f92e6446c2d441e2f1bc97a` |

L'HTML interattivo è identico alla copia nella radice dello ZIP. Il file funziona localmente con JavaScript per i controlli manuali. I dati dettagliati sono in et183/out. In Test restano codice, risultati aggregati, riferimenti e impronte. Lo ZIP contiene anche i livelli dei conti, griglie, percorsi, serie dei cambi e input ausiliari per la verifica locale. Nessuna chiave di accesso richiesta per il ricalcolo dopo lo scaricamento.

Per il controllo rapido estrarre lo ZIP in una cartella nuova. Eseguire `bash et183/replica.sh` dalla radice estratta. L'opzione di replica integrale ricrea i livelli a partire dai dati di origine. Richiede anche queste copie private della cartella ETF.

| Archivio | SHA-256 |
|---|---|
| Perseo_ET173.zip | `92c942cc27f8af6139c50cfe3df42c60389c2f8a22ae471e4fc3bbe3c0f4e226` |
| Perseo_ET181.zip | `1a005967b5351e78f7b1d04093d687a77c98aae37d0068999012a9b2ff216305` |
| Perseo_ET182.zip | `2d629d0adb38453f28640f5c111bc6bf7b3b8d00c9ba01e9244d4f5f34faabf8` |

Il dato di cambio conservato è eurusd.csv, 1.247 cambi giornalieri USD per EUR dal 20 dicembre 2021 al 2 novembre 2026. Fonte di riferimento BCE tramite Frankfurter e Longbridge. Per replicare usare la copia con la stessa impronta. La griglia riporta per ogni valutazione la data del cambio utilizzato, sempre anteriore. Le aperture prese a riferimento non sono simultanee.

Per ricostruire l'intero percorso eseguire `bash et183/replica.sh /percorso/archivi`. Il programma crea una directory separata e genera il rapporto a fine esecuzione. Per controllare le copie dei CSV compressi confrontare i dati decompressi. I livelli sono nell'archivio NumPy con chiave per regola, forma 300 × 3 × 1196. Ordine delle repliche per quota crescente di catalogo e indice progressivo da 1 a 100, ordine delle aree USA, EU, TR. Percentuali in frazione di unità nelle misure di rendimento e perdita. Le colonne USA, EU, TR delle griglie esprimono punti percentuali.
