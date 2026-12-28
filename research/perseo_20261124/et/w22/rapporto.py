from pathlib import Path
import pandas as pd,numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
import os
base=Path(os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter'))
for label,name in [('r','400Regular'),('b','700Bold')]:fm.registerFont(TTFont(label,str(base/('Inter_'+name+'.ttf'))))
W,H=600,820
c=canvas.Canvas('Perseo_W22.pdf',pagesize=(W,H),invariant=True)
c.setTitle('Perseo ETF   /   W22   •   Perché la taratura perde su TR?')
c.setAuthor('Perseo ETF')
ink='#142D42';muted='#465F71';teal='#006E66';loss='#AE4128';grey='#D9E4E7';light='#F1F6F7';pink='#FBF0EA';blue='#306693'
def rect(x,y,w,h,co):
 c.setFillColor(HexColor(co));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def tx(x,y,s,size=10,b=False,col=ink,right=False):
 c.setFont('b' if b else 'r',size);c.setFillColor(HexColor(col))
 (c.drawRightString if right else c.drawString)(x,H-y,str(s))
def para(x,y,s,size=11,w=518,leading=16,col=muted):
 for l in simpleSplit(s,'r',size,w):
  tx(x,y,l,size,False,col);y+=leading
 return y
def rule(y):rect(40,y,520,.75,grey)
def head(i,section,title):
 rect(40,29,13,13,teal);tx(60,40,'PERSEO ETF     /     W22',10,True,teal)
 tx(560,40,section.upper(),9,True,muted,True);rule(55)
 tx(40,94,title,23,True)
 rule(773);tx(40,793,'28 DIC 2026     /     SIMULAZIONI STORICHE     /     GEN 2024 – OTT 2026',8,True,muted)
 tx(560,793,f'{i}   /   3',9,True,teal,True)
def title(y,s):tx(40,y,s,14,True)
def fmt(x,sign=False,pct=False):
 x=0 if abs(x)<.005 else x
 return (('+' if sign and x>0 else '')+('%.2f'%x).replace('.',',').replace('-','−')+('%' if pct else ''))
import math
w=Path('W22')
def inp(name):return pd.read_csv(w/(name+'.csv'))
def tab(y,xs,cols,rows,step=23,hi=(),tone=(),fs=10):
 rect(40,y,520,23,ink)
 for j,(x,s) in enumerate(zip(xs,cols)):tx(x,y+15,s,8.5,True,'#FFFFFF',j>0)
 y+=23
 for i,row in enumerate(rows):
  if i in hi or i%2==0:rect(40,y,520,step,'#E1F2EF' if i in hi else light)
  prev=40
  for j,(x,s) in enumerate(zip(xs,row)):
   bold=i in hi or j==0
   wd=fm.stringWidth(s,'b' if bold else 'r',fs)
   left=x-wd if j else x
   assert left>=prev+3,(s,prev,left)
   prev=x if j else x+wd
   co=ink if j not in tone else (loss if s.startswith('−') else teal if s.startswith('+') else muted)
   tx(x,y+step/2+3.4,s,fs,bold,co,j>0)
  y+=step
 return y
def p(y,s,limit,sz=10.6):
 a=para(40,y,s,sz,520,15)
 assert a<=limit+1,(s[:30],a,limit)
def callout(y,label,msg,h=72):
 rect(40,y,520,h,'#E6F3F0');rect(40,y,3,h,teal)
 tx(53,y+19,label,10.6,True,teal)
 assert para(53,y+37,msg,10.1,490,14,ink)<=y+h+1
def link(x,y,label,path):
 tx(x,y,label,9,True,blue)
 c.linkURL('https://github.com/AM1975MA/Test/blob/'+path,(x,H-y-3,x+fm.stringWidth(label,'b',9),H-y+11),relative=0)
head(1,'Decisione  /  Trade Republic','Perché la taratura perde su TR')
p(122,'Gli stop troppo stretti hanno escluso i conti da alcuni forti rimbalzi. Congelare le scelte iniziali peggiora il rendimento. Ripristinare insieme pesi e stop di D migliora il risultato in 26 panieri TR su 30, ma lascia ancora un divario rispetto a D.',170,11)
rect(40,181,520,74,light)
for x,val,desc,co in [(52,'+6,17 punti','CAGR rispetto a W21',teal),(230,'+2,45 punti','Calo massimo meno grave',teal),(413,'−1,68 punti','CAGR rispetto a D',loss)]:
 tx(x,211,val,18,True,co);tx(x,233,desc,9,True,muted)
title(287,'Le quattro modifiche a confronto')
p(306,'Mediane sui 30 panieri TR. Le ultime due colonne riportano gli scarti annui in punti percentuali, calcolati prima entro ciascun paniere e poi aggregati.',339,10)
ctrl=inp('conti').query("scenario=='base' and campo=='panieri' and area=='TR'").set_index('metodo')
pairs=inp('confronti').query("scenario=='base' and campo=='panieri' and area=='TR'").set_index(['variante','controllo'])
def diff(a,b):
 if a==b:return '–'
 if (a,b) in pairs.index:return fmt(pairs.loc[(a,b),'deltaCAGR'],True)
 return fmt(-pairs.loc[(b,a),'deltaCAGR'],True)
codes=['D','T','F','G','A','M1213']
long=['D · Voto per coppia','T · Sette tarature di W21','F · Scelte iniziali congelate','G · Solo crescita storica','A · Ultimi 12 mesi maturi','Pesi e stop di D, altre 5 tarature']
rows=[[lab,fmt(ctrl.loc[i].CAGR,pct=True),fmt(ctrl.loc[i].maxDD,pct=True),diff(i,'T'),diff(i,'D')] for i,lab in zip(codes,long)]
tab(343,[48,302,395,472,550],['Regola','CAGR','Calo massimo','vs T','vs D'],rows,25,(0,5),(3,4),10)
p(540,'Le scelte iniziali perdono altri 2,00 punti rispetto a T. Eliminare la penalità per il calo storico ne recupera 2,69. Limitare la storia a dodici mesi ne recupera 3,70. Nessuna delle quattro modifiche supera D sulla mediana degli scarti TR.',591)
title(614,'Il catalogo TR completo dà un segnale diverso')
p(635,'Sul catalogo intero A rende il 56,38% annuo contro il 54,52% di D, ma il calo massimo raggiunge il 25,24% contro il 20,54%. A supera D solo in 11 dei 30 panieri. Il vantaggio sul catalogo intero non basta per adottare la modifica.',685)
callout(693,'Decisione di ricerca','Mantenere Ridge 0,1 + UNICA come riferimento. Conservare D e XD101 per il confronto su date nuove, insieme a Ridge a pesi uguali. Tutti i 48 intervalli simultanei includono zero.',66)
c.showPage()
head(2,'Meccanismo  /  Stesso conto iniziale','Due mesi spiegano gran parte del divario')
p(120,'A ogni rinnovo si copia lo stato del conto D e si modifica un solo parametro per un mese. I grafici mostrano il rendimento medio in più o in meno sui 30 panieri TR. Sono scarti mensili in punti percentuali, separati dal CAGR dei conti continui.',166,10.6)
q=inp('mesi').query("area=='TR' and campo=='panieri' and stato=='D'")
for n,(lab,cap,at,note) in enumerate([('L13','Stop · L13',10,'Novembre 2024'),('L12','Pesi · L12',22,'Novembre 2025')]):
 y=187+170*n
 v=q[q.layer==lab].sort_values('mese').media_pb.values/100
 assert v.argmin()==at
 tx(40,y,cap,13,True);tx(560,y,note+'     '+fmt(v[at],True)+' punti',10.4,True,loss,True)
 zero=y+45
 step=486/34
 for j in [0,12,24]:
  x=72+step*j
  rect(x,y+13,0.6,115,grey);tx(x+1,y+142,str(2024+j//12),8.5,True,muted)
 for t in (2,0,-4,-8):
  yy=zero-t*8.95
  tx(63,yy+3,('+' if t>0 else '')+str(t).replace('-','−'),8,False,muted,True)
  rect(70,yy,490,.6,grey if t else muted)
 for j,a in enumerate(v):
  h=abs(a)*8.95
  rect(72+j*step+2,zero-h if a>=0 else zero,step-4,h,teal if a>=0 else loss if j==at else '#DE9074')
title(529,'Lo stop fisso ha fatto perdere parte del rimbalzo')
p(550,'Il 4 novembre 2024 lo stop fisso al 5,5% causa 18 uscite aggiuntive, 13 su DAVV.DE e 5 su BLCH.DE. Nel campione simulato i due ETF salgono del 39,73% e del 41,51% dal prezzo di stop prima dello slittamento alla quinta apertura successiva. Sono due movimenti condivisi da più panieri.',605,10.3)
p(617,'Nel conto continuo L13, ripristinare la distanza di D sui due ETF per quel giorno riduce lo svantaggio annuo mediano da 5,12 a 2,00 punti. È una verifica scelta a posteriori. In questo conto 17 panieri evitano lo stop perché le posizioni iniziali possono differire da D.',670,10.3)
callout(678,'Pesi · 28 conferme su 30 a novembre 2025','I 17 panieri con budget standard e pesi uguali perdono in media 7,30 punti nel mese rispetto a D. Escludendo novembre 2025, lo scarto locale medio di L12 passa da −18,15 a −2,80 punti base al mese.',82)
c.showPage()
head(3,'Controlli  /  Tre aree','Quanto regge la spiegazione')
title(130,'CAGR mediano per area e calo massimo su TR')
allc=inp('conti').query("scenario=='base' and campo=='panieri'").pivot(index='metodo',columns='area',values='CAGR')
seq=['R','R010','D','D101','XD101','T','G','A','M1213']
nm=['Ridge 0,1 + UNICA','Ridge a pesi uguali','D · Voto per coppia','D101 · Budget standard','XD101 · Limite di volatilità','T · Sette tarature','G · Solo crescita','A · Ultimi 12 mesi','Pesi e stop di D, altre 5 tarature']
tab(146,[48,299,375,449,550],['Conto','TR','USA','EU','Calo max TR'],[[s,*[fmt(allc.loc[i,j],pct=True) for j in ['TR','USA','EU']],fmt(ctrl.loc[i].maxDD,pct=True)] for s,i in zip(nm,seq)],22,(2,4),(),9.7)
p(390,'D101 ha il CAGR mediano più alto tra i conti mostrati, ma aggrava il calo massimo rispetto a D in 29 panieri TR su 30. XD101 migliora il calo in 24, con 2,93 punti annui in meno nella mediana degli scarti.',435,10.3)
title(456,'Il punteggio storico premia difese che poi costano')
p(477,'Su 800 scelte dello stop diverse da D, il 48% del vantaggio storico medio nel punteggio deriva dalla penalità per il calo. In 294 casi la crescita degli ultimi dodici mesi non superava D. Senza la penalità, 618 delle 800 scelte resterebbero uguali.',522,10.3)
p(534,'Su tutti i 1.020 mesi-paniere TR, L13 perde 32,26 punti base al mese rispetto a D a parità di stato iniziale. Di questi, 5,19 dipendono da commissioni e slittamento. Per L12 la perdita è di 18,15 punti base, di cui 5,57 di attriti. Un punto base equivale a 0,01 punti percentuali.',584,10.3)
title(607,'Verifiche e limiti')
p(628,'Walk-forward annidato, 34 mesi e 93 universi, con almeno 18 sedute tra fine della stima e decisione. Conti simulati da 10.000 € o 10.000 $ negli USA, quote intere, costi e stop inclusi, prima delle imposte. Controllate 2.604 repliche esatte di saldi e ordini W21.',673,10.1)
p(685,'Il recupero di 6,17 punti scende a 4,74 con un giorno di ritardo e vale 5,47 nello stress severo. L’intervallo simultaneo al 95% va da −4,63 a +16,97 punti. Campione già osservato, ETF condivisi, segnali a monte e liquidità del broker ancora da verificare.',738,10.1)
link(40,752,'Piano registrato','c6e9c34119c0294ee92616b68f96c9be7223d7fa/research/perseo_20261124/et/w22/PIANO.md')
link(186,752,'Confronti appaiati','c06eee22e16c52bff0072b3779015c66e50b18cd/research/perseo_20261124/et/w22/confronti.csv')
link(350,752,'Intervalli sui 48 confronti','c06eee22e16c52bff0072b3779015c66e50b18cd/research/perseo_20261124/et/w22/intervalli.csv')
c.showPage();c.save()
