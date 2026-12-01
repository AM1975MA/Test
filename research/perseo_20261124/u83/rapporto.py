"""Generate the two-page decision report from the verified tables."""
from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
HERE=Path(__file__).resolve().parent
RES=HERE/"results"
for name,filename in (("Body","OpenSans-Regular.ttf"),("Bold","OpenSans-Semibold.ttf")):
    pdfmetrics.registerFont(TTFont(name,"/usr/share/fonts/truetype/open-sans/"+filename))
c=Canvas(str(HERE/"Rapporto_Perseo_U83.pdf"),pagesize=A4)
c.setTitle("Perseo U83 | Due ETF, pesi diversi")
c.setAuthor("Ricerca Perseo")
W,H=A4; M=45; right=W-M
ink="#182C36"; teal="#006D68"; muted="#49626B"; pale="#E3EEED"; sand="#B79051"; line="#CDDAD9"
def label(x,y,s,size=10,font="Body",color=ink):
    c.setFillColor(colors.HexColor(color));c.setFont(font,size);c.drawString(x,y,s)
def align(x,y,s,size=10,font="Body",color=ink):
    c.setFillColor(colors.HexColor(color));c.setFont(font,size);c.drawRightString(x,y,s)
def hr(y):c.setStrokeColor(colors.HexColor(line));c.line(M,y,right,y)
def body(y,s,width=None,size=10.4):
    for text in simpleSplit(s,"Body",size,width or right-M):
        label(M,y,text,size);y-=16
    return y
def frame(page):
    c.setFillColor(colors.HexColor("#F6F9F8"));c.rect(0,H-43,W,43,fill=1,stroke=0)
    label(M,H-27,"PERSEO   /   RICERCA ETF",9,"Bold",teal)
    align(right,H-27,"U83     •     1 DICEMBRE 2026",8.5,"Bold",muted)
    hr(36);label(M,21,"Ricerca retrospettiva  ·  2 gennaio 2020 — 13 novembre 2026",8,"Body",muted)
    align(right,21,f"{page} / 2",8,"Bold",teal)
def pct(v):return f"{100*v:.2f}%".replace(".",",").replace("-","−")
def table(y,heads,data,widths):
    xx=[M]
    for v in widths:xx.append(xx[-1]+v)
    c.setFillColor(colors.HexColor(pale));c.rect(M,y-6,sum(widths),23,fill=1,stroke=0)
    for i,h in enumerate(heads):
        if i:align(xx[i+1]-7,y+1,h,8.5,"Bold",teal)
        else:label(M+6,y+1,h,8.5,"Bold",teal)
    y-=23
    for row in data:
        label(M+6,y,str(row[0]),9.6,"Bold")
        for i,v in enumerate(row[1:],1):align(xx[i+1]-7,y,str(v),9.5)
        hr(y-8);y-=24
    return y

def bars(y,ann):
    x=M+42;w=right-x-4; step=w/7;bottom=y-120;top=y+40
    cv=lambda val:bottom+(val+.2)/1.*(top-bottom)
    for val in (-.2,0,.4,.8):
        yy=cv(val)
        c.setStrokeColor(colors.HexColor(line));c.line(x,yy,right,yy)
        align(x-6,yy-3,f"{int(val*100)}%",8,"Body",muted)
    for i,rec in enumerate(ann.itertuples()):
        center=x+(i+.5)*step
        for offset,ret,col in ((-10,rec.base,"#B4C7C9"),(2,rec.net,teal)):
            c.setFillColor(colors.HexColor(col));c.rect(center+offset,min(cv(0),cv(ret)),10,abs(cv(ret)-cv(0)),fill=1,stroke=0)
        align(center+10,bottom-14,str(rec.year)+("*" if rec.year==2026 else ""),8.5)
