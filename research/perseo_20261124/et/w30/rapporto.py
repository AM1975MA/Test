from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W30')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W30.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W30 | Protezioni dinamiche di BP')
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
    txt(40,39,'PERSEO   /   ETF      +      W30     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W30      •      Simulazione storica, gennaio 2024 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  6',8.7,'b',sea,True)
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
full=read('cataloghi');base=full.query("scenario=='vigilia'").set_index(['area','metodo'])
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
from varianti import labels,extra
D='DIRETTA'
def delta(x):return fmt(x,True) if abs(x)>=.005 else '0,00'
def regola(y,key,t):
    txt(40,y,key,10.3,'b',sea)
    assert par(y,t,9.85,150,403,13.8)<=y+43
frame(1,'RISULTATO','Cali meno profondi in tutti e tre i mercati')
wrap(113,'DIRETTA usa le quattro protezioni senza supervisore. Migliora il rendimento in Europa e lo riduce di meno di un punto annuo su TR e USA. Quando cambiano i titoli del paniere o l’orario di esecuzione, quel costo può salire sensibilmente.',161)
title(182,'Cataloghi completi con quantità decise alla vigilia')
rows=[]
for a in areas:
    for k in ['BP',D]:
        t=base.loc[a,k]
        rows.append([a+'   '+k,pct(t.CAGR),pct(t.maxDD),fmt(t.Sharpe),str(int(t.ordini)),f'{t.saldo:,.0f}'.replace(',','.')+(' $' if a=='USA' else ' €')])
table(198,['Regola','CAGR','MaxDD','Sharpe','Ordini','Saldo'],rows,[49,214,297,376,452,545],24)
wrap(386,'Simulazione con 10.000 unità iniziali per mercato, netta dei costi ipotizzati e prima delle imposte. Il CAGR annualizza il rendimento composto. Il MaxDD indica la perdita massima da un picco alle aperture. I prezzi infragiornalieri possono mostrare perdite maggiori.',438,9.55)
title(471,'Due obiettivi da distinguere')
regola(497,'Crescita intatta','Solo FERMO migliora entrambe le misure nei tre cataloghi. Su TR e USA la protezione è minima, rispettivamente 0,019 e 0,013 punti di calo evitato. In EU il vantaggio è 0,66 punti.')
regola(564,'Calo minore','DIRETTA è la prova principale fissata in anticipo. Il calo migliora di 2,72 punti TR, 2,53 USA e 1,71 EU. Per il CAGR gli scarti sono −0,94, −0,89 e +2,54 punti annui. I numeri sono calcolati prima dell’arrotondamento.')
box(656,'Decisione di ricerca','Mantenere BP come riferimento. DIRETTA è la candidata da confrontare su date nuove per la protezione dal rischio. Nessuna alternativa supera insieme crescita, calo, robustezza sui 90 panieri e tenuta alle esecuzioni avverse.',93)
c.showPage()
frame(2,'PERCORSO','Dove cambia il rischio')
txt(40,113,'Perdita percentuale dal massimo precedente',10.2,'b')
line(379,109,397,109,'#9A5A36',2);txt(402,113,'BP',9.2,'b',rust)
line(435,109,453,109,sea,2);txt(458,113,'DIRETTA',9.2,'b',sea)
legends=[
'Il minimo resta il 22 aprile 2025, ma il picco di DIRETTA è precedente. Il recupero arriva il 18 luglio, una settimana prima di BP. La sequenza più lunga sotto il massimo sale comunque da 160 a 169 sedute.',
'Durante la discesa di BP dal 29 gennaio al 24 marzo 2026, DIRETTA perde il 15,99% contro il 18,67%. Il suo peggior episodio diventa quello dal 29 ottobre al 20 dicembre 2024.',
'Dal 13 marzo al 5 agosto 2024 BP perde l’11,41% e DIRETTA il 7,77%. Il calo massimo di DIRETTA si sposta al 2–23 marzo 2026. La sequenza più lunga sotto il picco scende da 138 a 120 sedute.']
for j,a in enumerate(areas):
    y=147+199*j;t=base.loc[a,D];old=base.loc[a,'BP']
    txt(40,y,a,12.4,'b',sea)
    txt(555,y,'MaxDD  '+pct(old.maxDD)+'  →  '+pct(t.maxDD)+'      CAGR  '+pct(old.CAGR)+'  →  '+pct(t.CAGR),9.5,'b',ink,True)
    draw(a,D,76,y+20,477,79)
    assert par(y+133,legends[j],9.5,40,515,13.3)<y+180
