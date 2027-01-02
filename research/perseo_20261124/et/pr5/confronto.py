"""Rilettura PR5, dalla radice del pacchetto di replica, con reportlab e font Lato."""
import sys,os
from pathlib import Path
import pandas as pd,numpy as np
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
fonts=Path(os.environ.get('LATO','/usr/share/fonts/truetype/artifacts/lato'))
for k,f in [('R','Lato_400Regular'),('B','Lato_700Bold')]:fm.registerFont(TTFont(k,str(fonts/(f+'.ttf'))))
a=pd.read_csv('pr5/out/senza_tetto_TR.csv').query("area=='TR' and gruppo=='FULL'").set_index(['sc','mod'])
b=pd.read_csv('priv5/parti_N.csv').query("area=='TR'")
M=['G6B','RQK']
for sc in ['n1','n2']:
    p=b[b.sc==sc].pivot(index='gruppo',columns='mod',values='saldo')
    assert p.shape==(30,9) and not p.isna().any().any()
    for g in ['FULL']+list(p.index):
        with np.load('priv5/TR_'+g+'_N.npz') as f:
            for m in M:
                y=f[sc+m]
                r=a.loc[sc,m].saldo if g=='FULL' else p.loc[g,m]
                assert abs(y[-1]-r)<.00001
                assert abs(10000*np.exp(f[sc+m+'r'].sum())-r)<.00001
    print(sc,p[M].mean().to_dict())
avg=p.mean();wins=(p.RQK>p.G6B).sum()
g,r=[a.loc['n2',m] for m in M]
assert wins==16 and round(r.saldo-g.saldo)==4470 and round(avg.RQK-avg.G6B)==101
c=Canvas(sys.argv[1],pagesize=(595,842),invariant=True);c.setTitle('Perseo ETF | Il confronto fisso con G6B');c.setAuthor('Perseo ETF')
ink='#102F3D';mid='#46616D';blue='#185383';green='#006854';red='#A33621';line='#C7D6D9';pale='#E9F5F1'
def box(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,842-y-h,w,h,fill=1,stroke=0)
def t(x,y,s,size=11,font='R',col=ink,right=False):
    c.setFont(font,size);c.setFillColor(HexColor(col))
    n=fm.stringWidth(s,font,size)
    assert (x-n if right else x)>=0 and (x if right else x+n)<=577,(x,y,s,n)
    (c.drawRightString if right else c.drawString)(x,842-y,s)
def eur(v):return f'{v:,.0f} €'.replace(',','.')
def pct(v,s='%'):return f'{v:+.2f}'.replace('.',',')+s
box(0,0,595,6,green)
t(36,34,'PERSEO ETF     /     PR5     /     CONFRONTO FISSO',10,'B',green)
t(559,34,'2 GENNAIO 2027',10,'B',mid,True)
t(36,76,'RQK migliora G6B?',30,'B')
t(36,104,'Sul paniere TR completo guadagna 4.470 € in più, ma perde mezzo punto',14,'B')
t(36,123,'nei 47 mesi ordinari. Il vantaggio resta da confermare.',14,'B')
box(36,144,523,53,'#EEF3F6')
t(48,165,'Stesse condizioni per entrambe le strategie',12,'B')
t(48,184,'10.000 € iniziali   /   2 sedute di ritardo   /   costi base   /   nessun tetto ai volumi',11)
t(36,227,'01    Paniere TR completo',17,'B')
box(36,241,523,29,ink)
for x,u in [(47,'Misura'),(288,'G6B'),(402,'RQK'),(547,'Scarto RQK')]:t(x,260,u,11,'B','#FFFFFF',x>50)
for i,(k,lbl) in enumerate([('r22','22 mesi difficili'),('r47','47 mesi ordinari'),('r13','13 mesi eccezionali'),('saldo','Capitale finale')]):
    h=270+34*i
    box(36,h,523,34,pale if i==3 else '#F4F7F9' if i==1 else '#FFFFFF')
    t(47,h+22,lbl,12,'B' if i==3 else 'R')
    for x,z in [(288,g),(402,r)]:t(x,h+22,eur(z[k]) if i==3 else pct(z[k]),12,'B' if i==3 else 'R',ink,True)
    d=r[k]-g[k]
    t(547,h+22,'+'+eur(d) if i==3 else pct(d,' punti'),12,'B',red if d<0 else green,True)
t(36,423,'Rendimenti composti per gruppo. Scarti calcolati prima degli arrotondamenti.',10,'R',mid)
t(36,457,'02    Il vantaggio si ripete sui 30 sottopanieri?',17,'B')
t(36,480,'Differenza di capitale finale fra RQK e G6B',11,'B',mid)
for y,lbl,val in [(505,'Paniere completo',r.saldo-g.saldo),(537,'Media dei 30',avg.RQK-avg.G6B)]:
    t(36,y,lbl,12,'B');box(164,y-11,299,13,'#EFF3F5');box(164,y-11,299*val/(r.saldo-g.saldo),13,green if y==505 else blue)
    t(556,y,'+'+eur(val),13,'B',ink,True)
t(36,569,'RQK supera G6B in 16 sottopanieri su 30. I saldi medi sono 36.701 € per RQK',12)
t(36,586,'e 36.600 € per G6B. I sottopanieri condividono ETF e date.',12)
t(36,613,'Un solo rinvio, il 4 aprile 2022, spiega circa l’88% del vantaggio sul paniere',12,'B')
t(36,630,'completo. Togliendo quel rinvio, il margine scende a circa 538 €.',12,'B')
box(36,656,523,95,'#F8F3E9')
t(49,679,'Da dove venivano i 114.000 €?',14,'B')
t(49,700,'Con una sola seduta di ritardo G6B raggiungeva 114.529 € con il vecchio tetto',11.5)
t(49,716,'al 10% e 113.840 € senza tetto. A due sedute senza tetto arriva a 87.692 €.',11.5)
t(49,732,'Il ritardo è una scelta della simulazione. TR non impone questa attesa per vendere.',11.5)
box(36,771,523,1,line)
t(36,791,'Simulazione storica dal 2 gennaio 2020 all’apertura del 2 novembre 2026, prima delle imposte.',10,'R',mid)
t(36,806,'Costi simulati di 1 € più 0,15% per eseguito e 0,10% aggiuntivo sulle uscite protette.',10,'R',mid)
t(36,821,'Fonti del progetto   /   PR3 e PR4, conti TR   /   PR5, conti completi e 30 metà del catalogo TR.',9,'R',mid)
c.showPage();c.save()
