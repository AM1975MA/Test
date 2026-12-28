from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W29')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W29.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W29 | Drawdown di BP e robustezza EU')
c.setAuthor('Perseo ETF')
ink='#152D3D';sea='#006964';light='#E8F4F1';grey='#425D6B';rule='#D6E3E4';rust='#993D1F'
def rect(x,y,l,t,color):
    c.setFillColor(HexColor(color));c.rect(x,h-y-t,l,t,fill=1,stroke=0)
def txt(x,y,t,z=10,f='i',clr=ink,right=False):
    c.setFillColor(HexColor(clr));c.setFont(f,z)
    if right:x-=pdfmetrics.stringWidth(t,f,z)
    assert x>20 and x+pdfmetrics.stringWidth(t,f,z)<w-20,(x,t)
    c.drawString(x,h-y,t)
def par(y,t,size=10.4,x=40,width=515,dy=15,color=ink):
    line=''
    for word in t.split():
        trial=(line+' '+word).strip()
        if pdfmetrics.stringWidth(trial,'i',size)>width:
            txt(x,y,line,size,clr=color);line=word;y+=dy
        else:line=trial
    txt(x,y,line,size,clr=color)
    return y
def frame(n,tag,title):
    rect(0,0,w,6,sea)
    txt(40,39,'PERSEO   /   ETF      +      W29     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,23,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W29      •      Simulazione storica, gennaio 2024 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  5',8.7,'b',sea,True)
def title(y,s):
    txt(40,y,s,13,'b',ink)
def table(y,cols,rows,xx,height=25):
    for j,row in enumerate([cols]+rows):
        yy=y+j*height
        rect(40,yy,515,height,ink if not j else ('#F0F5F6' if j%2 else '#FFFFFF'))
        prev=0
        for i,k in enumerate(row):
            size=9.5 if j else 9.0
            f='b' if not i or not j else 'i'
            width=pdfmetrics.stringWidth(k,f,size)
            assert xx[i]-(width if i else 0)>prev+4,(k,prev)
            txt(xx[i],yy+height*.5+3.4,k,size,f,'#FFFFFF' if not j else ink,i>0)
            prev=xx[i]+(width if not i else 0)
    rect(40,yy+height,515,.7,rule)
def fmt(x,sign=False):
    return (format(x,'+.2f' if sign else '.2f')).replace('.',',').replace('-','−')
read=lambda f:pd.read_csv(p/(f+'.csv'))
import numpy as np
full=read('cataloghi');base=full.query("scenario=='base'").set_index(['area','metodo'])
pan=read('panieri')
curves=read('privato/curve')
areas=['TR','USA','EU'];focus=dict(TR='CODA',USA='RECUP',EU='GRADI')
def pct(x):return fmt(x)+'%'
def line(x,y,x1,y1,color=rule,width=.65):
    c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,h-y,x1,h-y1)
def box(y,label,t,height=72):
    rect(40,y,515,height,light);rect(40,y,3,height,sea)
    txt(53,y+19,label,10.5,'b',sea)
    assert par(y+37,t,9.9,53,489,14)<=y+height-5
def wrap(y,t,limit,sz=10.4):assert par(y,t,sz)<=limit,t
def draw(a,k,x,y,width,height):
    f=curves[curves.area==a];date=pd.to_datetime(f.data);n=len(f)
    for r in [0,10,20]:
        yy=y+r*height/26
        line(x,yy,x+width,yy)
        txt(x-7,yy+3,('−' if r else '')+str(r)+'%',8.1,'i',grey,True)
    for yr in [2024,2025,2026]:
        xx=x+width*np.flatnonzero(date.dt.year==yr)[0]/(n-1)
        line(xx,y,xx,y+height)
        txt(xx,y+height+11,str(yr),8.2,'i',grey)
    for name,color in [('BP','#9A5A36'),(k,sea)]:
        v=f[name].to_numpy()
        dd=1-v/np.maximum.accumulate(v)
        c.setStrokeColor(HexColor(color));c.setLineWidth(1 if name==k else 1.2)
        path=c.beginPath();path.moveTo(x,h-y)
        for i,val in enumerate(dd):path.lineTo(x+i*width/(n-1),h-y-val*100*height/26)
        c.drawPath(path)
        j=dd.argmax();c.setFillColor(HexColor(color));c.circle(x+j*width/(n-1),h-y-dd[j]*100*height/26,2.1,fill=1,stroke=0)