a=pd.read_csv(RES/"CONTI.csv").query('window=="INTERO" and bps==15')
ann=pd.read_csv(RES/"ANNI.csv").query('parent=="U76" and market=="TR" and mode=="TOTALE"')
def rec(p,m,v):return a[(a.parent==p)&(a.market==m)&(a["mode"]==v)].iloc[0]
frame(1)
label(M,757,"Due ETF, pesi diversi",29,"Bold")
body(722,"Su Trade Republic dare più capitale al più forte dei due ETF già scelti aumenta il rendimento storico. Congelerei la regola per una prova prospettica su U76 TR.",size=12)
label(M,648,"27,65%",32,"Bold",teal);label(220,648,"+5,27 punti",25,"Bold",ink)
label(M,626,"CAGR netto su U76 TR",9.5,"Body",muted);label(220,626,"di CAGR rispetto al 50/50",9.5,"Body",muted)
hr(605)
label(M,580,"Confronto a parità di calendario e costi",14,"Bold")
data=[]
for par,m,txt in (("U76","USA","USA · U76"),("U76","EU","Europa · U76"),("U76","TR","TR · U76"),("U78","TR","TR · U78")):
    b=rec(par,m,"GENITORE");t=rec(par,m,"TOTALE");data.append((txt,pct(b.cagr),pct(t.cagr),pct(b.dd),pct(t.dd)))
table(548,["Paniere","CAGR base","CAGR U83","MaxDD base","MaxDD U83"],data,[111,92,96,105,100])
body(413,"Costi di 15 punti base per lato più 1 per ordine, prima delle imposte. Nel replay integrale il motore ricalcola veto, protezioni e quantità. U44 storico su TR ha CAGR 24,85% e drawdown −26,95%.",size=9.6)
label(M,341,"Rendimento per anno su U76 TR",14,"Bold")
for x,legend,color in ((M,"Genitore 50/50","#B4C7C9"),(M+130,"U83",teal)):
    c.setFillColor(colors.HexColor(color));c.rect(x,320,7,7,fill=1,stroke=0)
    label(x+12,320,legend,9,"Body",muted)
bars(262,ann)
body(104,"* Il 2026 termina il 13 novembre. Da luglio alla stessa data U83 perde il 7,03%, contro il 6,35% del genitore. Il vantaggio dal 2020 convive con una fase recente più debole.",size=9.4)
c.showPage();frame(2)
label(M,757,"Quanto regge il vantaggio",25,"Bold")
body(721,"Ogni mese si confrontano i rendimenti delle ultime 63 sedute. Si sommano notte e seduta, limitando ciascun log-rendimento giornaliero a ±0,10. Servono almeno 50 osservazioni comuni. La coppia investe due terzi sul più forte e un terzo sull’altro.",size=10.7)
label(M,634,"Lo stesso segnale su due basi TR",14,"Bold")
data=[]
for mode,name in (("GENITORE","50/50"),("TOTALE55","55/45"),("TOTALE60","60/40"),("TOTALE","66,7/33,3"),("TOTALE_INV","66,7/33,3 invertito")):
    data.append((name,pct(rec("U76","TR",mode).cagr),pct(rec("U78","TR",mode).cagr)))
table(602,["Pesi nella coppia","CAGR su U76 TR","CAGR su U78 TR"],data,[192,155,157])
label(M,435,"Il controllo sugli ordini",13,"Bold",teal)
body(413,"Con le date originali di ribilanciamento e stop congelate, U76 TR raggiunge il 27,56% e U78 TR il 28,22%. Sul primo conto, invertendo la direzione si scende al 16,57%. Con il doppio del costo proporzionale il replay integrale U76 TR guadagna ancora 5,08 punti di CAGR sul genitore.",size=10.3)
label(M,326,"Concentrazione e precisione",13,"Bold",teal)
body(304,"Neutralizzati dicembre 2023 e aprile 2026, i due mesi migliori, rimangono +3,38 punti di CAGR su U76 TR. Neutralizzati invece i due ETF con il maggior contributo, Gold Miners e Semiconductor di VanEck, rimangono +2,86 punti. Il segnale ha favorito il migliore dei due ETF in 41 dei 71 mesi valutabili.",size=10.3)
label(M,216,"Incertezza e verifica esterna",13,"Bold",teal)
body(194,"Il bootstrap a blocchi sui cicli completi dà da +0,11 a +11,57 punti di CAGR su U76 TR. Correggendo per quattro confronti, l’intervallo diventa da −1,02 a +14,07. I conti TR condividono mercati e date. Nel 2019 sono verificabili soltanto due coppie TR, entrambe con previsione di direzione errata.",size=10.3)
body(108,"Il ramo di ricerca conserva protocolli, conti, ordini e attribuzioni. Per i nuovi mesi sceglierei U76 TR con regola TOTALE congelata, affiancata ai controlli U76 equiponderato e U44.",size=9.7)
c.showPage();c.save()
