"""Rapporto statico da CSV W20. Python, reportlab, pandas e Inter oppure DejaVu Sans."""
from pathlib import Path
import numpy as np,pandas as pd
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
W=Path('W20');p=W/'privato'
for style,t,d in [('I','400Regular',''),('J','700Bold','-Bold')]:
 f=Path('/usr/share/fonts/truetype/artifacts/inter/Inter_'+t+'.ttf')
 fm.registerFont(TTFont(style,str(f if f.exists() else '/usr/share/fonts/truetype/dejavu/DejaVuSans'+d+'.ttf')))
c=canvas.Canvas('Perseo_W20.pdf',pagesize=(595,842),invariant=1)
c.setTitle('Perseo ETF | W20 · Come combinare i 13 modelli')
navy='#16314B';gray='#455C70';teal='#007969';gold='#AD541B';blue='#3761AE';red='#B13D4B';soft='#E8F4F1';rule='#D6E2E5'
def rect(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,842-y-h,w,h,fill=1,stroke=0)
def line(x,y,u,v,col=rule,th=.7):
 c.setStrokeColor(HexColor(col));c.setLineWidth(th);c.line(x,842-y,u,842-v)
def txt(x,y,s,sz=10,col=navy,b=False,right=False):
 c.setFillColor(HexColor(col));font='J' if b else 'I';c.setFont(font,sz)
 width=fm.stringWidth(s,font,sz);assert x+(-width if right else width)>=0 and x+(0 if right else width)<595,(s,width)
 (c.drawRightString if right else c.drawString)(x,842-y,s)
def par(y,s,w=519,x=38,sz=10.4,col=gray,lead=15):
 for q in simpleSplit(s,'I',sz,w):txt(x,y,q,sz,col);y+=lead
 return y
def header(i,tag,title,sub):
 rect(0,0,595,6,teal);txt(38,35,'PERSEO    /    ETF      +      W20',9.4,teal,True);txt(557,35,tag.upper(),9,gray,True,True)
 txt(38,78,title,21.5,navy,True);assert par(104,sub,sz=11.2,lead=16)<=160
 line(38,796,557,796);txt(38,816,'27 DIC 2026     /     SIMULAZIONI STORICHE     /     GEN 2024 – OTT 2026',8,gray,True);txt(557,816,f'{i}    /    6',9,navy,True,True)
def title(y,s):txt(38,y,s,13,navy,True)
def box(y,head,s,h=76):
 rect(38,y,519,h,soft);rect(38,y,3,h,teal);txt(51,y+20,head,10.6,teal,True);assert par(y+38,s,491,51,9.8,navy,13.8)<=y+h+5
def tab(y,cols,ends,rows,h=24,high=()):
 rect(38,y,519,h,navy)
 for n,row in enumerate([cols]+rows):
  if n:rect(38,y,519,h,soft if n in high else '#F2F6F8' if n%2 else '#FFFFFF')
  for j,(s,x) in enumerate(zip(row,ends)):txt(x,y+h/2+3.4,str(s),9.2 if n else 8.6,'#FFFFFF' if not n else teal if n in high else navy,n==0 or n in high,j>0)
  y+=h
 line(38,y,557,y);return y
def num(x):return f'{x:,.2f}'.replace(',',' ').replace('.',',').replace('-','−')
def pct(x):return num(x)+'%'
def money(x):return f'{x:,.0f}'.replace(',','.')+' €'
prices=pd.read_csv(p/'curve.csv')
summary=pd.concat([pd.read_csv(W/'risultati.csv'),pd.read_csv(W/'rischio.csv')]).drop_duplicates(['area','scenario','metodo'])
def data(area,key,sc='base'):return summary.query('area==@area and metodo==@key and scenario==@sc').iloc[0]
def chart(gr,y,h,series,ticks):
 x=81;w=464
 q=prices[(prices.area=='TR')&(prices.gruppo==gr)]
 for tick in ticks:
  v=y+h*(1-(tick-ticks[0])/(ticks[-1]-ticks[0]));line(x,v,x+w,v);txt(x-7,v+3,f'{tick:,.0f}'.replace(',','.'),8,gray,False,True)
 for j,dt in [(0,'gen 24'),(6,'lug 24'),(12,'gen 25'),(18,'lug 25'),(24,'gen 26'),(30,'lug 26'),(34,'nov 26')]:
  txt(x+j*w/34-14,y+h+16,dt,8,gray)
 for j,(k,s,col) in enumerate(series):
  a=q[q.metodo==k].saldo.values;assert len(a)==35 and a.min()>=ticks[0] and a.max()<=ticks[-1],(k,a.min(),a.max())
  yy=y+h*(1-(a-ticks[0])/(ticks[-1]-ticks[0]))
  for i in range(34):line(x+w*i/34,yy[i],x+w*(i+1)/34,yy[i+1],col,1.8)
  a0=40+132*j;line(a0,y-18,a0+13,y-18,col,2.4);txt(a0+18,y-15,s,8.5,col,True)
