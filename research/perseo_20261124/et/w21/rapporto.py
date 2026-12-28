"""Sintesi W21. Dalla radice di replica con W21/privato/conti.csv, reportlab e font Inter."""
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
c=canvas.Canvas('Perseo_W21.pdf',pagesize=(W,H),invariant=True)
c.setTitle('Perseo ETF   /   W21   •   Che cosa aggiunge ciascun layer?')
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
 rect(40,29,13,13,teal);tx(60,40,'PERSEO ETF     /     W21',10,True,teal)
 tx(560,40,section.upper(),9,True,muted,True);rule(55)
 tx(40,94,title,23,True)
 rule(773);tx(40,793,'28 DIC 2026     /     SIMULAZIONI STORICHE     /     GEN 2024 – OTT 2026',8,True,muted)
 tx(560,793,f'{i}   /   3',9,True,teal,True)
def title(y,s):tx(40,y,s,14,True)
def fmt(x,sign=False,pct=False):
 x=0 if abs(x)<.005 else x
 return (('+' if sign and x>0 else '')+('%.2f'%x).replace('.',',').replace('-','−')+('%' if pct else ''))
def table(y,xs,cols,rows,step=25,high=(),tone=(),fs=10):
 rect(40,y,520,24,ink)
 for j,(x,s) in enumerate(zip(xs,cols)):tx(x,y+16,s,8.5,True,'#FFFFFF',j!=0)
 y+=24
 for i,row in enumerate(rows):
  if i in high or i%2==0:rect(40,y,520,step,'#E2F2EE' if i in high else light)
  for j,(x,s) in enumerate(zip(xs,row)):
   color=ink
   if j in tone:color=loss if s.startswith('−') else (teal if s.startswith('+') else muted)
   assert fm.stringWidth(s,'b',fs)<=(xs[j]-xs[j-1]-5 if j>1 else (200 if j==0 else 96)),s
   tx(x,y+step/2+3.5,s,fs,i in high or j==0,color,j!=0)
  y+=step
 return y
def note(y,hd,body,height=75):
 rect(40,y,520,height,light);rect(40,y,3,height,teal);tx(54,y+20,hd,11,True,teal)
 end=para(54,y+39,body,10.2,490,14)
 assert end<y+height+10,(body,end,y+height)
def read(fn):return pd.read_csv('W21/'+fn+'.csv')
s=read('risultati').query("scenario=='base'").set_index(['area','metodo'])
a=read('confronti').set_index(['area','scenario','variante','riferimento'])
tr=read('privato/conti').query("area=='TR' and gruppo!='FULL' and scenario=='base'").pivot(index='gruppo',columns='metodo',values='CAGR')
assert abs((tr['T']-tr['D']).median()+9.422405498)<1e-6
head(1,'Decisione  /  Trade Republic','La taratura peggiora 24 panieri TR su 30')
para(40,121,'La regola D assegna un voto a ciascuna coppia distinta proposta dai 13 modelli. La versione T regola sette parametri ogni mese. Su TR, D ottiene rendimenti più alti e perdite dal massimo più contenute nella maggior parte dei confronti separati.',11.2,520,16)
title(191,'Quanto cambia il rendimento annuo di ogni paniere')
tx(40,210,'CAGR di T meno CAGR di D, in punti percentuali. Ogni barra rappresenta un paniere TR.',10,False,muted)
diff=(tr['T']-tr['D']).sort_values().values
for t in [10,0,-10,-20]:
 y=269-t*3.6
 rect(77,y,483,.65 if t else 1,grey if t else muted);tx(68,y+3,str(t).replace('-','−'),9,False,muted,True)
for i,v in enumerate(diff):rect(79+i*16.05,min(269,269-3.6*v),11.7,abs(v*3.6),teal if v>0 else loss)
tx(78,385,'24 peggiorano',10,True,loss);tx(318,385,'Mediana  −9,42 punti',10,True,ink,True);tx(560,385,'6 migliorano',10,True,teal,True)
title(425,'Rendimento e rischio sui 30 panieri TR')
rows=[]
for n,k in [('Ridge + UNICA','R'),('Ridge a pesi uguali','R010'),('D  ·  voto per coppia','D'),('XD101  ·  rischio ridotto','XD101'),('T  ·  sette tarature','T')]:
 r=s.loc['TR',k];rows.append([n,fmt(r.mediana,pct=True),fmt(r.maxDD_mediano,pct=True),fmt(r.Sharpe),fmt(r.delta_R,True)+' pp'])
