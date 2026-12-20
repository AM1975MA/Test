# Perseo · ET179 A–E · 20 dicembre 2026

**Conservare UNICA.** La calibrazione continua L03 riduce l’errore medio sull’universo, ma il trasferimento ai pesi è respinto sullo storico di sviluppo. L’efficacia prospettica rimane da misurare. E14 resta candidata. Mantenere ORIG, coppie F7, pesi selettivi e protezioni di UNICA con esecuzione D2. V01, phase1 e casuale restano sospesi.

[Storico della chat ET172–178 e 15 layer](https://github.com/AM1975MA/Test/blob/405dc7ee89c721cee472a0ffd3cb6e4593b36872/research/perseo_20261124/et/et178/CHAT_ETF.md) · [Piano ET179 prima dei calcoli](https://github.com/AM1975MA/Test/blob/f2242fb2808b167b864ec2530f5e818e80ff781f/docs/perseo/esperimenti/2026-12-20_ET179ABCDE_v1.md) · [Decisioni congelate](https://github.com/AM1975MA/Test/blob/c7dc40a364ffc2b3c771d1c93992512295d4b17d/research/perseo_20261124/et/et179/decisions.csv) · [Risultati depositati](https://github.com/AM1975MA/Test/commit/7acadb66b3332bed1f7c02c533ddc260ec0bfe45) · [Confronto ET174](https://github.com/AM1975MA/Test/blob/711f05f81d40523776e4bbd5a5224cf2a9d30286/research/perseo_20261124/et/et174/README.md)

## 1. Verifica sui piani nuovi · aperta

Mandato della chat ETF dopo ET178. Proseguire la verifica L03 mantenendo aggiornata la wiki. Verificati lo stato del ramo di ricerca, il registro, lo Spazio, l’inventario della cartella ETF di Library e gli input ET174. Nessun piano P01 con previsioni L03 e deposito verificabile prima dell’apertura reperito dopo ottobre 2026. La valorizzazione del 2 novembre e il segnale di portafoglio europeo non sono il piano completo. Non si può stimare un risultato prospettico.

[Procedura per il primo piano ammissibile](AVANTI.md) e [controlli di acquisizione](acquisizione.py). 28 prove sintetiche, di cui 25 casi respinti, 2 accettati e un gruppo senza dati validi conservato senza punteggio. Il programma non certifica l’autenticità di una ricevuta esterna. Nessuna acquisizione futura, pianificazione o modifica operativa avviata.

## 2. Brier e ordinamento · sviluppo storico

Stessa origine di ET174, con tutto il confronto separato dalle osservazioni future. Le 55.088 previsioni sono riprodotte su 102 piani, 34 per paniere. Escluse dal solo punteggio 1.651 osservazioni prive di termine completo (ottobre USA e TR) e 1.167 prive di prezzi o volumi idonei. 52.270 esiti validi e 200 sui titolari. Evento di scarto di almeno cinque punti, in valore assoluto, rispetto alla mediana dei rappresentanti. Segno ET90 congelato, parametri trimestrali stimati dai soli mesi maturi. Per ogni gruppo, Brier medio per piano, poi mesi equiponderati. I 200 punteggi per gruppo e piano di universo e coppia coincidono con ET174 entro 3 × 10⁻¹⁶.

Riduzione percentuale di Brier di A2 continua rispetto ad A1 di ET130 per fasce. Positivo indica minore errore. Medie sui mesi validi di ciascun paniere, 33 / 34 / 33.

| Gruppo | USA | EU | TR |
|---|---:|---:|---:|
| Tutti | +0,33% | +1,09% | +1,35% |
| Esclusi i titolari | +0,37% | +1,02% | +1,36% |
| Coppia F7 | −0,46% | +2,44% | +1,09% |
| Favorito | −1,34% | +2,86% | −1,84% |
| Compagno | +0,44% | +1,96% | +4,37% |

Rispetto ad A0 di ET90, sulla coppia +6,91 / −1,12 / +24,86%. Su 33 mesi comuni, l’unica banda principale interamente favorevole ad A2 contro A1 riguarda l’universo TR. Nessuna delle tre bande per la coppia esclude zero. Sul favorito USA e TR il miglioramento medio dell’universo si inverte. L’ampiezza A2 non inverte l’ordine grezzo di A0 in nessuno dei 102 piani e introduce 10.307 pareggi fra coppie di ETF nello stesso piano. Questo dato riguarda solo la probabilità di uno scostamento ampio. ORIG non cambia. [Risultati](predictive.csv) · [Contributi in Brier](attribution.csv) · [Ordine](ordering.csv) · [Bande](bands_prediction.csv) · [Criteri](gates_prediction.csv).

## 3. Scelte di peso e CAGR · trasferimento respinto

Per isolare L03 si mantiene S1 di ET130. Se il rischio relativo atteso del favorito supera di oltre 30 punti base quello del compagno si dimezza lo scostamento dal 50/50. H11 usa A1, H21 usa A2. Lo scarto fra H21 e H11 attribuisce il cambiamento alla sola calibrazione. Lo scarto fra H21 e UNICA misura l’intera regola di peso. UNICA e F7 hanno i significati storici. Periodo dal 2 gennaio 2024 al 2 novembre 2026, 34 mesi di sviluppo. CAGR dopo gli attriti e prima delle imposte. Scarti in punti calcolati prima dell’arrotondamento.

| Area | UNICA | H11 fasce | H21 continua | H21 − H11 | H21 − UNICA |
|---|---:|---:|---:|---:|---:|
| USA | 67,57% | 58,66% | 58,95% | +0,29 | −8,63 |
| EU | 28,08% | 28,99% | 28,42% | −0,57 | +0,34 |
| TR | 65,43% | 62,43% | 63,14% | +0,71 | −2,29 |

38 riduzioni comuni, 59 mantenimenti, 3 tagli aggiunti e 2 eliminati. Il 3 gennaio 2025 negli USA e il 2 luglio 2024 su TR spiegano da soli il rispettivo vantaggio sul modello a fasce. Tornando a H11 in quella sola data lo scarto si azzera. In EU ciascun cambiamento danneggia il risultato. Una singola omissione lascia H21 sotto H11 di 0,20–0,51 punti. Contro UNICA il +0,34 europeo scende a −0,04 senza l’intervento comune del 1° luglio 2024. Quel controllo usa le [omissioni ET174](https://github.com/AM1975MA/Test/blob/711f05f81d40523776e4bbd5a5224cf2a9d30286/research/perseo_20261124/et/et174/omissions.csv) dopo aver verificato che H21 e H22 coincidono in tutti i piani.

| Δ punti rispetto a UNICA, salvo indicazione diversa | USA | EU | TR |
|---|---:|---:|---:|
| K, solo tagli comuni | −8,63 | +0,55 | −2,99 |
| N, solo tagli aggiunti | 0,00 | −0,20 | +0,72 |
| R, solo tagli rimossi | −0,30 | +0,36 | 0,00 |
| M2 rispetto a M1, saldo invece della sola coda | 0,00 | −0,47 | 0,00 |
| H21, costo 30 pb | −8,13 | +0,34 | −2,11 |
| H21, ritardo una seduta | −7,36 | +0,70 | −1,32 |
| H21, stress congiunto | −6,82 | +0,69 | −1,16 |

K, N e R sono conti autonomi. Gli scarti non sono additivi. Nessun nuovo taglio negli USA, un solo nuovo taglio su TR. Due sole modifiche del saldo M, entrambe in EU. Ogni stress è confrontato con UNICA nello stesso scenario. Il costo base è 15 pb per lato più 1 per ordine. Lo scenario congiunto include il ritardo, 30 pb per lato e 10 pb aggiuntivi sugli stop. [Piani](changes.csv) · [Omissioni singole](episodes.csv) · [Scarti](gains.csv) · [Conti](accounts.csv) · [Ordini senza quotazioni](events.csv.gz).

12.000 ricampionamenti circolari sincronizzati, seme 20261212, blocchi 6 con sensibilità 3 e 12, massimo standardizzato simultaneo al 95%. Due famiglie previsive da 6 confronti, una economica da 12 sui 34 mesi comuni, di cui 3 senza variazione. Nessun limite economico inferiore positivo con blocchi di sei mesi. Sono scarti log annualizzati, distinti dai punti di CAGR. Nessuna inferenza dai soli cinque episodi. Le bande non correggono tutta l’esplorazione Perseo. [Bande](bands_economic.csv) · [Robustezza](robust.csv) · [Criteri](gates_economic.csv) · [Verdetto](verdict.csv).

**Condizione di riesame.** Su nuovi piani autentici verificare prima la calibrazione sui titolari e separare il favorito dal compagno. Una modifica dei pesi richiede beneficio economico stabile su UNICA, robusto a costi e omissioni. Disponibilità originaria e rendimenti totali restano limiti. Nessuna promozione.

## Controlli e replica privata

- 120 percorsi con Q D2 dal 2020, 24.950 eseguiti simulati dal 2024, 84 controlli coincidenti con ET174 su patrimonio, pesi e ordini. La revisione indipendente dei file locali conferma il calcolo predittivo, le bande, la fragilità e gli otto percorsi di omissione, con errore di CAGR inferiore a 3 × 10⁻¹⁶. Cronologia Git verificata separatamente. [Parità](parity174.csv) · [Cassa e CAGR](checks.csv) · [Controlli sintetici](technical.csv).
- Perseo_ET179.zip contiene il rapporto, gli script, gli esiti e la copia privata di Perseo_ET174.zip, identificata in [inputs.sha256](inputs.sha256). Estrarre in una cartella nuova. Dalla radice eseguire `python et179/replica.py`, poi `python et179/report.py` e `python et179/validate.py`. Ambiente Python 3.12 con le dipendenze di [ET174](https://github.com/AM1975MA/Test/blob/711f05f81d40523776e4bbd5a5224cf2a9d30286/research/perseo_20261124/et/et174/requirements.txt). Le quotazioni e gli importi completi restano nel pacchetto privato. Verificate le [impronte di congelamento](frozen.sha256), le [45 uscite](outputs.sha256) in una cartella separata e il rapporto HTML identico.
