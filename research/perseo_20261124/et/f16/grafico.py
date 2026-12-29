"""F16. Curve di capitale su scala logaritmica al netto degli attriti simulati."""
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
p,L,Z,B,A,dest=map(Path,sys.argv[1:7])
df=pd.read_csv(p/'quadro.csv').query("area=='TR' and scenario=='c1'").set_index('regola')
ink='#102E48';teal='#007A6F';blue='#5D6BB2';slate='#486175';grid='#D4DFE4';gold='#AD5700'
labels=dict(I='Indice I',P='F16 P',Z='F13 Z',h='F15 h',C='F16 C',d='F16 d')
colors=dict(I=slate,P='#A03B51',Z=teal,h=gold,d=gold,C=blue)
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
for k,folder in [('I',L),('Z',Z),('P',A),('C',A),('h',B),('d',A)]:
    with np.load(folder/'TR_nav.npz') as z:
        if v:assert np.array_equal(d,z['days'])
        v[k]=z['lungo_FULL_c1_'+k];d=pd.DatetimeIndex(z['days'])
        assert min(v[k])>0 and abs(v[k][-1]-df.loc[k,'finale'])<.01
mo=np.flatnonzero(~d.to_period('M').duplicated())
rm=pd.read_csv(p/'mensili.csv').query("area=='TR'").reset_index(drop=True)

txt(.052,.969,'PERSEO    /    ETF      •      F16',12,teal,True)
txt(.95,.969,'TR     /     10.000 € SIMULATI',11,teal,True,'right')
txt(.052,.936,'I costi assorbono il guadagno dei 22 mesi ordinari',21.6,ink,True)
txt(.052,.911,'Il riferimento Z perde il 5,25%. La prova principale P perde il 5,66%. C e d sono confronti esplorativi.',11.7,slate)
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
        a.plot(xx,vals,lw=2.2 if k=='Z' else (1.85 if early else 1.4),c=colors[k],solid_capstyle='round',ls=(0,(4,3)) if k=='P' else ('-' if k!='C' else (0,(2,2))))
        a.plot(xx[-1],vals[-1],marker='o',ms=4,c=colors[k],clip_on=False)
txt(.052,.875,'01    I 22 mesi ordinari su scala logaritmica',15.0,ink,True)
legend('ZPCd',.849)
panel(.691,.143,'dCZP',[8000,8500,9000,9500,10000,10500],[7900,10600],True)
txt(.052,.657,'Gennaio 2022 – novembre 2023, base 10.000 €. Luglio 2022 è escluso dal calcolo dei 22 (fascia grigia).',11.3,slate)
txt(.052,.636,'Senza settembre 2022, anche il vantaggio di d su Z scende da 1,26 punti a circa zero.',11.4,teal,True)
txt(.052,.598,'02    Come si arriva al −5,25% del riferimento Z',15,ink,True)
txt(.052,.574,'Contributi in punti percentuali, a quantità e prezzi simulati invariati. Sono inclusi 320 eseguiti.',11.5,slate)
c=pd.read_csv(p/'costi_TR.csv').query("scenario=='c1' and regola=='Z' and segmento=='ord22'").iloc[0]
vals=[c.movimenti,c.scarto_eseguiti,c.fisso,c.variabile,c.totale]
assert abs(sum(vals[:4])-vals[-1])<1e-6
a=fig.add_axes([.12,.460,.818,.10]);axstyle(a)
a.set_ylim(-7.2,7.3);a.set_xlim(-.63,4.63)
a.set_yticks([-6,-3,0,3,6])
a.set_xticks(range(5),['ETF e dividendi','Stop¹','Costo fisso','Costo variabile','Saldo netto'])
a.axhline(0,color=slate,lw=.9)
for i,(y,vv) in enumerate(zip([0,*np.cumsum(vals[:3]),0],vals)):
    cl=teal if i==0 else (ink if i==4 else colors['P'])
    a.bar(i,vv,width=.63,bottom=y,color=cl)
    if i<4:a.plot([i+.315,i+.685],[y+vv]*2,c=slate,lw=1,ls=(0,(2,2)))
    a.text(i,y+vv/2,('+' if vv>0 else '')+it(vv),fontsize=11.4,c='white',ha='center',va='center',weight='bold')
txt(.052,.424,'¹ Differenza fra prezzi degli stop e aperture. Solo 0,08 punti derivano dallo slittamento aggiuntivo.',11.1,slate)
txt(.052,.405,'I 62 eseguiti pari ad almeno il 20% del conto assorbono 3,89 dei 7,56 punti di costo.',11.4,teal,True)
txt(.052,.365,'03    Capitale giornaliero con tutti i rialzi, in euro',15,ink,True)
legend('ZPI',.340)
assert max(v[k].max() for k in 'IZP') < 134000 and min(v[k].min() for k in 'IZP') > 6500
panel(.193,.133,'IZP',[7500,10000,15000,20000,30000,50000,75000,100000],[6500,134000])
txt(.052,.158,'Scala logaritmica. Z e P quasi sovrapposti. La fascia grigia include tutti i 23 mesi della prima finestra.',11,slate)
def row(y,ls,b=False,c=ink,sz=11.6):
    for i,(l,x) in enumerate(zip(ls,[.052,.313,.473,.646,.78,.947])):
        txt(x,y,l,sz,c,b,'left' if i==0 else 'right')
row(.129,['TR · 1 seduta','22 ordinari','44 ordinari','13 forti / Z','CAGR','Calo max'],True,slate,11.4)
rule(.119)
for i,k in enumerate('ZPCd'):
    r=df.loc[k]
    row(.106-.016*i,[labels[k],it(r.ord22)+'%',it(r.ord47)+'%',it(r.rapporto_Z)+'%',it(r.CAGR)+'%',it(r.MaxDD)+'%'],k in 'ZP',colors[k])
rule(.045)
txt(.052,.032,'I 44 ordinari iniziano a gennaio 2020. Nei 13 mesi con H almeno a +10% si confrontano i fattori composti con Z.',10.3,slate)
txt(.052,.016,'Dal 2 gennaio 2020 al 2 novembre 2026. Costi simulati inclusi, imposte escluse. Storico già usato per la ricerca.',10.3,slate)
fig.savefig(dest,dpi=205,facecolor='white')
