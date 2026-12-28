"""Rapporto a partire dai riepiloghi di W25, con grafici vettoriali."""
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
c=canvas.Canvas('Perseo_W25.pdf',pagesize=(W,H),invariant=True)
c.setTitle('Perseo ETF   /   W25 e W25B   /   Perché il 2026 pesa così tanto')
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
 rect(40,28,12,12,teal);tx(60,39,'PERSEO ETF     /     W25 + W25B',10,True,teal)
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
def read(n):return pd.read_csv('W25/riepiloghi/'+n+'.csv')
def it(n):return f'{n:,.0f}'.replace(',','.')
head(1,'01    /    Risultato','Perché il 2026 pesa così tanto su TR')
para(118,'D e XB scelgono gli stessi ETF. Nel 2026 anticipano due forti rialzi, in Corea a maggio e nelle società aurifere ad agosto. Il vantaggio cambia molto con il paniere e con il giorno di esecuzione.',11.4,520,16,ink,until=160)
title(188,'Da 10.000 € al saldo finale sui 30 panieri TR')
key(40,213,'D',teal);key(100,213,'XB',blue);key(163,213,'Ridge 0,1 + UNICA (R)',muted)
tx(560,211,'Mediana del capitale a ogni apertura mensile',8.5,False,muted,True)
data=read('andamento').query("area=='TR' and insieme=='panieri' and sc=='base'")
X=lambda i:80+i*412/34
Y=lambda v:404-(v-8000)*172/19000
rect(X(24),227,X(34)-X(24),177,pale)
for h in range(10000,27000,4000):
 line(X(0),Y(h),X(34),Y(h),grey,.6);tx(73,Y(h)+3,it(h),8,False,muted,True)
for i,l in [(0,'Gen 24'),(6,'Lug'),(12,'Gen 25'),(18,'Lug'),(24,'Gen 26'),(30,'Lug'),(34,'2 nov')]:
 tx(X(i),419,l,8.3,False,muted,center=True)
for k,co,dy in [('R',muted,3),('XB',blue,10),('D',teal,-2)]:
 v=data[data.k==k].mediana.to_numpy();assert len(v)==35
 for i in range(34):line(X(i),Y(v[i]),X(i+1),Y(v[i+1]),co,1.9)
 c.setFillColor(HexColor(co));c.circle(X(34),H-Y(v[-1]),2.4,fill=1,stroke=0)
 tx(558,Y(v[-1])+dy,it(v[-1])+' €',9.4,True,co,True)
title(454,'Vantaggio rispetto a R, in punti percentuali')
tab(469,['Periodo TR','Misura','D','XB','Vittorie D / XB'],[
['2024–2025','CAGR','+1,40','+0,65','16 / 15'],
['Gen–ott 2026','Cumulato','+30,91','+20,71','27 / 26'],
['Tutti i 34 mesi','CAGR','+11,02','+10,73','24 / 24'],
['34 mesi, ritardo di 1 seduta','CAGR','+5,23','+0,89','18 / 15'],
['2024–25, ritardo di 1 seduta','CAGR','−3,08','−2,83','13 / 10']],[168,81,73,71,127],22.5,9.5,[3])
para(623,'Per ogni paniere si sottrae il rendimento di R da quello del candidato. La tabella riporta la mediana dei 30 scarti e quanti sono positivi per ciascun modello. Le curve mostrano mediane variabili nel tempo. I rendimenti sono al netto degli attriti simulati, prima delle imposte.',9.5,520,13.4,until=666)
call(685,'Il 2026 genera l’83,8% del vantaggio logaritmico medio di D e il 79,4% di quello di XB sui 34 mesi. La concentrazione temporale e gli ampi intervalli di incertezza rendono prematuro sostituire Ridge + UNICA.',66)
c.showPage()
head(2,'02    /    Attribuzione','Due mesi spiegano quasi tutto lo scarto')
para(118,'Aprile e maggio sommano 21,70 dei 22,16 punti logaritmici di vantaggio di D nel 2026. Per XB sono 15,54 su 17,34. Negli altri otto mesi i guadagni e le perdite relative si compensano in larga parte.',10.8,520,15.2,ink,until=161)
title(184,'Contributo mensile al vantaggio su R nel 2026')
key(40,207,'D',teal);key(98,207,'XB',blue);tx(560,205,'Media dei 30 panieri TR  ·  punti logaritmici',9,False,muted,True)
q=read('mensili').query("area=='TR' and insieme=='panieri' and sc=='base' and mese>='2026'")
zero=317
for i in [3,4]:rect(65+i*49.4,217,48,165,pale)
for z in [12,8,4,0,-4,-8]:
 y=zero-8*z;line(64,y,560,y,muted if not z else grey,.8 if not z else .55);tx(57,y+3,str(z).replace('-','−'),8.3,False,muted,True)
