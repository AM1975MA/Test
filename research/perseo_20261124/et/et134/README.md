# Perseo · ET134 e ET134B · L07, i primi due posti

18 dicembre 2026 · [Rapporto](Perseo_ET134.html) · [Tabella](Perseo_ET134_risultati.csv) · [Protocollo ET134](../../../../docs/perseo/esperimenti/2026-12-18_ET134_v1.md) · [Protocollo ET134B](../../../../docs/perseo/esperimenti/2026-12-18_ET134B_v1.md)

**Tra i dieci nomi della graduatoria R, quale ordine porta più rialzi e meno ribassi forti ai primi due posti?** H non supera i criteri di ET134. Conservare R come controllo sui primi dieci e ORIG come riferimento sui primi due. Valutare I solo su date nuove, tenendo separati il numero di rialzi persi e i ribassi evitati. Nessun aggiornamento del modello attivo. Due posti definiscono la profondità di misura. I pesi e il numero di titolari non dipendono da questa prova.

## Disegno

- Unico layer variabile L07. L01–06 e L08–15, UNICA, E14 e V01 invariati. Sono le stesse famiglie idonee e le stesse previsioni di [ET132–133B](../et132/README.md). 174 piani tra gennaio 2022 e ottobre 2026. USD in USA, EUR in EU e TR. Un rappresentante P01 per famiglia. Rialzo e ribasso forti ad almeno 5 punti percentuali sopra o sotto la mediana dei rendimenti da apertura ad apertura. Nessun reintegro dopo gli esiti.
- R ordina i primi venti ET90 per prodotto dei ranghi ET90 e ORIG con spareggio ET90. H e U modificano soltanto l’ordine dei primi dieci di R. H usa rilevanza +1, 0 e −1. U tratta il ribasso come un esito intermedio. I pesi delle coppie favoriscono gli scambi che coinvolgono i primi due posti. Il confronto H contro U comprende anche la diversa disponibilità di esempi. Alcuni mesi senza vincitori informano soltanto H.
- Stime trimestrali sui mesi con scadenza precedente all’inizio del trimestre. Cinque ingressi congelati, ossia ranghi ET90 e ORIG trasformati, log volatilità, probabilità di estremo e probabilità del segno condizionata all’estremo. Penalità quadratica e termine fisso legato alla posizione R. Ispirazione metodologica da S04 di Poh e altri, dalla scheda S05 di Liu e altri e da S06 di Zhang e altri. L’adattamento è interno al progetto.
- T2 usa gli esiti +1, 0 e −1 dei primi due con pesi normalizzati proporzionali a 1 e 1/log₂(3). Misura principale su tutti i mesi dal 2024 con dieci esiti osservabili in tutte le graduatorie ET133. Compresi un mese USA e quattro EU senza vincitori forti. NDCG@10 sui soli 32, 30 e 28 mesi informativi. I risultati si riferiscono a classifiche e non a rendimenti di portafoglio.

## ET134 · Candidato H

| Paniere | Mesi T2 | T2 R → H | Rialzi R → H | Ribassi R → H | NDCG@10 R → H | Δ T2 senza i tre mesi migliori |
|---|---:|---:|---:|---:|---:|---:|
| USA | 33 | 0,0303 → 0,0978 | 20 → 18 | 18 → 12 | 0,3610 → 0,3463 | −0,0333 |
| EU | 34 | 0,0361 → 0,0721 | 13 → 12 | 11 → 8 | 0,3306 → 0,3135 | −0,0250 |
| TR | 28 | 0,0553 → −0,0657 | 27 → 22 | 23 → 25 | 0,4338 → 0,4154 | −0,1509 |

A sei mesi le bande simultanee al 95% di H meno R sono [−0,1584, +0,2934], [−0,1255, +0,1976] e [−0,2683, +0,0264]. H contro U vale +0,1672, +0,0427 e −0,1348. Solo a dodici mesi sono interamente negative due bande in TR. Nessun vantaggio robusto della penalità.

