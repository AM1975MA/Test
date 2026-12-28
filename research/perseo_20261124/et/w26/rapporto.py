"""Rapporto a partire dai riepiloghi di W26, con grafici vettoriali."""
from pathlib import Path
import pandas as pd,os
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
fonts=Path(os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter'))
for label,name in [('r','400Regular'),('b','700Bold')]:fm.registerFont(TTFont(label,str(fonts/('Inter_'+name+'.ttf'))))
W,H=600,820
c=canvas.Canvas('Perseo_W26.pdf',pagesize=(W,H),invariant=True)
c.setTitle('Perseo ETF   /   W26   /   Corea, auriferi e altri settori')
c.setAuthor('Perseo ETF')
ink='#12334A';muted='#415F70';teal='#007364';red='#A24226';grey='#D2E0E2';light='#F1F6F7';pale='#E1F3EE';blue='#3764AC';warm='#FBF1E7'
def rect(x,y,w,h,co):
 c.setFillColor(HexColor(co));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def tx(x,y,s,size=10,b=False,col=ink,right=False,center=False):
 s=str(s);font='b' if b else 'r';w=fm.stringWidth(s,font,size)
 if center:x-=w/2
 if right:x-=w
 assert x>=20 and x+w<=580,(x,y,s,w)
 c.setFont(font,size);c.setFillColor(HexColor(col));c.drawString(x,H-y,s)
def para(y,s,size=10.4,width=520,leading=14.7,col=muted,x=40,until=770,b=False):
 for line in simpleSplit(s,'b' if b else 'r',size,width):
  tx(x,y,line,size,b,col);y+=leading
 if y-leading>until:print("VERIFICARE",y-leading,until,s[:50])
 return y
def head(n,section,title):
 rect(40,28,12,12,teal);tx(60,39,'PERSEO ETF     /     W26',10,True,teal)
 tx(560,39,section.upper(),9,True,muted,True);rect(40,54,520,1,grey)
 tx(40,91,title,21.5,True)
 rect(40,777,520,.75,grey);tx(40,795,'28 DIC 2026     /     SIMULAZIONI STORICHE     /     GEN 2024 – OTT 2026',8,True,muted)
 tx(560,795,f'{n}   /   5',9,True,teal,True)
def title(y,s):tx(40,y,s,13,True)
def call(y,s,h=60):
 rect(40,y,520,h,pale);rect(40,y,3,h,teal)
 para(y+18,s,10.2,493,14,ink,53,y+h-6)
def tab(y,heads,rows,widths,h=23,fs=9.6,hi=[]):
 assert sum(widths)==520
 for i,row in enumerate([heads]+rows):
  rect(40,y,520,h,ink if not i else pale if i in hi else light if i%2 else '#FFFFFF')
  x=40
  for j,(w,s) in enumerate(zip(widths,row)):
   b=(i==0 or j==0 or i in hi);size=fs-.6 if i==0 else fs
   if fm.stringWidth(s,'b' if b else 'r',size)>w-10:print('COLONNA',s,w)
   co='#FFFFFF' if not i else (red if s.startswith('−') and i in hi else ink)
   tx(x+7 if j==0 else x+w-7,y+h*.5+size*.35,s,size,b,co,j>0)
   x+=w
  y+=h
 rect(40,y,520,.65,grey);return y
def link(x,y,label,url):
 tx(x,y,label,9,True,blue);w=fm.stringWidth(label,'b',9);rect(x,y+2,w,.45,blue)
 c.linkURL(url,(x,H-y-4,x+w,H-y+10),relative=0,thickness=0)
def key(x,y,lab,col):
 rect(x,y-7,13,3,col);tx(x+18,y-2,lab,9,True,col)
def line(x,y,x1,y1,col,w=1):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,H-y,x1,H-y1)
def read(n):return pd.read_csv('W26/riepiloghi/'+n+'.csv')
def it(n):return f'{n:,.0f}'.replace(',','.')
def n(x,d=2,sign=True):
 return (f'{x:+.{d}f}' if sign else f'{x:.{d}f}').replace('.',',').replace('-','−')
areas=['TR','USA','EU']
def point(x,y,color):
 c.setFillColor(HexColor(color));c.circle(x,H-y,4.2,stroke=0,fill=1)
