"""Rapporto sintetico e curve giornaliere dalle tabelle di confronto."""
from pathlib import Path
import numpy as np
import pandas as pd
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

HERE=Path(__file__).resolve().parent
rl_config.invariant=1
for key,f in [('Sans','DejaVuSans'),('Bold','DejaVuSans-Bold'),('Serif','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(key,'/usr/share/fonts/truetype/dejavu/'+f+'.ttf'))
C=Canvas(str(HERE/'CONFRONTO_COMPLETO_U73_U44.pdf'),pagesize=A4)
C.setTitle('Perseo · U73 e U44 sugli stessi panieri dal 2020')
C.setAuthor('Progetto ETF')
W,H=A4; ink='#193542';teal='#146a67';blue='#355589';muted='#526673';left=43
def label(x,y,s,size=10,font='Sans',color=ink,right=False):
    C.setFont(font,size);C.setFillColor(HexColor(color))
    (C.drawRightString if right else C.drawString)(x,y,s)
def line(x,y,xx,yy,col='#d7e1e4',width=.6):
    C.setStrokeColor(HexColor(col));C.setLineWidth(width);C.line(x,y,xx,yy)
def pct(x):
    return f'{x*100:,.2f}%'.replace(',','@').replace('.',',').replace('@','.').replace('-','−')
def amount(x):
    return f'{x:,.0f}'.replace(',','.')
s=pd.read_csv(HERE/'SINTESI.csv').set_index(['market','model'])
d=pd.read_csv(HERE/'NAV.csv.gz',parse_dates=['date'])
label(left,805,'PERSEO  /  RICERCA ETF',9,'Bold',teal)
label(W-left,805,'1 dicembre 2026',9,color=muted,right=True)
line(left,795,W-left,795)
label(left,757,'U73 e U44 sugli stessi panieri',25,'Serif')
label(left,731,'2 gennaio 2020 – 2 novembre 2026   ·   82 rotazioni mensili',11,'Bold',teal)
label(left,703,'U44 chiude con più capitale e un drawdown inferiore in tutti e tre i mercati.',10)
label(left,687,'Importi su un capitale iniziale di 10.000, nella valuta del rispettivo conto.',9,color=muted)
x=[left+8,137,311,384,461,545];y=658
C.setFillColor(HexColor('#24545b'));C.rect(left,y-5,W-2*left,22,fill=1,stroke=0)
for i,n in enumerate(['Paniere','Modello','Totale','CAGR','MaxDD','Finale']):
    label(x[i],y+2,n,9,'Bold','#ffffff',i>=2)
names={'USA':'USA · 149','EU':'Europa · 165','TR':'TR · 1.846'}
methods=[('U44','U44'),('COMUNE_ESTERO2','U73 completa'),('COMUNE_ESTERO','U73 ETF fisso')]
for market in names:
    for j,(key,name) in enumerate(methods):
        y-=21
        if key=='U44':
            C.setFillColor(HexColor('#eaf3f2'));C.rect(left,y-5,W-2*left,20,fill=1,stroke=0)
        row=s.loc[market,key];font='Bold' if j==0 else 'Sans'
        label(x[0],y+2,names[market] if not j else '',8.5,font)
        label(x[1],y+2,name,8.5,font)
        for xp,val in zip(x[2:],[pct(row['cum']),pct(row.cagr),pct(row.maxdd),amount(row.final_10000)],strict=True):
            label(xp,y+2,val,8.4,font,right=True)
    line(left,y-6,W-left,y-6)
label(left,432,'Come cresce il capitale',15,'Serif')
line(left,410,left+17,410,teal,2);label(left+24,407,'U44',8.5)
line(left+77,410,left+94,410,blue,2);label(left+101,407,'U73 completa',8.5)
label(W-left,407,'Valore giornaliero · scala logaritmica comune',8,color=muted,right=True)
for j,market in enumerate(names):
    x0=left+22+j*174; w=138; y0=255; ht=121
    label(x0,y0+ht+10,names[market].split(' · ')[0],10,'Bold')
    for level in (5000,10000,30000,100000):
        yy=y0+(np.log(level)-np.log(4000))/np.log(175000/4000)*ht
        line(x0,yy,x0+w,yy)
        if j==0:label(x0-4,yy-2,f'{level//1000}k',6.9,color=muted,right=True)
    for model,col in [('U44',teal),('COMUNE_ESTERO2',blue)]:
        v=d[(d.market==market)&(d.model==model)].sort_values('date')
        dx=(v.date-v.date.iloc[0]).dt.days.values/(v.date.iloc[-1]-v.date.iloc[0]).days
        yy=y0+np.log(v.pre.values/4000)/np.log(175000/4000)*ht
        assert yy.min()>=y0 and yy.max()<=y0+ht
        path=C.beginPath();path.moveTo(x0,yy[0])
        for xx,ypos in zip(dx[1:],yy[1:],strict=True):path.lineTo(x0+xx*w,ypos)
        C.setLineWidth(.9);C.setStrokeColor(HexColor(col));C.drawPath(path)
    label(x0,y0-11,'gen 2020',7,color=muted);label(x0+w,y0-11,'nov 2026',7,color=muted,right=True)
label(left,210,'Come leggere il confronto',13,'Bold',teal)
for i,txt in enumerate([
    'I tre cataloghi di partenza sono quelli di U44. U73 deduplica i cloni e sceglie due ETF',
    'di cluster diversi, al 50/50. La variante a ETF fisso conserva il primo ETF di ogni gruppo.',
    'U44 mantiene pesi, stop e rientri propri. Il divario misura l’intera strategia.',
    'Costi nominali di 15 punti base per lato più un’unità per ordine. Valutazione alle aperture.',
    'L’unico ribilanciamento rinviato di U73 è quello europeo del 1º giugno 2020, eseguito',
    'il 2 giugno. Tutte le 82 rotazioni sono incluse. I rendimenti precedono le imposte personali.']):
    label(left,190-15*i,txt,9)
line(left,73,W-left,73);label(left,55,'Perseo U73  ·  Confronto storico completo',8,color=muted)
C.linkURL('https://github.com/AM1975MA/Test/tree/research/perseo-u73-gruppi-20261201/research/perseo_20261124/u73/confronto_completo',(359,45,554,69),relative=0)
label(W-left,55,'Dati e codice nel repository Test',8,'Bold',teal,right=True)
C.showPage();C.save()
