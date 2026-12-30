# F22 · Revisione indipendente

Dalla radice della [replica](../REPLICA.md), dopo avere ricostruito i conti storici, eseguire le prime due righe Python per il [piano principale](../PIANO.md). Le ultime due eseguono la verifica distinta dell'[appendice D](../DISTANZA.md).

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B f22/revisione/riesame.py
python3 -B f22/revisione/stallo.py
python3 -B f22/revisione/riesame.py --distanza
python3 -B f22/revisione/stallo.py --distanza
```

Entrambi i programmi possono ricevere il codice di una singola area per verificarla senza scrivere le tabelle finali. Le procedure usano gli ingressi e le tracce archiviate, senza importare il simulatore o gli stimatori della strategia. La verifica riguarda la correttezza dei calcoli sullo storico noto. I [conti](../audit/) sono oggetto di un controllo separato.

## Maturazione e scelte

[scelte.csv](scelte.csv) raggruppa area, ritardo e popolazione. La popolazione «metà» somma le 30 composizioni. Gli scarti riportano il massimo assoluto e intervallo_min la distanza minima in sedute fra una chiusura del bersaglio e il mese di stima che la utilizza.

- Il registro delle proposte fornisce identificativi, date, importi, disponibilità e rivalutazione. La revisione ricava dalle aperture precedenti i rendimenti delle due componenti e dell'indice. Ripete il calcolo di costo, calma e accelerazione. Lo stato di stallo usa l'ultimo saldo di g prima della proposta, nello scenario base del ritardo corrispondente. Negli stress il costo di esecuzione entra con la tariffa dello stress.
- Per gli episodi interni con dieci aperture successive si controllano la coincidenza del ramo intero con g, il saldo iniziale comune e le commissioni del ramo intero. I tre rami conservano il massimo e l'età di g al momento dell'asta. Si calcolano i vantaggi netti delle due alternative e la rinuncia al rialzo alle aperture 1, 3 e 5. Per P un contatore giornaliero ricostruisce le differenze di stallo fino alla decima apertura.
- Tutte le stime usano il calendario locale e le sole osservazioni mature con almeno cinque sedute dall'ultima apertura di esito. Alla dodicesima osservazione disponibile si confrontano la media e le tre regressioni Ridge, qui risolte tramite scomposizione ai valori singolari su matrici centrate e ponderate. La scelta interna per ciascun bersaglio si verifica sulle ultime 48 previsioni emesse in avanti già mature, con almeno otto osservazioni. Fino a quel momento si usa la media. In caso di punteggi equivalenti per le frazioni, entro 10⁻¹², ha precedenza la maggiore percentuale di rotazione.
- Le colonne scarto_stime e scarto_metodi confrontano rispettivamente le previsioni selezionate e quelle dei quattro modelli. Le decisioni vengono ricostruite per tutte le proposte interne e per ogni episodio delle otto regole sui conti esterni, compresi gli avvii brevi. Il programma si arresta alla prima divergenza di scelta. I contatori delle previsioni esterne conteggiano le proposte per le quali esistono stime anche quando la regola meccanica non se ne serve.
- Sui cataloghi lunghi di P, P_completi conta le proposte con dieci aperture successive e P_non_interrotti quelle senza una seconda proposta prima della decima apertura. Si confrontano i saldi del ramo scelto con il conto esterno fino alla prima proposta successiva o alla fine delle dieci aperture. Per i casi non interrotti si verifica anche la somma delle commissioni.

[scelte_D.csv](scelte_D.csv) contiene l'appendice esplorativa. Si verifica anche che le proposte, gli indicatori, i tre rami, le commissioni e i primi quattro bersagli restino quelli del piano principale. La nuova penalità usa la differenza di profondità media del calo nei dieci saldi seguenti. episodi_profondita_diversa conta differenze di profondità media oltre 10⁻¹² in frazione di capitale. D_vs_P conta le scelte diverse sugli stessi stati interni di g.

## Effetto della penalità

[penalita.csv](penalita.csv) e [penalita_D.csv](penalita_D.csv) isolano i cambi di decisione sui cataloghi del percorso interno g e del rispettivo conto esterno continuo P o D. I confronti sono condizionati allo stesso stato prima di ciascuna asta.

- episodi riguarda le proposte la cui asta cade nella finestra. dieci_aperture richiede anche il decimo saldo successivo entro il termine della stessa finestra. stallo_diverso richiede che almeno due dei tre rami producano un numero diverso di sedute di stallo fra quelle dieci. Lo stesso controllo è presente anche per D, pur avendo D come bersaglio la profondità del calo.
- ammissibili richiede prezzi validi, previsione presente, assenza di accelerazione e presenza di calma oppure di stallo di g. Si conta prima della selezione per utilità e del controllo sul vantaggio netto. Le due colonne successive limitano il conteggio alle proposte con esito disponibile e ai casi che cambiano lo stallo.
- solo_penalita confronta la scelta finale con quella ottenuta usando il punteggio di R, mantenendo i filtri di P o D. solo_filtro confronta quest'ultima decisione con T, togliendo il vincolo di calma o stallo. Le due differenze possono sovrapporsi e non sono additive. P_vs_T o D_vs_T indica la differenza complessiva. zero, meta e intero contano le frazioni decise prima delle restrizioni di esecuzione.

## Durata e obiettivi

[stallo.csv](stallo.csv) e [stallo_D.csv](stallo_D.csv) riportano i valori del catalogo per ciascuna area, scenario e regola, insieme al numero di metà che superano ogni condizione nelle colonne con suffisso _30. La minuscola p indica P del ciclo F20. L'inizio di gennaio 2022 è escluso dal conteggio delle variazioni e il primo saldo di gennaio 2025 è incluso. stallo conta le sedute dal 63° giorno sotto l'ultimo massimo, mantenendo la storia dal 2020. Il raggiungimento del massimo azzera il contatore. stallo82 riguarda l'intero storico e stallo_fuori ne sottrae il conteggio del triennio. Le due misure di rendimento con esclusioni moltiplicano soltanto i fattori ammessi. Nel calcolo dei mesi forti vale il riferimento locale H con soglia 10%, identificato a consuntivo.

tutti6 combina riduzione di almeno 21 sedute, guadagno di almeno due punti percentuali negli ordinari brevi, calo rispetto al massimo storico e rendimento triennale almeno pari a Z, fattore e numero dei mesi forti su 82 mesi almeno pari a Z. tutti9 richiede inoltre che lo stallo complessivo e il calo massimo su 82 mesi non aumentino e che il CAGR non diminuisca. Tolleranza di 10⁻⁸ punti per i confronti sui rendimenti. Le soglie 42 e 84, il massimo azzerato a gennaio 2022 e il diverso perimetro dei mesi forti sono controlli di sensibilità.

Questo riesame non rigenera tutte le opportunità originarie o gli ordini delle alternative inattuate e non dimostra l'indipendenza dei campioni. I rami alternativi derivano dal medesimo storico e si sovrappongono. La variazione di una singola decisione a stato fissato non determina da sola il rendimento del conto continuo.
