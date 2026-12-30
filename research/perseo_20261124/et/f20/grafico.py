"""Sintesi grafica F20 con capitale in scala logaritmica."""
from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
from matplotlib.dates import YearLocator,DateFormatter
from matplotlib.lines import Line2D
import sys
base=Path('f20/risultati')
t=pd.read_csv(base/'quadro.csv').query("scenario=='c1' and area=='TR'").set_index('regola')
a=pd.read_csv(base/'mensili_c1.csv').query("area=='TR'")

navy='#102e4c';blue='#30609d';teal='#007c73';pale='#edf4f6';gray='#526b7f';light='#d8e2e8';red='#bd3948';gold='#aa5707';purple='#6652ab'
colors=dict(Z=navy,g=gold,p=teal,P=red)
names={'Z':'Z','g':'g','p':'F19','P':'F20'}
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':gray,'xtick.color':gray,'ytick.color':gray,'xtick.labelsize':10,'ytick.labelsize':10})
fig=plt.figure(figsize=(11,14.4),facecolor='white')
def txt(x,y,s,c=navy,sz=12,w='normal',ha='left'):
    fig.text(x,y,s,ha=ha,va='center',color=c,fontsize=sz,weight=w)
def pct(x):return ('%+.2f'%x).replace('.',',').replace('-','−')+'%'
def line(y):
    fig.add_artist(Line2D([.065,.938],[y,y],color=light,lw=.8,transform=fig.transFigure))
import matplotlib.ticker as mt
from matplotlib.patches import Rectangle
dest=Path(sys.argv[1] if len(sys.argv)>1 else 'out/Perseo_F20_log.png')
def axbase(rect):
    ax=fig.add_axes(rect)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=6)
    ax.grid(which='major',axis='y',color=light,lw=.7)
    return ax
def euro(x):return f'{round(x):,}'.replace(',','.')+' €'
txt(.065,.969,'PERSEO    /    ETF      •      F20',teal,11,'bold')
txt(.935,.969,'TR     /     SCENARIO BASE c1',teal,10,'bold','right')
txt(.065,.929,'Rinviare meno protegge i mesi forti',navy,23,'bold')
txt(.065,.898,'F20 mantiene 13 rialzi su 13. Nei 22 mesi ordinari il risultato rimane negativo.',gray,12)
line(.875)
txt(.065,.847,'01    Capitale simulato in scala logaritmica',navy,15,'bold')
txt(.065,.821,'10.000 € iniziali    •    gennaio 2020 – ottobre 2026    •    costi simulati inclusi, imposte escluse',gray,10.5)
ax=axbase([.142,.594,.649,.203])
with np.load('sim20/TR_nav.npz') as v:
    days=pd.to_datetime(v['days']); series={k:v['lungo_FULL_c1_'+k] for k in 'ZP'}
with np.load('sim19/TR_nav.npz') as v:series['p']=v['lungo_FULL_c1_P']
ax.set_yscale('log');ax.set_ylim(7600,133000)
ax.yaxis.set_major_locator(FixedLocator([8000,10000,15000,20000,30000,50000,75000,100000,125000]))
ax.yaxis.set_minor_locator(NullLocator())
ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{int(x/1000)} mila'))
ax.set_xlim(pd.Timestamp('2020-01-01'),days[-1]);ax.xaxis.set_major_locator(YearLocator());ax.xaxis.set_major_formatter(DateFormatter('%Y'))
ax.axvspan(pd.Timestamp('2024-01-01'),days[-1],color=pale)
for k,offset in [('p',-15),('Z',13),('P',0)]:
    v=series[k];color=colors[k]
    ax.plot(days,v,c=color,lw=1.6 if k!='p' else 1.15,ls='--' if k=='p' else '-',alpha=.95)
    ax.annotate(names[k]+'  '+euro(v[-1]),xy=(days[-1],v[-1]),xytext=(14,offset),textcoords='offset points',va='center',color=color,fontsize=10.4,fontweight='bold',arrowprops=dict(arrowstyle='-',lw=.8,color=color),annotation_clip=False)
