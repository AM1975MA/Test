# W11 · Quanto è costato il veto sul drawdown?

**Su TR il veto ha escluso E0414 proprio durante il periodo più redditizio.** Passando dal veto alla penalità graduale il CAGR simulato sale dal 30,48% al 79,25%. Anche scegliere solo in base al capitale interno porta al 79,60%. Il risultato più solido di questa diagnosi riguarda il costo storico del veto. Rimane incerto il valore aggiunto della penalità.

Perseo ETF · 26 dicembre 2026 · Simulazione di ricerca su 34 mesi già studiati, dal 2 gennaio 2024 all’apertura del 2 novembre 2026. Nessun ordine reale.

## 1 · Da 10.000 € sul catalogo TR

| Regola | CAGR | Max drawdown | Saldo | Cambi | Ordini |
|---|---:|---:|---:|---:|---:|
| Ridge 0,1 + UNICA | 28,33% | −30,18% | 20.274 € | 0 | 291 |
| Veto W10 | 30,48% | −30,07% | 21.252 € | 5 | 247 |
| Graduale | 79,25% | −26,12% | 52.271 € | 3 | 160 |
| Solo capitale | 79,60% | −27,70% | 52.559 € | 7 | 148 |

I tre selettori scelgono fra 13 strategie. I cambi contano le variazioni di strategia, gli ordini comprendono anche i movimenti interni. I saldi includono costi e dividendi lordi separati. La valorizzazione avviene alle aperture, quindi il calo infragiornaliero può essere maggiore.

## 2 · I 14 mesi che spiegano il divario

Da giugno 2025 a luglio 2026 il selettore rigido sceglie sempre Ridge 0,1 + UNICA. Graduale e solo capitale scelgono sempre E0414 storica. In quei 14 mesi il rendimento cumulato dei conti continui è +52,90% per il rigido e +283,62% per il graduale. I conti hanno patrimoni iniziali diversi all’ingresso nel periodo. Per isolare l’effetto ho ripetuto l’intera simulazione modificando solo le decisioni in quella finestra o solo fuori di essa.

| Dove si applica la regola graduale | CAGR TR | Saldo |
|---|---:|---:|
| Mai | 30,48% | 21.252 € |
| Solo nei 14 mesi | 80,70% | 53.474 € |
| Solo negli altri 20 mesi | 29,42% | 20.767 € |
| Sempre | 79,25% | 52.271 € |

La finestra era nota da W10. Questi due esperimenti spiegano un risultato passato. La data di fine dell’esclusione era ignota all’inizio e le differenze di rendimento non si sommano.

**Perché il veto rimane attivo.** Nel conto interno di E0414 la perdita dal 9 dicembre 2024 al 22 aprile 2025 è del 23,5532%. Il capitale recupera il picco l’8 agosto 2025. Il massimo calo storico rimane invariato. Ridge conserva un limite del 21,2235% fino alla decisione di luglio 2026. Ad agosto 2026 il limite sale al 23,5462% ed E0414 rimane esclusa per appena 0,71 punti base. A settembre il limite sale al 30,1255% per una perdita di Ridge ed E0414 torna ammissibile a parità di rischio storico misurato. Il veto dipende anche dal peggioramento del riferimento.

**Come agisce la penalità.** Il graduale riduce il capitale considerato per la classifica in proporzione al recupero aggiuntivo richiesto dal drawdown. Nei 14 mesi a E0414 basta un capitale interno superiore a quello di Ridge di circa il 3,05% per superarlo in graduatoria. Già alla decisione di giugno 2025 il confronto è 20.968 € contro 12.448 €. Il veto esclude E0414 a prescindere dal capitale.

## 3 · Il confronto decisivo con il solo capitale

Il graduale sceglie E0414 in 30 mesi su 34. Rispetto al solo capitale cambia cinque decisioni, tutte prima della finestra di esclusione. Nella base sacrifica 288 € di saldo e riduce la perdita massima di 1,57 punti. Rende meno in tutti e sette gli scenari. Sotto stress combinato la perdita massima è anche peggiore, 27,49% contro 23,84%.

