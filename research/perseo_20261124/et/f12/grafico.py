"""F12. Curve di capitale su scala logaritmica al netto degli attriti simulati."""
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
p,L,A,U,W,dest=map(Path,sys.argv[1:7])
df=pd.read_csv(p/'catalogo_TR.csv').query("scenario=='c1'").set_index('regola')
ann=pd.read_csv(p/'anni.csv').query("scenario=='c1' and area=='TR' and anno==2021").set_index('regola')
ink='#102E48';teal='#007A6F';blue='#5D6BB2';slate='#486175';grid='#D4DFE4';gold='#AD5700'
labels=dict(I='S&P 500',T='T · F11',F='F · F12',Q='Q · F11',Z='Z · F09',E='F senza i 3 rialzi')
colors=dict(I=gold,T='#5C62A2',F=teal,Q=ink,Z=slate,E='#AB3D56')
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
for k,folder in [('I',L),('Z',A),('Q',U),('T',U),('F',W)]:
    with np.load(folder/'TR_nav.npz') as z:
        if v:assert np.array_equal(d,z['days'])
        v[k]=z['lungo_FULL_c1_'+k];d=pd.DatetimeIndex(z['days'])
        assert min(v[k])>0 and abs(v[k][-1]-df.loc[k,'finale'])<.01 and abs(v[k][d.get_loc('2023-12-01')]-df.loc[k,'pre_dic23'])<.01

# I rendimenti dei mesi di H da +10% sono posti a zero solo per l'attribuzione.
rm=pd.read_csv(p/'mensili.csv').query("area=='TR'")
v['E']=v['F'].copy()
mo=np.flatnonzero(~d.to_period('M').duplicated())
for i in np.flatnonzero((rm.H.to_numpy()>=10)&(rm.t.to_numpy()<47)):
    j,k=mo[i:i+2];v['E'][k+1:]*=v['E'][j]/v['E'][k];v['E'][j+1:k+1]=v['E'][j]
assert abs(v['E'][mo[47]]-10325.20)<.01
txt(.052,.968,'PERSEO    /    ETF      •      F12',12,teal,True)
txt(.95,.968,'TR     /     10.000 € INIZIALI',11,teal,True,'right')
txt(.052,.927,'Tre mesi spiegano quasi tutto il rialzo iniziale',21.6,ink,True)
txt(.052,.894,'Capitale in euro su scala logaritmica. La fascia grigia copre gennaio 2022 – novembre 2023.',12,slate)
def legend(keys,y):
    for k,x in zip(keys,[.054,.27,.46,.66]):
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
        a.plot(d[:cut],v[k][:cut],lw=1.7 if k=='F' else 1.35,c=colors[k],solid_capstyle='round',ls=(0,(4,2)) if k in 'TE' else '-')
        a.plot(d[cut-1],v[k][cut-1],marker='o',ms=4,c=colors[k],clip_on=False)
    return a
txt(.052,.850,'01    I 47 mesi prima di dicembre 2023',15.3,ink,True)
legend('IFTE',.817)
panel(.604,.19,'IEFT','2023-12-01',[7500,9000,10000,12000,14000,16000,18000],[6600,18100])
txt(.052,.556,'F arriva a 15.503 €. Azzerando a posteriori i rendimenti di giugno e novembre 2020 e luglio 2022,',11.9,slate)
txt(.052,.534,'restano 10.325 €. La linea rossa isola il contributo degli altri 44 mesi ed è solo una diagnosi.',11.9,slate)
txt(.052,.492,'02    Intero periodo fino al 2 novembre 2026',15.3,ink,True)
legend('IFT',.459)
panel(.268,.170,'IFT','2026-11-02',[7500,10000,15000,20000,30000,50000,75000,100000],[6500,116000])
txt(.052,.219,'F e T quasi si sovrappongono. Entrambi recuperano stabilmente il livello di aprile 2022 dopo 592 giorni.',11.5,teal,True)
def row(y,ls,b=False,c=ink,sz=11.6):
    for i,(l,x) in enumerate(zip(ls,[.052,.357,.511,.654,.790,.947])):
        txt(x,y,l,sz,c,b,'left' if i==0 else 'right')
row(.184,['Conto TR','1 dic 2023','Fine 2023','CAGR','Calo max','Saldo finale'],True,slate,11.4)
rule(.171)
for i,k in enumerate('IZTQF'):
    r=df.loc[k]
    row(.156-.024*i,[labels[k],it(r.pre_dic23,0)+' €',it(r.fine23,0)+' €',it(r.CAGR)+'%',it(r.MaxDD)+'%',it(r.finale,0)+' €'],k in 'F',colors[k])
rule(.040)
txt(.052,.019,'Simulazione c1 alle aperture. Costi inclusi, imposte escluse. CAGR e calo massimo su 82 mesi.',10.6,slate)
fig.savefig(dest,dpi=205,facecolor='white')