table(441,[49,277,373,452,550],['Strategia','CAGR','Calo massimo','Sharpe','Scarto su Ridge'],rows,25,[2],[4])
para(40,610,'Le prime tre misure sono mediane. L’ultima colonna confronta prima le due strategie in ogni paniere e poi calcola la mediana dei 30 scarti. È così che il 25,25% di T e il 17,25% di Ridge danno uno scarto appaiato di appena +0,67 punti.',10.5,519,15)
note(676,'Decisione di ricerca','Mantenere Ridge fisso 0,1 + UNICA come riferimento. Conservare D e XD101 per la verifica su date nuove. I risultati osservati non giustificano il passaggio a T.',72)
c.showPage()
head(2,'Attribuzione  /  L08–L14','Lo stop è la modifica più costosa su TR')
para(40,122,'La taratura dello stop riduce il CAGR in 23 panieri TR su 30 quando gli altri layer sono attivi. In mediana comporta 13 uscite per stop in più. Il calo massimo cambia di appena −0,01 punti.',11.2,520,16)
title(190,'Effetto della taratura sul CAGR, in punti annui')
tx(40,210,'Dati appaiati per paniere. Un valore negativo indica una riduzione del rendimento.',10,False,muted)
rows=[]
for j,lab in enumerate(['Voto per coppia','Sostituzioni','Ribilanciamenti','Correlazione','Pesi e capitale','Stop','Rientro'],8):
 k='%02d'%j;x=a.loc['TR','base','L'+k,'D'];z=[a.loc[m,'base','T','M'+k] for m in ['TR','USA','EU']]
 rows.append(['L'+k+'  '+lab,fmt(x.deltaCAGR,True),*[fmt(q.deltaCAGR,True) for q in z],str(int(z[0].meglio))+' / 30'])
table(224,[48,244,319,386,447,550],['Layer','Solo TR','In T · TR','In T · USA','In T · EU','Migliora in TR'],rows,26,[5],[1,2,3,4],10)
para(40,450,'«Solo TR» indica l’effetto dell’aggiunta a D. «In T» confronta il conto completo con lo stesso conto senza quella taratura, mantenendo le altre sei. I conteggi finali riguardano il secondo confronto. Gli effetti interagiscono e non vanno sommati.',10.3,519,15)
title(524,'Perché il risultato cambia')
tx(40,550,'L13    /    La taratura dello stop aumenta le operazioni',11,True,teal)
para(40,569,'In 601 dei 1.020 mesi-paniere TR prevale la distanza fissa del 5,5%. Ripristinando lo stop dinamico di D, le uscite complessive per stop passano da 973 a 664. Il rendimento migliora anche omettendo a turno ciascuno dei 34 mesi.',10.6,519,15)
tx(40,631,'L12    /    Il catalogo TR completo dà un segnale opposto',11,True,teal)
para(40,650,'L’effetto dei pesi su T è +6,51 punti nel catalogo completo e −2,13 nei panieri TR. Il budget standard fisso di D101, già studiato in W20, migliora il CAGR rispetto a D in 25 panieri ma aggrava il calo massimo in 29.',10.6,519,15)
tx(40,712,'L10    /    La soglia di intervento resta inattiva',11,True,teal)
para(40,731,'Nessuna delle 3.162 finestre supera il margine richiesto per cambiare la regola di ribilanciamento. Il contributo nullo riguarda questa procedura di taratura.',10.6,519,15)
c.showPage()
head(3,'Controlli  /  34 mesi','Il vantaggio su Ridge dipende dai tempi')
para(40,122,'Con una seduta di ritardo T scende sotto Ridge sui panieri TR. Il divario rispetto a D rimane negativo in tutte le simulazioni di esecuzione. Le altre aree mostrano un quadro diverso.',11.2,520,16)
title(187,'Scarto mediano di T sullo stesso paniere')
rows=[]
for m in ['TR','USA','EU']:
 for k in ['R','D']:
  b=[a.loc[m,sc,'T',k] for sc in ['base','ritardo','severo']]
  rows.append([m+'   /   '+('Ridge' if k=='R' else 'D'),*[fmt(z.deltaCAGR,True) for z in b],fmt(b[0].deltaDD,True),str(int(b[0].meglio))+' / 30'])
table(203,[49,207,285,367,471,550],['Area e controllo','Base','Ritardo','Severo','Δ calo · base','Vince'],rows,23,[1],[1,2,3,4])
para(40,383,'Punti di CAGR nelle tre simulazioni. Un Δ calo positivo indica una perdita dal massimo più contenuta. Le vittorie si riferiscono al caso base. Confronti su 30 panieri per area.',10.2,519,15)
title(439,'Il catalogo intero è un conto separato')
rows=[]
for m in ['TR','USA','EU']:
 rows.append([m,*[fmt(s.loc[m,k].catalogo,pct=True) for k in ['R','D','XD101','T']],fmt(s.loc[m,'T'].maxDD_catalogo,pct=True)])
table(454,[49,190,275,359,446,550],['CAGR','Ridge','D','XD101','T','Calo di T'],rows,23,[0])
para(40,566,'Sul catalogo TR, 10.000 € simulati diventano 26.525 € con T e 34.317 € con D. Per T, 2 acquisti su 136 superano il volume giornaliero del listino di riferimento. La liquidità effettiva presso il broker resta da verificare.',10.4,519,15)
title(631,'Portata della verifica')
para(40,651,'Walk-forward annidato, con almeno 18 sedute tra chiusura del campione interno e decisione. Quote intere sul 95%, ticket di 1, costo di 15 punti base per lato e 10 aggiuntivi sugli stop. Stress severo con ritardo, costi di 30 e 50 punti base e acquisti entro l’1% del volume mediano precedente.',10,519,14)
para(40,717,'L’intervallo simultaneo al 95% per T meno D su TR va da −27,04 a +8,20 punti. I 90 panieri condividono titoli e mesi. I segnali storici U109, F7 e U76 restano da certificare. Ricerca retrospettiva, prima delle imposte.',10,519,14)
c.showPage();c.save()
