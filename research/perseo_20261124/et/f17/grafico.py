"""F17. Curve di capitale su scala logaritmica al netto degli attriti simulati."""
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
from matplotlib.dates import DateFormatter,YearLocator
from matplotlib.ticker import NullLocator
p,L,Z,A,B,dest=map(Path,sys.argv[1:7])
df=pd.read_csv(p/'sintesi_completa.csv').query("area=='TR' and scenario=='c1' and ((blocco=='principale' and regola in ['I','Z','P','B','R']) or (blocco=='tranche' and regola=='g'))").set_index('regola')
ink='#102E48';teal='#007A6F';blue='#5D6BB2';slate='#486175';grid='#D4DFE4';gold='#AD5700'
labels=dict(I='Indice I',P='P · principale',Z='Z · riferimento',R='R · rinvio',g='g · selettiva',B='B · netto')
colors=dict(I=slate,P='#AC3F53',Z=ink,R=gold,g=teal,B=blue)
def it(v,n=2):
    return f'{v:,.{n}f}'.replace(',','x').replace('.',',').replace('x','.').replace('-','−')
fig=plt.figure(figsize=(10.8,18.3),facecolor='white')
def txt(x,y,s,size=12,c=ink,b=False,ha='left'):
    fig.text(x,y,s,ha=ha,va='center',color=c,fontsize=size,weight='bold' if b else 'normal')
def rule(y,x=.052,r=.95,c=grid,l=1):
    fig.add_artist(Line2D([x,r],[y,y],color=c,linewidth=l,solid_capstyle='round',transform=fig.transFigure))
def axstyle(ax):
    ax.grid(axis='y',color=grid,linewidth=.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis='both',labelcolor=slate,length=0,labelsize=11,pad=7)
    ax.margins(x=0)

v={}
for k,folder in [('I',L),('Z',Z),('P',A),('R',A),('g',B),('B',A)]:
    with np.load(folder/'TR_nav.npz') as z:
        if v:assert np.array_equal(d,z['days'])
        v[k]=z['lungo_FULL_c1_'+k];d=pd.DatetimeIndex(z['days'])
        assert min(v[k])>0 and abs(v[k][-1]-df.loc[k,'finale'])<.01
mo=np.flatnonzero(~d.to_period('M').duplicated())
rm=pd.read_csv(p/'risultati/mensili.csv').query("area=='TR'").reset_index(drop=True)
rm['g']=pd.read_csv(p/'tranche/risultati/mensili.csv').query("area=='TR'").g.to_numpy()

txt(.052,.969,'PERSEO    /    ETF      •      F17',12,teal,True)
txt(.95,.969,'TR     /     10.000 € SIMULATI',11,teal,True,'right')
txt(.052,.936,'Piccoli acquisti, un risparmio misurabile',21.6,ink,True)
txt(.052,.911,'Nei 22 mesi ordinari g evita 21 eseguiti e risparmia 24,15 €. Il rendimento migliora di 0,08 punti.',11.7,slate)
def legend(keys,y):
    for k,x in zip(keys,[.054,.30,.54,.78]):
        rule(y,x,x+.031,colors[k],3)
        txt(x+.043,y,labels[k],11.7,colors[k],True)
def panel(y,h,keys,ticks,ylim,early=False):
    a=fig.add_axes([.138,y,.805,h])
    axstyle(a)
    a.set_yscale('log')
    a.set_yticks(ticks);a.yaxis.set_major_formatter(FuncFormatter(lambda u,pos:it(u,0)))
    a.yaxis.set_minor_locator(NullLocator())
    a.set_ylim(*ylim);a.set_xlim((d[mo[24]],d[mo[47]]) if early else (d[0],d[-1]))
    if early:
        a.set_xticks(d[mo[[24,28,32,36,40,44,47]]],['gen 22','mag 22','set 22','gen 23','mag 23','set 23','dic 23'])
        a.axvspan(d[mo[30]],d[mo[31]],facecolor='#EBF1F4',zorder=-2)
    else:
        a.set_xticks([max(pd.Timestamp(j,1,1),d[0]) for j in range(2020,2027)])
        a.xaxis.set_major_formatter(DateFormatter('%Y'))
        a.axvspan(d[mo[24]],d[mo[47]],facecolor='#EBF1F4',zorder=-2)
    a.grid(axis='x',color=grid,linewidth=.5,alpha=.72)
    a.axhline(10000,color=slate,ls=(0,(3,4)),lw=.95)
    for k in keys:
        if early:
            xx=d[mo[24:48]]
            vals=np.r_[10000,10000*np.cumprod(1+np.where(rm.forte[24:47].values,0.,rm[k][24:47].values)/100)]
            assert abs(vals[-1]-10000*(1+df.loc[k,'ord22']/100))<.01
        else:xx=d;vals=v[k]
        a.plot(xx,vals,lw=2.2 if k=='Z' else (1.85 if early else 1.4),c=colors[k],solid_capstyle='round',ls=(0,(4,3)) if k=='P' else ('-' if k!='g' else (0,(3,1.8))))
        a.plot(xx[-1],vals[-1],marker='o',ms=4,c=colors[k],clip_on=False)