frame(1,'DECISIONE','BP resta il riferimento')
wrap(112,'Nessuna delle 35 alternative soddisfa insieme i criteri sul rendimento, sul massimo calo e sulla robustezza in Europa. Una sola, FERMO, migliora entrambe le misure sui tre cataloghi completi. Su TR e USA la riduzione del calo è inferiore a 0,01 punti.',153)
title(182,'Quanto cambia il profilo dei tre cataloghi')
rows=[]
for a in areas:
    for k in ['BP','N','FERMO']:
        t=base.loc[a,k]
        rows.append([a+'   '+k,pct(t.CAGR),pct(t.maxDD),fmt(t.Sharpe),str(int(t.ordini)),f'{t.saldo:,.0f}'.replace(',','.')+(' $' if a=='USA' else ' €')])
table(198,['Regola','CAGR','MaxDD','Sharpe','Ordini','Saldo'],rows,[49,214,297,376,452,545],22)
wrap(438,'Base di W28 con 10.000 unità iniziali per conto, costi simulati inclusi, prima delle imposte. Il MaxDD è la perdita più profonda rispetto a un massimo precedente, misurata alle aperture. Il CAGR annualizza 34 mesi di rendimenti composti.',480,9.55)
title(514,'Che cosa ha funzionato')
wrap(539,'FERMO conserva i pesi obiettivo finché titoli attivi e budget restano uguali. Evita 28 ordini sui tre cataloghi. In EU il calo migliora di 0,61 punti e il CAGR di 0,59. Sui 30 panieri TR il calo mediano appaiato peggiora di 0,013 punti. Nello stress all’1% il CAGR del catalogo TR perde 1,74 punti rispetto a BP.',599)
wrap(619,'Il selettore primario N rivaluta la protezione ogni mese sulla base delle prove interne. In USA aumenta il CAGR di 4,13 punti ma approfondisce il calo di 1,10. In TR e in EU sacrifica rispettivamente 4,18 e 2,88 punti annui.',664)
box(690,'Indicazione per la ricerca','Approfondire CODA per il rischio TR e GRADI per gli ingressi EU. Le diagnosi per area derivano da risultati già osservati. Qualsiasi regola che le combini richiede una verifica su date successive.',78)
c.showPage()
frame(2,'ORIGINE DELLE PERDITE','Tre cali diversi richiedono prove diverse')
txt(40,113,'Calo dal massimo precedente, alle aperture',10.2,'b')
line(378,109,396,109,'#9A5A36',2);txt(401,113,'BP',9.2,'b',rust)
line(432,109,450,109,sea,2);txt(455,113,'Variante locale',9.2,'b',sea)
legends=[
'Dal 2 dicembre 2024 al 22 aprile 2025, recupero il 25 luglio. I tre giorni peggiori costano 9,36 punti del picco. CODA riduce del 20% il budget se la semivolatilità negativa a 21 sedute supera il 20% annuo.',
'Dal 29 gennaio al 24 marzo 2026, recupero il 6 maggio. I tre peggiori giorni pesano 15,85 punti, di cui 9,54 nel primo. RECUP stringe del 15% lo stop e anticipa di una seduta i termini di rientro.',
'Dal 13 marzo al 5 agosto 2024, recupero il 27 settembre. Nessuno stop nel calo, costi per 1,91 punti. GRADI introduce metà di ogni aumento del peso obiettivo e completa il giorno dopo se il segnale persiste.']
for j,a in enumerate(areas):
    y=147+199*j;k=focus[a];t=base.loc[a,k];old=base.loc[a,'BP']
    txt(40,y,a+'   /   '+k,12.4,'b',sea)
    txt(555,y,'MaxDD  '+pct(old.maxDD)+'  →  '+pct(t.maxDD)+'      CAGR  '+pct(old.CAGR)+'  →  '+pct(t.CAGR),9.5,'b',ink,True)
    draw(a,k,76,y+20,477,79)
    assert par(y+133,legends[j],9.5,40,515,13.3)<y+180
