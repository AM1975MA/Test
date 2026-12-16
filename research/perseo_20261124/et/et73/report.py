"""Compact research report for ET73–75B, rendered from the published tables."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
H=Path(__file__).resolve().parent
F=Path(os.environ.get('FONT_ROOT','/usr/share/fonts/truetype/artifacts'))
for name,fn in [('R','inter/Inter_400Regular.ttf'),('B','inter/Inter_700Bold.ttf'),('L','lora/Lora_700Bold.ttf')]:
    fm.registerFont(TTFont(name,str(F/fn)))
W,Y=A4
c=canvas.Canvas(str(H/'Perseo_ET73-75B.pdf'),pagesize=A4,invariant=1)
c.setTitle('Perseo | I primi cinque giorni e il resto del piano')
c.setAuthor('Perseo • Ricerca ETF')
ink='#112E3C';blue='#225788';teal='#007567';red='#B23F2C';grey='#4B6170';light='#EAF4F1';line='#C9D7DD';paper='#F2F6F8'
l=40;r=W-40
def t(x,y,s,size=10,font='R',col=ink,align='l'):
    w=fm.stringWidth(s,font,size)
    assert (x-w if align=='r' else x)>=8 and (x if align=='r' else x+w)<=W-8,(s,w)
    c.setFillColor(HexColor(col));c.setFont(font,size)
    (c.drawRightString if align=='r' else c.drawString)(x,Y-y,s)
def rect(x,y,w,h,co):
    c.setFillColor(HexColor(co));c.rect(x,Y-y-h,w,h,stroke=0,fill=1)
def hr(y,col=line):rect(l,y,r-l,.65,col)
def para(y,s,size=10.6,lead=15,x=l,width=None,col=grey,font='R'):
    for a in simpleSplit(s,font,size,width or r-x):
        t(x,y,a,size,font,col)
        y+=lead
    return y
def title(i,section,h,sub):
    t(l,36,'PERSEO     /     ETF',10,'B',teal)
    t(r,36,'ET73–75B     •     16 DICEMBRE 2026',8.5,'B',grey,'r')
    hr(49,ink)
    t(l,76,f'0{i}     {section.upper()}',9,'B',teal)
    t(l,113,h,24,'L')
    assert para(139,sub,11,16)<197
def end(i,refs):
    hr(786)
    t(l,806,'Fonti',8.3,'B',grey)
    x=l+35
    for name,sha in refs:
        t(x,806,name,8.3,'B',teal)
        w=fm.stringWidth(name,'B',8.3)
        c.linkURL('https://github.com/AM1975MA/Test/commit/'+sha,(x,Y-810,x+w,Y-795),relative=0,thickness=0)
        x+=w+16
    t(r,806,f'{i}   /   3',9,'B',ink,'r')
    c.showPage()
def head(y,s):t(l,y,s,14.4,'L')
def table(y,xs,h,rows,step=25,accent=-1):
    rect(l,y,r-l,23,ink)
    for i,(x,a) in enumerate(zip(xs,h)):t(x,y+15,a,8.4,'B','#FFFFFF','r' if i else 'l')
    y+=23
    for j,row in enumerate(rows):
        if j==accent:rect(l,y,r-l,step,light)
        elif j%2==0:rect(l,y,r-l,step,paper)
        for i,(x,a) in enumerate(zip(xs,row)):
            t(x,y+step*.67,a,9.7,'B' if not i or j==accent else 'R',teal if j==accent else ink,'r' if i else 'l')
        y+=step
    hr(y)
def num(x,d=2,sign=False):
    return format(x,('+' if sign else '')+'.'+str(d)+'f').replace('.',',').replace('-','−')
def pct(x):return num(100*x)+'%'
def read(k):return pd.read_csv(H/'out'/(k+'.csv'),float_precision='round_trip')
lock='453474fe5346c827bf9479ee3d25c55b4288ed5f'
pred='9c6bd7f3a01fd367fd01b1a1a2abf31e9358bb54'
books='02d1223fcfbb4f193eccb13314162188ebf011b1'
rnd='46bc547ec6b671cf44659bfca3df3839b282db13'
metrics='c6b35a64b62eb9fa142a445da40faa6bf7cb519d'
audit='7a00444e165e3be6bffa539efc84adc16b055e10'
names={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
accounts=read('accounts').query('year==2022')
title(1,'Esito della prova','Due stime, solo due scelte diverse',
    'Sui 58 piani mensili di ciascun paniere, separare i primi cinque giorni dal periodo successivo cambia due decisioni su 174. Entrambe riguardano Trade Republic (TR).')
rect(l,183,r-l,83,light)
t(l+13,207,'UNICA resta il riferimento. E14 rimane candidata.',12,'B',teal)
para(227,'La nuova regola DUE perde 0,36 punti annui rispetto a NETTO su TR. In USA ed Europa le tre regole DUE, NETTO ed E14 producono gli stessi ordini. La prova non giustifica un cambio di strategia.',10.1,14,l+13,r-l-25,ink)
head(299,'Rendimento annuo composto simulato')
para(318,'Da gennaio 2022 al 2 novembre 2026, al netto dei costi simulati e prima delle imposte.',9.5)
rows=[]
for m in names:
    h=accounts.query("market==@m and scenario=='base'").set_index('rule')
    rows.append([names[m]]+[pct(h.loc[k,'cagr']) for k in ['UNICA','PARI','E14','NETTO','DUE']])
table(333,[l+9,227,303,381,462,r-10],['Paniere','UNICA','50/50','E14','NETTO','DUE'],rows,26,2)
para(454,'NETTO stima in una volta sola il vantaggio di portare al 75% il secondo ETF rispetto a E14. DUE stima separatamente il vantaggio iniziale e quello residuo. Somma le due stime prima dell’apertura. La decisione resta mensile e le protezioni restano attive.',10.1,14)
head(524,'Quanto migliora la previsione del vantaggio?')
para(543,'Radice dell’errore quadratico medio (RMSE), in punti percentuali per piano. Valori più bassi sono migliori.',9.5)
rows=[]
for m in names:
    h=read('accuracy').query("market==@m and sample=='full' and segment=='total'").set_index('rule')
    rows.append([names[m]]+[num(h.loc[k,'rmse'],3) for k in ['ZERO','NETTO','DUE']]+[f'{int(h.loc["DUE","sign_correct"])}/58'])
table(558,[l+9,245,342,424,r-10],['Paniere','Stima zero','NETTO','DUE','Segni giusti DUE'],rows,24,2)
para(677,'Su TR il segno del margine stimato è corretto 33 volte contro 26 di NETTO. Sui nove piani in cui i segni divergono, DUE ne coglie otto. È un dato esplorativo. Per decidere il peso servono anche probabilità e stabilità, che riducono a due le scelte diverse.',10.1,14.2)
para(737,'Nessuna delle 12 differenze di errore supera il controllo simultaneo al 95%. La finestra di cinque sedute è stata individuata sullo stesso storico.',9.6,13.4,col=grey,font='B')
end(1,[('Protocollo',lock),('Previsioni',pred),('Conti',books),('Intervalli',metrics)])
title(2,'Trade Republic','Dove nasce il recupero',
      'Rispetto a E14, nei 12 piani attivi DUE perde in media 1,08 punti nel tratto iniziale e recupera 1,46 punti nel residuo. Cinque interventi su dodici chiudono in vantaggio.')
head(194,'Vantaggio netto di ogni intervento su E14')
para(213,'Punti percentuali sul saldo iniziale comune. La linea verticale di ogni colonna indica lo zero.',9.4)
months='Gen Feb Mar Apr Mag Giu Lug Ago Set Ott Nov Dic'.split()
def label(s):return months[int(s[-2:])-1]+' '+s[:4]
v=read('active').query('DUE').copy()
assert len(v)==12
rect(l,229,r-l,24,ink)
for x,a in [(49,'Piano'),(275,'Prime 5 sedute'),(458,'Periodo residuo'),(544,'Totale')]:
    t(x,245,a,8.9,'B','#FFFFFF','l' if x==49 else 'r')
for j,(_,row) in enumerate(v.iterrows()):
    y=254+23*j
    if row.month=='2023-11':rect(l,y,r-l,23,light)
    elif j%2==0:rect(l,y,r-l,23,paper)
    t(49,y+15,label(row.month),9.2,'B')
    for key,origin,right in [('first',161,275),('rest',329,458)]:
        value=row[key]
        rect(origin,y+2,.65,19,'#9EB0B6')
        rect(origin+min(0,value*6.4),y+8,abs(value)*6.4,7,teal if value>=0 else red)
        t(right,y+15,num(value,sign=abs(value)>1e-10),9.4,'R',ink,'r')
    t(544,y+15,num(row.total,sign=True),9.9,'B',red if row.total<0 else teal,'r')
hr(531)
para(548,'La prima parte termina dopo cinque sedute o al cambio anticipato, se precedente. A luglio e ottobre 2023 il cambio azzera il tratto residuo. Il totale usa i valori prima dell’arrotondamento.',9.3,13)
head(601,'Il peso di novembre 2023')
para(623,'Il recupero di quel solo piano vale 11,49 punti sui 17,47 complessivi della seconda parte. Escludendolo, il recupero medio degli altri undici scende a 0,54 punti. Il risultato medio per intervento passa da +0,37 a −0,49 punti.',10.4,15)
rect(l,680,r-l,83,paper)
t(l+12,702,'Quattro decisioni sostengono il vantaggio su E14',11.3,'B',ink)
para(722,'Ricalcolando il conto senza un intervento per volta, il CAGR scende sotto il 54,44% di E14 in quattro casi. Senza marzo 2022 vale 54,39%, senza novembre 2022 il 53,12%, senza novembre 2023 il 52,35% e senza aprile 2025 il 53,90%.',9.8,13.8,l+12,r-l-24,ink)
end(2,[('Percorsi appaiati','1f457cd1c0a18f05ae6507a356fd1b54fc681420'),('Scelte',metrics),('Diagnosi ET75B',audit)])
title(3,'Decisioni e robustezza','Il costo delle due scelte diverse',
      'DUE e NETTO condividono 11 sovrappesi su TR. DUE evita la perdita di gennaio 2024 ma introduce una perdita maggiore a luglio 2026. La tabella mostra il conto completo.')
h=read('leave_TR').set_index('code')
rows=[]
for code,a,b,tag in [('00','No','No','Solo le scelte comuni'),('10','Sì','No','NETTO'),('01','No','Sì','DUE'),('11','Sì','Sì','Entrambi i mesi')]:
    z=h.loc['pair_'+code]
    rows.append([tag,a,b,str(z.n),pct(z.cagr)])
table(181,[49,277,373,456,545],['Simulazione TR','Gen. 2024','Lug. 2026','Interventi','CAGR'],rows,24,2)
para(322,'Nei piani isolati, il sovrappeso di gennaio perde 1,07 punti fino al cambio dopo una seduta. A luglio perde 2,35 punti, di cui 2,22 nei primi cinque giorni. A luglio DUE raccoglie 378 conferme su 500, appena tre oltre la soglia.',10.2,14.7)
head(392,'Quanto spesso fa meglio il caso?')
para(411,'Numero di conti per fascia di CAGR. Ognuno sceglie 12 mesi a caso fra 58, a parità di difese.',9.5)
rands=100*read('random_accounts').cagr.to_numpy()
edges=np.arange(np.floor(rands.min()),np.ceil(rands.max())+1)
freq,_=np.histogram(rands,bins=edges)
x=lambda a:l+12+(a-edges[0])/(edges[-1]-edges[0])*(r-l-24)
for val,n in zip(edges,freq):
    height=n/max(freq)*83
    rect(x(val),538-height,x(val+1)-x(val)-1,height,'#ACC3CD')
due=accounts.query("market=='TR' and scenario=='base' and rule=='DUE'").cagr.item()*100
rect(x(due),441,1.8,98,teal)
t(x(due)+6,447,'DUE  54,98%',9.6,'B',teal)
for k in range(35,81,5):
    if edges[0]<=k<=edges[-1]:t(x(k)-9,553,str(k)+'%',8.3,'R',grey)
para(578,'367 conti su 1.000 raggiungono o superano DUE. La mediana è 53,69%. I conti condividono gli stessi dati storici. Il 36,7% descrive il confronto e non stima la probabilità di successo futura.',10.2,14.4)
head(639,'Costi, rischio e verifica futura')
para(661,'Il conto base applica 15 punti base per lato più 1 per ordine. Con costi variabili raddoppiati, il calo massimo su TR passa dal 26,45% di E14 al 29,62% di DUE. Con una seduta di ritardo DUE perde 0,47 punti annui su NETTO.',10.3,14.7)
para(719,'Le 174 previsioni, i 60 percorsi principali e le bande sono stati verificati con un secondo calcolo. I registri 2027–28 restano vuoti. Si valuteranno i disaccordi su nuovi piani con entrambe le stime registrate prima dell’apertura.',10.1,14.5,col=teal,font='B')
end(3,[('Conti casuali',rnd),('Scenari',books),('Verifica e replica',audit)])
c.save()
