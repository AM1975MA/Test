"""Genera il PDF nella directory di replica. Uso: python3 pr6/pdf.py nome.pdf"""
from pathlib import Path
import numpy as np,pandas as pd,sys,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
fonts=Path(os.environ.get('LATO','/usr/share/fonts/truetype/artifacts/lato'))
for k,f in [('R','Lato_400Regular'),('B','Lato_700Bold')]:fm.registerFont(TTFont(k,str(fonts/(f+'.ttf'))))
read=lambda x:pd.read_csv('pr6/out/'+x+'.csv')
full,mean=[read(k).set_index(['ritardo','modello']) for k in ('completo','media30')]
diff=read('scarti').set_index(['ritardo','paniere'])
ap=read('aprile').set_index('ritardo')
a=np.load('priv6/calcolo.npz')
c=Canvas(sys.argv[1],pagesize=(595,842),invariant=True)
c.setTitle('Perseo ETF | G6B e RQK ai tre ritardi su TR');c.setAuthor('Perseo ETF')
ink='#102F3D';mid='#46616D';blue='#225781';green='#006854';red='#A33621';line='#C7D6D9';pale='#E9F5F1';gold='#F8F3E9'
def box(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,842-y-h,w,h,fill=1,stroke=0)
def t(x,y,s,size=11,font='R',col=ink,right=False):
    c.setFont(font,size);c.setFillColor(HexColor(col));n=fm.stringWidth(s,font,size)
    assert (x-n if right else x)>=0 and (x if right else x+n)<=575,(x,y,s,n)
    (c.drawRightString if right else c.drawString)(x,842-y,s)
def eur(v):return f'{v:,.0f} €'.replace(',','.')
def pct(v,s='%'):return f'{v:+.2f}'.replace('.',',')+s
def page(i,lab):
    box(0,0,595,6,green)
    t(34,32,'PERSEO ETF     /     PR6     /     '+lab,10,'B',green)
    t(560,32,'2 GENNAIO 2027      /      '+str(i)+' DI 2',9,'B',mid,True)
def footer(a,b):
    box(34,781,526,1,line)
    t(34,801,a,9.5,'R',mid);t(34,816,b,9.5,'R',mid);c.showPage()
def table(x,tag,top):
    pos=[45,119,252,338,418,546]
    box(34,top,526,25,ink)
    for j,lab in enumerate(['Ritardo','Modello','22 difficili','47 ordinari','13 forti','Saldo finale']):
        t(pos[j],top+17,lab,10,'B','#FFFFFF',j>=2)
    for i,d in enumerate([2,1,0]):
        y=top+25+53*i
        box(34,y,526,53,[('#EDF2F6'),('#F8FAFC'),pale][i])
        t(45,y+22,['2 sedute','1 seduta','0 sedute'][i],11.3,'B')
        t(45,y+37,['Storico','Confronto','Con riserva'][i],8.6,'R',mid)
        for j,k in enumerate(['G6B','RQK']):
            r=x.loc[d,k];z=y+19+20*j
            t(119,z,k,11.3,'B',blue if not j else green)
            for u,field in enumerate(['r22','r47','r13','saldo']):
                num=r[field]
                t(pos[u+2],z,eur(num) if u==3 else pct(num),11.1,'B' if u==3 else 'R',ink if num>=0 else red,True)
        box(34,y+52,526,1,'#FFFFFF')
    t(34,top+204,'Scarto di saldo RQK meno G6B',10,'B',mid)
    for x1,d in zip([202,325,449],[2,1,0]):
        v=diff.loc[d,tag].saldo
        t(x1,top+204,str(d)+(' seduta' if d==1 else ' sedute'),9,'R',mid)
        t(x1+107,top+204,('+' if v>0 else '')+eur(v),10.5,'B',green if v>0 else red,True)
page(1,'STRATEGIE A PARITÀ DI CONDIZIONI')
t(34,72,'G6B e RQK ai tre ritardi',29,'B')
t(34,97,'Sul paniere completo RQK vince sempre sul saldo. Sui 30 sottopanieri',13.5,'B')
t(34,115,'il vantaggio medio si riduce e a una seduta si inverte.',13.5,'B')
t(34,139,'10.000 € iniziali   /   2 gennaio 2020 - 2 novembre 2026   /   stessi costi, nessun tetto ai volumi',10.8,'R',mid)
t(34,172,'01    Paniere TR completo',17,'B')
table(full,'FULL',184)
t(34,412,'A zero sedute RQK recupera 11,39 punti sui 22 mesi e cede 0,32 punti sui 47.',11.3,'B')
t(34,429,'Il piano deve essere pronto prima dell’apertura. La tempestività storica resta da provare.',11,'R',mid)
t(34,467,'02    Media dei 30 sottopanieri TR',17,'B')
table(mean,'MEDIA30',479)
t(34,707,'RQK supera G6B in 16 sottopanieri a due sedute, 11 a una e 18 a zero.',11.3,'B')
t(34,725,'A zero sedute i 22 mesi chiudono in perdita in tutti i 30 sottopanieri per entrambe',11)
t(34,741,'le strategie. Le 15 coppie di metà condividono strumenti e date.',11)
footer('Ogni gruppo riporta il rendimento composto dei mesi selezionati. Le medie si calcolano sui 30 conti separati.',
       'Saldi prima delle imposte. Scarti calcolati sui dati non arrotondati. Riferimento invariato di PR5 a due sedute.')
