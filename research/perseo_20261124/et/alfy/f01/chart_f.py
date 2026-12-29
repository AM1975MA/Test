from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,pandas as pd
from scipy.stats import t as student
from matplotlib.lines import Line2D
a=pd.read_csv('results/signal.csv')
s=a[(a.model=='mix')&(a.target=='resid')].set_index(['market','H','view'])
night='#152e44'
grey='#516879'
blue='#135ABC'
jade='#00826C'
fig=plt.figure(figsize=(12.7,8.35),facecolor='white')
def lab(x,y,t,z=11,c=night,w='normal',ha='left'):
    fig.text(x,y,t,color=c,weight=w,size=z,ha=ha,va='center')
lab(.05,.95,'ALFY   /   02 EXPERIMENTAL     •     PROVA F2',11,jade,'bold')
lab(.05,.888,'Quanto segnale aggiunge il modello al momentum?',21,night,'bold')
lab(.05,.836,'Media dei ranghi di Ridge e LightGBM sul target residuale PCA. Confronto sulle stesse sedute e sugli stessi ETF.',11.6,grey)
for x,col,name in [(.05,blue,'RESEARCH'),(.202,jade,'STRESS')]:
    fig.add_artist(Line2D([x,x+.022],[.778,.778],transform=fig.transFigure,lw=3,color=col))
    lab(x+.03,.778,name,10.4,col,'bold')
lab(.346,.778,'Intervalli al 95% prima della correzione per i confronti multipli',10.6,grey)
order=[('USA',5),('USA',21),('TR',5),('TR',21),('EU',5),('EU',21)]
for i,(l,r,title) in enumerate([(-.07,.17,'Rank IC medio'),(-.15,.18,'Differenza di Rank IC rispetto al momentum')]):
    left=[.18,.59][i]
    ax=fig.add_axes([left,.229,.354,.43])
    lab(left,.704,title,11,night,'bold')
    ax.set_xlim(l,r)
    ax.set_ylim(-.5,5.5)
    ax.set_yticks([])
    ax.spines[:].set_visible(False)
    fmt=lambda x:f'{x:.2f}'.replace('.',',').replace('-','−')
    ticks=np.arange(-1,4)*.05 if i==0 else np.arange(-3,4)*.05
    ax.set_xticks(ticks,[fmt(x) for x in ticks],color=grey,fontsize=9.7)
    ax.tick_params(length=0,pad=7)
    ax.grid(axis='x',color='#dfe6ee',lw=.8)
    ax.axvline(0,color=night,lw=1.35)
    for k,(m,h) in enumerate(order):
        y=5-k
        if k in [1,3]:ax.axhline(y-.5,color='#dfe6ee',lw=1)
        if i==0:
            lab(.05,.229+.43*(y+.5)/6,m,12,night,'bold')
            lab(.099,.229+.43*(y+.5)/6,str(h)+' sed.',10.6,grey)
        for v,c,off in [('RESEARCH',blue,.15),('STRESS',jade,-.15)]:
            p=s.loc[(m,h,v)]
            mean=p['rank_ic'] if not i else p.delta
            se=p.se if not i else p.delta/p.t_delta
            err=student.ppf(.975,p.n-1)*se
            ax.errorbar(mean,y+off,xerr=err,fmt='o',ms=6.9,capsize=3.7,elinewidth=2,color=c,mec='white',mew=.7)
lab(.05,.135,'USA a 5 sedute è l’unico caso in cui entrambi gli intervalli del vantaggio escludono lo zero.',12,night,'bold')
lab(.05,.087,'Dopo la correzione di Holm nessuno dei 72 confronti conferma un vantaggio. TR ed EU condividono gran parte degli ETF.',10.8,grey)
lab(.05,.042,'Periodo di verifica da dicembre 2020 a ottobre 2026. ADV21 ≥ 1 milione. I valori sono correlazioni di rango, senza costi di portafoglio.',9.8,grey)
fig.savefig(Path('private/Alfy_02_Experimental.png'),dpi=165)