wrap(759,'Ogni grafico mostra una variante diversa scelta a posteriori per la diagnosi. Non esiste un portafoglio validato che riunisca questi tre risultati. I punti indicano i minimi.',780,9.25)
c.showPage()
frame(3,'FOCUS EUROPA','Gli ingressi graduali in Europa')
wrap(112,'GRADI porta il CAGR del catalogo EU dal 30,20% al 30,86% e il MaxDD dal −11,46% al −9,42%. Le sedute consecutive sotto il massimo scendono da 138 a 118. Servono 282 ordini contro 211 per BP.',163)
title(186,'Distribuzione nei 30 panieri europei')
rows=[]
for k in ['BP','GRADI','FERMO','N','R']:
    r=pan.query("scenario=='base' and area=='EU' and metodo==@k").iloc[0]
    rows.append([k,pct(r.CAGR),pct(r.p10),pct(r.maxDD),pct(r.codaDD),str(int(r.meglioR))+' / 30' if k!='R' else '—'])
table(202,['Regola','CAGR med.','CAGR P10','DD med.','DD coda','Vince su R'],rows,[49,204,290,376,457,545],23)
wrap(360,'Il P10 individua il rendimento della fascia debole. La coda DD è il 90° percentile della profondità. R è Ridge 0,1 + UNICA. I panieri riutilizzano gli stessi titoli in 15 partizioni complementari.',395,9.45)
title(427,'GRADI contro BP al variare delle condizioni di esecuzione')
rows=[]
for k,nm in [('base','Base'),('ritardo','Ritardo di 1 seduta'),('vol10','Vigilia e limite 10%'),('vol1','Stress con limite 1%')]:
    r=pan.query("scenario==@k and area=='EU' and metodo=='GRADI'").iloc[0]
    rows.append([nm,fmt(r.dCAGR,True),fmt(r.dmaxDD,True),str(r.meglioBP),str(r.meglioDD),str(r.entrambi)])
table(443,['Esecuzione','Δ CAGR','Δ DD','↑ CAGR','↑ DD','Insieme'],rows,[49,256,331,410,478,545],24)
wrap(582,'Scarti mediani appaiati in punti. Un Δ DD positivo indica una perdita minore. Le ultime tre colonne contano i panieri su 30. Con le quantità decise alla chiusura precedente e senza vincoli di volume, i miglioramenti congiunti sono 27. Con una seduta di ritardo scendono a 3.',631,9.65)
box(652,'Quanto dipende da agosto 2024','Togliendo agosto 2024, il vantaggio di CAGR sul catalogo diventa −0,74 punti, mentre il calo resta migliore di 0,45 punti. Fra i panieri, entrambe le mediane appaiate restano favorevoli in tutte le 34 esclusioni di un mese. Resta il problema della tempestività di esecuzione.',100)
c.showPage()
frame(4,'CONFRONTO COMPLETO','Tutte le alternative rispetto a BP')
wrap(111,'Scarti in punti sui cataloghi completi. Valori positivi indicano più crescita o minore perdita. L’ultima colonna conta le vittorie di CAGR contro Ridge + UNICA nei 30 panieri EU. BP vince 13 volte.',148,9.7)
names=base.loc['TR'].index.tolist()
names=[k for k in names if k not in ['R','BP']]
assert len(names)==35
xx=[48,193,248,316,374,444,501,545]
for i,text in enumerate(['Regola','TR ann.','TR DD','USA ann.','USA DD','EU ann.','EU DD','EU/R']):
    if i==0:rect(40,151,515,20,ink)
    txt(xx[i],164,text,8.35,'b','#FFFFFF',i>0)