wrap(757,'Un punto identifica il minimo di ogni curva. Lo stesso algoritmo opera nelle tre aree. Ogni conto ha il proprio calendario di mercato, patrimonio e storico.',781,9.25)
c.showPage()
frame(3,'MECCANISMO','Quando intervengono le protezioni')
wrap(112,'BP sceglie i titoli. Prima dell’apertura, DIRETTA stabilisce quanto comprare, quanto capitale esporre e quale stop applicare. Le quattro regole seguono lo stesso ordine in ogni mercato.',150)
regola(175,'F   FERMO','Se i titoli attivi e il budget sono uguali a ieri, conserva i pesi pieni precedenti. Evita scambi dovuti soltanto a variazioni del consenso tra modelli.')
regola(235,'G   GRADI','Se il titolo perde a cinque sedute o meno del 40% del paniere sale, applica metà dell’aumento di peso. Completa alla seduta successiva se il segnale persiste. Nessun rinvio delle vendite.')
regola(299,'C   CODA','Limita il budget all’80% se la semivolatilità negativa a 21 sedute supera il 20% annuo e la coppia scende a cinque sedute o la partecipazione è sotto il 40%. Conserva i freni BP più severi.')
regola(363,'R   RECUP','Se la volatilità a 21 sedute supera il 30% annuo e il rendimento della coppia è positivo a 21 sedute, riduce del 15% la distanza dello stop e anticipa di una seduta i termini di rientro.')
title(439,'Quanto contribuisce ciascuna regola')
sh=read('attribuzione').query("ambito=='catalogo' and scenario=='vigilia'").set_index(['area','azione'])
rows=[]
for k,lab in [('C','CODA'),('R','RECUP'),('G','GRADI'),('F','FERMO')]:
    rows.append([lab]+[delta(sh.loc[(a,k),j]) for a in areas for j in ('shap_CAGR','shap_DD')])
table(458,['Azione','TR ann.','TR DD','USA ann.','USA DD','EU ann.','EU DD'],rows,[49,182,242,325,398,474,545],23)
wrap(595,'Contributi in punti sulla crescita annua e sulla riduzione del calo. Ogni valore è la media del contributo aggiuntivo nei 24 ordini di inserimento possibili, calcolato sulle 16 combinazioni. La somma prima degli arrotondamenti restituisce lo scarto tra DIRETTA e BP.',648,9.55)
box(684,'Perché una protezione può costare rendimento','Su TR è soprattutto RECUP a sottrarre crescita. Negli USA il costo maggiore viene dal tetto CODA, che riduce anche la partecipazione al rimbalzo. In EU il contributo principale alla riduzione del calo proviene da GRADI.',85)
c.showPage()
frame(4,'TRASFERIBILITÀ','Quanto conta la composizione del paniere')
wrap(111,'I 90 panieri derivano da 15 divisioni in due metà per ciascuna area. Condividono date e strumenti. Ogni riga confronta DIRETTA e BP sulle stesse 30 metà.',156)
rows=[]
for a in areas:
    t=pan.query("scenario=='vigilia' and area==@a and metodo=='DIRETTA'").iloc[0]
    rows.append([a,delta(t.dCAGR),delta(t.dmaxDD),str(int(t.meglioBP)),str(int(t.meglioDD)),str(int(t.entrambi)),str(int(t.meglioR))])
table(166,['Area','Δ CAGR','Δ DD','↑ CAGR','↑ DD','Insieme','Su UNICA'],rows,[49,176,242,323,384,459,545],26)
wrap(293,'Δ indica la mediana delle differenze in punti. I numeri a destra contano i panieri con crescita superiore, perdita minore, entrambi i vantaggi e CAGR superiore a Ridge 0,1 + UNICA.',330,9.6)
title(363,'Il risultato europeo cambia con il ritardo')
rows=[]
for sc,lab in zip(['vigilia','ritardo','vol10','cap_rit','vol1'],['Vigilia','Ritardo di 1 seduta','Limite 10%','Limite 10% e ritardo','Limite 1% in stress']):
    t=pan.query("scenario==@sc and area=='EU' and metodo=='DIRETTA'").iloc[0]
    r=full.query("scenario==@sc and area=='EU' and metodo=='DIRETTA'").iloc[0]
    rows.append([lab,pct(r.CAGR),pct(r.maxDD),delta(t.dCAGR),delta(t.dmaxDD),str(int(t.entrambi))+' / 30'])
table(384,['Esecuzione','CAGR EU','DD EU','Δ ann. 30','Δ DD 30','Insieme'],rows,[49,245,319,400,475,545],24)
wrap(549,'Le prime due percentuali riguardano il catalogo completo. Le differenze successive riguardano i panieri. In vigilia il CAGR mediano sale dal 15,35% al 18,37% e il decimo percentile dal 7,89% al 9,48%. Escludendo un mese alla volta, entrambi gli scarti mediani restano positivi in tutte le 34 prove.',620,9.75)
box(650,'Un esempio concreto, 2 agosto 2024','Ho ripetuto la simulazione europea disattivando solo l’ingresso graduale di quel giorno. In orario la protezione vale +2,20% del conto alla successiva apertura. Col ritardo costa lo 0,69%. Fra i 42 ingressi graduali europei, quelli favorevoli nella prima seduta passano da 25 a 19.',102)
c.showPage()
frame(5,'CONFRONTO','Il supervisore è facoltativo')
wrap(112,'Scarti in punti sui cataloghi completi rispetto a BP di vigilia. Un valore positivo indica più crescita annua o una perdita meno profonda. L’ultima colonna conta le vittorie di CAGR su UNICA nei 30 panieri EU.',151,9.7)
names0=[k for k in labels if k not in ['BP','UNICA']]
assert len(names0)==35
xx=[48,193,248,316,374,444,501,545]
for i,text in enumerate(['Regola','TR ann.','TR DD','USA ann.','USA DD','EU ann.','EU DD','EU/U']):
    if i==0:rect(40,151,515,20,ink)
    txt(xx[i],164,text,8.35,'b','#FFFFFF',i>0)
