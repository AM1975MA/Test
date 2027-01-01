"""G9. Capitale e distanza dal massimo."""
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
navy='#102e46';teal='#007566';orange='#be4c1c';grey='#526679';paper='#f7f9fa';grid='#d5dfe6';plum='#754075'
with np.load('sim8/TR_mercato.npz') as e:d=e['days'];mo=e['mo']

with np.load('g9priv/TR_conto.npz') as b:
    series=[b['c1Z'],b['c1F'],b['c1G9']]
colors=[navy,teal,orange];labels=['Z  ·  riferimento','F  ·  RQ e G9','G9 da solo']
fig=plt.figure(figsize=(10.5,12.9),dpi=170,facecolor=paper)
def label(x,y,t,size=11,c=grey,w=False,align='left'):
    fig.text(x,y,t,fontsize=size,color=c,fontweight='bold' if w else 'normal',fontfamily='DejaVu Sans',va='center',ha=align)
def line(y,x1=.065,x2=.96,c=grid,lw=1,ls='-'):
    fig.add_artist(Line2D([x1,x2],[y,y],color=c,lw=lw,ls=ls,transform=fig.transFigure))
def euro(x):return f'{x:,.0f}'.replace(',','.')
def pct(x):return f'{x:+.2f}%'.replace('.',',').replace('-','−')
label(.064,.962,'PERSEO ETF     /     G9     •     TRADE REPUBLIC     /     2 GEN 2020 – 2 NOV 2026',10.4,teal,True)
label(.064,.920,'Il recupero nei mesi ordinari e il costo dell’attesa',19.9,navy,True)
label(.064,.884,'Su TR il filtro F porta i 22 mesi sopra zero. Il periodo più lungo sotto il massimo dura ancora 348 sedute.',10.45)
for i,(c,t) in enumerate(zip(colors,labels)):
    x=.066+i*.224;line(.848,x,x+.033,c,2.4,'--' if i==0 else '-');label(x+.044,.848,t,10.4,c,True)
label(.936,.848,'Capitale in €  ·  scala log',10.1,grey,False,'right')
def panel(pos,low,high,ticks,months,dates,zoom=False):
    ax=fig.add_axes(pos,facecolor='white')
    if not zoom:ax.set_yscale('log')
    ax.set_ylim(low,high)
    ax.set_xlim((d[mo[24]],d[mo[60]]) if zoom else (d[0],d[-1]))
    ax.yaxis.set_major_locator(FixedLocator(ticks));ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:(f'{x:g}%'.replace('-','−') if zoom else euro(x))))
    ax.set_xticks(d[mo[months]],dates)
    ax.tick_params(colors=grey,length=0,pad=7,labelsize=9.6);ax.grid(axis='y',color=grid,linewidth=.7)
    for s in ax.spines.values():s.set_visible(False)
    if not zoom:ax.axvspan(d[mo[24]],d[mo[60]],color='#f4f0e5')
    for i in [2,1,0]:
        y=series[i]
        if zoom:y=100*(y/np.maximum.accumulate(y)-1)
        ax.plot(d,y,lw=[1.11,1.58,1.21][i],color=colors[i],ls='--' if i==0 else '-')
    if not zoom:ax.text(.51,.91,'2022–2024',color='#736845',fontsize=9.8,ha='center',transform=ax.transAxes)
panel([.124,.601,.807,.222],6800,150000,[8000,10000,15000,25000,40000,70000,120000],np.arange(0,82,12),list(map(str,range(2020,2027))))
label(.064,.542,'Distanza dal massimo nel 2022–2024',14,navy,True)
label(.935,.542,'Media del calo  ·  Z 5,85%    F 5,75%    G9 7,55%',9.4,grey,False,'right')
panel([.124,.353,.807,.165],-20.2,.35,[-20,-15,-10,-5,0],np.arange(24,60,6),['gen 22','lug 22','gen 23','lug 23','gen 24','lug 24'],True)
label(.064,.292,'Con nove rinvii, F conserva i rialzi nello scenario base',14.3,navy,True)
a=pd.read_csv('g9/conti.csv').query("area=='TR' and scenario=='c1'").set_index('modello')
x=[.064,.310,.466,.625,.780,.932]
def row(y,values,c=grey,head=False):
    for i,(l,t) in enumerate(zip(x,values)):label(l,y,t,9.7 if head else 10.4,c,head or i==0,'right' if i else 'left')
row(.258,['Regola','Saldo','2022–24','22 ordinari','13 forti','Stallo¹'],grey,True)
line(.242,.065,.933)
for i,rule in enumerate(['Z','RQ','G9','F']):
    v=a.loc[rule]
    row(.223-i*.028,[['Z','RQ (G8)','G9','F (RQ e G9)'][i],euro(v.finale)+' €',pct(v.triennio),pct(v.ord22),pct(v.forti),str(int(v.stallo))],[navy,grey,orange,teal][i])
line(.121,.065,.933)
label(.064,.100,'¹ Sedute del triennio trascorse da almeno 63 sedute sotto il massimo. I gruppi di 22 e 13 mesi sono retrospettivi.',9.45)
label(.064,.079,'10.000 € iniziali, una seduta di ritardo, limite di volume al 10%, costi simulati inclusi e imposte escluse.',9.6)
label(.064,.058,'Nei cinque scenari alternativi F perde parte dei rialzi rispetto a Z. Liquidità all’apertura sul broker non verificata.',9.45)
label(.064,.032,'Fonte interna  ·  Perseo G9  /  verifica storica esplorativa',9,grey,True)
fig.savefig('out/Perseo_G9_TR.png',facecolor=paper);plt.close(fig)