La scomposizione di R rispetto a L07 per NDCG@10 usa le medie realizzate entro dieci fasce di volatilità, poi distinte per probabilità di estremo. In USA la differenza di +0,0527 comprende +0,0094 per volatilità, +0,0133 per estremo e +0,0299 residuo. In EU il totale di +0,0110 comprende +0,0059, −0,0048 e +0,0099. In TR resta entro le fasce l’intero divario di +0,0440. Con cinque fasce i residui valgono +0,0433, +0,0039 e +0,0440. La suddivisione può unire ETF con rischi diversi. Il residuo non dimostra abilità direzionale. Entro i dieci, solo 14, 12 e 12 coppie hanno estremi opposti a rischio simile.

## ET134B · Diagnosi successiva

ORIG ha il miglior T2 medio. Dopo avere visto questo dato si è introdotto I, ordine ORIG dei soli dieci di R. Le differenze dipendono dal percorso di confronto. L’accesso agli altri ETF si misura a criterio ORIG fermo.

| Paniere | T2 I | T2 ORIG | Ordine I − R | Accesso ORIG − I | Primi due ORIG fuori dai venti ET90 |
|---|---:|---:|---:|---:|---:|
| USA | 0,1584 | 0,1838 | +0,1281 | +0,0254 | 10 su 66 |
| EU | 0,0769 | 0,0949 | +0,0408 | +0,0180 | 7 su 68 |
| TR | 0,0772 | 0,1947 | +0,0219 | +0,1176 | 42 su 56 |

I migliora in media T2 rispetto a R in ciascun paniere. Nei primi due, i rialzi variano di +2, +2 e −3 e i ribassi di −6, −1 e −4. NDCG@10 diventa 0,3646, 0,3451 e 0,4228. In TR, con quattro mesi ulteriori osservabili ai primi due, il contributo di accesso scende a +0,0283 e quello di ordine sale a +0,0433. In EU, esclusi dalla sola misura due piani oltre la data di conoscenza di UNICA, ORIG − R passa da +0,0588 a +0,0383. Nessuna banda fra ORIG, I e R esclude zero. Restano aperte disponibilità storica e rettifiche dei prezzi. Lo storico è già stato utilizzato.

## Replica e controlli

Da `research/perseo_20261124/et` eseguire `bash et134/replica.sh` con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 e SciPy 1.17.0. Usare il checkout completo del ramo indicato nel registro. Ripristinare la copia autorizzata privata di `inputs/ETF/Perseo_Q_Ricerca_20261213.zip` con SHA-256 `471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424`. Gli script verificano impronte iniziali e finali del padre e dei nuovi risultati. Solo indici di riga anonimi, dati derivati e aggregati.

- ET134 · [registrazione](https://github.com/AM1975MA/Test/commit/d873ccb4e7542e04fa30b3997fc123cf51080e87) · [posizioni](https://github.com/AM1975MA/Test/commit/b01e24cabff403cd527f89ed09bc6d89386f9404) · [misure](https://github.com/AM1975MA/Test/commit/702bf80cfd4a39f3d625ac6eaa6a42efe9ddba8a) · [controprova](revisione.md). [Stime](lock/fit.csv), [cronologia](lock/training.csv), [mesi](out/monthly.csv), [sintesi](out/summary.csv), [bande](out/bands.csv), [cambi](out/moves.csv), [rischio](out/components.csv), [coppie](out/pairs.csv).
- ET134B · [registrazione](https://github.com/AM1975MA/Test/commit/609e85c748e2a0ec11932c38a65ded9f366318ab) · [posizioni](https://github.com/AM1975MA/Test/commit/fd06ee130fc9816bca53cc6d29ba72c6e94c2ef3) · [misure](https://github.com/AM1975MA/Test/commit/a0a9e5f2a24a12b06a1a296749197b625826bcb8) · [controprova](b/revisione.md). [Sintesi](b/summary.csv), [esclusioni](b/changes.csv), [contributi](b/parts.csv), [bande](b/bands.csv).
- 1.304 valori mensili NDCG@10 del padre riprodotti. Verifica indipendente delle 116.060 posizioni H e U, delle 1.740 posizioni I e delle 54 e 252 bande simultanee. Ricampionamento circolare di 34 mesi di calendario con lacune conservate, 12.000 repliche per blocchi di 3, 6 e 12 mesi. Famiglie distinte. I numeri nel testo sono arrotondati.