for i,lab in enumerate('Gen Feb Mar Apr Mag Giu Lug Ago Set Ott'.split()):
 xx=89+i*49.4;tx(xx,399,lab,8.7,i in [3,4],ink,center=True)
 for k,x,co in [('D',xx-13,teal),('XB',xx+1,blue)]:
  v=q[q.k==k].media_log.values[i];dy=8*v
  rect(x,min(zero,zero-dy),12,max(abs(dy),.35),co)
title(433,'Quali ETF hanno fatto la differenza')
tab(446,['Mese','Scelta o esposizione','D meno R','XB meno R'],[
['Febbraio','Società aurifere','+6,67','+5,62'],
['Aprile','Tutto il portafoglio','+10,65','+7,12'],
['Maggio','ETF azionari Corea','+11,24','+8,98'],
['Agosto','Società aurifere','+8,10','+7,06']],[93,222,102,103],21,9.4,[3])
para(573,'In aprile VVSM (semiconduttori), HYCN e HDR0 (idrogeno) valgono insieme +7,94 punti logaritmici per D. A maggio i tre maggiori contributi coreani arrivano da IQQK (+5,67), FLXK (+3,15) e DBX8 (+2,42). I contributi tematici comprendono costi e perdite evitate.',10,520,14.2,until=625)
para(637,'Sull’intero 2026 le società aurifere valgono +11,85 per D e +10,48 per XB. La Corea aggiunge +10,16 e +8,14. Tutto il resto vale +0,15 e −1,28. I risultati positivi di aprile su altri ETF si riducono nei mesi successivi.',10,520,14.2,until=679)
call(695,'Omettendo aprile e maggio dalle curve già calcolate, il vantaggio annualizzato sui 32 mesi rimasti scende a +1,18 punti per D e +1,76 per XB. Con un giorno di ritardo scende a −6,50 e −6,26. È una diagnosi retrospettiva.',64)
c.showPage()
head(3,'03    /    Selezione','Il contributo dei quattro percorsi storici')
para(118,'D raggruppa le proposte uguali di nove percorsi Ridge e quattro storici. Ogni coppia distinta riceve un voto, poi i pesi attivi determinano i due ETF finali. XB mantiene gli stessi nomi e modifica esposizione e ribilanciamenti.',10.7,520,15.2,ink,until=160)
title(188,'Da dove arrivano le scelte di D a inizio mese')
tab(203,['Tema e mese','Solo Ridge','Entrambi','Solo storici','Panieri D','Panieri R'],[
['Auriferi · febbraio','16','5','7','23 / 30','17 / 30'],
['Corea · maggio','0','0','28','26 / 30','0 / 30'],
['Auriferi · agosto','0','0','26','26 / 30','0 / 30']],[141,76,71,81,76,75],22.5,9.3,[2,3])
para(312,'Le tre colonne centrali contano le posizioni con voto positivo. Un paniere può contenere due ETF dello stesso tema. A maggio, per esempio, 28 posizioni coreane ricadono in 26 panieri. I rendimenti medi successivi degli ETF scelti sono +28,32% per la Corea a maggio e +24,64% per gli auriferi ad agosto.',9.8,520,14,until=364)
title(388,'Capacità di selezione e gestione del rischio')
para(410,'Nelle 282 coppie complete su 300 del 2026, D batte R 157 volte, con 27 pareggi. A pesi uguali lo scarto medio del mese successivo è +2,33 punti. Il percentile medio cambia di appena −0,11 su 100. Limitando ogni rendimento al 90° percentile del proprio paniere lo scarto scende a +0,80 punti.',10,520,14.2,until=460)
para(474,'Nel conto con il 50% per posto attivo e le stesse protezioni di R, i nomi di D valgono −10,15 punti di CAGR nel 2024–25 e +11,06 punti cumulati nel 2026. Lo stop dinamico di D vale +10,20 punti nel 2026 a parità del resto. La banda di XB incide per −0,02. Questi effetti interagiscono.',10,520,14.2,until=524)
title(553,'W25B   /   Se si rifà la selezione senza quei temi')
tab(568,['Esclusioni su TR','D · CAGR','XB · CAGR','D · 2026','XB · 2026'],[
['Nessuna','+11,02','+10,73','+30,91','+20,71'],
['4 ETF Corea','+9,43','+8,05','+24,96','+18,83'],
['7 ETF auriferi','+3,80','+0,72','+9,79','+6,45'],
['Entrambi i gruppi','−0,31','−2,13','+6,38','+1,45']],[165,87,91,87,90],21,9.4,[4])
para(695,'Scarti mediani appaiati in punti contro R, ricalcolato ogni volta. CAGR sui 34 mesi e cumulato sui dieci mesi del 2026. Sul catalogo TR completo, senza gli 11 ETF, D mantiene +9,09 punti di CAGR e XB scende a −0,63. I temi sono stati individuati dopo l’analisi dei risultati. Le esclusioni misurano la sensibilità storica.',10,520,14.2,until=760)
c.showPage()
head(4,'04    /    Negoziazione','Cosa si può verificare su Trade Republic')
para(118,'Il capitale iniziale è 10.000 €. Per i 290 ISIN negoziati dai tre modelli, il catalogo storico W17 riporta una pagina TR. Il documento italiano consultato, di 374 pagine, ne contiene 289. La singola eccezione è SC0R, ritirato da Xetra a dicembre, dopo il test.',10.6,520,15,ink,until=166)
title(191,'Prezzi e quantità esposti su Tradegate BSX')
para(212,'529 rilevazioni datate fra settembre 2025 e dicembre 2026 coprono i 290 ISIN. Limitando l’analisi a dicembre 2026, dalle 09:00 alle 17:30, rimangono 189 ISIN con entrambi i lati. Per ciascuno ho usato l’ultima rilevazione disponibile in quella fascia.',10,520,14.5,until=253)
tab(266,['Campione diurno','ISIN','≥ 9.500 €','Spread mediano','90° perc.','Oltre 30 pb'],[
['Dicembre 2026','189','189','21,39 pb','89,33 pb','79']],[120,44,79,113,77,87],23,9.3,[1])
para(332,'Le quantità esposte coprivano 9.500 € su entrambi i lati in quelle istantanee. Su 79 strumenti metà dello spread superava i 15 punti base ipotizzati per lato, assumendo il prezzo medio come riferimento. Un solo ISIN coincide per giorno con ordini simulati, a orari diversi.',9.9,520,14.2,until=378)
title(402,'Ordini rispetto al volume giornaliero Xetra')
tab(417,['Conti TR','Ordini','Oltre il volume¹','Volume nullo','Oltre 1%²'],[
['D · catalogo','231','4','1','86'],
['XB · catalogo','255','3','1','80'],
['D · 30 panieri','7.273','96','21','2.661'],
['XB · 30 panieri','7.910','88','23','2.512']],[148,69,117,101,85],20.5,9.4)
para(537,'¹ Quantità di un singolo ordine superiore al volume positivo di giornata.  ² Oltre l’1% del volume mediano delle 20 sedute precedenti. I conteggi dei panieri comprendono esposizioni ripetute.',9.2,520,12.7,until=568)
para(584,'Il 2 settembre 2026 D vende 2.055 quote WDEE sul catalogo completo, XB ne vende 1.684. Xetra ne registra 168. Il 28 dicembre alle 09:45 Tradegate espone 3.900 quote in acquisto. È un’altra giornata. Sui due temi centrali, nel 2026, nessuno dei 489 ordini di D e 511 di XB supera il volume del giorno o ha volume nullo.',9.85,520,14,until=645)
call(652,'Con il limite preventivo dell’1% su acquisti, vendite e stop, il CAGR mediano TR passa dal 32,34% al 27,11% per D, dal 29,98% al 25,79% per XB e dal 17,25% al 13,19% per R. Restano 7, 6 e 20 posizioni in attesa di uscita per stop. Il limite è una prova di stress.',74)
link(40,749,'Catalogo TR', 'https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf#page=317')
link(132,749,'Esecuzione TR','https://support.traderepublic.com/it-it/925')
link(233,749,'WDEE · Tradegate','https://www.tradegatebsx.com/orderbuch.php?isin=IE000AIFGRB9')
link(348,749,'CIB0 · Tradegate','https://www.tradegatebsx.com/orderbuch.php?isin=IE0005TF96I9')
link(460,749,'Avviso Xetra','https://www.cashmarket.deutsche-boerse.com/cash-en/Stay-Informed/newsroom/Xetra-Frankfurt-Newsboard/XETR-Deletion-of-Instruments-from-XETRA-18.12.2026-5843650')
c.showPage()
head(5,'05    /    Robustezza','Il confronto tra TR, USA ed Europa')
para(118,'Negli USA D e XB avevano già un vantaggio nel 2024–25. In Europa restano indietro sui panieri, anche se il catalogo completo chiude in positivo rispetto a R. Il risultato TR dipende di più dal 2026 e dalla composizione del catalogo.',10.6,520,15,ink,until=164)
title(187,'Scarto rispetto a R per area, in punti percentuali')
tab(200,['30 panieri','CAGR 24–25','Gen–ott 26','CAGR totale','Vittorie','Catalogo¹'],[
['TR · D','+1,40','+30,91','+11,02','24 / 30','+26,19'],
['TR · XB','+0,65','+20,71','+10,73','24 / 30','+20,90'],
['USA · D','+8,66','+16,70','+12,06','24 / 30','+36,99'],
['USA · XB','+7,21','+16,84','+10,70','24 / 30','+32,75'],
['EU · D','−6,00','+1,42','−3,11','8 / 30','+5,36'],
['EU · XB','−5,28','−1,18','−4,97','6 / 30','+3,52']],[100,91,88,92,68,81],21.5,9.4,[1,2])
para(370,'¹ Scarto di CAGR sul catalogo intero dell’area. Le altre colonne riguardano le 30 metà. Il 2026 è cumulato. Le vittorie si riferiscono ai 34 mesi. Ogni area comprende 15 partizioni A/B per famiglia.',9.25,520,12.8,until=397)
title(423,'Controlli temporali e limiti della prova')
para(446,'Il walk-forward annidato ripete 34 decisioni mensili per 93 universi. Per le misure interne si usano solo conti fino alla prima apertura del mese precedente, con almeno 18 sedute di distacco. Ridge usa esiti a 21 sedute con almeno altre cinque di attesa. S11 viene ristimato ogni trimestre oscurando gli esiti futuri. Lo stop è stimato sulle sole metà corrispondenti delle tre aree.',9.9,520,14.2,until=511)
para(522,'Le 1.860 curve confrontabili e i relativi ordini coincidono con W24B. I 34 mesi sono già stati usati nello sviluppo. Restano condizionamenti dalle priorità M5 e M6, dai punteggi U40, dai segnali comuni, dagli orari di disponibilità e dal catalogo ricostruito a posteriori.',9.9,520,14.2,until=568)
para(590,'Su 10.000 ricampionamenti mensili sincronizzati in blocchi da sei, gli intervalli simultanei al 95% includono zero per tutti i confronti sui panieri. Per TR vanno da −23,31 a +45,36 punti per D e da −20,21 a +41,67 per XB. I panieri condividono titoli e periodi.',9.9,520,14.2,until=638)
call(652,'Ridge 0,1 + UNICA e il protocollo W21-N restano invariati. Per verificare la liquidità effettiva occorrono, per lo stesso ordine, ora, sede, lato, quantità disponibili, prezzo richiesto, prezzo eseguito e residuo. Manca questo riscontro diretto su TR.',65)
para(737,'Conto con quote intere sul 95% del capitale, 1 unità monetaria per ordine, 15 pb per lato e altri 10 pb sugli stop. TR ed EU in euro, USA in dollari. Valutazione finale all’apertura del 2 novembre 2026 prima degli ordini.',9.1,520,12.4,until=765)
c.showPage();c.save()