header(1,'La decisione','Il favorito finiva a metà classifica','Nel test sui 30 panieri Trade Republic, il modello scelto come primo per i risultati passati finiva in media al 7° posto su 13 nel mese in cui lo usavamo.')
title(158,'Il caso del −2,18% annuo')
par(180,'Per simulare la perdita dei maggiori vincitori, avevamo tolto a posteriori due ETF sulle miniere d’oro e uno sui semiconduttori. Ho ripetuto i nove cambi di modello, lasciando invariati conto, posizioni e costi fino al giorno della scelta.')
chart('T123',275,173,[('G','Scelta mensile',red),('R','Ridge + UNICA',navy),('D','Voto per coppia',teal),('XD101','Rischio limitato',blue)],[5000,10000,15000,20000,25000])
txt(38,487,'Saldo mensile in euro da 10.000 € iniziali. Ultima valorizzazione all’apertura del 2 novembre 2026.',8.5,gray)
title(525,'Che cosa sarebbe successo aspettando un mese?')
a=pd.read_csv(W/'T123.csv');rows=[]
for j,s in [(5,'Gennaio 2026'),(7,'Giugno 2026'),(8,'Luglio 2026')]:
 v=a.iloc[j];rows.append([s,pct(v.conto),pct(v.attesa),num(v.effetto)+' punti'])
tab(540,['Cambio','Cambiando','Mantenendo','Differenza'],[47,302,423,548],rows,24,[1])
par(659,'A inizio gennaio il nuovo modello era primo anche dopo la penalità per il rischio. A fine mese era ultimo. A giugno quasi tutta la perdita sarebbe arrivata comunque. A luglio il cambio è servito.')
box(711,'Sei cambi su nove hanno peggiorato il mese','Rinviare tutti i cambi di un mese avrebbe portato il rendimento annuo da −2,18% a +1,14%. Ridge fisso è arrivato al +14,70%. Anche la permanenza su una scelta debole ha avuto un costo.')
c.showPage()
header(2,'I 90 panieri','Tredici modelli, circa tre coppie','Le diverse versioni di uno stesso modello spesso propongono gli stessi ETF. Ho confrontato tre modi di raccogliere le proposte e due modi di gestire il rischio.')
title(152,'Rendimento annuo mediano nei 30 panieri di ciascuna area')
rlabels=[('R','Ridge fisso + UNICA'),('G','Scelta mensile di un modello'),('C','Un voto per modello'),('F','Metà Ridge e metà storici'),('D','Un voto per coppia diversa'),('B','Coppie con pesi e budget tarati'),('D101','Coppie con budget standard'),('XD101','Budget standard con limite di rischio'),('K','Nomi Ridge, consenso solo sui pesi')]
tab(169,['Regola','TR','USA','EU'],[47,361,455,548],[[s]+[pct(data(ar,k).mediana) for ar in ['TR','USA','EU']] for k,s in rlabels],24,[5,8])
par(429,'Per ogni coppia diversa conto una sola proposta. Se sei modelli propongono A e B e gli altri sette propongono C e D, le due coppie ottengono metà voce ciascuna. All’interno della prima, i sei modelli si dividono quella metà. Poi sommo i pesi di ciascun ETF e tengo i primi due.')
title(501,'Quanto è sceso il conto dal massimo precedente?')
r=pd.read_csv(W/'rischio.csv').query("scenario=='base'").set_index(['area','metodo'])
tab(516,['Calo massimo mediano','TR','USA','EU'],[47,361,455,548],[[s]+[pct(r.loc[(ar,k),'DD_mediano']) for ar in ['TR','USA','EU']] for k,s in [rlabels[0],rlabels[4],rlabels[7],rlabels[8]]],23,[3])
par(654,'Il voto per coppia supera Ridge in 26 panieri TR e 26 USA su 30, ma solo in 8 europei. La versione con limite di rischio migliora sia rendimento sia calo massimo in 20, 17 e 5 panieri rispettivamente.')
box(709,'Il controllo più importante','Usando solo le quattro proposte storiche con le stesse difese comuni, TR arriva al 40,82% annuo mediano e a un calo del 26,40%. Una parte rilevante del vantaggio dipende da quella fonte. Il beneficio di avere tutti e 13 resta incerto.')
c.showPage()
header(3,'Architettura','Un compito per ogni layer','La struttura da verificare su TR usa una sola sequenza di regole. I primi sette layer restano quelli di partenza. I successivi combinano le proposte senza scegliere un modello vincitore.')
parts=[
('01','Dati e famiglie','L01–02','Quali ETF si potevano considerare alla data della scelta? Verificare prezzi disponibili e famiglie. Conservare traccia delle esclusioni.'),
('02','Previsioni e graduatorie','L03–07','Produrre i candidati con gli ingressi già disponibili. Qui restano congelati i segnali di ampiezza, segno e rischio. La loro origine va verificata.'),
('03','Proposte e due ETF','L08–09','Raggruppare le coppie identiche prima delle uscite. Sommare il sostegno ricevuto da ogni ETF dopo le uscite e tenere i due più sostenuti.'),
('04','Costo e capitale a rischio','L10–11','Stimare attriti e rischio. Nella variante a rischio limitato ridurre la quota se negli ultimi 12 mesi disponibili la volatilità supera quella di Ridge.'),
('05','Ripartizione tra i due nomi','L12','Usare i pesi relativi delle proposte. La variante con limite parte dal 100% del budget con due nomi e dal 50% con uno, poi applica la riduzione.'),
('06','Uscita, rientro e conto','L13–15','Usare stop dinamico, regole di rientro e limiti comuni. Simulare un unico conto, con commissioni e quote intere. Verificare gli acquisti contro i volumi.')]
for i,(no,label,layer,body) in enumerate(parts):
 y=152+i*74;line(38,y,557,y)
 txt(38,y+21,no,11,teal,True);txt(72,y+21,label,11,navy,True);txt(557,y+21,layer,9,gray,True,True)
 assert par(y+40,body,480,72,9.8,gray,13)<=y+73