def sub(y,s):return para(y,s,9.3,520,13.2)
head(1,'01    /    Decisione','Corea in corsa, auriferi in recupero')
para(121,'I quattro percorsi condividono la stessa graduatoria e generano al massimo due coppie di ETF. Hanno colto la prosecuzione del rialzo coreano e il rimbalzo delle società aurifere. Il vantaggio sugli altri settori resta incerto.',11.6,520,16.3,ink,until=160)
title(197,'Variazione media degli ETF scelti nei panieri TR')
key(40,222,'21 sedute precedenti',blue);key(242,222,'Dall’ingresso alla decisione successiva',teal)
a=read('episodi').query("tipo=='panieri'").set_index('tema')
xx=lambda v:216+6.85*v
for v in [-10,0,10,20,30,40]:
 x=xx(v);line(x,242,x,365,muted if v==0 else grey,.8)
 tx(x,381,str(v).replace('-','−')+'%',8.6,False,muted,center=True)
for j,k in enumerate(['Corea','Auriferi']):
 y=248+j*70;v=a.loc[k]
 tx(40,y+14,k,11.5,True);tx(40,y+33,'5 maggio' if not j else '4 agosto',9,False,muted)
 for l,(val,col) in enumerate([(v.prima21,blue),(v.dopo_mese,teal)]):
  yi=y+l*21;rect(min(xx(0),xx(val)),yi,abs(val)*6.85,15,col)
  tx(xx(val)+(6 if val>0 else -5),yi+11,n(val)+'%',9.7,True,col,val<0)
sub(408,'28 posizioni coreane e 26 aurifere, ciascun tema in 26 panieri su 30. Prima si confrontano le chiusure fino alla vigilia dell’ingresso. Dopo si confrontano le aperture del 5 maggio e 2 giugno, del 4 agosto e 2 settembre 2026. Rendimenti lordi dei titoli, con più posizioni sullo stesso evento.')
title(480,'Che cosa rimane negli altri settori')
z=read('trasferimento').query("insieme=='panieri' and periodo=='totale'").set_index('area')
ci=read('intervalli').query("insieme=='panieri' and metrica=='settori'").set_index('area')
rows=[]
for m in areas:
 v=z.loc[m];u=ci.loc[m]
 rows.append([m,n(v.spread),f'{int(v.vinti)}/34',n(u.inf)+'  /  '+n(u.sup),n(v.gain_storico,3)])
tab(495,['Area','Scarto mensile','Mesi vinti','Intervallo 95%','Riduzione errore²'],rows,[68,109,91,129,123],hi=[1])
sub(609,'Scarto in punti percentuali tra settori proposti e altri settori. Ogni mese pesa una volta. Gli intervalli simultanei comprendono lo zero. L’ultima colonna misura la riduzione dell’errore quadratico medio in punti² aggiungendo la proposta a momentum e volatilità. Un valore negativo indica un peggioramento.')
call(669,'Su TR lo scarto passa da +0,16 punti al mese nel 2024–2025 a +2,37 nei dieci mesi del 2026. La prova non supera i criteri di trasferibilità. Restano invariati Ridge 0,1 + UNICA e il protocollo W21-N.',68)
c.showPage()
head(2,'02    /    Origine dei nomi','Come si forma la coppia su TR')
para(119,'Il punteggio storico combina il modello di rendimento RETURN (47,5%) con HYBRID (52,5%), che integra tre orizzonti e usa la memoria degli ultimi tre segnali. Il rango è relativo agli ETF ammessi.',10.9,520,15.4,ink,until=161)
title(183,'Corea   /   Il 5 maggio entra IQQK')
tab(198,['Rango al 30 aprile','RETURN','HYBRID','Senza memoria','Con memoria'],[
 ['IQQK','23','25','15','1'],['FLXK','22','36','18','2'],['LKOR','21','59','8','3'],['DBX8','26','63','14','4']],[128,80,74,124,114],h=21.5,hi=[1])
para(329,'Il modello regionale U91 esclude il secondo ETF dello stesso gruppo e abbina IQQK a XB0T. Alla chiusura del 4 maggio nel portafoglio U90 resta solo VVSM. Il piano U109 completa il posto libero con IQQK. Nel catalogo completo Ridge colloca IQQK al 247° posto. Nei panieri ci sono 15 ingressi diretti e 13 tramite scorrimento della graduatoria.',until=395)
title(424,'Auriferi   /   Il 4 agosto entra IS0E')
tab(439,['Rango al 31 luglio','RETURN','HYBRID','Senza memoria','Con memoria'],[
 ['IS0E','3','11','n.d.','1'],['CD91','1','14','n.d.','2'],['ETLX','5','12','n.d.','3']],[128,80,74,124,114],h=21.5,hi=[1])
