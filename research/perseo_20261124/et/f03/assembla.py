"""F03. Un solo livello di riscontro per scheda, conservando la prima mappa separata."""
import csv
from collections import Counter
from pathlib import Path
p=Path(__file__).resolve().parent
def read(n):
    with (p/n).open() as f:return list(csv.DictReader(f))
a=read('storico/mappa.csv')
b=read('impronte.csv')
n=Counter(r['test'] for r in b)
assert all(r['identico']=='1' for r in b)
assert n=={'ET12–14':51,'W10':6,'W11':14,'W12':31,'W13':31,'W14':51,'W15':47,'W16':10,'W21':109,'W21N':12,'W22':116}
assert len(a)==len({r['sigla'] for r in a})==685
R='rieseguita da input congelati'
P='ricalcolo parziale'
T={}
def put(key,descr,prova='impronte.csv',st=P):
    for k in key.split():T[k]=(st,descr,prova)
put('ET12 ET13 ET14','Procedura congiunta ET12–14, inclusa ET14-E. Coincidono i 51 file di risultati comuni, 540 conti. Si conta un solo pacchetto.',st=R)
put('W10','Tre Ridge su ciascuna area. Controllo dei sei file di stime e delle coppie di W06. Nessuna estensione a tutti i conti W10.')
for k,d in [('W11','Conti, statistiche, episodi e revisione.'),('W12','Conti, statistiche, diagnosi e revisione.'),('W14','Tre aree, test, coda e verifica.'),('W15','Coalizioni, conti, controlli, analisi congiunta e rapporto.'),('W16','Ricostruzione delle griglie, nomi, conti e confronti.'),('W21','Sette tarature, 22.134 scelte riconciliate. TR perde rispetto a D in 24 metà su 30.'),('W22','28.458 rami mensili riconciliati. Recupero parziale su TR togliendo la taratura di pesi e stop.')]:
    put(k,d+f' Coincidono {n[k]} file.',st=R)
put('W13','Coincidono 31 esiti. Due impronte iniziali diverse, ridge_full.csv.gz e pairs.pkl. Controllo condizionato ai bersagli W10 e alle griglie.','ingressi_W13.csv')
put('W21N','Collaudo storico e controllo dello stop, 837 percorsi. Registro di gennaio conservato vuoto. Zero mesi prospettici completi.')
put('W31','279 conti BP riconciliati, 483.786 saldi e 155.556 ordini con le regole originali.','controllo_BP.csv')
put('F02','Riaddestramento LightGBM nativo, 12.772 stime e 3.506.624 punteggi identici. Spareggi USA sensibili alla precedenza.','ranking/README.md')
put('W19','Sostituzioni D e NO_CLUSTER rigenerate sui 93 universi, 8.339 formazioni attive per regola.','dati/locali.csv')
put('W23','S11 ristimato con segnali e distanze ereditate, 3.405 stime valide e 372 tagli.','dati/s11.csv')
put('U109 F7','Controllo dei 269 piani attivi U109 e di tutti i 271 piani F7 compresi i due inattivi.','dati/u109_f7.csv')
put('M4 M5 M6','Ristime storiche e su prefisso per la catena F7, condizionate agli input ereditati.','dati/filiera.csv')
put('U76','177.120 righe candidate. Riconciliate le priorità su dati intermedi, con prova separata del calendario EU.','dati/u76.csv')
put('U47','Saldi su 162 curve. Eseguito il codice originale per sei casi di controllo, 9.900 valorizzazioni e 3.530 ordini.','dati/LEGGIMI.md')
put('W08','Verifica del raccordo e del prefisso W08 con i controlli U47 fino a giugno 2026.','dati/u47.csv')
put('W09','Confronto del blocco storico U44 con il sorgente U47 e ristime parziali delle origini. Resta la differenza di versione W13.','dati/LEGGIMI.md')
assert set(T)<={r['sigla'] for r in a}
rows=[]
for r in a:
    k=r['sigla']
    s,d,u=T.get(k,(r['stato_storico'],r['ambito'],'storico/README.md'))
    rows.append([r['numero'],r['serie'],k,s,d,u])
with (p/'copertura.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['numero','serie','sigla','livello','verifica','riscontro'])
    w.writerows(rows)
print(Counter(r[3] for r in rows))
