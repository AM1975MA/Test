"""Consolida i confronti numerici e produce gli aggiornamenti di copertura."""
import csv,collections
from pathlib import Path
def leggi(p):
    with open(p) as f:return list(csv.DictReader(f))
def salva(p,righe):
    with open(p,'w') as f:
        w=csv.DictWriter(f,fieldnames=list(righe[0]));w.writeheader();w.writerows(righe)
rep={38:'Fattori europei F1–F3 e verifica indipendente sullo snapshot compatto.',
40:'Filtro storico per 9 ETF a distribuzione rieseguito. La sigla ricorre nel codice del filtro. Manca un verbale autonomo.',
77:'Predizioni a 125 sedute e struttura della coppia.',
78:'Selezione delle variabili su orizzonti brevi.',
79:'Confronto degli orizzonti brevi e controllo del segno.',
81:'Allocazione dei primi due, contabilità e diagnostica.',
82:'Allocatore a breve orizzonte, previsioni, pesi e conti.',
83:'Allocazione fra 0 e 100%, previsioni, pesi e conti.',
84:'Allocatore aggressivo, analisi degli eventi e seguito. Esclusi due riepiloghi ausiliari.',
85:'Affidabilità, utilità e analisi degli errori.',
86:'Affidabilità sulle code ed estensioni. Escluso un intervallo supplementare.',
87:'Test di segno su 90 eventi USA. Escluse le permutazioni, il registro e un riepilogo.',
88:'Prezzi EIA e segno. Il ritardo di pubblicazione è ipotetico.',
89:'Audit della disponibilità dei dati futures. Acquisizione a monte esclusa.',
90:'Filtro di errore sui futures. Catalogo e dati di mercato congelati.',
106:'Diagnostica su 20 percorsi, comprese le quattro repliche del riferimento. Esclusi sei prospetti accessori.',
107:'Simulazione dei 200 percorsi, nessuno supera le soglie. Esclusi otto prospetti indipendenti o accessori.'}
par={47:'Primo stadio di OLC47. Composizione dei mesi e annualizzazione su 42 righe.',
48:'Verificati errori di previsione, fattori mensili e 192 scelte di maturità.',
50:'CAGR su 40 combinazioni e differenze rispetto al 50/50 europeo.',
51:'Differenze di costo e di rendimento, CAGR 2021–24 su 22 combinazioni.',
52:'CAGR di sei politiche EU dai rendimenti annui del foglio dei risultati.',
54:'CAGR di cinque politiche per mercato in EU e USA.',
59:'183 righe, 15 possibili corrispondenze con proxy. Nessuna quotazione di sede attestata.',
80:'72 righe di metriche dai rendimenti giornalieri originali.',
93:'36 righe di metriche dai rendimenti giornalieri USA.',
97:'240 righe di metriche dai rendimenti delle varianti principale, B, C e D.',
100:'Composizione agosto–ottobre di sei percorsi, tre per mercato.',
101:'Conti nativi e prudenti. Riprodotti CAGR e perdite massime di 80 percorsi.',
102:'CAGR e perdite massime di 76 percorsi dai saldi giornalieri.',
103:'CAGR e perdite massime di 48 percorsi dai saldi giornalieri.'}
casi={'ET01':'Rinvii collettivi a una lacuna. Manca una prova individuale.',
      'ET02':'Due usi di et2 nel codice riguardano ExtraTrees. Manca una prova individuale.',
      'ET03':'Nessuna fonte primaria attribuibile a ET03 nel perimetro esaminato.',
      'ET04':'Nessuna fonte primaria attribuibile a ET04 nel perimetro esaminato.'}
attese={38:10,40:2,77:3,78:4,79:4,81:9,82:9,83:8,84:19,85:14,86:22,87:4,88:5,89:5,90:8,106:42,107:803}
R=[];M=[r for r in leggi('ricalcoli.csv') if r['sigla'].startswith('OLC')]+leggi('ricalcoli_et.csv');out=[]
def voce(sigla,livello,verifica,p):
    out.append(dict(sigla=sigla,livello=livello,verifica=verifica,riscontro='origini/'+p))
for k,v in casi.items():voce(k,'lacuna',v,'README.md')
voce('OLC49','solo documentale','Il foglio NOTE, cella B2 di OLC50, cita ETF_OLC49_EU_RISK_20261105. Protocollo e risultati individuali ancora mancanti.','README.md')
for n,s in rep.items():
    d=leggi(f'esito{n}.csv')
    assert len(d)==attese[n]==len({r['tabella'] for r in d})
    assert all(int(r['fuori_tolleranza'])==int(r['altri_diversi'])==0 and r['sigla']==f'OLC{n}' for r in d)
    R+=d
    voce(f'OLC{n}','ricalcolo parziale' if n==40 else 'rieseguita da input congelati',s+f' Concordano {len(d)} tabelle.','repliche.csv')
for n in range(5,10):
    k=f'ET0{n}'
    p,y=[r['righe_verificate'] for r in M if r['sigla']==k]
    voce(k,'ricalcolo parziale',f'Capitale, CAGR e perdita massima su {p} percorsi e {y} rendimenti annuali dai saldi congelati.','ricalcoli.csv')
for n,s in par.items():
    voce(f'OLC{n}','ricalcolo parziale',s,'ricalcoli.csv')
assert {r['sigla'] for r in M}=={r['sigla'] for r in out if r['riscontro'].endswith('ricalcoli.csv')}
assert len(M)==34 and len(R)==971
assert len(out)==len({r['sigla'] for r in out})
for dp,name in [(R,'repliche'),(M,'ricalcoli')]:
    assert all(int(r['fuori_tolleranza'])==0 for r in dp)
    print(name,len(dp),sum(int(r['numeri']) for r in dp),max(float(r['errore_max']) for r in dp))
    salva(name+'.csv',dp)
print(len(out),collections.Counter(r['livello'] for r in out))
salva('aggiornamenti.csv',sorted(out,key=lambda r:(r['sigla'][:2],int(r['sigla'].lstrip('ETOLC')))))