para(549,'Sei auriferi sono già nei primi dieci di RETURN e occupano i primi sei ranghi combinati. Le alternative locali per replicare BNO e USO non superano i filtri. IS0E è acquistato il 3 agosto nel conto simulato U90. Tolta la riserva SXR8, passano RARE e IS0E. Ridge colloca IS0E al 403° posto. Nei panieri ci sono 11 ingressi diretti e 15 ripieghi.',until=627)
call(652,'Senza memoria il migliore coreano scende all’ottavo posto. A luglio manca la variante senza memoria. F7 non modifica i due ingressi. In W26B nessuna componente, presa da sola, migliora in modo convincente le previsioni sugli altri settori.',74)
c.showPage()
head(3,'03    /    Peso dei quattro percorsi','Quanto conta ciascun voto')
para(120,'UNICA, E0013 ed E0414 ricevono la stessa coppia storica con filtro sui gruppi di ETF simili. S11 può ricevere una coppia diversa perché nel ripiego rinuncia a quel filtro. Ogni coppia distinta dispone di un voto, ripartito fra i percorsi che la propongono.',11.1,520,15.5,ink,until=174)
title(200,'Quota del voto storico destinato alle posizioni scelte')
p=read('percorsi').query("tipo=='panieri'").set_index(['percorso','tema'])
q=read('rimozioni').query("tipo=='panieri'").set_index('tema')
rows=[]
for k in ['UNICA','E0013','E0414','S11']:
 x,y=[p.loc[k,j] for j in ('Corea','Auriferi')]
 rows.append([k,n(x.quota*100,1,False)+'%',n(y.quota*100,1,False)+'%',str(int(q.loc['Corea','senza_'+k]))+' / 28',str(int(q.loc['Auriferi','senza_'+k]))+' / 26'])
tab(217,['Percorso','Voto Corea','Voto auriferi','Corea senza','Auriferi senza'],rows,[104,94,103,109,110],hi=[4])
sub(353,'Le ultime due colonne contano le posizioni che restano quando si toglie il singolo percorso e si ripesano le coppie. La quota di voto è misurata prima della normalizzazione finale dei pesi del portafoglio.')
call(403,'Senza S11 restano 25 posizioni coreane e 12 aurifere. Quattro panieri auriferi presentano un pareggio entro la precisione numerica. A seconda dello spareggio ne rimangono da 9 a 13. Togliendo tutti i percorsi storici, le posizioni dei due episodi scendono a zero.',74)
title(512,'Quando la stessa esposizione ha perso')
tab(530,['Tema','Ingresso','Posizioni','Prima, 21 sedute','Dopo, un mese'],[
 ['Corea','lug 2026','4','−8,89%','−10,07%'],['Corea','ott 2026','3','+6,20%','−15,78%'],['Auriferi','ott 2025','20','+18,07%','−6,69%'],['Auriferi','mar 2026','6','+19,49%','−21,03%'],['Auriferi','ott 2026','2','−7,92%','−9,69%']],[95,85,80,136,124],h=21)
sub(680,'Esempi dei 34 mesi, selezionati a posteriori per mostrare errori in entrambe le direzioni. A ottobre 2026 la valutazione termina all’apertura del 2 novembre. Nei due episodi favorevoli una seduta di ritardo riduce il rendimento medio al 20,32% per la Corea e al 22,12% per gli auriferi.')
c.showPage()
head(4,'04    /    Trasferimento','La prova sugli altri settori')
para(121,'Tolti i quattro ETF coreani e i sette produttori d’oro da TR, ho confrontato i settori proposti con gli altri dello stesso paniere. La prova settoriale esclude anche tutti i metalli preziosi e le linee prive di una classificazione W19.',11,520,15.5,ink,until=171)
title(197,'Vantaggio medio sul resto dei settori, in punti al mese')
f=read('settori').query("insieme=='panieri' and segnale=='H'").set_index(['area','settore'])
rows=[]
for k in ['tecnologia','materiali','energia','finanza','consumi','industria','salute']:
 v=[f.loc[m,k] for m in areas]
 rows.append([k.capitalize()]+[n(t.differenza)+'   ·   '+str(int(t.vinti))+'/'+str(int(t.mesi)) for t in v])
tab(212,['Settore','TR   ·   mesi vinti','USA   ·   mesi vinti','EU   ·   mesi vinti'],rows,[110,133,138,139],h=21.5,hi=[1])
sub(407,'Settori comuni con almeno tre mesi di segnale in ciascuna area. Media dei differenziali nei mesi con segnale sul settore. I conteggi dopo il punto indicano mesi favorevoli e mesi osservati. Le singole righe hanno valore descrittivo. La tecnologia cambia segno in EU e i materiali negli USA.')
title(480,'Se si confrontano solo settori nella stessa fase')
b=read('fasi').query("insieme=='panieri' and periodo=='totale'").set_index(['area','misura'])
rows=[]
for m in areas:
 rows.append([m]+[n(b.loc[m,j]['media'])+'    ('+str(int(b.loc[m,j].vinti))+'/'+str(int(b.loc[m,j].mesi))+')' for j in ['positivo','negativo']]+[n(b.loc[m,'rid_mse']['media'],3)])