| CAGR TR | Ridge | Veto | Graduale | Solo capitale |
|---|---:|---:|---:|---:|
| Base | 28,33% | 30,48% | 79,25% | 79,60% |
| Ritardo 1 seduta | 33,85% | 26,06% | 56,81% | 57,76% |
| Ritardo 2 sedute | 22,00% | 15,25% | 43,24% | 44,04% |
| Attrito 30 pb | 23,27% | 24,85% | 71,91% | 72,02% |
| Stop 50 pb | 25,86% | 28,44% | 77,65% | 77,84% |
| Tetto acquisti 1% | 13,07% | 10,45% | 63,15% | 64,62% |
| Combinato | 8,60% | 0,82% | 37,95% | 40,00% |

**Eseguibilità.** Per il graduale, in 29 dei 156 abbinamenti titolo e seduta il volume lordo simulato supera il 5% del volume Xetra. Tre superano il 100%. Il 2 luglio 2026 il conto compra 2.079 quote contro 360 scambiate. Nello stress combinato la quota massima scende al 26,42%. Mancano prezzi denaro e lettera con orari ed eseguiti del broker. Nessuno di questi saldi dimostra la realizzabilità su Trade Republic.

## 4 · La regola funziona anche altrove?

| Area e griglia | CAGR veto | CAGR graduale | CAGR solo capitale | Calo veto | Calo graduale |
|---|---:|---:|---:|---:|---:|
| TR · 9 | 25,37% | 25,63% | 19,93% | −30,16% | −30,18% |
| TR · 13 | 30,48% | 79,25% | 79,60% | −30,07% | −26,12% |
| USA · 9 | 9,56% | 9,56% | 1,40% | −17,86% | −17,86% |
| USA · 13 | 33,72% | 87,74% | 100,77% | −24,02% | −29,20% |
| EU · 9 | 22,43% | 15,04% | 19,86% | −13,51% | −18,13% |
| EU · 13 | 22,43% | 22,93% | 22,00% | −13,51% | −20,59% |

Con i soli nove percorsi locali il vantaggio su TR è di 0,26 punti. Aggiungendo i quattro percorsi storici sale a 48,78. Negli USA il graduale sceglie S11 in 29 mesi e aumenta il massimo calo di 5,19 punti rispetto al veto. In Europa il guadagno di 0,50 punti costa 7,07 punti di calo aggiuntivo. I criteri di rendimento e rischio del piano sono soddisfatti solo su TR nella griglia estesa.

**Sensibilità TR.** Dimezzare la penalità dà un CAGR dell’82,83%. Raddoppiarla o annualizzare il rendimento interno dà il 79,25%. Le varianti sono diagnostiche. Selezionare ora il valore più redditizio userebbe di nuovo lo stesso campione.

## 5 · Quanto è stabile il vantaggio?

| TR · rendimento di periodo | 2024 | 2025 | Gen–ott 2026 |
|---|---:|---:|---:|
| Ridge | 20,46% | 22,34% | 37,57% |
| Veto | 54,70% | 2,91% | 33,50% |
| Graduale | 51,13% | 59,62% | 116,67% |
| Solo capitale | 57,99% | 53,54% | 116,67% |

Azzerando su entrambi i conti maggio e giugno 2026 e agosto 2025, i tre mesi più favorevoli al graduale rispetto al veto, il vantaggio scende da 48,78 a 11,18 punti di CAGR. Si conserva la durata senza ricalcolare le decisioni. Gli scarti sono calcolati prima dell’arrotondamento.

| Graduale TR meno | Δ CAGR | Banda simultanea indicativa 95% |
|---|---:|---:|
| Ridge | +50,93 | −59,14 / +160,99 |
| Veto | +48,78 | −52,69 / +150,24 |
| Solo capitale | −0,35 | −10,47 / +9,78 |

Tutte le 18 bande in punti percentuali comprendono zero. Due confronti USA sono identici. Ci sono solo cinque blocchi interi disgiunti da sei mesi. Le bande usano 10.000 ricampionamenti circolari appaiati con gli stessi mesi per aree e strategie, seme 11026, e il 95° percentile del massimo scarto assoluto standardizzato. Riguardano le traiettorie osservate. Non ripetono la selezione a ogni estrazione e non correggono tutta la ricerca anteriore.