title(621,'Dove nasce il miglioramento su TR')
par(644,'Con identica ripartizione, esposizione, stop e modalità di rientro, il solo cambio dei nomi vale −0,37 punti annui mediani contro Ridge. Su quegli stessi nomi aggregati, passare da pesi uguali ai pesi di consenso vale +5,38 punti. Lo stop dinamico aggiunge +5,86 rispetto allo stop fisso. I confronti sono separati e non vanno sommati.')
box(713,'Una strada più semplice da mantenere come controllo','Lasciando i nomi a Ridge, usare i 13 soltanto per i pesi aggiunge appena 0,51 punti mediani su TR rispetto al 50/50 con le stesse difese. La differenza è incerta.',72)
c.showPage()
header(4,'Trade Republic','Il catalogo intero racconta un’altra storia','La scelta mensile ha ottenuto il 79,25% annuo nel catalogo originale e il 20,96% nel paniere mediano. È importante leggere i due risultati separatamente.')
chart('FULL',183,193,[('G','Scelta mensile',red),('R','Ridge + UNICA',navy),('D','Voto per coppia',teal),('XD101','Rischio limitato',blue)],[0,15000,30000,45000,60000,75000])
txt(38,414,'Catalogo completo TR. Saldo mensile in euro, dopo i costi simulati e prima delle imposte.',8.6,gray)
x=pd.read_csv(p/'rischio.csv');z=x.query("area=='TR' and gruppo=='FULL' and scenario=='base'").set_index('metodo')
title(451,'Da 10.000 euro sul catalogo completo')
tab(466,['Metodo','Saldo','Rend. annuo','Calo max','Ordini','Costi'],[46,247,340,419,475,548],[[s,money(z.loc[k,'saldo']),pct(z.loc[k,'CAGR']),pct(z.loc[k,'maxDD']),str(int(z.loc[k,'ordini'])),money(z.loc[k,'costi'])] for k,s in [('R','Ridge + UNICA'),('D','Voto per coppia'),('XD101','Rischio limitato')]],24,[3])
title(598,'Quanto costa eseguire un giorno dopo')
par(620,'Nei 30 panieri TR, il vantaggio mediano della variante a rischio limitato scende da +12,43 a +2,12 punti annui rispetto a Ridge. Passa da 24 vittorie a 16. Con ritardo, costi maggiorati e acquisti limitati all’1% del volume mediano precedente, il rendimento mediano è 15,89% contro 5,58% di Ridge.')
box(710,'Due acquisti superano il volume di tutta la giornata','Nel catalogo completo accade per 2 acquisti su 152 nella variante a rischio limitato. Sono volumi del listino di riferimento, diversi dagli eseguiti Trade Republic. Il saldo simulato richiede una verifica dei prezzi realmente disponibili.')
c.showPage()
header(5,'Controprove','Cosa cambia sul catalogo completo?','Le prime tre colonne di risultati mostrano quanto sarebbe cresciuto il conto ogni anno, in media composta, potendo scegliere tra tutti gli ETF del rispettivo catalogo.')
title(151,'Rendimento annuo sul catalogo intero')
variants=[rlabels[j] for j in [0,1,2,3,4,5,7,8]]
tab(168,['Regola','TR','USA','EU'],[47,361,455,548],[[s]+[pct(data(ar,k).catalogo) for ar in ['TR','USA','EU']] for k,s in variants],23,[1,5,7])
par(396,'Nei cataloghi interi il selettore mensile vince su TR e USA fra queste otto regole. In Europa il voto per coppia supera Ridge sul catalogo intero, ma perde in 22 dei 30 panieri. Il risultato dipende dagli ETF disponibili.')
title(463,'E se cambiassimo soltanto la ripartizione tra i due ETF?')
par(487,'Ho lasciato a Ridge i nomi, la quota da investire e le protezioni di UNICA. Se entrambi gli ETF sono attivi, ricevono metà ciascuno. La tabella mostra il vantaggio annuo mediano in punti, calcolato prima in ogni paniere rispetto a Ridge con i pesi originali.')
fifty=pd.read_csv(W/'robustezza.csv').query("ambito=='panieri' and codice=='R010'").set_index(['area','scenario'])
tab(544,['Vantaggio del 50/50 in punti','TR','USA','EU'],[47,361,455,548],[[s]+[num(fifty.loc[(ar,k),'delta_R']) for ar in ['TR','USA','EU']] for k,s in [('base','Esecuzione ordinaria'),('ritardo','Un giorno di ritardo'),('severo','Ritardo, costi e limite sui volumi')]],24,[1])
par(663,'Su TR il 50/50 migliora il rendimento in 21 panieri su 30 e migliora anche il calo massimo in 14. Nel catalogo completo TR il rendimento scende invece dal 28,33% al 24,32%.')
box(710,'Perché tenere il 50/50 come confronto','È la regola più semplice che ha dato piccoli vantaggi mediani per paniere in tutte le aree con un giorno di ritardo. Negli USA il margine è di soli 0,04 punti e diventa negativo nello scenario più severo. Tutti gli intervalli del controllo includono lo zero.')
c.showPage()
header(6,'Attendibilità','Quanto possiamo fidarci del risultato?','Ho ripetuto il confronto in 34 mesi di prova. Ogni mese i parametri utilizzano solo i risultati già disponibili alla prima apertura del mese precedente.')
title(150,'Il vantaggio su TR dipende molto dal 2026')
tab(167,['Rischio limitato contro Ridge','Scarto mediano','Vittorie TR'],[47,432,548],[[s,num(v)+' punti',str(n)+' su 30'] for s,v,n in [('Tutto il periodo',12.43,24),('Escludendo il 2024',19.79,27),('Escludendo il 2025',11.62,24),('Escludendo il 2026',.90,17)]],24,[4])
par(308,'Escludere un anno significa togliere quei rendimenti dal conteggio, lasciando le decisioni già calcolate. Questi confronti misurano il peso di ciascun anno sul risultato.')
title(371,'Perché resta un’ipotesi di ricerca')
items=[
('Storia breve e condivisa','I 90 panieri riusano mesi e strumenti. Con 10.000 ricampionamenti a blocchi di sei mesi, la fascia simultanea al 95% per il vantaggio TR a rischio limitato va da −22,18 a +47,03 punti annui. Include lo zero.'),
('Il peso delle parità','In 5.758 sedute su 66.650, contando separatamente i conti, secondo e terzo ETF sono a pari merito. Due spareggi opposti portano il rendimento mediano TR a rischio limitato al 30,42% e al 31,42%, contro il 31,84% del calcolo originale.'),
('Controlli sui tempi e sui conti','Ho verificato le date, ripetuto 7.520 simulazioni interrotte e ricostruito i saldi dagli ordini. La taratura del budget di W20B è stata corretta e ricalcolata. La provenienza completa dei segnali storici U109, F7 e U76 resta aperta.'),
('Ipotesi di esecuzione','Quote intere sul 95% del capitale, 1 € o 1 $ per ordine, 0,15% per lato e 0,10% aggiuntivo sugli stop. Prezzi nominali e dividendi separati su TR. Dimensionamento ed esecuzione alla stessa apertura simulata.')]
for j,(s,t) in enumerate(items):
 y=402+j*77;txt(38,y,s,10.5,navy,True);assert par(y+17,t,519,38,9.6,gray,13)<=y+73
box(710,'Decisione per Perseo','Conservare Ridge fisso + UNICA come riferimento. Congelare le regole da verificare su date nuove, con prezzi eseguibili e confronto tra il contributo dei nomi, dei pesi e delle protezioni. Nessuna modifica operativa.')
c.showPage();c.save()
