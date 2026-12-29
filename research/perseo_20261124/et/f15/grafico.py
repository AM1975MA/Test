"""F15. Curve di capitale su scala logaritmica al netto degli attriti simulati."""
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
p,att,L,Z,A,B,dest=map(Path,sys.argv[1:8])
df=pd.read_csv(p/'confronto.csv').query("area=='TR' and scenario=='c1'").set_index('regola')
ink='#102E48';teal='#007A6F';blue='#5D6BB2';slate='#486175';grid='#D4DFE4';gold='#AD5700'
labels=dict(I='S&P 500',P='F15 · P',Z='Z e F15 P',h='F15 · h',D='F15 · D',p='F15 · p')
colors=dict(I=slate,P=teal,Z=teal,h=gold,D='#A63953',p='#4954A2')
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
for k,folder in [('I',L),('Z',Z),('P',A),('D',A),('h',B),('p',B)]:
    with np.load(folder/'TR_nav.npz') as z:
        if v:assert np.array_equal(d,z['days'])
        v[k]=z['lungo_FULL_c1_'+k];d=pd.DatetimeIndex(z['days'])
        assert min(v[k])>0 and abs(v[k][-1]-df.loc[k,'finale'])<.01
mo=np.flatnonzero(~d.to_period('M').duplicated())
rm=pd.read_csv(p/'mensili.csv').query("area=='TR'").reset_index(drop=True)
np.testing.assert_array_equal(v['P'],v['Z'])
txt(.052,.969,'PERSEO    /    ETF      •      F15',12,teal,True)
txt(.95,.969,'TR     /     10.000 € SIMULATI',11,teal,True,'right')
txt(.052,.936,'Con due sedute di ritardo h perde il vantaggio',21.6,ink,True)
txt(.052,.911,'La variante h riduce la quota dell’indice in sei mesi. La prova principale P replica il riferimento Z.',11.7,slate)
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
        a.plot(xx,vals,lw=2.2 if k=='Z' else (1.85 if early else 1.4),c=colors[k],solid_capstyle='round',ls=(0,(4,2)) if k=='h' else '-')
        a.plot(xx[-1],vals[-1],marker='o',ms=4,c=colors[k],clip_on=False)
txt(.052,.875,'01    I 22 mesi ordinari dello stallo, su scala logaritmica',15.0,ink,True)
legend('ZhDI',.849)
panel(.686,.149,'IDZh',[8000,8500,9000,9500,10000,10500],[7700,10600],True)
txt(.052,.650,'Da gennaio 2022 a novembre 2023, con il solo luglio 2022 azzerato a posteriori (fascia grigia). Valori in euro.',11.2,slate)
txt(.052,.630,'Partendo da 10.000 €, D chiude a 9.969 €, h a 9.598 € e Z a 9.475 €. D perde parte dei grandi rialzi.',11.3,teal,True)
txt(.052,.592,'02    Capitale giornaliero con i 13 rialzi eccezionali',15,ink,True)
legend('ZhDI',.566)
panel(.403,.149,'IDZh',[7500,10000,15000,20000,30000,50000,75000,100000],[6500,116000])
txt(.052,.367,'Euro in scala logaritmica. La fascia grigia copre i 23 mesi del primo grafico, incluso luglio 2022.',11.3,slate)
txt(.052,.331,'03    Quanto guadagna o perde h rispetto a Z',15,ink,True)
txt(.052,.308,'Differenza mensile in punti percentuali con ordini eseguiti dopo una o due sedute. Stessi segnali.',11.3,slate)
tab=pd.read_csv(att/'attribuzione_TR_mensile.csv').query("regola=='h' and ordinario22==1").pivot(index='mese',columns='scenario',values='delta')
series=tab.loc[['2022-05','2022-06','2022-09','2022-10','2023-05','2023-09','2023-10']]
assert (tab.drop(series.index).loc[:,['c1','c2']].abs().max(1)<.20).all()
ax=fig.add_axes([.138,.188,.805,.090]);axstyle(ax)
ax.set_xticks(np.arange(len(series)),['mag 22','giu 22','set 22','ott 22','mag 23','set 23','ott 23'])
ax.set_yticks([-1.5,-.75,0,.75,1.5]);ax.yaxis.set_major_formatter(FuncFormatter(lambda u,pos:it(u,2)))
ax.set_xlim(-.58,len(series)-.42);ax.set_ylim(-1.6,1.6)
ax.axhline(0,color=ink,lw=.8)
for key,color,delta in [('c1',gold,-.18),('c2',blue,.18)]:
    xx=np.arange(len(series))+delta;yy=series[key]
    ax.bar(xx,yy,width=.34,color=color)
    for i,(a,b) in enumerate(zip(xx,yy)):
        if abs(b)>.28:ax.text(a,b+.13*np.sign(b),it(b),fontsize=8.9,ha='center',va='center',color=color,weight='bold')
for x,c,title in [(.14,gold,'Una seduta'),(.39,blue,'Due sedute')]:
    rule(.288,x,x+.024,c,4);txt(x+.032,.288,title,10.6,c,True)
txt(.052,.153,'Sei mesi con tagli di h e giugno 2022, quando cambiano le posizioni ereditate da maggio.',10.8,slate)
def row(y,ls,b=False,c=ink,sz=11.6):
    for i,(l,x) in enumerate(zip(ls,[.052,.313,.473,.646,.78,.947])):
        txt(x,y,l,sz,c,b,'left' if i==0 else 'right')
row(.126,['TR · 1 seduta','22 ordinari','44 ordinari','13 forti / Z','CAGR','Calo max'],True,slate,11.4)
rule(.117)
for i,k in enumerate('ZhDp'):
    r=df.loc[k]
    row(.104-.016*i,[labels[k],it(r.ord22)+'%',it(r.ord47)+'%',it(r.rapporto_Z)+'%',it(r.CAGR)+'%',it(r.MaxDD)+'%'],k in 'Zh',colors[k])
rule(.045)
txt(.052,.032,'I 44 ordinari iniziano a gennaio 2020. Nei 13 mesi con EJ almeno a +10% si confrontano i fattori composti con Z.',10.3,slate)
txt(.052,.016,'Dal 2 gennaio 2020 al 2 novembre 2026. Costi simulati inclusi, imposte escluse. Le varianti h e p sono esplorative.',10.3,slate)
fig.savefig(dest,dpi=205,facecolor='white')
