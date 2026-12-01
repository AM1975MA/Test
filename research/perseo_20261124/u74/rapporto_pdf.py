"""Scheda italiana a una pagina con il confronto storico e la finestra TR."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from studio import HERE, read
import pandas as pd

INK='#192F40'; MUTED='#506575'; TEAL='#007969'; ORANGE='#A84F23'; PALE='#EAF4F0'; RULE='#CEDCD9'
W,H=A4
for tag,file in [('Regular','DejaVuSans'),('Bold','DejaVuSans-Bold'),('Serif','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(tag,Path('/usr/share/fonts/truetype/dejavu')/(file+'.ttf')))
c=Canvas(str(HERE/'Rapporto_U44_protezione_TR.pdf'),pagesize=A4,invariant=1)
c.setTitle('U44 · Protezione della coppia ETF sul paniere Trade Republic')
c.setAuthor('Progetto ETF')

def line(x1,y1,x2,y2,f=RULE,lw=.6):
    c.setStrokeColor(colors.HexColor(f));c.setLineWidth(lw);c.line(x1,y1,x2,y2)
def rect(x,y,w,h,f):
    c.setFillColor(colors.HexColor(f));c.rect(x,y,w,h,fill=1,stroke=0)
def txt(x,y,s,size=10,font='Regular',f=INK,right=False):
    c.setFillColor(colors.HexColor(f));c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,y,s)
def pct(v):
    return ('−' if v<0 else '+')+f'{abs(v)*100:.2f}'.replace('.',',')+'%'
def render():
    txt(40,804,'PERSEO  /  RICERCA ETF',9,'Bold',TEAL);txt(555,804,'1 dicembre 2026',9,'Regular',MUTED,True)
    line(40,794,555,794)
    txt(40,755,'U44 e il calo di Trade Republic',25,'Serif')
    txt(40,725,'Con due ETF molto correlati, dimezzare il capitale investito ha protetto TR.',11,'Bold',TEAL)
    txt(40,704,'Sul periodo completo migliora sia il rendimento sia la perdita massima di TR.',10)
    txt(40,688,'Negli USA la stessa regola sacrifica rendimento. U44 resta il riferimento comune.',10)
    txt(40,650,'Quanto rende e quanto perde dal picco',15,'Serif')
    txt(40,632,'2 gennaio 2020 – 13 novembre 2026, ultima apertura disponibile su tutti e tre i panieri',9,'Regular',MUTED)
    s=read(HERE/'COPPIA_SINTESI.csv').query("case=='BASE' and window=='INTERO'").set_index(['market','method'])
    rect(40,594,515,25,'#234859')
    txt(48,603,'Paniere',9,'Bold','#FFFFFF')
    for x,label in [(245,'CAGR U44'),(344,'Con la regola'),(445,'MaxDD U44'),(547,'Con la regola')]:
        txt(x,603,label,9,'Bold','#FFFFFF',True)
    for j,(m,label) in enumerate([('USA','USA'),('EU','Europa'),('TR','Trade Republic')]):
        y=571-26*j
        if m=='TR':rect(40,y-7,515,25,PALE)
        txt(48,y,label,10,'Bold')
        for x,method,field in [(245,'U44','cagr'),(344,'COPPIA','cagr'),(445,'U44','maxdd'),(547,'COPPIA','maxdd')]:
            txt(x,y,pct(s.at[(m,method),field]),10,'Bold' if m=='TR' else 'Regular',TEAL if m=='TR' else INK,True)
        line(40,y-8,555,y-8)
    txt(40,477,'Trade Republic da luglio',15,'Serif')
    txt(40,459,'Capitale all’apertura del 1º luglio 2026 posto uguale a 100. Ordini ETF ricostruiti.',9,'Regular',MUTED)
    daily=read(HERE/'COPPIA_TR_VERIFICA_ETF.csv',parse_dates=['date']).set_index('date')
    xs=lambda d:72+388*(d-daily.index[0]).days/(daily.index[-1]-daily.index[0]).days
    ys=lambda v:284+(v-81)*4.5
    for v in [85,90,95,100,105,110]:
        y=ys(v);line(72,y,460,y);txt(64,y-3,str(v),8,'Regular',MUTED,True)
    for d in ['2026-07-01','2026-08-03','2026-09-01','2026-10-01','2026-11-02']:
        date=pd.Timestamp(d);x=xs(date)
        txt(x-7,269,{'07':'lug','08':'ago','09':'set','10':'ott','11':'nov'}[d[5:7]],9,'Regular',MUTED)
    for col,name,color in [('u44','U44',ORANGE),('etf_replay','Con la regola',TEAL)]:
        v=100*daily[col]/daily[col].iloc[0]
        points=[(xs(d),ys(n)) for d,n in v.items()]
        path=c.beginPath();path.moveTo(*points[0])
        for x,y in points[1:]:path.lineTo(x,y)
        c.setStrokeColor(colors.HexColor(color));c.setLineWidth(1.7);c.drawPath(path)
        txt(468,points[-1][1]-3,name,9,'Bold',color)
    txt(40,235,'Perché è intervenuta',14,'Serif')
    txt(40,215,'A fine agosto i due ETF minerari avevano una correlazione di 0,94. A fine settembre',10)
    txt(40,199,'solare ed energia pulita erano a 0,89. La soglia di 0,80 dimezza il capitale alla rotazione.',10)
    txt(40,177,'Dal 1º luglio al 13 novembre il risultato sugli ordini ETF passa da −10,91% a −2,05%.',10,'Bold')
    txt(40,161,'Il calo dal picco del 28 agosto al minimo del 6 novembre passa da −21,92% a −14,16%.',10)
    line(40,142,555,142)
    txt(40,124,'Come interpretare il test',10,'Bold',TEAL)
    for j,st in enumerate(['Lo storico usa il conto netto U44 più una riserva in liquidità, con costi stimati sui trasferimenti.',
        'Su TR da luglio è disponibile anche il riscontro sui singoli ETF. Il periodo recente ha motivato la',
        'regola. Negli 82 mesi completi l’intervallo al 95% del vantaggio di CAGR TR va da −1,70 a +8,51 punti.']):
        txt(40,107-14*j,st,8.5,'Regular',MUTED)
    line(40,51,555,51)
    txt(40,34,'U44  /  Ricerca sulla protezione del capitale',8,'Regular',MUTED);txt(555,34,'Repo Test  ·  U74',8,'Bold',TEAL,True)
    c.save()

if __name__=='__main__':
    render()
