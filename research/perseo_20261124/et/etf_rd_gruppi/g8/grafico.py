"""G8. Confronto di RQ e Z, tutto il periodo e triennio."""
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
navy='#102e46';teal='#007566';orange='#be4c1c';grey='#526679';paper='#f7f9fa';grid='#d5dfe6';plum='#754075'
with np.load('sim8/TR_mercato.npz') as e:d=e['days'];mo=e['mo']

with np.load('g8priv/TR_conto.npz') as a, np.load('g8priv/TR_orizzonti.npz') as b:
    series=[a['c1Z'],b['c1RQ'],b['v1RQ']]
colors=[navy,teal,orange];labels=['Z  ·  10%','RQ  ·  10%','RQ  ·  1%']
fig=plt.figure(figsize=(10.5,12.9),dpi=170,facecolor=paper)
def label(x,y,t,size=11,c=grey,w=False,align='left'):
    fig.text(x,y,t,fontsize=size,color=c,fontweight='bold' if w else 'normal',fontfamily='DejaVu Sans',va='center',ha=align)
def line(y,x1=.065,x2=.96,c=grid,lw=1,ls='-'):
    fig.add_artist(Line2D([x1,x2],[y,y],color=c,lw=lw,ls=ls,transform=fig.transFigure))
def euro(x):return f'{x:,.0f}'.replace(',','.')
def pct(x):return f'{x:+.2f}%'.replace('.',',').replace('-','−')
label(.064,.962,'PERSEO ETF     /     G8     •     TRADE REPUBLIC     /     2 GEN 2020 – 2 NOV 2026',10.4,teal,True)
label(.064,.920,'Quando conviene aspettare prima di cambiare ETF',19.7,navy,True)
label(.064,.883,'RQ rinvia 11 cambi su 77 valutabili. Il vantaggio rispetto a Z dipende da poche decisioni del 2022.',10.9)
for i,(c,t) in enumerate(zip(colors,labels)):
    x=.066+i*.214;line(.848,x,x+.035,c,2.4,'--' if i==0 else '-');label(x+.046,.848,t,10.4,c,True)
label(.936,.848,'Capitale in €  ·  scala log',10.1,grey,False,'right')
def panel(pos,low,high,ticks,months,dates,zoom=False):
    ax=fig.add_axes(pos,facecolor='white')
    ax.set_yscale('log');ax.set_ylim(low,high)
    ax.set_xlim((d[mo[24]],d[mo[60]]) if zoom else (d[0],d[-1]))
    ax.yaxis.set_major_locator(FixedLocator(ticks));ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:euro(x)))
    ax.set_xticks(d[mo[months]],dates)
    ax.tick_params(colors=grey,length=0,pad=7,labelsize=9.6);ax.grid(axis='y',color=grid,linewidth=.7)
    for s in ax.spines.values():s.set_visible(False)
    if not zoom:ax.axvspan(d[mo[24]],d[mo[60]],color='#f4f0e5')
    for i in [2,1,0]:
        ax.plot(d,series[i],lw=[1.28,1.58,1.3][i],color=colors[i],ls='--' if i==0 else '-')
    if not zoom:ax.text(.51,.91,'2022–2024',color='#736845',fontsize=9.8,ha='center',transform=ax.transAxes)
panel([.124,.601,.807,.222],6800,150000,[8000,10000,15000,25000,40000,70000,120000],np.arange(0,82,12),list(map(str,range(2020,2027))))
label(.064,.542,'Il triennio 2022–2024',14.8,navy,True)
label(.935,.542,'Stallo da almeno 63 sedute  ·  Z 319, RQ 317 al 10%',9.9,grey,False,'right')
u=np.concatenate([q[mo[24]:mo[60]+1] for q in series])
ticks=[v for v in [8000,10000,12000,15000,18000,22000,27000,33000,40000,50000,60000,80000] if u.min()*.93<v<u.max()*1.08]
panel([.124,.353,.807,.165],u.min()*.93,u.max()*1.08,ticks,np.arange(24,60,6),['gen 22','lug 22','gen 23','lug 23','gen 24','lug 24'],True)
label(.064,.292,'Quanto resta al variare della quantità negoziabile',14.5,navy,True)
a=pd.read_csv('g8/capienza_rq.csv').query("ritardo==1").set_index(['modello','limite_pct'])
x=[.064,.310,.466,.625,.780,.932]
def row(y,values,c=grey,head=False):
    for i,(l,t) in enumerate(zip(x,values)):label(l,y,t,9.7 if head else 10.4,c,head or i==0,'right' if i else 'left')
row(.258,['Regola / limite','Saldo','2022–24','22 ordinari','13 forti','Stallo¹'],grey,True)
line(.242,.065,.933)
for i,(rule,lim) in enumerate([('Z',10),('RQ',10),('Z',1),('RQ',1)]):
    v=a.loc[(rule,lim)]
    row(.223-i*.028,[f'{rule}  /  {lim}%',euro(v.finale)+' €',pct(v.triennio),pct(v.ord22),pct(v.forti),str(int(v.stallo))],[navy,teal,grey,orange][i])
line(.121,.065,.933)
label(.064,.100,'¹ Sedute di stallo nel triennio. I 22 mesi ordinari e i 13 forti sono stati identificati a posteriori sulla serie di H.',9.5)
label(.064,.079,'10.000 € iniziali, una seduta di ritardo, costi simulati inclusi, imposte escluse. I limiti si applicano al minore',9.5)
label(.064,.058,'tra volume del giorno e mediana precedente. Quantità effettiva all’apertura sul broker non verificata.',9.5)
label(.064,.032,'Fonte interna  ·  Perseo G8H–I  /  verifica storica esplorativa',9,grey,True)
fig.savefig('out/Perseo_G8_TR.png',facecolor=paper);plt.close(fig)
