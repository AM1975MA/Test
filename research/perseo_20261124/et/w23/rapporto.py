from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W23')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W23.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W23 | Lo stop isolato per paniere')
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
    txt(40,39,'PERSEO   /   ETF      +      W23     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,23,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W23      •      Simulazione storica, gennaio 2024 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  2',8.7,'b',sea,True)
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
t=read('risultati').query("ambito=='panieri' and scenario=='base'").set_index(['area','metodo'])
x=read('incrocio').query("area=='TR' and confronto=='R010'").set_index(['scenario','periodo','modello'])
m=read('confronti').query("ambito=='panieri' and scenario=='base'").set_index(['area','modello','confronto'])
assert (t.n==30).all() and len(read('mensili'))>100
frame(1,'RISULTATI','Il vantaggio di D dipende dal periodo')
par(108,'Con lo stop ricalcolato per ciascun paniere, D precede Ridge 50/50 su TR e USA. In EU prevale Ridge 50/50. Su TR il risultato cambia segno se si esclude il 2026 e si ritarda l’esecuzione di una seduta.',10.7)
title(166,'Rendimento annuo composto mediano')
txt(40,184,'30 panieri per area, ordini simulati all’apertura. Le ultime due colonne contano le vittorie su Ridge 50/50.',9.1,'i',grey)
rows=[]
for a in ['TR','USA','EU']:
    rows.append([a]+[fmt(t.loc[(a,k),'CAGR'])+'%' for k in ['D_I','XD101_I','R010']]+[str(int(m.loc[(a,k,'R010'),'meglio']))+' / 30' for k in ['D_I','XD101_I']])
table(198,['Area','D','XD101','Ridge 50/50','Vince D','Vince XD101'],rows,[50,167,251,358,446,543])
title(334,'TR   /   Quanto cambia il vantaggio su Ridge 50/50')
par(352,'Mediana delle differenze di CAGR nello stesso paniere, in punti percentuali annui. Le differenze si calcolano prima di prendere la mediana. Un valore negativo favorisce Ridge.',9.3,color=grey,dy=13)
rows=[]
for label,sc,pr in [('34 mesi, apertura','base','34mesi'),('34 mesi, una seduta dopo','ritardo','34mesi'),('2024–2025, apertura','base','24mesi'),('2024–2025, una seduta dopo','ritardo','24mesi')]:
    row=[x.loc[(sc,pr,k)] for k in ['D_I','XD101_I']]
    rows.append([label]+[fmt(r.mediana,1) for r in row]+[str(int(r.meglio))+' / 30' for r in row])
table(381,['Periodo ed esecuzione','D','XD101','Vince D','Vince XD101'],rows,[50,278,358,446,543])
par(527,'L’ultima riga è un controllo esplorativo aggiunto dopo i risultati principali. Nel catalogo TR intero, nelle stesse condizioni, D resta a +5,79 e XD101 a +7,39 punti. Il catalogo da solo nasconde questa fragilità.',9.8,dy=14)
title(589,'XD101 limita le perdite rispetto a D')
par(612,'Su TR il calo massimo dal picco si riduce in 27 panieri su 30. Il miglioramento mediano è di 1,99 punti, a fronte di 2,95 punti annui di rendimento in meno. Il calo massimo mediano è del 21,28% per D, del 19,60% per XD101 e del 23,16% per Ridge 50/50.',10.2,dy=15)
rect(40,669,515,101,light)
txt(54,692,'Decisione di ricerca',11,'b',sea)
par(713,'Ridge 0,1 + UNICA resta il riferimento. D e XD101 rimangono in osservazione. Gli intervalli simultanei al 95% su TR includono lo zero per entrambi i confronti con Ridge 50/50. I 34 mesi erano già stati esaminati. Il primo mese prospettico resta da verificare.',10.2,x=54,width=484,dy=15)
c.showPage()
frame(2,'CONTROLLI','Come è stato isolato lo stop')
par(109,'In W21-N il modello dello stop usava esempi di entrambe le metà di ogni partizione. W23 lo ristima ogni mese sui soli titoli ammessi per quella metà nelle tre aree, con esiti già disponibili. Le stime restano congiunte fra le aree.',10.5)
title(176,'Effetto della correzione rispetto a W21')
txt(40,195,'Variazioni appaiate del CAGR in punti annui. Le ultime due colonne riportano i panieri in peggioramento.',9.2,'i',grey)
rows=[]
for a in ['TR','USA','EU']:
    row=[m.loc[(a,k+'_I',k)] for k in ['D','XD101']]
    rows.append([a]+[fmt(r.delta,True) if r.delta else '0,00' for r in row]+[str(int(r.peggio))+' / 30' for r in row])
table(210,['Area','D','XD101','D in calo','XD101 in calo'],rows,[50,188,292,413,543])
par(331,'Su TR cambiano 369 esiti di addestramento di S11, 10 decisioni e 752 coefficienti di esposizione XD101 su 1.020. In EU la mediana è zero, ma la stima congiunta di S11 cambia cinque decisioni. Nei tre cataloghi interi la correzione lascia invariati i risultati.',10,dy=14)
title(399,'Walk-forward annidato e controlli di contaminazione')
def point(y,k,s):
    txt(40,y,k,10.3,'b',sea)
    end=par(y,s,9.85,154,399,14)
    return end
point(424,'Tempo','3.162 finestre mensili. Gli esiti Ridge a 21 sedute richiedono altre cinque sedute di attesa. S11 usa esiti conclusi prima del trimestre. La volatilità interna di XD101 si ferma almeno 18 sedute prima della decisione.')
point(484,'Isolamento','3.596 stime mensili dello stop su due criteri di ammissione. Nessun titolo fuori paniere negli ordini. Ricalcolati i 13 percorsi, le etichette di S11, la volatilità e i conti. Riprodotti tutti i 1.116 controlli W21.')
point(544,'Limite','Universo retrospettivo, segnali U109, F7, U76 e riferimenti di mercato condivisi. La provenienza temporale completa resta da provare. Le 15 partizioni per area si sovrappongono.')
point(604,'Incertezza','10.000 ricampionamenti sincronizzati in blocchi di sei mesi. Per TR, rispetto a Ridge 50/50, gli intervalli vanno da −23,91 a +45,56 punti per D e da −24,52 a +39,50 per XD101. Degeneri 8 confronti principali su 42.')
rect(40,660,515,110,'#F9F1EB')
txt(54,682,'Eseguibilità su Trade Republic da verificare',11,'b',rust)
par(703,'Capitale simulato di 10.000 €, quote intere sul 95%, 1 € per ordine, 15 punti base per lato e 10 aggiuntivi sugli stop, prima delle imposte. Sul catalogo TR intero 2 acquisti su 123 per D e 2 su 152 per XD101 superano il volume giornaliero di riferimento. Mancano eseguiti reali del broker.',10,x=54,width=484,dy=14)
c.showPage()
c.save()
