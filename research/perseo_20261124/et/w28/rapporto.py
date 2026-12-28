from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W28')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W28.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W28 | Confronto sui tre cataloghi completi')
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
    txt(40,39,'PERSEO   /   ETF      +      W28     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,23,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W28      •      Simulazione storica, gennaio 2024 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  3',8.7,'b',sea,True)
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

areas=['TR','USA','EU']
ret=read('est_risultati');base=ret.query("ambito=='catalogo' and scenario=='base'").set_index(['area','metodo'])
r=read('classifica').set_index('metodo')
cap=read('capienza').query("ambito=='catalogo' and metodo=='BP'").set_index(['area','scenario'])
curve=read('est_curve').query("metodo=='BP'")
focus=base.xs('BP',level=1).loc[areas]
def pct(v):return fmt(v)+'%'
def cash(v,a):return f'{v:,.0f}'.replace(',','.')+(' $' if a=='USA' else ' €')
def point(y,k,s):
    txt(40,y,k,10.3,'b',sea)
    return par(y,s,9.85,154,399,14)
def note(y,hh,t,body,tone=sea):
    rect(40,y,515,hh,light if tone==sea else '#FAF1EA')
    txt(54,y+22,t,11,'b',tone)
    end=par(y+43,body,10,x=54,width=485,dy=14)
    assert end<y+hh-5,(end,hh)
frame(1,'CATALOGHI COMPLETI','Una sola regola per i tre mercati')
assert par(109,'Tra le versioni aperte a tutti gli ETF osservabili, BP ottiene il risultato più alto nel mercato più debole. Il CAGR supera il 30% in ciascun catalogo. Il risultato è storico e la scelta finale è avvenuta dopo aver confrontato le alternative.',10.6)<148
title(174,'BP   /   Da 10.000 unità di capitale iniziale')
txt(40,193,'Rendimento annuo composto, calo massimo alle aperture e saldo dopo i costi simulati, prima delle imposte.',9,'i',grey)
rows=[]
for a,u in focus.iterrows():
    rows.append([a,pct(u.CAGR),pct(u.maxDD),fmt(u.Sharpe),cash(u.saldo,a),str(int(u.ordini))])
table(207,['Area','CAGR','Calo max','Sharpe','Saldo finale','Ordini'],rows,[50,175,270,352,460,543],24)
title(332,'Come è cresciuto il capitale')
txt(40,351,'Valore mensile per conto in valuta locale. Stessa scala per le tre serie.',9.3,'i',grey)
colors=[sea,'#325AAB',rust]
for j,a in enumerate(areas):
    rect(362+j*67,344,12,2.4,colors[j]);txt(379+j*67,350,a,8.5,'b',colors[j])
