"""F10. Curve di capitale su scala logaritmica al netto degli attriti simulati."""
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
p,L,A,B,dest=map(Path,sys.argv[1:6])
df=pd.read_csv(p/'catalogo_TR.csv').query("scenario=='c1'").set_index('regola')
ann=pd.read_csv(p/'anni.csv').query("scenario=='c1' and area=='TR' and anno==2021").set_index('regola')
ink='#102E48';teal='#007A6F';blue='#5D6BB2';slate='#486175';grid='#D4DFE4';gold='#AD5700'
labels={'H':'EJ originale','I':'S&P 500','Z':'F09','J':'J · mensile','G':'G · graduale','F':'F10 principale'}
colors=dict(H=ink,I=gold,Z=blue,J=teal,G='#923C6F',F=ink)
def it(v,n=2):
    return f'{v:,.{n}f}'.replace(',','x').replace('.',',').replace('x','.').replace('-','−')
fig=plt.figure(figsize=(10.6,14.4),facecolor='white')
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
for k,folder in [('H',L),('I',L),('Z',A),('J',B),('G',B),('F',B)]:
    with np.load(folder/'TR_nav.npz') as z:
        if v:assert np.array_equal(d,z['days'])
        v[k]=z['lungo_FULL_c1_'+k];d=pd.DatetimeIndex(z['days'])
        assert min(v[k])>0 and abs(v[k][-1]-df.loc[k,'finale'])<.01 and abs(v[k][d.get_loc('2023-12-01')]-df.loc[k,'pre_dic23'])<.01
txt(.052,.967,'PERSEO    /    ETF      •      F10',12,teal,True)
txt(.95,.967,'TR     /     10.000 € INIZIALI',11,teal,True,'right')
txt(.052,.926,'Più capitale nei primi anni, stessa lunga pausa',22,ink,True)
txt(.052,.893,'Scala logaritmica in euro. La stessa distanza verticale indica la stessa variazione percentuale.',12.2,slate)
for k,x in zip(['H','I','Z','J','G'],[.052,.247,.433,.565,.774]):
    rule(.856,x,x+.034,colors[k],3)
    txt(x+.045,.856,labels[k],11.8,colors[k],True)
def panel(y,h,keys,end,ticks,ylim):
    a=fig.add_axes([.138,y,.805,h])
    axstyle(a)
    cut=d.get_loc(end)+1
    a.set_yscale('log')
    a.set_yticks(ticks);a.yaxis.set_major_formatter(FuncFormatter(lambda u,pos:it(u,0)))
    a.yaxis.set_minor_locator(NullLocator())
    a.set_ylim(*ylim);a.set_xlim(d[0],d[cut-1])
    years=range(2020,d[cut-1].year+1)
    a.set_xticks([max(pd.Timestamp(j,1,1),d[0]) for j in years])
    a.xaxis.set_major_formatter(DateFormatter('%Y'))
    a.grid(axis='x',color=grid,linewidth=.5,alpha=.72)
    a.axhline(10000,color=slate,ls=(0,(3,4)),lw=.95)
    a.axvspan(pd.Timestamp('2022-04-21'),min(pd.Timestamp('2023-12-14'),d[cut-1]),facecolor='#EDF2F5',zorder=-2)
    for k in keys:
        a.plot(d[:cut],v[k][:cut],lw={'H':1.32,'I':1.35,'Z':1.27,'J':1.67,'G':1.53}[k],c=colors[k],solid_capstyle='round')
        a.plot(d[cut-1],v[k][cut-1],marker='o',ms=4,c=colors[k],clip_on=False)
    return a
txt(.052,.813,'01    Prima del balzo di dicembre 2023',15,ink,True)
txt(.052,.785,'Al 1° dicembre J vale 15.278 €, contro 14.528 € di F09 e 14.509 € del riferimento passivo.',12,slate)
a=panel(.568,.195,'HZIJ','2023-12-01',[7500,9000,10000,12000,14000,16000,18000],[6800,18100])
txt(.052,.518,'La fascia grigia inizia il 21 aprile 2022. J torna sopra il proprio massimo di quel giorno per 21 sedute',11.4,slate)
txt(.052,.498,'consecutive solo a partire dal 14 dicembre 2023. F09 ci riesce dieci giorni prima.',11.4,slate)
txt(.052,.458,'02    Intero periodo fino al 2 novembre 2026',15,ink,True)
txt(.052,.431,'Con il rientro graduale G il capitale finale sale a 90.218 €. Il vantaggio su J arriva dopo il 2023.',12,slate)
a=panel(.237,.17,'HIJG','2026-11-02',[7500,10000,15000,20000,30000,50000,75000,100000],[6500,111000])
def row(y,ls,b=False,c=ink,sz=11.6):
    for i,(l,x) in enumerate(zip(ls,[.052,.352,.515,.661,.794,.947])):
        txt(x,y,l,sz,c,b,'left' if i==0 else 'right')
row(.184,['Conto TR','2021','1 dic 2023','Fine 2023','CAGR','Calo max'],True,slate,11.4)
rule(.171)
for i,k in enumerate('IHZFJG'):
    r=df.loc[k]
    row(.156-.021*i,[labels[k],it(ann.loc[k,'rendimento'])+'%',it(r.pre_dic23,0)+' €',it(r.fine23,0)+' €',it(r.CAGR)+'%',it(r.MaxDD)+'%'],k in 'JG',colors[k])
rule(.037)
txt(.052,.019,'Conti simulati alle aperture, scenario c1. Costi inclusi, imposte escluse. CAGR e calo massimo su 82 mesi.',10.6,slate)
fig.savefig(dest,dpi=205,facecolor='white')
