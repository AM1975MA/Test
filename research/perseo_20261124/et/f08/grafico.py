"""Dal fascicolo F08. Argomenti directory risultati, PNG."""
import sys
from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.font_manager import fontManager
from matplotlib.ticker import FuncFormatter
for font in Path('/usr/share/fonts/truetype/artifacts/lato/').glob('*.ttf'):fontManager.addfont(str(font))
plt.rcParams.update({'font.family':['Lato','DejaVu Sans'],'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.unicode_minus':False,'font.size':12})
p=Path(sys.argv[1])
s=pd.read_csv(p/'saldi_TR.csv').set_index('regola')
d=pd.read_csv(p/'episodi_TR.csv')
df=pd.read_csv(p/'cataloghi_TR.csv').query("scenario=='c1' and periodo=='lungo'").set_index('regola')
ink='#132F48';teal='#007765';red='#B13D27';slate='#566C7D';grid='#D7E1E5';ochre='#AB6B10'
fig=plt.figure(figsize=(10.5,13.4),facecolor='white')
def txt(x,y,s,size=13,c=ink,b=False,align='left'):
    fig.text(x,y,s,color=c,fontsize=size,weight='bold' if b else 'normal',ha=align,va='center')
def line(x1,x2,y,c=grid,w=1):
    fig.add_artist(Line2D([x1,x2],[y,y],color=c,linewidth=w,transform=fig.transFigure,solid_capstyle='round'))
def eur(n):return f'{n:,.0f}'.replace(',','.')+' €'
def pct(n):return (f'{n:.2f}%').replace('.',',').replace('-','−')
def setup(g):
    g.set_axisbelow(True);g.grid(axis='y',color=grid,linewidth=.8)
    g.tick_params(length=0,pad=7,colors=slate,labelsize=11)
txt(.052,.965,'PERSEO    /    ETF     •     F08                                   TR    /    82 MESI SIMULATI',12,teal,True)
txt(.052,.922,'Quando il modello cambia idea troppo in fretta',23,ink,True)
txt(.052,.887,'Due scelte spiegano il 73% dello svantaggio medio sui primi due ETF.',15,slate)
txt(.052,.839,'01    Cosa perde o guadagna la graduatoria adattiva',16.5,ink,True)
txt(.052,.812,'Differenza con Ridge a memoria lunga sul rendimento lordo a 21 sedute, in punti percentuali.',12.2,slate)
a=fig.add_axes([.117,.616,.829,.164]);setup(a)
dates=pd.to_datetime(d.stima);dx=d.delta.to_numpy()
a.bar(dates,dx,width=22,color=np.where(dx<0,red,teal),zorder=3)
a.axhline(0,color=ink,lw=.9)
a.set_ylim(-51,16);a.set_yticks([-40,-20,0,10])
a.set_xticks(pd.date_range('2021-01-01','2026-01-01',freq='YS'),list(range(2021,2027)))
a.set_xlim(pd.Timestamp('2020-12-01'),pd.Timestamp('2026-11-01'))
for j,lab in [('2024-11','Nov 2024'),('2026-04','Apr 2026')]:
    b=d[d.mese==j].iloc[0]
    a.annotate(lab+'\n'+f'{b.delta:.2f}'.replace('.',',').replace('-','−')+' p.p.',xy=(pd.Timestamp(b.stima),b.delta),xytext=(-8,2),textcoords='offset points',ha='right',va='bottom',color=red,fontsize=11.6,weight='bold')
txt(.052,.559,'02    Come cambia il capitale se si affidano al modello i primi due ETF',15.8,ink,True)
txt(.052,.532,'Conti da 10.000 € con le stesse regole di esecuzione. Valori alle aperture di fine periodo.',12.1,slate)
for x,k,c in [(.06,'Perseo EJ',ink),(.322,'Ridge a memoria lunga',teal),(.675,'Adattiva',red)]:
    line(x,x+.038,.5,c,3);txt(x+.049,.5,k,12.4,c,True)
a=fig.add_axes([.12,.299,.726,.17]);setup(a)
t=pd.to_datetime(['2020-01-02']+list(s.columns))
a.set_xlim(t[0],t[-1])
a.set_ylim(0,100000);a.set_yticks([10000,30000,50000,70000,90000]);a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:eur(x).replace(' €','')))
a.set_xticks(t[np.arange(0,73,12)],list(range(2020,2027)))
for k,c in [('H',ink),('R',teal),('A',red)]:
    y=np.r_[10000,s.loc[k].values]
    assert max(y)<100000
    a.plot(t,y,color=c,lw=2.2)
    a.plot(t[-1],y[-1],'o',ms=5,mec='white',mew=.7,color=c,clip_on=False)
    a.annotate(eur(y[-1]),(t[-1],y[-1]),xytext=(8,0),textcoords='offset points',ha='left',va='center',color=c,fontsize=12,weight='bold',annotation_clip=False)
line(.052,.949,.252,grid,1.3)
xx=[.052,.518,.674,.806,.948]
for x,name in zip(xx,['Alternativa per Perseo','2020–22','Dal 2024','CAGR','Calo max']):
    txt(x,.231,name,11.9,slate,True,'left' if x<.2 else 'right')
for r,(k,name,c) in enumerate([('H','EJ originale',ink),('HA','Scelta adattiva del peso minore',red),('L','Quota di mercato L',teal),('V','Quota L con filtro appreso V',ochre)]):
    x=df.loc[k];ss=.201-r*.027
    for i,v in zip(xx,[name,pct(x.inizio),pct(x.dal2024),pct(x.CAGR),pct(x.MaxDD)]):
        txt(i,ss,v,12,c,i<.2,'left' if i<.2 else 'right')
line(.052,.949,.1,grid,1.2)
txt(.052,.078,'Il filtro V cambia solo 3 decisioni di L. Il calo massimo peggiora di 1,09 punti.',12.4,ink,True)
txt(.052,.054,'In alto, 62 confronti completi. In basso, rendimenti annui composti e calo massimo sull’intero periodo.',10.9,slate)
txt(.052,.033,'Gennaio 2020–ottobre 2026. Scenario centrale, costi simulati inclusi, imposte escluse. Storico già esaminato.',10.9,slate)
fig.savefig(sys.argv[2],dpi=170)
