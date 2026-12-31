"""Curve di portafoglio giornaliere su scala logaritmica."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
import numpy as np
from matplotlib.dates import date2num
C={'O':'#214b81','D':'#b84224','S':'#087b70','L':'#836594'}
ink='#142f42';grey='#496479'
p=Path('out');p.mkdir(exist_ok=True)
with np.load('sim8/TR_mercato.npz') as z:d=z['days'].astype('datetime64[D]');m=z['mo']
with np.load('sim25/TR/FULL_conti.npz') as z:v={k:z['c1_'+k] for k in ('O','D')}
with np.load('sim25/TR/stallo.npz') as z:v.update({k:z['c1_'+k] for k in 'LS'})
fig=plt.figure(figsize=(11.4,11.3),facecolor='white')
def tx(x,y,txt,size=12,c=ink,b=False):
    fig.text(x,y,txt,color=c,fontsize=size,weight='bold' if b else 'normal',ha='left',va='center')
tx(.045,.96,'PERSEO     /     TRADE REPUBLIC                                   31 DIC 2026     •     SIMULAZIONE',10,grey,True)
tx(.043,.914,'F25 replica F23 sul catalogo TR',25,ink,True)
tx(.045,.875,'10.000 € iniziali   •   Un giorno di Borsa di ritardo   •   Costi inclusi, imposte escluse',12,grey)
def num(x):return f'{x:,.0f}'.replace(',','.')
for left,k,name in zip([.045,.286,.523,.76],['O','L','D','S'],['F23 e F25','F23 libera','D · Durata','S · Solo in stallo']):
    tx(left,.827,name,12,C[k],True);tx(left,.797,num(v[k][-1])+' €',18,C[k],True)
def panel(top,bot,lo,hi,levels,lim,labels,keys):
    ax=fig.add_axes([.117,bot,.824,top-bot]);ax.set_yscale('log')
    part=slice(m[lo],m[hi]+1)
    if lo==0:ax.axvspan(d[m[24]],d[m[60]],color='#eef3f6',lw=0)
    for k in keys:
        line=v[k][part]
        ax.plot(d[part],line if not lo else 100*line/line[0],lw=1.5 if not lo else 1.8,c=C[k],
                ls='--' if k=='S' else '-',alpha=.98)
    ax.set_ylim(lim);ax.yaxis.set_major_locator(FixedLocator(levels));ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:num(x)))
    ticks=list(range(lo,hi,12 if lo==0 else 6))
    ax.set_xticks(d[m[ticks]],labels);ax.set_xlim(d[m[lo]],d[m[hi]])
    ax.tick_params(length=0,pad=8,colors=grey,labelsize=11)
    ax.set_axisbelow(True);ax.grid(axis='y',color='#dce4e8',lw=.8)
    for sp in ax.spines.values():sp.set_visible(False)
tx(.045,.747,'01     Patrimonio in euro, scala logaritmica',15,ink,True)
tx(.638,.747,'In grigio il triennio 2022–24',11,grey)
panel(.713,.468,0,82,[7500,10000,15000,20000,30000,50000,75000,100000],(6200,129000),[str(t) for t in range(2020,2027)],'LDOS')
tx(.045,.394,'02     Dal 2022 al 2024, scala logaritmica',15,ink,True)
tx(.63,.394,'Base 100 a inizio 2022',11,grey)
panel(.359,.147,24,60,[80,100,125,150,200,250],(73,275),['gen 22','lug 22','gen 23','lug 23','gen 24','lug 24'],'LDOS')
tx(.045,.077,'Nei 22 mesi ordinari, S sale del 18,34% e F23 perde il 2,12%. S conserva 12 dei 13 mesi forti.',11.5,ink,True)
tx(.045,.044,'S è una prova esplorativa su F23 libera. D applica le modifiche senza la soglia finale. Chiusura al 2 novembre 2026.',11,grey)
fig.savefig(p/'Perseo_F25_log.png',dpi=180)