txt(.052,.872,'01    Capitale giornaliero, scala logaritmica',15,ink,True)
legend('ZPgI',.846)
assert max(v[k].max() for k in 'IZPg') < 134000 and min(v[k].min() for k in 'IZPg') > 6500
panel(.679,.150,'IZPg',[7500,10000,15000,20000,30000,50000,75000,100000],[6500,134000])
txt(.052,.647,'Base 10.000 €. La fascia evidenzia gennaio 2022 – novembre 2023. Le curve di Z, P e g quasi coincidono.',11.1,slate)
txt(.052,.606,'02    Quanto cambia il rendimento dei 22 mesi rispetto a Z',14.7,ink,True)
legend('ZPRg',.58)
a=fig.add_axes([.138,.444,.805,.118]);axstyle(a)
a.set_xlim(0,23);a.axvspan(6,7,facecolor='#EBF1F4',zorder=-2)
a.set_xticks([0,4,8,12,16,20,23],['gen 22','mag 22','set 22','gen 23','mag 23','set 23','dic 23'])
a.set_yticks([-.8,-.4,0,.4,.8]);a.yaxis.set_major_formatter(FuncFormatter(lambda u,pos:it(u,1)))
a.set_ylim(-1.0,1.0);a.grid(axis='x',color=grid,linewidth=.5)
def cumul(k):
    return 100*np.r_[1.,np.cumprod(1+np.where(rm.forte[24:47].values,0.,rm[k][24:47].values)/100)]
for k in 'ZPRg':
    yy=cumul(k)-cumul('Z')
    assert abs(yy[-1]-(df.loc[k,'ord22']-df.loc['Z','ord22']))<1e-5
    print(k,yy.min(),yy.max())
    a.plot(np.arange(24),yy,c=colors[k],lw=1 if k=='Z' else 2.2,ls='--' if k=='Z' else '-')
    if k!='Z':
        a.scatter(23,yy[-1],s=22,color=colors[k],clip_on=False)
        a.text(22.8,yy[-1]+(.113 if k=='R' else -.125),('+' if yy[-1]>0 else '')+it(yy[-1]),ha='right',va='center',color=colors[k],weight='bold',fontsize=10.4)
txt(.052,.412,'Scarto cumulato in punti percentuali, scala lineare. Luglio 2022, eccezionale, è escluso da tutte le curve.',11.1,slate)
txt(.052,.389,'Senza aprile 2023 il vantaggio di g passa da +0,08 a −0,03 punti. Con due sedute di ritardo vale −0,02.',11.2,teal,True)
txt(.052,.352,'03    In quanti dei 90 panieri funziona g?',15,ink,True)
txt(.052,.328,'Confronto con Z nella stessa composizione. Le 30 metà per area condividono titoli e date.',11.3,slate)
from matplotlib.patches import Rectangle
r=df.loc['g']
for i,(l,val) in enumerate([('Costi inferiori nei due periodi',r.tagli90),('Rendimento ordinario migliore',r.ord22_migliore90),('Fattore dei rialzi mantenuto',r.forti_salvi90),('Tutti i dieci criteri superati',r.all90)]):
    y=.301-.026*i
    txt(.052,y,l,11.3,ink)
    for width,c in [(.454,'#EAF0F2'),(.454*val/90,teal if i<2 else blue)]:
        fig.add_artist(Rectangle((.412,y-.0053),width,.0106,color=c,transform=fig.transFigure))
    txt(.947,y,str(int(val))+' / 90',11.4,ink,True,'right')
txt(.052,.196,'I costi sono rapportati al capitale di inizio mese. I confronti usano i mesi ordinari di ciascun paniere.',10.7,slate)
def row(y,ls,b=False,c=ink,sz=11.4):
    for i,(l,x) in enumerate(zip(ls,[.052,.32,.467,.617,.786,.947])):
        txt(x,y,l,sz,c,b,'left' if i==0 else 'right')
row(.168,['TR · 1 seduta','22 ordinari','Costi 22','44 ordinari','13 forti / Z','CAGR'],True,slate,11.4)
rule(.158)
for i,k in enumerate('ZPRg'):
    r=df.loc[k]
    row(.141-.021*i,[labels[k],it(r.ord22)+'%',it(r.valuta22,0)+' €',it(r.ord47)+'%',it(r.rapporto_Z)+'%',it(r.CAGR)+'%'],k in 'Zg',colors[k])
rule(.062)
txt(.052,.047,'I 44 mesi ordinari iniziano a gennaio 2020. I 13 forti si misurano sul nucleo H con soglia +10%.',10.7,slate)
txt(.052,.031,'g è esplorativa. Dal 2 gennaio 2020 al 2 novembre 2026, costi simulati inclusi, imposte escluse.',10.7,slate)
fig.savefig(dest,dpi=205,facecolor='white')
