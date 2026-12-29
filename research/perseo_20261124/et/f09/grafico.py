"""F09. Argomenti prospetti, sim3, sim9, sim9b, file di uscita PNG."""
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
p,L,A,B,dest=map(Path,sys.argv[1:6])
df=pd.read_csv(p/'catalogo_TR.csv').query("scenario=='c1'").set_index('regola')
rr=pd.read_csv(p/'recuperi.csv').query("scenario=='c1' and area=='TR'").set_index('regola')
ink='#102E48';teal='#007C72';red='#B74127';slate='#486175';grid='#D4DFE4';gold='#AD5700'
labels={'H':'EJ originale','Z':'F09 · selettore','W':'F09B · stallo relativo'}
colors=dict(H=ink,Z=teal,W=gold)
def it(v,n=2):
    return f'{v:,.{n}f}'.replace(',','x').replace('.',',').replace('x','.').replace('-','−')
fig=plt.figure(figsize=(10.5,13.8),facecolor='white')
def txt(x,y,s,size=12,c=ink,b=False,ha='left'):
    fig.text(x,y,s,ha=ha,va='center',color=c,fontsize=size,weight='bold' if b else 'normal')
def rule(y,x=.052,r=.95,c=grid,l=1):
    fig.add_artist(Line2D([x,r],[y,y],color=c,linewidth=l,solid_capstyle='round',transform=fig.transFigure))
def axstyle(ax):
    ax.grid(axis='y',color=grid,linewidth=.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis='both',labelcolor=slate,length=0,labelsize=11,pad=7)
    ax.margins(x=0)
txt(.052,.965,'PERSEO   /   ETF     •     F09',12,teal,True)
txt(.95,.965,'TR     /     82 MESI SIMULATI',11,teal,True,'right')
txt(.052,.925,'Quando si può dire che il conto ha recuperato?',23,ink,True)
txt(.052,.892,'F09B supera il vecchio massimo in agosto 2023. Dopo sei sedute scende di nuovo sotto quel livello.',12.4,slate)
for k,x in zip(labels,[.06,.355,.645]):
    rule(.856,x,x+.035,colors[k],3)
    txt(x+.05,.856,labels[k],12.2,colors[k],True)
v={}
for k,folder in [('H',L),('Z',A),('W',B)]:
    with np.load(folder/'TR_nav.npz') as z:
        v[k]=z['lungo_FULL_c1_'+k];d=pd.DatetimeIndex(z['days'])
        assert abs(v[k][-1]-df.loc[k,'finale'])<.01
txt(.052,.811,'01    Il recupero dopo il picco del 21 aprile 2022',15,ink,True)
txt(.052,.783,'Ogni linea parte da 100 alla data del picco. Sotto 100 il conto è ancora in perdita rispetto a quel giorno.',11.8,slate)
a=fig.add_axes([.108,.591,.825,.162]);axstyle(a)
u=d.get_loc('2022-04-21');f=d.get_loc('2023-12-14')
for k in labels:
    a.plot(d[u:f+1],100*v[k][u:f+1]/v[k][u],color=colors[k],lw=1.65)
a.axhline(100,lw=1,color=slate,ls=(0,(4,4)))
a.set_ylim(76,113);a.set_yticks([80,90,100,110])
a.set_xticks(pd.to_datetime(['2022-04-21','2022-07-01','2022-10-03','2023-01-02','2023-04-03','2023-07-03','2023-10-02','2023-12-14']),
 ['Apr 22','Lug','Ott','Gen 23','Apr','Lug','Ott','Dic'])
date=pd.Timestamp(rr.loc['W','inizio_1']);val=100*v['W'][d.get_loc(date)]/v['W'][u]
a.scatter(date,val,s=33,color=gold,zorder=4)
a.annotate('30 agosto 2023',xy=(date,val),xytext=(-44,31),textcoords='offset points',ha='center',fontsize=11.2,color=gold,weight='bold',arrowprops=dict(arrowstyle='-',color=gold,lw=1.2))
txt(.052,.55,'Al primo recupero F09B anticipa EJ di 106 giorni. Con 21 sedute consecutive sopra il picco, di 15.',12,ink,True)
rule(.525)
txt(.052,.496,'02    Il capitale a partire da 10.000 €',15,ink,True)
txt(.052,.469,'Conto continuo. La tabella riporta il rendimento annuo composto e la massima perdita dal picco.',11.8,slate)
a=fig.add_axes([.12,.286,.81,.157]);axstyle(a)
for k in labels:
    a.plot(d,v[k],color=colors[k],lw=1.5)
a.xaxis.set_major_locator(YearLocator());a.xaxis.set_major_formatter(DateFormatter('%Y'))
a.set_xlim(pd.Timestamp('2020-01-01'),pd.Timestamp('2026-11-08'));a.set_ylim(0,105000)
a.set_yticks([10000,30000,50000,70000,90000]);a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:it(x,0)))
xx=[.052,.458,.627,.798,.946]
def row(y,values,c=slate,sz=11.8,bold=False):
    for i,(x,vv) in enumerate(zip(xx,values)):txt(x,y,vv,sz,c,bold or not i,'right' if i else 'left')
row(.239,['Strategia','Saldo finale','CAGR','Calo max','Pausa¹'],slate,11.3,True)
rule(.223)
for n,k in enumerate(labels):
    t=df.loc[k]
    row(.2-.029*n,[labels[k],it(t.finale,0)+' €',it(t.CAGR)+'%',it(t.MaxDD)+'%',str(int(t.pausa_giorni))+' gg'],colors[k],12.4)
rule(.119)
txt(.052,.096,'Nei 13 mesi con EJ almeno al +10%, 100 € diventano 911 € con EJ, 832 € con F09 e 864 € con F09B.',11.8,ink,True)
txt(.052,.074,'Questo confronto isola i mesi forti identificati a posteriori. Non rappresenta una strategia eseguibile.',11,slate)
txt(.052,.048,'¹ Intervallo più lungo fino al primo recupero. Gennaio 2020–ottobre 2026, saldo all’apertura del 2 novembre.',10.7,slate)
txt(.052,.028,'Ritardo di una seduta, costi simulati inclusi, imposte escluse. Storico già esaminato. F09B è esplorativa.',10.7,slate)
fig.savefig(dest,dpi=180)
