# F23 · Verifica contabile

Il controllo usa calendari e maschere del riferimento storico H di F06, dati di F08, distanze W31, piani ed eseguiti di Z (F13) e g (F17). La variante H di F23 è un conto distinto dal riferimento dei mesi forti. [verifica.py](verifica.py) e [rotazioni.py](rotazioni.py) derivano dal controllo di F22. Non importano il simulatore o gli stimatori.

## Replica

Dalla radice della replica, con gli archivi privati già ricostruiti, eseguire con le asserzioni attive

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B f23/audit/collaudo.py
python3 -B f23/audit/verifica.py orig sim8 sim13r sim17r sim23 f23/audit TR USA EU
```

Per controllare un'area appena disponibile e completare poi le altre, sostituire l'ultima riga con il percorso per area. Usare una cartella temporanea dedicata. Prima di unire i risultati, [unisci.py](unisci.py) riscontra le impronte delle tracce di F23 e dei due CSV di ciascuna area.

```bash
for m in TR USA EU
do
  python3 -B f23/audit/verifica.py orig sim8 sim13r sim17r sim23 "tmpver23/$m" "$m"
done
python3 -B f23/audit/unisci.py sim23 tmpver23 f23/audit
```

## Verifiche e limiti

- **[Collaudo](collaudo.csv).** Per ciascuna area 50 anomalie artificiali alterano saldi, ordini, date, piani, prefissi, frazioni o limiti. I casi sintetici includono troncamenti distinti per acquisti e vendite al 25% e al 75%, richieste eccedenti ed errori nella griglia. Il collaudo usa anche contatori sequenziali per lo stallo e una somma indipendente delle spese mensili.
- **[Conti](totali.csv).** Otto regole per tre aree, 31 composizioni per quattro scenari e quattro riavvii del catalogo a gennaio 2024. Sono attesi 3.072 conti, inclusi una sola volta i 768 controlli Z e g per i quali si esige l'uguaglianza esatta di saldi ed eseguiti con gli archivi di origine. Si ricostruiscono cassa, stacchi e valore all'apertura con uno scarto massimo ammesso inferiore a 0,0000001 unità monetarie. Si verificano quote intere, commissioni, limiti di partecipazione, prezzo limite, cassa di vigilia, stop, uscite residue e rientri.
- **Frazioni.** Per le proposte registrate si riscontrano cassa, capitale, posizione, primo prezzo di ingresso e maggiori variazioni delle componenti attive. Le colonne ferme, quarto, meta, tre_quarti, intere registrano la percentuale richiesta della variazione, da 0 a 100%. H, A, B, C e D ammettono solo gli estremi. Per E il limite è ricostruito mediante divisione intera del numero assoluto di quote moltiplicato per i quarti richiesti. Si controllano durata massima cinque aste, arresto dopo allarme, rispetto del limite iniziale e del piano del giorno, vendite con capienza e tetto degli acquisti. L'indice rimane autonomo. Si confrontano i prefissi di g e delle sei varianti fino al primo intervento diverso, con 21 coppie per combinazione. Il numero di saldi comuni contiene ripetizioni fra coppie.
- **[Misure](misure.csv).** Per area, scenario e regola sul catalogo si calcolano i nove obiettivi del [piano](../PIANO.md) rispetto a Z e i dieci criteri storici contro Z e g. I suffissi 30 contano le metà locali che li soddisfano. I mesi forti sono selezionati a consuntivo su H storico locale con soglia 10%. Le finestre ordinarie terminano a novembre 2023 e iniziano a gennaio 2022 o a gennaio 2020. I costi normalizzati sommano i rapporti fra spesa e capitale di inizio mese. Lo stallo parte dalla 63ª seduta sotto il massimo, azzerandosi anche in caso di pareggio. Stallo36 e DD36_storico conservano i massimi precedenti al 2022, stallo36_locale e DD36 li azzerano a gennaio 2022.
- **Ambito.** L'audit verifica i conti esterni e i limiti delle decisioni osservate. Il tetto ridotto per allarme acuto non ricostruisce tutte le fasi difensive successive. Il controllo non ricostruisce tutte le proposte non registrate, le richieste senza eseguiti o le alternative scartate. Non dimostra disponibilità storica sul broker, eseguibilità reale, assenza di revisioni dei dati o indipendenza statistica del campione.