for xx,k,l in [(.065,'Z','Riferimento F13'),(.357,'p','Rinvii adattivi'),(.66,'P','Rinvii con filtro')]:
    txt(xx,.548,names[k]+'    '+l,colors[k],11,'bold')
line(.526)
txt(.065,.5,'02    I 22 mesi ordinari, uno dopo l’altro',navy,15,'bold')
txt(.065,.475,'Da gennaio 2022 a novembre 2023, escluso luglio 2022, mese forte di H a consuntivo.',gray,10.5)
sel=a.iloc[24:47].query('forte==0');assert len(sel)==22
ax=axbase([.128,.33,.668,.121])
xx=np.arange(23)
ax.set_xlim(0,22);ax.set_yscale('log')
allcurves=[]
for k in 'pZP':
    ys=np.insert((1+sel[k].values/100).cumprod(),0,1.);allcurves.extend(ys)
    ax.plot(xx,ys,color=colors[k],lw=2,marker='o',ms=3)
    ax.annotate(names[k]+'  '+pct(100*(ys[-1]-1)),(22,ys[-1]),xytext=(12,{'p':6,'P':-2,'Z':-4}[k]),textcoords='offset points',va='center',color=colors[k],weight='bold',fontsize=11)
ax.set_xticks([0,4,8,12,16,20,22]);ax.set_xticklabels(['Inizio']+[sel.iloc[i-1].mese[5:]+'/'+sel.iloc[i-1].mese[2:4] for i in [4,8,12,16,20,22]])
ax.set_ylim(min(allcurves)*.975,max(allcurves)*1.02)
ax.yaxis.set_major_locator(FixedLocator(np.arange(.60,1.4,.05)))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v,i:('%+.0f%%'%(100*(v-1))).replace('-','−') if abs(v-1)>1.e-6 else '0%'));ax.yaxis.set_minor_locator(NullLocator())
ax.axhline(1.,color=gray,lw=.8,ls=':')
txt(.065,.286,'Rendimento composto su mesi selezionati, in scala logaritmica. Il periodo continuo dura 23 mesi.',gray,10)
line(.266)
txt(.065,.241,'03    Risultati sui medesimi calendari',navy,15,'bold')
for x,l in zip([.065,.31,.466,.61,.785,.927],['Regola','23 continui','CAGR','Calo max','Rialzi ≥10%','Eseguiti']):
    txt(x,.212,l,gray,10,'bold','left' if x==.065 else 'right')
for i,k in enumerate('ZgpP'):
    y=.187-i*.024
    v=t.loc[k]
    if k=='P':fig.add_artist(Rectangle((.053,y-.0115),.89,.023,color='#fff0ef',transform=fig.transFigure,zorder=-2))
    for x,l in zip([.065,.31,.466,.61,.785,.927],[dict(Z='Z   F13',g='g   F17',p='F19 P',P='F20 P')[k],pct(v.tutti23),pct(v.CAGR),pct(v.MaxDD),f'{int(v.sopra10)} su 13',f'{int(v.ordini82):,}'.replace(',','.')]):
        txt(x,y,l,colors[k],11,'bold','left' if x==.065 else 'right')
line(.095)
txt(.065,.073,'Il CAGR e il calo massimo coprono tutti gli 82 mesi. I 13 mesi forti sono definiti sul riferimento H.',gray,10)
txt(.065,.052,'Senza aprile 2022, il vantaggio di F20 su Z nei mesi ordinari scende da 3,91 a 0,03 punti.',navy,10.5,'bold')
txt(.065,.03,'Fonte    Perseo ETF, F20    /    Conti storici simulati fino al 2 novembre 2026    /    Dati ancora in verifica',gray,9)
fig.savefig(dest,dpi=180,facecolor='white')
