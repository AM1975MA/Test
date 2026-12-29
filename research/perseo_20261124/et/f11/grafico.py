"""F11. Curve di capitale su scala logaritmica al netto degli attriti simulati."""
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
p,L,A,B,U,dest=map(Path,sys.argv[1:7])
df=pd.read_csv(p/'catalogo_TR.csv').query("scenario=='c1'").set_index('regola')
ann=pd.read_csv(p/'anni.csv').query("scenario=='c1' and area=='TR' and anno==2021").set_index('regola')
ink='#102E48';teal='#007A6F';blue='#5D6BB2';slate='#486175';grid='#D4DFE4';gold='#AD5700'
labels=dict(I='S&P 500',J='J · mensile',Q='Q · rientro',L='F11 · selettore',D='D · ribassi',Z='F09',T='T · base')
colors=dict(I=gold,J='#586CA7',Q=teal,L=ink,D='#99365B',Z=slate,T='#684988')
def it(v,n=2):
    return f'{v:,.{n}f}'.replace(',','x').replace('.',',').replace('x','.').replace('-','−')
fig=plt.figure(figsize=(10.8,14.7),facecolor='white')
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
for k,folder in [('I',L),('Z',A),('J',B),('L',U),('Q',U),('T',U),('D',U)]:
    with np.load(folder/'TR_nav.npz') as z:
        if v:assert np.array_equal(d,z['days'])
        v[k]=z['lungo_FULL_c1_'+k];d=pd.DatetimeIndex(z['days'])
        assert min(v[k])>0 and abs(v[k][-1]-df.loc[k,'finale'])<.01 and abs(v[k][d.get_loc('2023-12-01')]-df.loc[k,'pre_dic23'])<.01

txt(.052,.968,'PERSEO    /    ETF      •      F11',12,teal,True)
txt(.95,.968,'TR     /     10.000 € INIZIALI',11,teal,True,'right')
txt(.052,.927,'Quando conviene tornare agli ETF selezionati?',22,ink,True)
txt(.052,.894,'Capitale in euro su scala logaritmica. A distanze verticali uguali corrispondono variazioni percentuali uguali.',11.9,slate)
def legend(keys,y):
    for k,x in zip(keys,[.054,.269,.485,.721]):
        rule(y,x,x+.031,colors[k],3)
        txt(x+.043,y,labels[k],11.7,colors[k],True)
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
    a.axvspan(pd.Timestamp('2022-01-03'),min(pd.Timestamp('2023-12-01'),d[cut-1]),facecolor='#EBF1F4',zorder=-2)
    for k in keys:
        a.plot(d[:cut],v[k][:cut],lw=1.6 if k=='Q' else 1.28,c=colors[k],solid_capstyle='round',ls=(0,(4,2)) if k=='J' else '-')
        a.plot(d[cut-1],v[k][cut-1],marker='o',ms=4,c=colors[k],clip_on=False)
    return a
txt(.052,.850,'01    Prima del balzo di dicembre 2023',15.3,ink,True)
legend('IJDQ',.817)
panel(.604,.19,'IDQJ','2023-12-01',[7500,9000,10000,12000,14000,16000,18000],[6800,18100])
txt(.052,.557,'Nella fascia grigia, da gennaio 2022 a novembre 2023, J guadagna il 3,19%, Q il 5,13% e D il 6,54%.',11.9,slate)
txt(.052,.535,'D chiude novembre in testa, ma partecipa meno ai rialzi successivi. Q supera J di 131 € a fine novembre.',11.9,slate)
txt(.052,.492,'02    Intero periodo fino al 2 novembre 2026',15.3,ink,True)
legend('IJLQ',.459)
panel(.268,.170,'ILJQ','2026-11-02',[7500,10000,15000,20000,30000,50000,75000,100000],[6500,116000])
txt(.052,.219,'Q chiude a 93.949 €. T, con le sole variabili settimanali originarie, chiude a 93.899 €.',12,teal,True)
def row(y,ls,b=False,c=ink,sz=11.6):
    for i,(l,x) in enumerate(zip(ls,[.052,.357,.511,.654,.790,.947])):
        txt(x,y,l,sz,c,b,'left' if i==0 else 'right')
row(.184,['Conto TR','1 dic 2023','Fine 2023','CAGR','Calo max','Saldo finale'],True,slate,11.4)
rule(.171)
for i,k in enumerate('IJDLTQ'):
    r=df.loc[k]
    row(.156-.021*i,[labels[k],it(r.pre_dic23,0)+' €',it(r.fine23,0)+' €',it(r.CAGR)+'%',it(r.MaxDD)+'%',it(r.finale,0)+' €'],k in 'Q',colors[k])
rule(.037)
txt(.052,.019,'Conti simulati alle aperture, scenario c1. Costi inclusi, imposte escluse. CAGR e calo massimo su 82 mesi.',10.6,slate)
fig.savefig(dest,dpi=205,facecolor='white')