for i,k in enumerate(names):
    y=171+i*15
    if i%2==0:rect(40,y,515,15,'#F1F5F6')
    if k in ['N','NC','FERMO','NB','GRADI','RECUP','CODA']:rect(40,y,3,15,sea)
    if k=='RISCHIO':line(40,y,555,y,ink,.9)
    txt(48,y+10.7,k,8.3,'b',ink)
    for j,m in enumerate(areas):
        a=base.loc[m,k]
        for col,val in enumerate([a.dCAGR,a.dmaxDD]):
            color=sea if val>.004999 else rust if val<-.004999 else grey
            txt(xx[2*j+1+col],y+10.7,fmt(val,True) if abs(val)>=.005 else '0,00',8.4,'i',color,True)
    txt(xx[-1],y+10.7,str(int(pan.query("area=='EU' and scenario=='base' and metodo==@k").meglioR.iloc[0])),8.3,'b',ink,True)
line(40,696,555,696)
wrap(719,'Sopra la linea scura figurano le 25 modifiche iniziali e i selettori N e NC. Sotto, W29B aggiunge sette prove e il selettore NB dopo l’esame dei cataloghi iniziali. Gli zeri includono scarti inferiori a 0,005 punti in valore assoluto. Ann. indica il CAGR. Definizioni e valori estesi nei file di progetto.',778,9.55)
c.showPage()
frame(5,'VERIFICHE','Che cosa dimostrano i controlli')
title(120,'Come sono state prese le decisioni')
wrap(143,'TR, USA ed EU hanno conti distinti. Ogni mese i selettori confrontano le regole su 18 mesi precedenti, chiusi alla prima apertura del mese prima, con almeno 18 sedute di distacco. I conti interni partono ad aprile 2022. Il conto esterno continua fra i mesi senza azzerare capitale, costi e posizioni.',204)
wrap(221,'N combina massimo calo, media quadratica delle perdite dal picco e cali su tre semestri. Esclude le regole che perdono oltre 0,01 di crescita log annua media nelle due simulazioni interne. NC impone crescita e calo non peggiori in entrambe. NB ripete N sulle varianti di W29B.',286)
title(308,'Riscontri quantitativi')
for j,(key,desc) in enumerate([
('1.488 conti','Verificati i percorsi BP e R di W28 e le 312.635 registrazioni di ordini.'),
('9.486 scelte','Ricalcolo mensile indipendente dei tre selettori e perturbazione del futuro.'),
('13.764 conti','37 regole per 93 universi in quattro scenari. Ulteriori 1.953 simulazioni separano quantità di vigilia, ritardo e capienza.'),
('60 file','Replica separata dei tre cataloghi e di 12 panieri. Impronte identiche per segnali, conti di W29, W29B e verifica esecutiva.'),
('10.000 repliche','Blocchi sincronizzati di sei mesi con sequenza giornaliera interna. Nessun vantaggio robusto sul calo dopo 432 confronti simultanei.')]):
    y=327+j*43
    line(40,y,555,y)
    txt(40,y+16,key,9.6,'b',sea)
    assert par(y+16,desc,9.45,146,409,13)<=y+32
title(571,'Il limite più importante')
wrap(595,'Le verifiche temporali eseguite non hanno rilevato anticipazioni nelle nuove regole. I cataloghi sono retrospettivi, i segnali comuni U109, F7 e U76 hanno provenienza solo parzialmente verificata e lo storico era già noto. S11 e lo stop condividono le aree della stessa metà. Nessun nuovo mese indipendente.',658)
box(678,'Esecuzione simulata','Quote intere sul 95%, ticket di un’unità e 15 punti base per lato, più 10 sugli stop. In base, quantità e prezzo usano la stessa apertura. Il controllo all’1% prevede una seduta di ritardo, 30 punti base per lato e 50 extra sugli stop. Nessun eseguito reale o garanzia di liquidità.',94)
c.showPage();c.save()