for i,k in enumerate(names0):
    y=171+i*15
    if i%2==0:rect(40,y,515,15,'#F1F5F6')
    if k in ['DIRETTA','FERMO','MODULI','SELETTORE','PRUDENTE']:rect(40,y,3,15,sea)
    if k in ['CODA','SELETTORE','SOLO_C']:line(40,y,555,y,ink,.9)
    txt(48,y+10.7,k,8.3,'b',ink)
    for j,m in enumerate(areas):
        a=base.loc[m,k]
        for col,val in enumerate([a.dCAGR,a.dmaxDD]):
            color=sea if val>.004999 else rust if val<-.004999 else grey
            txt(xx[2*j+1+col],y+10.7,delta(val),8.4,'i',color,True)
    txt(xx[-1],y+10.7,str(int(pan.query("area=='EU' and scenario=='vigilia' and metodo==@k").meglioR.iloc[0])),8.3,'b',ink,True)
line(40,696,555,696)
wrap(719,'Guida alla tabella',733,9.2)
wrap(735,'Combinazioni delle regole di pagina 3, controlli fissi e varianti, tre selettori mensili e dieci prove esplorative W30B. I nomi brevi indicano le sole regole incluse. I controlli CODA, RECUP e GRADI riprendono W29. Il valore 0,00 comprende scarti inferiori a 0,005 punti in valore assoluto.',778,9.25)
c.showPage()
frame(6,'METODO E LIMITI','Cosa possiamo concludere')
title(125,'I tre selettori mensili')
wrap(148,'SELETTORE sceglie una combinazione considerando crescita, calo massimo, cali semestrali e media quadratica delle perdite dal massimo. PRUDENTE richiede anche rendimento e calo non peggiori in entrambe le simulazioni interne. MODULI valuta il beneficio marginale di ogni componente e può tornare a BP.',205,10.05)
wrap(225,'Su TR MODULI raggiunge 68,66% di CAGR con MaxDD del −22,92%. In EU si ferma al 29,36% e PRUDENTE mantiene BP per 34 mesi su 34. Una scelta mensile può lasciare inutilizzata una protezione che servirebbe nella seduta successiva.',283,10.05)
title(315,'Come ho verificato i risultati')
for j,(key,desc) in enumerate([
('34 mesi','Confronti interni mobili di 18 mesi. Saldi fino alla prima apertura del mese prima, senza ordini di tale seduta. Almeno 18 sedute di separazione.'),
('9.486 scelte','Seconda formula per la selezione, alterazione dei saldi futuri e prova su prefissi. I 66.650 obiettivi diretti coincidono anche in sequenza.'),
('17.205 conti','37 regole compresi i due riferimenti, 93 universi e cinque scenari. Ricalcolati 1.798 modelli mensili di stop e verificati i saldi dagli ordini.'),
('390 confronti','Eliminato un episodio alla volta nelle tre aree, in orario e con ritardo. Gli effetti successivi sul patrimonio si sovrappongono.'),
('10.000 repliche','Blocchi sincronizzati di sei mesi senza ristima. Gli intervalli simultanei al 95% sui 432 confronti non confermano un vantaggio robusto.')]):
    y=332+j*46;line(40,y,555,y)
    txt(40,y+16,key,9.45,'b',sea)
    assert par(y+16,desc,9.35,145,410,13)<=y+32
wrap(587,'Quote intere sul 95%, ticket di un’unità e 15 punti base per lato, più 10 sugli stop. Stress all’1% con ritardo, 30 punti per lato e 50 extra. Su TR, DIRETTA supera il volume della giornata in sei casi e in altri due il volume manca. La simulazione al 10% riduce il suo vantaggio sul calo a 0,29 punti e costa 5,02 punti di CAGR rispetto a BP.',655,9.6)
box(676,'Limiti residui','Nessuna anticipazione rilevata nei controlli svolti. Restano lo storico già studiato, i cataloghi retrospettivi, i segnali comuni non completamente verificabili, gli orari delle fonti e la liquidità sul broker. Nessun mese indipendente o eseguito reale.',93)
c.showPage();c.save()
