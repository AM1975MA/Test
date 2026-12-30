"""Curve giornaliere su scala logaritmica, a date comuni."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
import numpy as np
from pathlib import Path
C=['#244e85','#b54718'];ink='#122e41';grey='#526976'
z=np.load('simtr/c1.npz');d=z['days'].astype('datetime64[D]');m=z['mo']
fig=plt.figure(figsize=(11,10.65),facecolor='white')
def tx(x,y,txt,size=12,c=ink,b=False,**kw):
    fig.text(x,y,txt,color=c,fontsize=size,weight='bold' if b else 'normal',ha='left',va='center',**kw)
tx(.047,.957,'PERSEO     /     F23 SU TRADE REPUBLIC                                     SIMULAZIONE    •    31 DIC 2026',10,grey,True)
tx(.045,.908,'Scelta libera degli ETF e piano originale',25,ink,True)
tx(.046,.866,'Capitale iniziale di 10.000 €   •   Un giorno di Borsa di ritardo   •   Costi inclusi, imposte escluse',12,grey)
tx(.045,.819,'F23 E originale     95.367 €',15,C[0],True)
tx(.502,.819,'F23 E libera     89.927 €',15,C[1],True)
def num(x):return f'{x:,.0f}'.replace(',','.')
def panel(top,bot,lo,hi,levels,lim,labels):
    ax=fig.add_axes([.117,bot,.825,top-bot]);ax.set_yscale('log')
    part=slice(m[lo],m[hi]+1)
    if lo==0:ax.axvspan(d[m[24]],d[m[60]],color='#eef3f6',lw=0)
    else:
        for i in [30,56,58]:ax.axvspan(d[m[i]],d[m[i+1]],color='#fce7d7',lw=0)
    for name,color in zip(('E','EL'),C):
        v=z[name][part]
        ax.plot(d[part],v if not lo else 100*v/v[0],lw=1.65 if not lo else 1.95,c=color)
    ax.set_ylim(lim);ax.yaxis.set_major_locator(FixedLocator(levels));ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:num(x)))
    ticks=list(range(lo,hi,12 if lo==0 else 6))
    ax.set_xticks(d[m[ticks]],labels)
    ax.set_xlim(d[m[lo]],d[m[hi]])
    ax.tick_params(length=0,pad=8,colors=grey,labelsize=11)
    ax.set_axisbelow(True);ax.grid(axis='y',color='#dce4e8',lw=.8)
    for sp in ax.spines.values():sp.set_visible(False)
    return ax
tx(.046,.755,'01     Patrimonio in euro, scala logaritmica',15,ink,True)
tx(.635,.755,'In grigio il triennio 2022–24',11,grey)
panel(.724,.484,0,82,[8000,10000,15000,20000,30000,50000,75000,100000],(7300,111000),[str(t) for t in range(2020,2027)])
tx(.046,.405,'02     Dal 2022 al 2024, scala logaritmica',15,ink,True)
tx(.639,.405,'Entrambi a 100 a inizio 2022',11,grey)
panel(.368,.145,24,60,[80,100,125,150,200,250],(76,272),['gen 22','lug 22','gen 23','lug 23','gen 24','lug 24'])
tx(.046,.077,'In arancio i tre mesi forti in cui la versione libera scende sotto il +10%.',12,C[1],True)
tx(.046,.042,'Luglio 2022, settembre e novembre 2024. Ultimo saldo al 2 novembre 2026, dopo 82 mesi.',11,grey)
Path('out').mkdir(exist_ok=True)
fig.savefig('out/Perseo_F23_TR_log.png',dpi=180)
