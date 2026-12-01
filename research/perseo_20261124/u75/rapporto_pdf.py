"""Scheda italiana con risultati aggregati e confronto recente a singoli ordini."""
from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

HERE=Path(__file__).resolve().parent
for tag,file in [('Regular','DejaVuSans'),('Bold','DejaVuSans-Bold'),('Serif','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(tag,Path('/usr/share/fonts/truetype/dejavu')/(file+'.ttf')))
c=Canvas(str(HERE/'Rapporto_U75_U44_tre_panieri.pdf'),pagesize=A4,invariant=1)
c.setTitle('U75 · Conferma locale e protezione di U44')
c.setAuthor('Progetto ETF')
INK='#203747';DARK='#184C54';MUTED='#526971';TEAL='#007D6D';LIGHT='#E7F4EF';LINE='#C8D9D9';GREY='#5F7187';OCHRE='#9C4B2D'
def text(x,y,s,size=9,font='Regular',color=INK,right=False):
    c.setFillColor(colors.HexColor(color));c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,y,s)
def rule(x,y,z,w,color=LINE,width=.6):
    c.setLineWidth(width);c.setStrokeColor(colors.HexColor(color));c.line(x,y,z,w)
def rect(x,y,w,h,color):
    c.setFillColor(colors.HexColor(color));c.rect(x,y,w,h,stroke=0,fill=1)
def pct(v):
    return ('−' if v<0 else '')+f'{abs(v)*100:.2f}'.replace('.',',')+'%'
def header(page,tag):
    text(39,803,'PERSEO   /   RICERCA ETF',9,'Bold',TEAL);text(555,803,tag,9,'Regular',MUTED,True)
    rule(39,790,555,790);rule(39,49,555,49)
    text(39,32,'1 dicembre 2026    ·    Test U75',8,'Regular',MUTED);text(555,32,f'{page} / 2',8,'Bold',TEAL,True)
s=pd.read_csv(HERE/'SINTESI.csv').query("case=='BASE' and window=='INTERO'").set_index(['market','method'])
r=pd.read_csv(HERE/'TR_RISCONTRO.csv').set_index('method')
def first():
    header(1,'U44 e le due protezioni')
    text(39,752,'Quando proteggere la coppia di ETF',24,'Serif')
    text(39,722,'La conferma locale recupera i rialzi persi negli USA',13,'Bold',TEAL)
    text(39,698,'Su TR la perdita recente passa dal 10,91% allo 0,62%. Negli USA la regola lascia',10)
    text(39,682,'tutte le posizioni di U44 a piena esposizione. In Europa il CAGR scende di 0,20 punti.',10)
    text(39,652,'Periodo completo sui tre panieri',15,'Serif')
    text(39,633,'2 gennaio 2020 – 13 novembre 2026. CAGR annuo e massima perdita da un picco giornaliero.',8.8,'Regular',MUTED)
    rect(39,597,516,23,DARK)
    for x,label in [(47,'Paniere'),(235,'CAGR U44'),(329,'CAGR U75'),(445,'MaxDD U44'),(548,'MaxDD U75')]:
        text(x,605,label,9,'Bold','#FFFFFF',x!=47)
    for j,(m,name) in enumerate([('USA','USA'),('EU','Europa'),('TR','Trade Republic')]):
        y=576-j*25
        if m=='TR':rect(39,y-8,516,23,LIGHT)
        text(47,y,name,9.5,'Bold')
        for x,meth,f in [(235,'U44','cagr'),(329,'CONFERMA','cagr'),(445,'U44','maxdd'),(548,'CONFERMA','maxdd')]:
            text(x,y,pct(s.at[(m,meth),f]),10,'Bold' if m=='TR' else 'Regular',TEAL if m=='TR' else INK,True)
        rule(39,y-8,555,y-8)
    text(39,486,'Trade Republic dal 1º luglio al 13 novembre 2026',15,'Serif')
    text(39,466,'Simulazione con ordini ETF, prezzi Xetra, stop e costi per ordine. Capitale iniziale ribasato a 100.',8.5,'Regular',MUTED)
    a=pd.read_csv(HERE/'TR_PATRIMONIO.csv.gz',parse_dates=['date']).pivot(index='date',columns='method',values='nav')
    a=100*a/a.iloc[0]
    x=lambda day:74+382*(day-a.index[0]).days/(a.index[-1]-a.index[0]).days
    y=lambda v:281+(v-82)*4.7
    for v in [85,90,95,100,105,110]:
        rule(74,y(v),456,y(v));text(65,y(v)-3,str(v),8,'Regular',MUTED,True)
    for date,label in [('2026-07-01','lug'),('2026-08-03','ago'),('2026-09-01','set'),('2026-10-01','ott'),('2026-11-02','nov')]:
        text(x(pd.Timestamp(date))-5,267,label,8,'Regular',MUTED)
    for m,name,color in [('U44','U44',OCHRE),('U74','U74 liquidità',GREY),('CONFERMA','U75 conferma',TEAL)]:
        path=c.beginPath()
        for i,(day,v) in enumerate(a[m].items()):
            (path.moveTo if i==0 else path.lineTo)(x(day),y(v))
        c.setStrokeColor(colors.HexColor(color));c.setLineWidth(1.7 if m=='CONFERMA' else 1.15);c.drawPath(path)
        offset=5 if m=='CONFERMA' else -5 if m=='U74' else 0
        text(464,y(a[m].iloc[-1])+offset-2,name,8.5,'Bold',color)
    text(39,229,'Come decide U75',14,'Serif')
    for j,st in enumerate(['Alla rotazione mensile si controlla se i due ETF di U44 hanno correlazione almeno 0,80',
           'nelle ultime 63 sedute. Se entrambi trovano conferma fra i primi dieci del paniere locale,',
           'il capitale resta interamente su U44. Altrimenti, con coppia molto correlata, metà va',
           'all’ETF S&P 500 se è sopra la media a dieci mesi, oppure in liquidità.']):
        text(39,207-j*15,st,9.5)
    rule(39,142,555,142)
    text(39,122,'Perché resta un candidato',10,'Bold',TEAL)
    for j,st in enumerate(['La regola è nata dopo le prime cinque prove. Su TR la conferma locale cambia solo due',
          'decisioni rispetto alla riserva in ETF ampio. USA ed Europa conservano il MaxDD di U44.',
          'La verifica completa usa i conti aggregati. Il riscontro per singolo ETF copre il tratto recente di TR.']):
        text(39,104-j*14,st,8.4,'Regular',MUTED)
    c.showPage()
def second():
    header(2,'I confronti e le prove di robustezza')
    text(39,753,'Sei strade a confronto',24,'Serif')
    text(39,726,'Le prime cinque prove sono state fissate prima del calcolo. La sesta è esplorativa.',10)
    text(39,702,'CAGR dal 2020 e rendimento cumulato TR dal luglio 2026 sugli ordini ETF.',9,'Regular',MUTED)
    rect(39,666,516,24,DARK)
    for x,label in [(47,'Metodo'),(294,'USA'),(374,'Europa'),(448,'TR'),(548,'TR recente')]:
        text(x,674,label,9,'Bold','#FFFFFF',x!=47)
    names=[('U44','U44 originale'),('U74','U74 correlazione e liquidità'),('MERCATO','ETF ampio o liquidità'),('FORZA','Forza relativa della coppia'),('VOLATILITA','Volatilità elevata'),
           ('RESIDUI','Correlazione al netto del mercato'),('APPRESO','Modello sugli altri due mercati'),('CONFERMA','U75 con conferma locale')]
    for j,(meth,name) in enumerate(names):
        y=645-j*24
        if meth=='CONFERMA':rect(39,y-8,516,23,LIGHT)
        text(47,y,name,8.5,'Bold' if meth in ['CONFERMA','U44'] else 'Regular')
        for x,m in [(294,'USA'),(374,'EU'),(448,'TR')]:text(x,y,pct(s.at[(m,meth),'cagr']),9,'Regular',INK,True)
        text(548,y,pct(r.at[meth,'total']),9,'Bold',TEAL,True);rule(39,y-8,555,y-8)
    text(39,437,'Due episodi spiegano il compromesso',15,'Serif')
    text(39,413,'Settembre 2025',10,'Bold',TEAL)
    text(39,395,'Entrambe le esposizioni erano sostenute dalla classifica TR. U75 mantiene il +16,17%',9.6)
    text(39,380,'di U44. Il precedente dimezzamento in liquidità chiude il mese al +8,00%.',9.6)
    text(39,354,'Luglio 2020',10,'Bold',TEAL)
    text(39,336,'La conferma locale mantiene l’intero rischio anche in questo caso. Il conto perde il 7,92%,',9.6)
    text(39,321,'contro il 3,67% della variante che trasferisce metà capitale alla riserva diversificata.',9.6)
    rule(39,297,555,297)
    text(39,272,'Quanto è solido il vantaggio su TR?',15,'Serif')
    for j,st in enumerate(['Prima di luglio 2026 il CAGR passa dal 28,71% di U44 al 30,56% di U75. Negli 82 mesi',
        'completi il vantaggio è di 3,72 punti annui. L’intervallo simultaneo descrittivo al 95%',
        'va da −2,82 a +10,27 punti. Nel controllo su due esenzioni TR scelte fra 16 mesi',
        'concentrati, 19 delle 120 combinazioni raggiungono almeno il risultato osservato.']):
        text(39,248-j*15,st,9.4)
    text(39,158,'Letture che hanno motivato le prove',10,'Bold',TEAL)
    for j,(name,url) in enumerate([('Faber · Regola mensile della media a dieci mesi','https://mebfaber.com/2009/02/19/a-quantitative-approach-to-tactical-asset-allocation-updated/'),
        ('Bongaerts, Kang e van Dijk · Conditional Volatility Targeting','https://repub.eur.nl/pub/130215/Bongaerts-Kang-van-Dijk-Conditional-volatility-targeting-2020-FAJ.pdf'),
        ('Blitz, Huij e Martens · Residual Momentum','https://repub.eur.nl/pub/22252/'),
        ('Cederburg et al. · On the Performance of Volatility-Managed Portfolios','https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3357038')]):
        y=138-j*15;text(39,y,name,8.5,'Regular',MUTED)
        c.linkURL(url,(39,y-2,440,y+8),relative=0,thickness=0)
    c.showPage()
first();second();c.save()
