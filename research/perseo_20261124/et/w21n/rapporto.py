"""Una pagina. Eseguire dopo verifica.py."""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W21N')
s=pd.read_csv(p/'stop.csv').query("ambito=='panieri'")
v=pd.read_csv(p/'controlli.csv')
assert v.finestre.sum()==3162 and v.repliche.sum()==837
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W21N.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W21-N | Date nuove e indipendenza dei panieri')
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
rect(40,34,32,4,sea)
txt(40,59,'PERSEO ETF     /     W21-N',10,'b',sea)
txt(w-40,59,'28 DICEMBRE 2026     •     RICERCA',9,'b',grey,True)
txt(40,100,'Lo stop dipende anche dagli ETF esclusi',24,'b')
par(126,'D, XD101 e Ridge 50/50 sono stati replicati sui 90 panieri e sui tre cataloghi. Nessun mese interamente successivo alla definizione dei modelli si è ancora concluso.',11.3,dy=16)
rect(40,164,515,79,light)
txt(54,185,'PRIMA FINESTRA CANDIDATA',9,'b',sea)
txt(54,211,'4 gennaio – 1° febbraio 2027',16,'b')
txt(54,231,'Taglio interno al 1° dicembre 2026. La graduatoria Ridge si rinnova il 5 gennaio.',9.8)
txt(40,277,'Quali panieri cambiano stop?',15,'b')
par(299,'Il modello comune ha appreso anche da ETF della metà complementare. Ho ristimato lo stop usando solo i titoli del gruppo nelle tre aree, mantenendo le posizioni originali. La tabella vale per D e per XD101 separatamente.',10.25)
rect(40,345,515,27,ink)
for x,t in [(50,'Area'),(237,'Panieri coinvolti'),(340,'Solo comune'),(437,'Solo locale'),(544,'Totale cambi')]:
    txt(x,363,t,9,'b','#FFFFFF',x!=50)
for j,m in enumerate(['TR','USA','EU']):
    a=s[s.area==m]
    k=['almeno_una','stop_solo_comune','stop_solo_locale','divergenze']
    assert (a[k].nunique()==1).all()
    n,u,l,t=a[k].iloc[0].tolist()
    y=373+29*j
    if not j:rect(40,y,515,28,light)
    rect(40,y+28,515,.7,rule)
    for x,val in zip([50,237,340,437,544],[m,f'{n} / 30',str(u),str(l),str(t)]):
        txt(x,y+18,val,10,'b' if x in (50,237,544) else 'i',sea if not j else ink,x!=50)
par(479,'“Solo comune” conta gli stop che scattano solo con la stima originale. “Solo locale” conta il caso inverso. Le stesse esposizioni possono ricorrere in più panieri. I conteggi non misurano il rendimento perso o guadagnato. Ridge 50/50 usa lo stop fisso.',9.45,dy=13,color=grey)
txt(40,544,'Cosa ha superato i controlli temporali',15,'b')
par(568,'Da gennaio 2024 a ottobre 2026, 3.162 finestre mensili. I 6.386 aggiornamenti Ridge e le 372 verifiche trimestrali S11 rispettano le scadenze controllate. I tagli interni precedono di 18–23 sedute il mese esterno. Le 837 simulazioni riproducono tutti i 187.750 ordini e i saldi di W21.',10.25)
txt(40,646,'Cosa impedisce di certificare la prova',15,'b',rust)
par(669,'Servono le serie aggiornate, la prova di disponibilità dei segnali U109, F7 e U76 e le decisioni registrate prima degli esiti. La sola data della seduta non documenta l’ora di pubblicazione. Occorre isolare lo stop e distinguere i segnali comuni dalle informazioni del singolo paniere.',10.25)
rect(40,734,515,.9,rule)
txt(40,756,'Resta il riferimento Ridge 0,1 + UNICA. Nessun cambio operativo.',10.7,'b',sea)
txt(40,784,'Piano W21-N',9,'b',sea)
txt(148,784,'Controllo dello stop',9,'b',sea)
txt(290,784,'Calendario Xetra',9,'b',sea)
txt(415,784,'Calendario NYSE',9,'b',sea)
for x,url in [(40,'https://github.com/AM1975MA/Test/blob/076e46b1902f54a9326f1d5d1087f1ad3e183894/research/perseo_20261124/et/w21n/PIANO.md'),(148,'https://github.com/AM1975MA/Test/blob/644fb0cff9f66970af72fc9612c4c581aa175d38/research/perseo_20261124/et/w21n/STOP.md'),(290,'https://www.cashmarket.deutsche-boerse.com/resource/blob/5674438/fb6e22c77930acea97641cf7d65ef78a/data/deutsche-boerse-trading-calendar-2027.pdf'),(415,'https://www.nyse.com/trade/hours-calendars')]:
    c.linkURL(url,(x,h-790,x+100,h-771),relative=0)
txt(40,806,'W21-N   /   Collaudo storico e protocollo prospettico',8.4,'i',grey)
txt(555,806,'1 / 1',8.4,'b',grey,True)
c.showPage();c.save()