## 6 · Decisione e prossima prova

**Conservare Ridge 0,1 + UNICA come riferimento.** Su TR meritano una verifica successiva sia il graduale sia la selezione per solo capitale. Il veto rigido resta un controllo di confronto. L’evidenza disponibile non giustifica una sostituzione operativa.

La prossima verifica utile è separare il merito del selettore da quello di E0414 e S11. Escludere a turno queste strategie e poi entrambe, a regole invariate, permette di misurare la dipendenza dai singoli percorsi. Per una conferma indipendente servono date nuove dopo il congelamento, universi datati e osservazioni di esecuzione TR.

## 7 · Metodo e replica

Ogni mese la griglia locale combina tre penalità Ridge (0,1, 0,01 e 1) con UNICA, E0013 ed E0414. L’estesa aggiunge UNICA, E0013, E0414 e S11 della filiera storica W09 senza le 112 integrazioni Q. Sono i tre cataloghi completi di W10. Le strategie erano già note su queste date. Restano i limiti sulla composizione storica, sui titoli cessati e sulle graduatorie ricostruite.

Il walk-forward annidato riparte dai bersagli datati di W10 e ricalcola 1.326 valutazioni interne da aprile 2022 fino alla prima apertura del mese precedente, usata solo per valorizzare il conto. La selezione è mensile. Il conto esterno parte liquido e resta continuo ai cambi. I modelli a monte mantengono gli addestramenti temporali di W10. L’annidamento riguarda le alternative dichiarate, con la penalità fissata prima della prova.

Con V capitale interno, D perdita massima positiva e D₀ quella di Ridge, il punteggio graduale è V × min(1, (1−D)/(1−D₀)) elevando solo il fattore di correzione a λ. Si usa λ=1, con λ=0 per il solo capitale. Il veto scarta chi supera D₀. Il confronto annualizzato usa il logaritmo della crescita diviso per gli anni prima della penalità logaritmica.

Quote intere, margine 5%, un’unità di valuta locale per eseguito, 15 punti base per lato, 10 aggiuntivi sugli stop. Aperture nominali Xetra per TR, rettificate per USA ed EU. Nessuna imposta o vendita finale. Lo stress combinato applica una seduta di ritardo, 30 pb per lato, 50 pb sugli stop e acquisti limitati all’1% del volume mediano delle 20 sedute precedenti. Le vendite restano integrali. Le scelte sono quelle della base in tutti gli stress.

La verifica ha riconciliato 1.224 scelte, 287 conti, 52.588 movimenti e 6.114 stop. Le simulazioni tronche confermano i prefissi dei conti di base. La revisione indipendente verifica le decisioni dai saldi W10 e i patrimoni dai movimenti. Lo scarto massimo è inferiore a 0,000000001 in valuta locale.

Ripristinare W10 e le sue dipendenze nella stessa radice di W11. Usare Python 3 con NumPy e pandas ed eseguire `bash W11/replica.sh` dalla radice. Le impronte delle fonti e degli esiti identificano le copie originali. Nel pacchetto privato sono inclusi gli ordini, le curve e i dettagli mensili. In conti.csv DD è una perdita positiva in percentuale, in scelte.csv e interni.csv è una frazione. I costi riportano commissioni e attrito per lato. Lo slittamento è già nel prezzo.

[Piano W11](https://github.com/AM1975MA/Test/blob/86b3d6ab677d6da76351ecec73eba334173d6b11/research/perseo_20261124/et/w11/PIANO.md) · [Revisione](https://github.com/AM1975MA/Test/blob/9708d7bfd95db0db8ec040a26e81aa5945e018b0/research/perseo_20261124/et/w11/revisione.md) · [Origine W10](https://github.com/AM1975MA/Test/blob/3143917facad90fbc9fcbf613dfe8baf2dfd6a1e/research/perseo_20261124/et/w10/README.md)
