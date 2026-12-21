# ET182 · Ripristino del 21 dicembre 2026

[Perseo_ET182.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-5675ac2f49b08191a6713c80aacab21f_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · Library privata /ETF · v0 · 255.689.682 byte · SHA-256 `2d629d0adb38453f28640f5c111bc6bf7b3b8d00c9ba01e9244d4f5f34faabf8`

[Perseo_ET182.html](https://chatgpt.com/library?file_id=libfile_fde3_f-a0b51d825ab481919832d6d46913fee9_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · Library privata /ETF · v0 · 354.247 byte. Copia autonoma inclusa nel pacchetto.

Il pacchetto contiene 210 file. Verificare l’impronta dell’archivio e poi eseguire `python -B et182/verifica.py` dalla radice estratta. [Elenco delle impronte](SHA256SUMS). Il materiale riservato resta nell’archivio, inclusi prezzi di esecuzione e file analitici di grande dimensione. [Replica dai dati originali](README.md#replica).

- I 900 elenchi sono in `out/panieri.csv.gz`. La cartella `disegno` contiene maschere, strati, famiglie, diagnostica F7, piani di riferimento e piani ricomposti.
- I confronti delle otto regole e dei singoli componenti sono in `out/conti.csv.gz`. I rendimenti logaritmici sono in `out/mesi.csv.gz`. Usare `out/post_conti.csv.gz` per POST e `out/pareggio.csv.gz` per E0244 con F7. Le tabelle incroci e senza_shock raccolgono le statistiche delle griglie, ciascuna con 10.000 righe.
- Le previsioni con i rispettivi esiti sono in `out/segnali.csv.gz`. Le variazioni di composizione si trovano nei file famiglie e influenza_ticker. Le cartelle ordini e ordini_post contengono gli eseguiti delle dodici regole principali nel caso base. I file nav, audit e piani_apertura permettono il riscontro dei conti.
- Per i misti usare prima `out/comuni_conti.csv.gz` su calendario sincronizzato. I file misti_dettaglio mantengono il raffronto fra i calendari mensili locali.

La ricostruzione delle scelte è documentata in [PIANO](PIANO.md), [DETTAGLIO](DETTAGLIO.md), [ESTENSIONE](ESTENSIONE.md) e [POST](POST.md). La versione iniziale scartata prima della selezione resta esclusa dagli esiti.
