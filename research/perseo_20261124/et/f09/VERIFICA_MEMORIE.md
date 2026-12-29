# F09 · Verifica indipendente delle memorie

**Nei tre cataloghi interi B e U scelgono sempre la stessa coppia ordinata di R.** La memoria veloce riceve un peso positivo solo in dieci delle 206 revisioni complessive dei tre cataloghi. Anche in quelle dieci revisioni la correzione non sposta i primi due nomi. Poiché U applica il peso obiettivo immediato senza bloccare i cambi di segno, rimuovere insieme i due vincoli non basta a cambiare la coppia in questi cataloghi.

| Catalogo | Primo mese con sei esiti | Primo peso B positivo | Revisioni B positive | Peso massimo B | Coppie diverse da R con B / M / U |
|---|---|---|---:|---:|---:|
| TR | Ottobre 2021 | Luglio 2026 | 2 su 69 | 1,66% | 0 / 33 / 0 |
| USA | Ottobre 2021 | Ottobre 2021 | 6 su 69 | 10,00% | 0 / 24 / 0 |
| EU | Novembre 2021 | Luglio 2022 | 2 su 68 | 1,02% | 0 / 24 / 0 |

Su TR il rapporto di affidabilità vale −0,364 a novembre 2024 e −0,130 ad aprile 2026. In entrambi i mesi il peso di D è zero. I due pesi positivi sono 1,66% a luglio 2026 e 0,78% a settembre 2026. Una coppia identica può comunque accompagnarsi a punteggi diversi per gli altri ETF. La coincidenza delle coppie non prova da sola che gli interventi limitati o gli ordini siano uguali.

## Riscontro sui 93 universi

[Dettaglio aggregato per catalogo e metà](verifica_memorie.csv). Delle 6.386 revisioni, 5.642 hanno almeno sei mesi economici utilizzabili e 1.233 assegnano un peso positivo a D con B. In 1.071 di queste la coppia di R rimane invariata. In 162 cambia almeno un nome o l’ordine dei nomi. Le differenze rispetto a R sono 2.638 con M e 164 con U. I sottoinsiemi sono sovrapposti.

I 279 confronti sui prefissi economici coincidono. La distanza minima dalla fine dell’esito al suo impiego è di 17 sedute per la stima di R e D e 19 per i pesi economici. Le verifiche coprono 1.753.312 proiezioni per modello. Gli scarti massimi della replica sono sotto 1,88 × 10⁻¹⁵ sui coefficienti, 3,39 × 10⁻¹⁵ sui punteggi, 2,23 × 10⁻¹⁶ sull’affidabilità e 5,56 × 10⁻¹⁷ sui pesi. Le coppie coincidono con quelle ricostruite indipendentemente.

## Metodo

Il controllo usa il [piano preregistrato](PIANO.md) e le funzioni di verifica indipendenti di F08 per le sole trasformazioni delle chiusure, i ranghi, la fattorizzazione QR e i controlli di uguaglianza. Non richiama lo stimatore di F09.

1. Per ogni composizione verifica l’allineamento dei nomi tra W17 e F29, i tagli mensili di F06, le maschere e le graduatorie di F02, l’identità delle date e degli strumenti proiettati tra F08 e F09. La prima revisione cade sulla seconda seduta del primo mese con almeno dodici date mature. Le finestre di 127 righe terminano alla chiusura precedente.
2. Ricostruisce R e D sulle sole coorti ammissibili. Una coorte richiede almeno undici ETF densi con esito a 21 sedute, cui seguono almeno altre cinque sedute. Ogni data contribuisce con il proprio blocco di regressori centrati e di esiti in rango. Il peso della data si distribuisce in parti uguali tra gli strumenti. La verifica risolve regressioni per minimi quadrati su blocchi QR, con penalità 0,1. Confronta i pesi temporali, i coefficienti, i punteggi corretti per disponibilità dei prezzi e le coppie con quelle di F08.
3. Per la parte economica legge cinque conti ombra centrali di F08, H, R, D, HR e HD. Inizia dal mese intero successivo alla prima stima. Ogni esito disponibile è ricostruito dal solo prefisso che termina con la prima apertura del mese successivo. La distanza dall’ultimo massimo viene misurata leggendo i saldi a ritroso fino al primo valore uguale al massimo. Un pareggio al massimo azzera la distanza.
4. Applica la perdita logaritmica aggiuntiva del 50%, la penalità di 0,01 quando il mese si chiude da almeno 63 sedute sotto il massimo e il guadagno logaritmico mancato se H ha reso almeno il 10% semplice. Calcola la media dei due differenziali di utilità, D meno R e HD meno HR. Ammette il risultato quando sono passate almeno cinque sedute dalla fine della misura.
5. Con almeno sei mesi ammessi, assegna metà del peso alla media uniforme e metà alla media esponenziale a dodici mesi di emivita. Ricostruisce il rapporto tra media ponderata e radice della media ponderata dei quadrati più 0,0001. Il peso obiettivo è metà della parte positiva del rapporto, limitato a 0,50. B può spostarsi al massimo di 0,10 per mese. M assegna sempre 0,25 a D. B e M arrestano a zero ogni coefficiente che cambierebbe segno rispetto a R. U adotta il peso obiettivo immediato senza vincolo di segno.
6. Ricalcola i tre vettori dei coefficienti da R e D ristimati, poi i punteggi e le coppie con ordinamento stabile. Verifica anche le coppie a peso zero e ripete la sequenza economica con i saldi troncati a 36, 48 e 72 mesi. Nei medesimi tre prefissi controlla gli indici di tutte le coorti della stima. I limiti per gli scarti assoluti sono 10⁻¹² su pesi e affidabilità e 10⁻¹⁰ su coefficienti e punteggi.

Il controllo copre la memoria della previsione. I saldi interni sono dati di ingresso. Le operazioni, la costruzione degli interventi sugli ETF e la scelta finale del piano richiedono verifiche distinte. La riproduzione sullo storico non misura l’efficacia su nuove date.

## Replica locale

Passare come primo argomento il percorso del verificatore F08, seguito dalle directory dei dati, del fascicolo F06 estratto, dei risultati privati F08 e F09 e dal nome del file di uscita. Mantenere attive le asserzioni e usare un solo processo.

```bash
python3 -B verifica_memorie.py verifica_apprendimento.py tmp8/data orig sim8 sim9 verifica_memorie.csv
```
