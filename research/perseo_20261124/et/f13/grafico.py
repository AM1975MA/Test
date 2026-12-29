"""F13. Curve di capitale su scala logaritmica al netto degli attriti simulati."""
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
p,pr,L,A,U,W,dest=map(Path,sys.argv[1:8])
df=pd.read_csv(pr/'catalogo_TR.csv').query("scenario=='c1'").set_index('regola')
ink='#102E48';teal='#007A6F';blue='#5D6BB2';slate='#486175';grid='#D4DFE4';gold='#AD5700'
labels=dict(I='S&P 500',F='F12 · F',P='F13 · P',Z='F13 · Z',J='F13 · J',K='F13 · K')
colors=dict(I=gold,F='#4954A2',P='#A63953',Z=teal,J=slate,K='#5F446D')
def it(v,n=2):
    return f'{v:,.{n}f}'.replace(',','x').replace('.',',').replace('x','.').replace('-','−')
fig=plt.figure(figsize=(10.8,15.2),facecolor='white')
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
for k,folder in [('I',L),('F',A),('P',U),('Z',W)]:
    with np.load(folder/'TR_nav.npz') as z:
        if v:assert np.array_equal(d,z['days'])
        v[k]=z['lungo_FULL_c1_'+k];d=pd.DatetimeIndex(z['days'])
        assert min(v[k])>0 and abs(v[k][-1]-df.loc[k,'finale'])<.01 and abs(v[k][d.get_loc('2023-12-01')]-df.loc[k,'pre_dic23'])<.01

mo=np.flatnonzero(~d.to_period('M').duplicated())
rm=pd.read_csv(p/'sintesi_mesi.csv').query("area=='TR'")
txt(.052,.968,'PERSEO    /    ETF      •      F13',12,teal,True)
txt(.95,.968,'TR     /     10.000 € INIZIALI',11,teal,True,'right')
txt(.052,.929,'Il vantaggio di Z si concentra nel 2021',22,ink,True)
txt(.052,.897,'Scala logaritmica in euro. La fascia grigia copre gennaio 2022 – novembre 2023.',12,slate)
def legend(keys,y):
    for k,x in zip(keys,[.054,.31,.54,.78]):
        rule(y,x,x+.031,colors[k],3)
        txt(x+.043,y,labels[k],11.7,colors[k],True)
def panel(y,h,keys,end,ticks,ylim,early=False):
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
        if early:
            xx=d[mo[:48]]
            vals=np.r_[10000,10000*np.cumprod(1+np.where(rm.forte[:47].values,0.,rm[k][:47].values)/100)]
            assert abs(vals[-1]-10000*(1+df.loc[k,'ord47']/100))<.01
        else:xx=d[:cut];vals=v[k][:cut]
        a.plot(xx,vals,lw=2.1 if k=='Z' else 1.4,c=colors[k],solid_capstyle='round',ls=(0,(4,2)) if k=='F' else '-')
        a.plot(xx[-1],vals[-1],marker='o',ms=4,c=colors[k],clip_on=False)
    return a
txt(.052,.854,'01    Contributo dei 44 mesi ordinari fino a novembre 2023',15.0,ink,True)
legend('IFPZ',.820)
panel(.61,.19,'IPFZ','2023-12-01',[8000,9000,10000,11000,12000,13000],[7700,13600],True)
txt(.052,.567,'A posteriori azzeriamo per tutti i rendimenti di giugno e novembre 2020 e luglio 2022. Valori mensili.',11.4,slate)
txt(.052,.544,'Z arriva a 10.608 €, F a 10.325 € e P a 10.156 €. L’indice arriva a 12.013 € sulle stesse date.',11.5,teal,True)
txt(.052,.503,'02    Capitale simulato, inclusi i 13 mesi eccezionali di EJ',15,ink,True)
legend('IFPZ',.471)
panel(.288,.16,'IZPF','2026-11-02',[7500,10000,15000,20000,30000,50000,75000,100000],[6500,116000])
txt(.052,.241,'Z e F tornano stabilmente sopra il livello del 21 aprile 2022 il 4 dicembre 2023, dopo 592 giorni.',11.5,slate)
def row(y,ls,b=False,c=ink,sz=11.6):
    for i,(l,x) in enumerate(zip(ls,[.052,.327,.487,.646,.78,.947])):
        txt(x,y,l,sz,c,b,'left' if i==0 else 'right')
row(.204,['Conto TR','44 ordinari','1 dic 2023','CAGR','Calo max','Saldo finale'],True,slate,11.4)
rule(.192)
for i,k in enumerate('IFPJKZ'):
    r=df.loc[k]
    row(.176-.021*i,[labels[k],it(r.ord47)+'%',it(r.pre_dic23,0)+' €',it(r.CAGR)+'%',it(r.MaxDD)+'%',it(r.finale,0)+' €'],k=='Z',colors[k])
rule(.055)
txt(.052,.038,'P è la prova principale. J, K e Z sono esplorative. EJ definisce i mesi eccezionali con un rendimento almeno del 10%.',10.4,slate)
txt(.052,.018,'Scenario c1 dal 2 gennaio 2020 al 2 novembre 2026. Costi inclusi, imposte escluse. CAGR e calo massimo su 82 mesi.',10.4,slate)
fig.savefig(dest,dpi=205,facecolor='white')