page(2,'DISPONIBILITÀ DEI DATI')
t(34,72,'Quando si può eseguire il piano?',25,'B')
t(34,101,'Esempio con piano pronto prima dell’apertura di lunedì in una settimana senza festività',11.5)
for i,(k,d) in enumerate([('0 sedute','Lunedì'),('1 seduta','Martedì'),('2 sedute','Mercoledì')]):
    x=34+i*177
    box(x,117,172,54,pale if i==0 else '#EDF2F6')
    t(x+12,137,k,10,'B',green if i==0 else mid);t(x+12,158,d,14,'B')
t(34,197,'I prezzi per decidere',12.5,'B')
t(34,215,'Le conferme e la dimensione degli ordini usano al più la chiusura valida precedente.',11)
t(34,231,'Per RQK abbiamo verificato 2.893 cambi di ETF. Le variabili di prezzo usano la storia',11)
t(34,247,'fino alla vigilia. Apertura e minimo del giorno servono a simulare esecuzioni e stop.',11)
t(34,273,'L’ora di arrivo resta da verificare',12.5,'B')
t(34,291,'Tutte le 106 formazioni di H sul paniere completo hanno una data interna precedente.',11)
t(34,307,'Mancano le ricevute con l’ora di arrivo di tutti gli input. Se il piano arriva dopo l’apertura,',11)
t(34,323,'il primo prezzo utilizzabile è quello successivo al segnale. La barra giornaliera non lo identifica.',11)
t(34,340,'Xetra indica le 9:00 come inizio della seduta principale. Il file storico non certifica l’ora del primo prezzo.',9.7,'B',blue)
c.linkURL('https://www.cashmarket.deutsche-boerse.com/cash-en/trading/trading-calendar-and-trading-hours',(34,498,538,514),relative=0)
t(34,366,'Capitale a ritardo zero sul paniere completo',16.5,'B')
t(34,384,'Aperture mensili   /   euro su scala logaritmica',10.2,'R',mid)
for x,k,co in [(355,'G6B',blue),(457,'RQK',green)]:
    t(x,384,k+'  '+eur(full.loc[0,k].saldo),10.5,'B',co)
X=lambda i:92+452*i/82
Y=lambda v:535-136*np.log(v/7000)/np.log(155000/7000)
for y in [10000,20000,40000,80000,140000]:
    box(92,Y(y),452,.6,line);t(85,Y(y)+3,eur(y),9.2,'R',mid,True)
for i in [0,12,24,36,48,60,72,82]:
    t(X(i)-12,553,str(2020+i//12) if i<82 else '11/26',9.4,'R',mid)
for k,co in [('RQK',green),('G6B',blue)]:
    p=c.beginPath()
    for i,y in enumerate(a['FULLn0'+k][a['mo']]):
        (p.moveTo if i==0 else p.lineTo)(X(i),842-Y(y))
    c.setStrokeColor(HexColor(co));c.setLineWidth(1.7)
    if k=='G6B':c.setDash(4,2)
    c.drawPath(p);c.setDash()
t(34,590,'Quanto pesa il rinvio del 4 aprile 2022?',16.5,'B')
t(34,610,'Margine finale di RQK rispetto a G6B, ricalcolando le operazioni successive.',11,'R',mid)
for i,d in enumerate([2,1,0]):
    x=34+i*177;box(x,623,172,77,gold)
    t(x+10,641,str(d)+(' seduta' if d==1 else ' sedute'),10,'B',mid)
    t(x+10,663,'+'+eur(diff.loc[d,'FULL'].saldo),14,'B')
    t(x+10,684,'Senza il rinvio   +'+eur(ap.loc[d].margine_senza),10.2,'R')
t(34,723,'A zero sedute quel rinvio spiega il 76% del vantaggio e cambia il segno dei 22 mesi.',11.4,'B')
t(34,740,'Togliendolo, il +4,47% di RQK diventa −3,83%. G6B resta il riferimento di ricerca.',11.4)
t(34,761,'Costi simulati di 1 € più 0,15% per eseguito e 0,10% aggiuntivo sulle uscite protette.',10,'R',mid)
footer('Fonti interne   /   HTR1, F11-F13, G8 e PR5. Riscontro PR6 con 186 conti e 12 curve verificate in TradingCalc.',
       'Storico già esaminato e catalogo ricostruito a posteriori. Nessun prezzo di esecuzione reale garantito.')
c.save()
