"""Sintesi grafica F21 con capitale in scala logaritmica."""
from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
from matplotlib.dates import YearLocator,DateFormatter
from matplotlib.lines import Line2D
import sys
base=Path('f21/risultati')
from criteri import eta
navy='#102e4c';blue='#30609d';teal='#007c73';pale='#edf4f6';gray='#526b7f';light='#d8e2e8';red='#bd3948';gold='#aa5707'
colors={'Z':navy,'p':teal,'P':red};lab={'Z':'Z  ·  riferimento','p':'F20 P','P':'F21 P'}
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':gray,'xtick.color':gray,'ytick.color':gray,'xtick.labelsize':10,'ytick.labelsize':10})
fig=plt.figure(figsize=(11,14.4),facecolor='white')
with np.load('sim8/TR_mercato.npz') as e:days,mo=e['days'],e['mo']
with np.load('sim21/TR_nav.npz') as z,np.load('sim20/TR_nav.npz') as f:
    V={'Z':z['lungo_FULL_c1_Z'],'p':f['lungo_FULL_c1_P'],'P':z['lungo_FULL_c1_P']}
y=pd.read_csv(base/'stallo.csv').query("area=='TR' and scenario=='c1'").set_index('regola')
def txt(x,y,s,c=navy,size=11,bold=0,ha='left'):
    fig.text(x,y,s,ha=ha,va='center',color=c,fontsize=size,weight='bold' if bold else 'normal')
def pct(x):return ('%+.2f%%'%x).replace('.',',').replace('-','−')
a,b=mo[24],mo[60]
txt(.065,.963,'PERSEO     /     F21                                    TRADE REPUBLIC     •     BASE A UNA SEDUTA',teal,11,1)
txt(.065,.923,'Quanto dura davvero la stagnazione?',navy,25,1)
txt(.065,.890,'Il recupero del massimo richiede 497 giorni con Z e 614 con F21. Il rialzo di dicembre 2023 cambia la scala.',gray,11)
for x,k in zip([.065,.391,.646],colors):
    fig.add_artist(Line2D([x,x+.044],[.854,.854],transform=fig.transFigure,lw=3,color=colors[k]))
    txt(x+.058,.854,lab[k],colors[k],12,1)
def graf(y0,he,b2,cuts,ticks,ylim,endpoints):
    ax=fig.add_axes([.09,y0,.772,he]);ax.set_yscale('log');ax.set_ylim(*ylim);ax.set_xlim(days[a],days[mo[b2]])
    ax.yaxis.set_major_locator(FixedLocator(ticks));ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:str(round(x))))
    ax.set_xticks(days[mo[cuts]],['gen '+str(20+i//12) if not i%12 else ('lug '+str(20+i//12) if i%12==6 else 'dic 23') for i in cuts])
    ax.grid(axis='y',color=light);ax.tick_params(length=0,pad=8);ax.axhline(100,color=gray,lw=1,ls='--')
    if b2==60:ax.axvspan(days[mo[47]],days[mo[48]],color='#faeacd',zorder=-2)
    for k in colors:
        sl=slice(a,mo[b2]+1);v=100*V[k][sl]/V[k][a]
        ax.plot(days[sl],v,color=colors[k],lw=1.6 if k=='P' else 1.4)
        ax.annotate(pct(v[-1]-100),(days[mo[b2]],v[-1]),xytext=(8,endpoints[k]),textcoords='offset points',
            color=colors[k],weight='bold',size=11,va='center',arrowprops=dict(arrowstyle='-',color=colors[k],lw=.8))
    return ax
txt(.065,.814,'01    Prima del balzo  ·  gennaio 2022 – novembre 2023',navy,14,1)
ax=graf(.624,.166,47,[24,30,36,42,47],[90,95,100,105,110],(86,114),dict(Z=0,p=0,P=0))
ax.axvspan(np.datetime64('2022-04-21'),np.datetime64('2023-08-31'),color='#e7eff4',alpha=.6,zorder=-2)
txt(.065,.579,'In azzurro il tempo impiegato da Z per recuperare il massimo del 21 aprile 2022, fino al 31 agosto 2023.',gray,10.6)
txt(.065,.542,'02    I tre anni insieme  ·  gennaio 2022 – dicembre 2024',navy,14,1)
ax=graf(.352,.164,60,[24,30,36,42,48,54,60],[90,100,125,150,200,250],(83,280),dict(Z=0,p=14,P=-9))
ax.text(days[mo[47]-8],205,'Dicembre 2023\nZ   +45,64%',ha='right',va='center',fontsize=10,color=gold,weight='bold')
txt(.065,.305,'Capitale giornaliero in scala logaritmica, base 100 il 3 gennaio 2022. La fascia gialla evidenzia dicembre 2023.',gray,10.6)
txt(.065,.27,'03    Sedute di stallo  ·  dal 63° giorno di borsa sotto il massimo',navy,14,1)
ax=fig.add_axes([.145,.162,.70,.088]);ax.set_xlim(days[a],days[b]);ax.set_ylim(-.5,2.5)
for i,k in enumerate(colors):
    u=2-i;days0=days[a:b+1]
    ax.fill_between(days0,u-.25,u+.25,color=pale)
    z=eta(V[k])[a+1:b+1]>=63;assert z.sum()==y.loc[k,'stallo']
    for i0,i1 in np.where(np.diff(np.r_[False,z,False].astype(int)))[0].reshape(-1,2):
        ax.fill_between([days0[i0],days0[i1]],u-.25,u+.25,color=colors[k])
    ax.text(-.015,u,lab[k].split('  ')[0],transform=ax.get_yaxis_transform(),ha='right',va='center',color=colors[k],size=11,weight='bold')
    ax.text(1.015,u,f'{z.sum()} / {b-a}',transform=ax.get_yaxis_transform(),ha='left',va='center',color=colors[k],size=11,weight='bold')
for i in [36,48]:ax.axvline(days[mo[i]],color=gray,lw=.8,ls=':')
ax.set_xticks(days[mo[[30,42,54]]],['2022','2023','2024']);ax.set_yticks([]);ax.tick_params(length=0)
txt(.065,.115,'Nei 22 mesi ordinari Z perde il 5,25%, F20 l’1,33% e F21 il 7,18%.',navy,14,1)
txt(.065,.087,'F21 riduce il calo massimo del triennio dal 17,77% al 14,60%. Il recupero avviene più tardi e a un livello diverso.',gray,10.7)
txt(.065,.054,'Simulazione con costi inclusi, imposte escluse. Mesi tra prime aperture. Massimo storico dal 2020.',gray,9.8)
txt(.065,.036,'I 22 ordinari escludono luglio 2022 a consuntivo. Le curve includono tutti i mesi. Dati Perseo F13, F20 e F21.',gray,9.8)
fig.savefig(Path(sys.argv[1]) if len(sys.argv)>1 else 'out/Perseo_F21_log.png',dpi=180)
