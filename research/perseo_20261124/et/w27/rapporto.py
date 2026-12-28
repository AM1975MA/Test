"""Rapporto vettoriale W27 a partire dalle tabelle di riepilogo."""
from pathlib import Path
import pandas as pd,numpy as np,os
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
fonts=Path(os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter'))
for label,name in [('r','400Regular'),('b','700Bold')]:fm.registerFont(TTFont(label,str(fonts/('Inter_'+name+'.ttf'))))
W,H=600,822
c=canvas.Canvas('Perseo_W27.pdf',pagesize=(W,H),invariant=True)
c.setTitle('Perseo ETF   /   W27   /   Quali ribassi si invertono?')
c.setAuthor('Perseo ETF')
ink='#102E46';sub='#41596C';teal='#006F64';gold='#916017';red='#AA462D';grey='#D2DFE2';light='#F0F5F6';pale='#E4F3EF';blue='#3764AC';warm='#FBEEE9';white='#FFFFFF'
R=Path('W27/riepiloghi')
A=['TR','USA','EU'];hr=['mese','5s']
def read(name):return pd.read_csv(R/(name+'.csv'))
q=read('sintesi').query("periodo=='totale'").set_index(['area','insieme','orizzonte'])
b=read('intervalli').set_index(['area','orizzonte','misura'])
t=read('transizioni').query("periodo=='totale' and insieme=='panieri'").set_index('area')
f=read('sintesi_B').query("periodo=='totale' and insieme=='panieri'").set_index(['area','orizzonte'])
def rect(x,y,w,h,co):
 c.setFillColor(HexColor(co));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def tx(x,y,s,size=10,bold=False,col=ink,align='l'):
 s=str(s);font='b' if bold else 'r';w=fm.stringWidth(s,font,size)
 if align=='c':x-=w/2
 if align=='r':x-=w
 assert x>=22 and x+w<=578,(x,y,s,w)
 c.setFont(font,size);c.setFillColor(HexColor(col));c.drawString(x,H-y,s)
def para(y,s,until,size=10.4,width=518,leading=14.9,col=sub,x=40):
 for line in simpleSplit(s,'r',size,width):
  tx(x,y,line,size,False,col);y+=leading
 assert y-leading<until,(s[:40],y-leading,until)
def head(i,section,title):
 rect(39,30,11,11,teal);tx(59,40,'PERSEO ETF     /     W27',10,True,teal)
 tx(560,40,section.upper(),9,True,sub,'r');rect(40,54,520,1,grey)
 tx(40,90,title,22,True)
 rect(40,779,520,1,grey)
 tx(40,797,'28 DIC 2026     /     RICERCA STORICA     /     GEN 2024 – OTT 2026',8,True,sub)
 tx(560,797,str(i)+'   /   4',9,True,teal,'r')
def title(y,s):tx(40,y,s,13,True)
def num(x,n=4,sign=False):
 return (('%+.*f' if sign else '%.*f')%(n,x)).replace('.',',').replace('-','−')
def pct(x):return num(x*100,1)+'%'
def si(x):return f'{int(x):,}'.replace(',','.')
def table(y,x,heads,rows,h=23,size=10,sign=False):
 rect(40,y,520,h,ink)
 for j,(xx,s) in enumerate(zip(x,heads)):tx(xx,y+h*.68,s,8.5,True,white,'r' if j else 'l')
 for i,row in enumerate(rows):
  y+=h;rect(40,y,520,h,light if not i%2 else white)
  for j,(xx,s) in enumerate(zip(x,row)):
   col=(teal if s.startswith('+') else red if s.startswith('−') else ink) if sign else ink
   tx(xx,y+h*.68,s,size,j==0,col,'r' if j else 'l')
 rect(40,y+h,520,.65,grey)
def callout(y,h,label,text):
 rect(40,y,520,h,pale);rect(40,y,3,h,teal);tx(54,y+20,label,11,True,teal)
 para(y+38,text,y+h-5,10.2,488,14,ink,54)
def link(x,y,label,url):
 tx(x,y,label,9,True,teal);w=fm.stringWidth(label,'b',9);rect(x,y+3,w,.6,teal)
 c.linkURL(url,(x,H-y-5,x+w,H-y+12),relative=0,thickness=0)
head(1,'Esito della prova','Quali ribassi si invertono?')
para(115,'Dopo un calo settoriale a 21 sedute, il modello a quattro fattori stima peggio della frequenza storica in tutte le aree e a entrambi gli orizzonti. Sui panieri TR l’errore mensile aumenta dell’8,5% rispetto alla frequenza.',162,11.3,519,16.3,ink)
title(185,'Errore delle probabilità sui 90 panieri')
para(204,'Brier medio, da 0 a 1. Valori più bassi indicano previsioni migliori. La base usa profondità del calo e volatilità. La frequenza è quella dei rimbalzi già osservati nel campione di stima.',238,9.9)
rows=[]
for h in hr:
 for m in A:
  d=q.loc[m,'panieri',h];rows.append([m+'  ·  '+('mese' if h=='mese' else '5 sedute'),str(int(d.mesi)),si(d.osservazioni),num(d.bfreq),num(d.b0),num(d.b15)])
table(247,[50,210,284,380,461,548],['Area e orizzonte','Mesi','Casi','Frequenza','Base','Completo'],rows,22)
title(434,'Quanto cambia l’errore rispetto alla frequenza?')
para(453,'Riduzione del Brier con bande simultanee al 95%. A sinistra dello zero il modello peggiora. Solo la banda mensile TR rimane interamente sotto zero.',486,9.8)
xcoord=lambda v:178+(v+.10)*2350
for v in [-.10,-.05,0,.05]:
 x=xcoord(v);rect(x,502,.8,153,sub if v==0 else grey);tx(x,495,num(v,2,True) if v else '0',8,False,sub,'c')
for i,(h,m) in enumerate([(h,m) for h in hr for m in A]):
 d=b.loc[m,h,'vsfreq'];y=515+i*25
 col=red if d.sup<0 else sub
 tx(41,y+3,m+'  ·  '+('mese' if h=='mese' else '5 sedute'),9.6,True)
 rect(xcoord(d.inf),y-1,xcoord(d.sup)-xcoord(d.inf),2,col)
 for edge in [d.inf,d.sup]:rect(xcoord(edge)-.6,y-4,1.2,8,col)
 c.setFillColor(HexColor(col));c.circle(xcoord(d.stima),H-y,3.8,stroke=0,fill=1)
 tx(557,y+3,num(d.stima,4,True),9.6,True,col,'r')
callout(673,85,'Decisione per Perseo','Il modello completo batte la frequenza su un solo paniere TR su 30 al mese e su nessuno a cinque sedute. Restano invariati Ridge 0,1 + UNICA e W21-N. Il test misura probabilità settoriali, senza simulare operazioni o rendimenti di portafoglio.')
c.showPage()
head(2,'Percorsi osservati','Un recupero iniziale può svanire')
para(116,'L’ingresso di riferimento è la seconda apertura locale del mese. Entrambe le variazioni partono da lì. Un rendimento positivo indica recupero anche se la perdita precedente non è stata interamente riassorbita.',165,11,519,16,ink)
title(184,'I quattro esiti dopo un calo')
keys=['precoce_confermato','effimero','tardivo','nessuno'];cols=[teal,'#F1C0A2','#A5C9E9','#526579']
for i,m in enumerate(A):
 y=205+i*38;tx(40,y+17,m,10.5,True);x=88
 for j,k in enumerate(keys):
  p=t.loc[m,k];w=472*p;rect(x,y,w-1,26,cols[j]);tx(x+w/2,y+17,pct(p),9.5,True,ink if j in [1,2] else white,'c');x+=w
for i,k in enumerate(['Positivo a 5 sedute e al mese','Positivo solo a 5 sedute','Positivo solo al mese','Mai positivo ai due controlli']):
 x=41+270*(i%2);y=334+22*(i//2);rect(x,y-9,10,10,cols[i]);tx(x+17,y,k,9.8,False,ink)
para(386,'Ogni mese utile ha lo stesso peso. Si calcola prima la media fra settori nel paniere e poi fra panieri. Esiti appaiati per 4.276 casi TR, 3.393 USA e 3.214 EU, prima dei requisiti di taratura. I panieri condividono titoli e date.',438,9.6)
title(458,'Cosa succede dopo le prime cinque sedute?')
rows=[]
for m in A:
 a=t.loc[m];rows.append([m,pct(a.quota_svaniti_su_positivi5),pct(a.quota_tardivi_su_negativi5)])
table(472,[50,309,547],['Area','Recuperi svaniti tra i positivi','Recuperi tardivi tra i non positivi'],rows,22)
para(585,'Su TR il 31,6% di chi è positivo a cinque sedute termina il mese senza guadagno. Fra i settori ancora in perdita o in pareggio, il 39,0% finisce invece in positivo. Il primo movimento è già incluso nel rendimento mensile.',636)
callout(653,104,'Soglia di previsione del 50% sui panieri TR','Al mese il modello completo produce 1.056 falsi rimbalzi e perde 1.166 recuperi reali su 4.278 casi. La base produce 1.247 falsi rimbalzi e perde 1.034 recuperi. Sono conteggi grezzi. Con pesi mensili uniformi l’accuratezza bilanciata del completo è 45,3% al mese e 42,2% a cinque sedute.')
c.showPage()
head(3,'Isolamento delle componenti','Il contributo dei quattro fattori')
para(116,'Per ogni fattore si misura di quanto scende l’errore quando lo si aggiunge. La media sui 24 ordini di inserimento ripartisce il risultato fra i quattro fattori. Un valore positivo aiuta. Tutte le bande dei singoli fattori comprendono zero.',164,10.9,519,16,ink)
title(185,'Riduzione media del Brier per fattore')
rows=[]
for h in hr:
 for m in A:
  r=q.loc[m,'panieri',h];rows.append([m+'  ·  '+('mese' if h=='mese' else '5 sedute')]+[num(r['sh'+k],4,True) for k in 'MFAC'])
table(199,[50,222,336,443,547],['Area e orizzonte','Memoria','Forza relativa','Accelerazione','Collettivo'],rows,22,10,True)
for j,(n,s) in enumerate([('Memoria','Media e quota positiva dei tre segnali mensili precedenti a 21 sedute.'),('Forza relativa','Rendimento a 21 e 63 sedute rispetto agli altri settori del paniere.'),('Accelerazione','Variazione fra periodi consecutivi di cinque e dieci sedute.'),('Collettivo','Famiglie che salgono o accelerano a cinque sedute e dispersione a 21.')]):
 y=381+j*20;tx(40,y,n,9.3,True);tx(143,y,s,9.3,False,sub)
title(487,'W27B   /   Da dove viene il contributo della forza relativa?')
para(508,'Controllo esplorativo mensile. Il primo confronto aggiunge alla base il rendimento a 63 sedute. Gli altri aggiungono, uno alla volta, tre modi di confrontare i settori a parità di storico a 21 e 63 sedute.',548,9.9)
table(559,[50,218,336,446,547],['Area','Solo 63 sedute','Scarto dai pari','Media dei pari','Percentile'],[[m]+[num(f.loc[(m,'mese'),k],4,True) for k in ['livello','scarti','altri','percentili']] for m in A],22,10,True)
callout(669,89,'Il vantaggio dipende da come si combina il segnale','Nelle 16 varianti TR la forza relativa contribuisce in media per +0,00286 al mese. Aggiunta da sola alla base vale −0,00007. A parità di livelli, lo scarto dai pari fino al 2025 è negativo in tutte e tre le aree. Tutti i 24 intervalli di W27B comprendono zero.')
c.showPage()
head(4,'Evidenze e limiti','Il legame con la selezione di W26C')
para(115,'W26C confrontava i settori scelti dai percorsi storici con gli altri settori in calo, solo quando entrambi erano presenti. W27 stima il segno di ogni settore in calo senza usare la scelta storica come variabile.',161,11,518,16,ink)
d=read('storico').query("periodo=='totale' and insieme=='panieri'").set_index('area')
table(176,[50,163,294,418,546],['Area','Mesi utili','Positivi scelti','Positivi altri','Scarto lordo¹'],[[m,str(int(d.loc[m,'mesi'])),pct(d.loc[m,'pos_H']),pct(d.loc[m,'pos_altri']),num(d.loc[m,'punti'],2,True)+' pp'] for m in A],23)
para(289,'¹ Differenza di rendimento lordo medio mensile in punti percentuali. Sull’intero TR lo scarto scende a +0,47 punti in 14 mesi. Le quote di rimbalzo sono 57,1% e 55,1%. Il dato dei panieri resta descrittivo e dipende dal gruppo selezionato.',340,9.8)
title(365,'Come sono state separate le date e i settori')
notes=[
('01','Campione','Tre cataloghi e 30 panieri per area. In ogni mese si escludono gli ETF coreani e auriferi di W25B, il comparto dei metalli preziosi e le linee senza settore. Ogni famiglia pesa una volta.'),
('02','Stime annidate','Storia crescente dal 2022. Per ogni mese e settore si sceglie la penalità su sei origini interne. Il settore da prevedere è escluso anche dalle medie di confronto interne. Esiti chiusi entro la prima apertura del mese precedente a ogni taglio.'),
('03','Copertura','Su 22.582 coppie di evento e orizzonte, nove non hanno sei origini utili e quattro non hanno esito. Su 22.569 casi valutabili il riscontro indipendente conferma tutte le scelte di penalità e i segni.'),
('04','Incertezza','10.000 ricampionamenti a blocchi di sei mesi comuni ai mercati, senza ristima. Correzione simultanea su 36 contrasti per W27 e 24 separati per W27B. Le date già studiate limitano la generalizzazione.')]
for i,(num1,k,s) in enumerate(notes):
 y=393+69*i;tx(40,y,num1,10,True,teal);tx(65,y,k,10,True)
 para(y+16,s,y+63,9.65,493,13.2,sub,65)
para(680,'Restano da verificare su dati nuovi le composizioni storiche e gli orari di disponibilità. Il test usa prezzi rettificati e rendimenti lordi. L’ultima finestra mensile termina il 2 novembre 2026.',723,9.8)
root='https://github.com/AM1975MA/Test/blob/'
link(40,750,'Piano W27',root+'32123121f09e00370bc0f7e49f25985df874b558/research/perseo_20261124/et/w27/PIANO.md')
link(148,750,'Piano W27B',root+'b337bf1437c6d2bf0eedbc07abcb05f50bce4d75/research/perseo_20261124/et/w27/FORZA.md')
link(264,750,'Origine W26C',root+'b931c83109413389133eb14186c0f195d3b94153/research/perseo_20261124/et/w26/FASI.md')
link(412,750,'Smart Wiki', 'https://chatgpt.com/space/page_6b1e61953e948191969383f7fd01e41d')
c.showPage();c.save()