px=lambda i:88+450*i/34
py=lambda v:530-(v-5000)*.00328
for q in range(10000,55000,10000):
    rect(88,py(q),450,1 if q==10000 else .55,rule)
    txt(79,py(q)+3,str(q//1000)+'.000',8,'i',grey,True)
for k,label in [(0,'gen 24'),(6,'lug 24'),(12,'gen 25'),(18,'lug 25'),(24,'gen 26'),(30,'lug 26'),(34,'nov 26')]:
    txt(px(k)-12,540,label,8,'i',grey)
for j,a in enumerate(areas):
    amount=curve.query('area==@a').saldo.to_list()
    assert len(amount)==35 and max(amount)<53500 and min(amount)>5000
    c.setLineWidth(1.95);c.setStrokeColor(HexColor(colors[j]));c.setFillColor(HexColor(colors[j]))
    path=c.beginPath();path.moveTo(px(0),h-py(amount[0]))
    for k,v in enumerate(amount[1:],1):path.lineTo(px(k),h-py(v))
    c.drawPath(path,stroke=1);c.circle(px(34),h-py(amount[-1]),2.6,stroke=0,fill=1)
title(577,'Quanto conta il 2026')
rows=[[a,pct(u.anno24),pct(u.anno25),pct(u.anno26),pct(u.CAGR24_25)] for a,u in focus.iterrows()]
table(591,['Area','2024','2025','Gen–ott 2026','CAGR 2024–25'],rows,[50,169,276,409,543],21)
note(690,83,'Il limite più importante è l’esecuzione','Su TR sei combinazioni di titolo e giornata superano il volume riportato e una non ha un volume utile. Con partecipazione all’1%, costi più alti e ritardo di una seduta il CAGR di BP scende al 23,66% su TR e all’11,01% in EU.',rust)
c.showPage()
frame(2,'SELEZIONE','Da dove viene il rendimento')
par(108,'W28 ha confrontato 16 regole con gli stessi costi e le stesse date. Dopo il primo confronto ho esteso la graduatoria alle quotazioni discontinue. Le ultime tre righe sono test esplorativi aggiuntivi.',10.5)
title(156,'CAGR per catalogo e peggior calo fra le tre aree')
rows=[]
for k,label in [('R','Ridge 0,1 + UNICA'),('R010','Ridge 50/50'),('D','D con stop isolato'),('F','F  ·  budget standard'),('B','B  ·  F con banda'),('N','N  ·  combinazione adattiva'),('BA','BA  ·  stima estesa'),('VA','VA  ·  BA con rischio ridotto'),('BP','BP  ·  graduatoria estesa')]:
    if k in r.index:
        row=r.loc[k];vals=[row[a] for a in areas]+[row.peggiorDD]
    else:
        row=base.xs(k,level=1).loc[areas];vals=list(row.CAGR)+[row.maxDD.min()]
    rows.append([label]+list(map(pct,vals)))
table(172,['Regola','TR','USA','EU','Calo max'],rows,[50,283,367,446,543],21)
title(414,'Le regole di BP')
point(439,'1   Selezione','Tre modelli Ridge con tre gestioni ciascuno e quattro percorsi storici generano 13 proposte. Alla seconda seduta mensile anche le serie discontinue possono entrare nelle tre graduatorie. Contano solo i dati già chiusi.')
point(499,'2   Pesi','Ogni coppia diversa conta una volta. Si somma il sostegno ricevuto dai singoli ETF e si tengono i primi due. Con due posizioni attive si usa il budget intero, con una sola si dimezza. Restano i pesi relativi del voto.')
point(559,'3   Ordini','A parità di strumenti e di posizioni attive, se entrambi i pesi cambiano al massimo di cinque punti si conservano gli obiettivi precedenti. Quote intere sul 95% del capitale, stop dinamico isolato per paniere e regole di rientro di D.')
point(619,'4   Copertura','Ammessi almeno una volta 1.846 ETF su TR, 76 USA e 157 EU. Quattro linee prive di prezzi. BP ne acquista rispettivamente 55, 34 e 31. Sui cataloghi interi nessuno dei 210 titoli sempre esclusi dalla Ridge originaria arriva fra gli acquisti.')
note(684,90,'Conta soprattutto la quota investita','Passare da D a F aumenta il CAGR di 12,19 punti su TR, 8,79 negli USA e 3,12 in EU. Su TR peggiora il calo di 4,40 punti. La banda elimina 15 ordini sui tre conti. Aprire la graduatoria riduce il rendimento di B di 0,74 punti su TR e di 0,18 in EU.')
c.showPage()
frame(3,'ROBUSTEZZA','Dove la strategia è più fragile')
title(114,'CAGR al variare delle condizioni di esecuzione')
vig=read('vigilia').query("metodo=='BP' and ambito=='catalogo' and scenario=='base'").set_index('area')
rows=[['Simulazione iniziale']+[pct(focus.loc[a].CAGR) for a in areas],['Quantità alla chiusura precedente']+[pct(vig.loc[a].vigilia) for a in areas]]
for scenario,label in [('base','Limite al 10% dei volumi'),('ritardo','Limite al 10% e una seduta di ritardo'),('severo','Limite all’1%, ritardo e costi maggiori')]:
    rows.append([label]+[pct(cap.loc[(a,scenario)].CAGR) for a in areas])
table(130,['BP sui cataloghi completi','TR','USA','EU'],rows,[50,350,445,543],22)
assert par(282,'Nelle ultime tre righe il limite vale anche per le uscite. La mediana dei 20 giorni passati limita gli ordini. Il volume della giornata limita la quantità eseguita. Su TR, al 10%, due stop restano parzialmente ineseguiti nella giornata e una vendita è ancora in coda alla fine.',9.6,dy=14)<326
title(347,'Risultati sui 30 panieri di ciascuna area')
cp=read('est_confronti').query("ambito=='panieri' and scenario=='base' and modello=='BP'").set_index(['area','riferimento'])
parts=ret.query("ambito=='panieri' and scenario=='base' and metodo=='BP'").set_index('area')
rows=[]
for a in areas:
    u=parts.loc[a];v=cp.loc[a,'D'];q=cp.loc[a,'R']
    rows.append([a,pct(u.CAGR),pct(u.calo_peggiore),fmt(v.delta,1),str(int(v.vince))+'/30',fmt(q.delta,1),str(int(q.vince))+'/30'])
table(365,['Area','CAGR med.','Calo peggiore','vs D','Vittorie','vs R','Vittorie'],rows,[50,165,270,337,403,476,544],23)
par(477,'Scarti di CAGR in punti annui, calcolati nello stesso paniere prima della mediana. R è Ridge 0,1 + UNICA. I 90 panieri condividono mercati e periodi. In EU BP supera D in 27 casi ma supera R solo in 13.',9.7,dy=14)
title(535,'Cosa è stato verificato')
point(560,'Annidamento','3.162 finestre mensili. Target Ridge a 21 sedute, distacco minimo richiesto di cinque. Verifiche su dati troncati e riconciliazione di 1.116 controlli W23. Restano l’universo retrospettivo e segnali comuni di origine parzialmente verificata.')
point(620,'Incertezza','Diecimila ricampionamenti simultanei a blocchi di sei mesi. Tutti i 50 intervalli stimabili sui 54 confronti dell’estensione includono zero. Le 34 mensilità erano già note. Occorre una verifica prospettica su decisioni registrate prima degli esiti.')
note(684,90,'Ipotesi di conto','10.000 € su TR e EU, 10.000 $ su USA. Un’unità per ordine e 15 punti base per lato, più 10 sugli stop. Stress con 30 e 50 punti base rispettivamente. Dividendi separati su TR, serie rettificate su USA ed EU. Prezzi di apertura simulati. Mancano eseguiti reali del broker.',rust)
c.showPage()
c.save()
