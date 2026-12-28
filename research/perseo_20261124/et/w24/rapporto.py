"""Rapporto sui risultati di W24. Eseguire dalla radice con i file di riepilogo e privato/esecuzione.csv."""
from pathlib import Path
import pandas as pd,numpy as np,os
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
base=Path(os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter'))
for label,name in [('r','400Regular'),('b','700Bold')]:fm.registerFont(TTFont(label,str(base/('Inter_'+name+'.ttf'))))
W,H=600,820
c=canvas.Canvas('Perseo_W24.pdf',pagesize=(W,H),invariant=True)
c.setTitle('Perseo ETF   /   W24 e W24B   •   Come migliorare i risultati su TR')
c.setAuthor('Perseo ETF')
ink='#102E43';muted='#415C70';teal='#00695F';red='#AB4126';grey='#D3E1E5';light='#EFF5F6';pale='#E1F3EE';blue='#225F90'
def rect(x,y,w,h,co):
 c.setFillColor(HexColor(co));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def tx(x,y,s,size=10,b=False,col=ink,right=False):
 c.setFont('b' if b else 'r',size);c.setFillColor(HexColor(col))
 (c.drawRightString if right else c.drawString)(x,H-y,str(s))
def para(y,s,size=10.6,width=520,leading=15,col=muted,x=40):
 for l in simpleSplit(s,'r',size,width):
  tx(x,y,l,size,False,col);y+=leading
 return y
def head(n,section,title):
 rect(40,28,12,12,teal);tx(60,39,'PERSEO ETF     /     W24 + W24B',10,True,teal)
 tx(560,39,section.upper(),9,True,muted,True);rect(40,54,520,1,grey)
 tx(40,92,title,22,True)
 rect(40,776,520,.75,grey);tx(40,795,'28 DIC 2026     /     SIMULAZIONI STORICHE     /     GEN 2024 – OTT 2026',8,True,muted)
 tx(560,795,f'{n}   /   4',9,True,teal,True)
def title(y,s):tx(40,y,s,13,True)
def panel(y,h,title,s):
 rect(40,y,520,h,pale);rect(40,y,3,h,teal);tx(54,y+21,title,11,True,teal)
 assert para(y+39,s,10.2,491,14,ink,54)-14<=y+h-6
def table(y,heads,rs,xs,highlight=(),ht=25):
 rect(40,y,520,23,ink)
 for j,(s,x) in enumerate(zip(heads,xs)):tx(x,y+15,s,8.8,True,'#FFFFFF',j>0)
 for i,row in enumerate(rs):
  t=y+23+ht*i
  if i in highlight or i%2==0:rect(40,t,520,ht,pale if i in highlight else light)
  for j,(s,x) in enumerate(zip(row,xs)):tx(x,t+ht*.66,s,9.6,i in highlight,teal if i in highlight else ink,j>0)
 rect(40,y+23+ht*len(rs),520,.6,grey)
def pct(q):return ('%.2f%%'%q).replace('.',',').replace('-','−')
def fmt(q):return f'{q:+.2f}'.replace('.',',').replace('-','−')
def val(x):return f'{x:,.0f}'.replace(',','.')
def load(name):return pd.read_csv('W24/'+name+'.csv')
a=load('risultati');b=load('risultatiB');ab=pd.concat([a,b[(b.metodo=='XB')|b.scenario.isin(['prima','volume'])]])
def row(m,market='TR',kind='panieri',sc='base'):
 r=ab.query('metodo==@m and area==@market and ambito==@kind and scenario==@sc')
 assert len(r)==1
 return r.iloc[0]
head(1,'Decisione di ricerca','Su TR pesi e stop di D recuperano terreno')
para(118,'Il test confronta 13 modelli combinati su 90 panieri e tre cataloghi. D assegna un voto per coppia di ETF. XD101 usa le stesse proporzioni e riduce il capitale in funzione della volatilità storica.')
panel(151,82,'La proposta completa P non supera la prova su TR','P guadagna 3,53 punti annui sul catalogo completo rispetto a D con stop isolato. Sui 30 panieri perde invece 2,33 punti in mediana e vince solo in 13. Il calo massimo del catalogo peggiora di 2,36 punti.')
title(264,'Rendimento e rischio su Trade Republic')
para(284,'CAGR e calo massimo mediani dei 30 panieri. Le ultime due colonne riguardano il catalogo completo.',9.8)
models=[('R','Ridge 0,1 + UNICA'),('R010','Ridge a pesi uguali'),('T_I','T · sette tarature'),('M1213_I','T con pesi e stop di D'),('D_I','D · voto per coppia'),('XD101_I','XD101 · rischio limitato'),('XB','XB · XD101 con banda'),('P','P · proposta completa')]
rr=[]
for m,label in models:
 r=row(m);f=row(m,kind='catalogo')
 rr.append([label,pct(r.CAGR),pct(r.maxDD),str(round(r.Sharpe,2)).replace('.',','),pct(f.CAGR),val(f.saldo)+' €'])
table(299,['Metodo','CAGR','Calo max','Sharpe','CAGR intero','Saldo intero'],rr,[48,244,318,379,469,552],(4,6),24)
para(535,'Capitale iniziale di 10.000 €. Risultati al netto dei costi simulati, prima delle imposte. D, XD101, T e varianti usano lo stop stimato nel gruppo, indicato nei dati dal suffisso _I per i controlli.',9.6,520,14)
title(585,'Quale modifica vale la pena conservare?')
para(607,'1. Su T, ripristinare insieme pesi e stop di D recupera 4,29 punti annui e riduce il calo di 1,39 punti in mediana. Il recupero si osserva in 22 panieri. Eliminare anche le altre cinque tarature aggiunge 0,82 punti rispetto a questo passaggio.')
para(665,'2. Su XD101, la banda di ribilanciamento riduce costi e ordini in tutti e 30 i panieri TR. XB rinuncia a 2,77 punti annui rispetto a D, ma riduce il calo massimo di 2,02 punti in mediana e lo migliora in 27 panieri.')
para(728,'Gli scarti confrontano i metodi nello stesso paniere prima di prendere la mediana. Possono quindi differire dalla sottrazione fra le colonne della tabella. Gli scarti fra passaggi non si sommano.',9.4,520,13)
c.showPage()
head(2,'Contributo delle modifiche','Quando evitare un ribilanciamento')
para(118,'Se gli ETF restano gli stessi e ogni peso varia di meno di 5 punti di portafoglio, XB mantiene i pesi obiettivo precedenti, salvo riduzioni di esposizione. Stop e rientri restano attivi. Il confronto è con XD101 a parità di segnali e di scala del rischio.')
title(184,'XB meno XD101 sui 30 panieri TR')
para(205,'Differenza di CAGR per paniere, in punti percentuali annui. I panieri sono ordinati per risultato.',9.6)
dd=load('privato/esecuzione').query("scenario=='base' and area=='TR' and gruppo!='FULL'").pivot(index='gruppo',columns='metodo',values='CAGR')
v=np.sort((dd.XB-dd.XD101_I).values);assert (v>0).sum()==25
for val0 in [-.5,0,.5,1.0]:
 y=314-74*val0;rect(79,y,480,.7,grey if val0 else muted);tx(71,y+3,('0' if not val0 else fmt(val0)),8.5,False,muted,True)
for j,value in enumerate(v):rect(81+16*j,min(314-74*value,314),12,abs(74*value),teal if value>0 else red)
tx(81,373,'5 panieri in perdita relativa',9,True,red);tx(558,373,'25 panieri in guadagno relativo',9,True,teal,True)
panel(393,78,'32 ordini in meno e 41,88 € di costi risparmiati in mediana','Il saldo finale aumenta di 80,19 € in mediana sui 34 mesi. Il vantaggio annuo di 0,20 punti resta incerto. L’intervallo simultaneo al 95% su TR va da −0,14 a +0,53 punti.')
title(501,'La stessa banda nei tre mercati')
rr=[]
for ar in ['TR','USA','EU']:
 t=load('confrontiB').query("area==@ar and ambito=='panieri' and variante=='XB'").set_index('scenario')
 i=load('intervalliB').query("area==@ar and ambito=='panieri' and variante=='XB'").iloc[0]
 rr.append([ar,*[fmt(t.loc[sc].delta) for sc in ['base','ritardo','severo']],str(int(t.loc['base'].meglio))+'/30',fmt(i.inf)+'  /  '+fmt(i.sup)])
table(517,['Area','Base','Ritardo','Severo','Migliori¹','Intervallo 95%'],rr,[48,164,244,324,407,552],(0,),23)
para(627,'¹ Panieri con CAGR più alto nel caso base. Scarti mediani appaiati in punti. Tra i 24 intervalli della prova aggiuntiva solo quello sui panieri USA per XB rispetto a XD101 esclude zero.',9.6,520,14)
title(679,'Quanto pesa il 2026?')
para(701,'Senza il 2026 il vantaggio della banda su TR è di 0,27 punti. Rimane di 0,08 togliendo i tre mesi più favorevoli al confronto. Sul catalogo TR intero XB guadagna solo 0,07 punti in base e perde 1,08 punti in stress severo contro XD101.')
c.showPage()
head(3,'Robustezza e controlli','Quanto dipende dall’esecuzione')
para(118,'Su TR il limite di volume incide più del calcolo delle quote alla chiusura precedente. I volumi storici Xetra servono per la simulazione. La quantità disponibile sul broker rimane da verificare.')
title(172,'CAGR mediano dei 30 panieri TR per scenario')
rr=[]
for sc,label in [('base','Base'),('costi','Costo di 30 pb per lato'),('ritardo','Ritardo di una seduta'),('prima','Quote prima dell’apertura'),('volume','Quote anticipate + limite 1%'),('severo','Stress severo')]:
 rr.append([label]+[pct(row(m,sc=sc).CAGR) for m in ['R','D_I','XB','P']])
table(189,['Ipotesi','Ridge','D','XB','P'],rr,[48,306,388,472,552],(0,),23)
para(370,'Caso base con quote intere sul 95% del capitale, 1 € per ordine, 15 punti base per lato e 10 aggiuntivi sugli stop. Stress severo con ritardo, 30 punti base per lato, 50 in più sugli stop e acquisti limitati all’1% del volume mediano delle 20 sedute precedenti.',9.7,520,14)
panel(428,80,'Due acquisti superano il volume giornaliero del listino','Sul catalogo completo TR succede in 2 dei 123 acquisti di D e in 2 dei 128 di XB. Il limite dell’1% è uno stress. Anche con questo limite e quantità calcolate prima dell’apertura rimane un caso per ciascun metodo.')
title(539,'I controlli e i limiti che restano')
para(561,'1. Stima mensile dello stop sulle sole metà ammesse, con TR, USA ed EU riuniti nello stesso gruppo. Ricalcolati S11 e i conti interni. Le 3.162 finestre hanno almeno 18 sedute di distacco. Un secondo calcolo conferma nomi e pesi di P.')
para(617,'2. Controllati 194 piani storici e le date di 92.434 righe di graduatoria. Restano condivisi segnali di mercato e priorità a monte. I dati disponibili non provano gli orari originali di ricezione né l’indipendenza completa dei panieri.')
para(674,'3. I 34 mesi sono già stati studiati. I 90 panieri condividono periodi e titoli. Con 10.000 ricampionamenti sincronizzati a blocchi di sei mesi, tutti i 72 intervalli stimabili sui 90 confronti principali includono zero.')
para(736,'Resta il riferimento Ridge 0,1 + UNICA. Tenere XB come verifica separata su date nuove, senza cambiare la prova W21-N né la strategia operativa.',9.7,520,14,teal)
c.showPage()
head(4,'Diagnosi per componente','Il voto spiega gran parte del divario')
para(118,'D assegna un voto a ciascuna coppia distinta di ETF. La proposta P divide prima i voti a metà fra nove modelli Ridge e quattro storici, poi elimina i duplicati dentro ogni gruppo. Questa scelta penalizza TR e favorisce gli USA.')
title(185,'Contributi sui panieri, in punti di CAGR')
d=load('confronti').query("ambito=='panieri' and scenario=='base'").set_index(['variante','riferimento','area'])
rr=[]
for x,y,l in [('M1213_I','T_I','Ripristino dei pesi e dello stop di D'),('D_I','M1213_I','Eliminazione delle altre tarature'),('V','D_I','Voto diviso tra le due famiglie'),('B','V','Più capitale in caso di accordo'),('Q','B','Limite basato sulle perdite passate'),('P','Q','Banda sui piccoli ribilanciamenti'),('P','D_I','Combinazione P contro D')]:
 rr.append([l]+[fmt(d.loc[x,y,ar].delta) for ar in ['TR','USA','EU']])
table(202,['Modifica rispetto al passaggio precedente','TR','USA','EU'],rr,[48,386,471,552],(6,),23)
para(403,'Con due ETF sostenuti da entrambe le famiglie, B aumenta il capitale di metà della distanza dal 100%. Su TR questo accade solo in 21 sedute di un singolo paniere. Q riduce l’esposizione quando le perdite giornaliere interne di B superano in media quadratica quelle di D negli ultimi dodici mesi.',9.8,520,14)
panel(464,86,'La risposta cambia se si esclude il 2026','Nei panieri TR, P supera Ridge di 9,19 punti annui sull’intero periodo ma perde 4,75 punti nel 2024–25. Senza il 2026 e con una seduta di ritardo, anche D e XB perdono rispettivamente 3,08 e 2,83 punti contro Ridge.')
title(584,'Quanta informazione arriva dal resto del catalogo?')
para(607,'Le coppie finali appartengono sempre al gruppo. Su 1.290 formazioni storiche TR, 958 partono da almeno un nome esterno. Il filtro del gruppo li sostituisce prima del voto. Togliendo tutte le priorità U109 e F7 cambiano 703 coppie con filtro di cluster. Questo conteggio include anche le priorità interne.')
para(685,'La verifica successiva richiede la ricostruzione delle priorità M5 e delle previsioni M6 per gruppo e una prova registrata prima delle aperture su mesi nuovi. I risultati qui riportati descrivono lo storico disponibile.')
tx(40,755,'Piano, controlli per componente e dati aggregati della prova',9.7,True,teal)
c.linkURL('https://github.com/AM1975MA/Test/tree/b344cea008b031da6ee2366831e3bde84fd36942/research/perseo_20261124/et/w24',(39,61,360,78),relative=0)
c.showPage();c.save()
