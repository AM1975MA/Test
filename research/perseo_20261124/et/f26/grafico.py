"""Curve di portafoglio giornaliere su scala logaritmica."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
import numpy as np
from matplotlib.dates import date2num
C={'O':'#214b81','E':'#b84224','B':'#007b67','D':'#9160a3'}
ink='#142f42';grey='#496479'
p=Path('out');p.mkdir(exist_ok=True)
with np.load('sim8/TR_mercato.npz') as z:d=z['days'].astype('datetime64[D]');m=z['mo']
with np.load('sim26/TR/FULL_conti.npz') as z:v={s:{k:z[s+'_'+k] for k in 'OBDE'} for s in ['c1','c2']}
fig=plt.figure(figsize=(11.4,12.4),facecolor='white')
def tx(x,y,txt,size=12,c=ink,b=False):
    fig.text(x,y,txt,color=c,fontsize=size,weight='bold' if b else 'normal',ha='left',va='center')
tx(.045,.96,'PERSEO     /     TRADE REPUBLIC                                   31 DIC 2026     •     SIMULAZIONE',10,grey,True)
tx(.043,.914,'F26 cambia esito con una seduta in più',23,ink,True)
tx(.045,.875,'10.000 € iniziali   •   Scala logaritmica   •   Costi inclusi, imposte escluse',12,grey)
def num(x):return f'{x:,.0f}'.replace(',','.')
for left,k,name in zip([.045,.286,.523,.76],['O','B','D','E'],['F23 originale','B · Lista fissa','D · Persistenza','E · Adattiva']):
    tx(left,.831,name,12,C[k],True)
    tx(left,.802,num(v['c1'][k][-1])+' €',18,C[k],True)
    tx(left,.774,num(v['c2'][k][-1])+' €',14,C[k])
def panel(sc,box,lo,hi,levels,lim,labels,keys):
    ax=fig.add_axes(box);ax.set_yscale('log')
    part=slice(m[lo],m[hi]+1)
    if lo==0:ax.axvspan(d[m[24]],d[m[60]],color='#eef3f6',lw=0)
    for k in keys:
        line=v[sc][k][part]
        ax.plot(d[part],line if not lo else 100*line/line[0],lw=1.5 if not lo else 1.8,c=C[k],
                ls='--' if k=='B' else '-',alpha=.98)
    ax.set_ylim(lim);ax.yaxis.set_major_locator(FixedLocator(levels));ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:num(x)))
    ticks=list(range(lo,hi,12 if lo==0 else 12))
    ax.set_xticks(d[m[ticks]],labels);ax.set_xlim(d[m[lo]],d[m[hi]])
    ax.tick_params(length=0,pad=8,colors=grey,labelsize=11)
    ax.set_axisbelow(True);ax.grid(axis='y',color='#dce4e8',lw=.8)
    for sp in ax.spines.values():sp.set_visible(False)
tx(.045,.736,'Saldi finali con una seduta di ritardo nella prima riga e due nella seconda.',10.5,grey)
tx(.045,.683,'01     Patrimonio in euro con una seduta di ritardo',15,ink,True)
tx(.72,.683,'In grigio il 2022–24',10,grey)
panel('c1',[.117,.414,.825,.238],0,82,[7500,10000,15000,20000,30000,50000,75000,100000],(6700,127000),[str(t) for t in range(2020,2027)],'DEOB')
tx(.045,.349,'02     Dal 2022 al 2024',15,ink,True)
tx(.60,.349,'Base 100 al primo giorno del 2022',11,grey)
for sc,left,lab in [('c1',.106,'Una seduta di ritardo'),('c2',.567,'Due sedute di ritardo')]:
    tx(left,.308,lab,11.5,grey,True)
    panel(sc,[left,.127,.37,.16],24,60,[85,100,125,150,200,250,300],(77,319),['2022','2023','2024'],'DEOB')
tx(.045,.063,'Nei 22 mesi ordinari la lista fissa rende +18,34% e +15,47%. La variante adattiva rende −16,63% e +7,11%.',11,ink,True)
tx(.045,.033,'Storico già esaminato, con chiusura il 2 novembre 2026. Le curve si sovrappongono fino al 2022.',10.5,grey)
fig.savefig(p/'Perseo_F26_log.png',dpi=180)