tab(495,['Area','Dopo 21 sedute ≥ 0','Dopo 21 sedute < 0','Riduzione errore²'],rows,[70,152,152,146],hi=[1])
sub(609,'W26C, analisi aggiunta dopo la prima lettura. Fase definita a fine mese. Su TR, dopo un calo, il vantaggio è +1,90 punti, con banda da −0,15 a +3,95. Fino al 2025 è +1,67 punti in 15 mesi valutabili. Sul catalogo TR intero il vantaggio è +0,47 nei 14 mesi con confronto.')
call(673,'A parità di fase, aggiungere la scelta storica al modello TR aumenta l’errore quadratico medio di 0,279 punti². Il dato sui recuperi resta un’ipotesi da verificare su segnali futuri.',59)
c.showPage()
head(5,'05    /    Conto e controlli','Cosa cambia sul conto simulato')
para(119,'Il confronto isola i nomi attivi del voto a 13 percorsi rispetto ai soli nove Ridge. Ogni posto attivo riceve il 50% del budget investibile con le protezioni di Ridge 0,1 + UNICA. I conti escludono gli 11 ETF su TR e conservano le altre esposizioni del catalogo.',10.9,520,15.2,ink,until=172)
title(191,'Scarto di CAGR appaiato, in punti annui')
b=read('confronti').query("candidato=='DP' and contro=='NP'").set_index(['area','insieme','periodo','scenario'])
rows=[]
for m in areas:
 v=b.loc[m,'panieri','totale','base']
 rows.append([m,n(v.delta),str(int(v.vinti))+'/30',n(b.loc[m,'panieri','pre26','base'].delta),n(b.loc[m,'panieri','totale','ritardo'].delta),n(b.loc[m,'panieri','totale','costi'].delta),n(b.loc[m,'intero','totale','base'].delta)])
tab(206,['Area','Panieri','Vittorie','Fino al 2025','+1 seduta','30 pb','Intero'],rows,[55,75,68,95,85,74,68],hi=[1])
sub(320,'Mediane sui 30 panieri per area. Ultima colonna riferita al catalogo intero alle condizioni di base. Su TR l’intervallo simultaneo dello scarto sui panieri va da −24,24 a +7,86 punti. Il calo massimo migliora di 3,10 punti in mediana. Con tutti i pesi e le protezioni originali D contro il singolo Ridge vale −0,31 punti di CAGR sui panieri e +9,09 sull’intero TR.')
title(396,'Verifiche e limiti')
def item(y,label,txt,until):
 tx(40,y,label,10.4,True,teal);para(y,txt,9.7,398,13.4,ink,162,until)
item(423,'Calendario','34 mesi esterni, 90 panieri e 3 cataloghi. Stima dal 2022, sei mesi interni valutabili per la taratura. Sono ammessi solo esiti conclusi entro la prima apertura del mese precedente. Il settore verificato resta fuori da stima e taratura della nuova regressione.',472)
item(493,'Dati mancanti','Il 4 dicembre 2023 la serie TR rettificata copre solo 22 aperture. Due mesi interni restano senza esiti settoriali. Integrando i rendimenti mancanti con prezzi nominali e dividendi, il peggioramento su TR passa da 0,149 a 0,182 punti².',544)
item(564,'Costi e controlli','10.000 euro su TR ed EU e 10.000 dollari negli USA. Budget 95%, quote intere, 15 pb per lato, 1 per ordine e 10 pb ulteriori sugli stop. Riconciliati 1.860 conti e 393.347 ordini. Verificate separatamente 175.008 previsioni. Ricampionamento sincronizzato di blocchi di sei mesi.',617)
item(636,'Limite decisivo','Verificati 92.434 ranghi e 78 piani TR. I punteggi originali e alcuni segnali comuni restano congelati a monte. Mancano disponibilità puntuale e orari certificati. Lo storico è già stato studiato. La verifica prospettica rimane aperta.',694)
u='https://github.com/AM1975MA/Test/blob/dd6309052dc42df70a58ad7ed55b0384a74f0f85/research/perseo_20261124/et/w26/'
link(40,735,'Piano W26',u+'PIANO.md');link(147,735,'Origine dei segnali',u+'origini/ORIGINE.md')
link(293,735,'Intervalli',u+'riepiloghi/intervalli.csv');link(401,735,'Revisione dei calcoli',u+'revisione/REVISIONE.md')
c.showPage()
c.save()
