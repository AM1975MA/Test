"""Sintesi grafica F23 con capitale in scala logaritmica."""
from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FuncFormatter,NullLocator
from matplotlib.dates import YearLocator,DateFormatter
from matplotlib.lines import Line2D
import sys
base=Path('f23/risultati')
from criteri import eta
navy='#102e4c';blue='#30609d';teal='#007c73';pale='#edf4f6';gray='#526b7f';light='#d8e2e8';red='#bd3948';gold='#aa5707'
colors={'Z':navy,'E':red,'X':teal}
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':gray,'ytick.color':gray,'xtick.labelsize':10,'ytick.labelsize':10})
fig=plt.figure(figsize=(11,15.2),facecolor='white')
with np.load('sim8/TR_mercato.npz') as e:days,mo=e['days'],e['mo']
with np.load('sim23/TR_nav.npz') as z,np.load('sim23x/TR_nav.npz') as old:V={k:old['lungo_FULL_c1_E'] if k=='X' else z['lungo_FULL_c1_'+k] for k in colors}
y=pd.read_csv(base/'stallo.csv').query("area=='TR' and scenario=='c1'").set_index('regola')
y.loc['X']=pd.read_csv('f23/doppia/stallo.csv').query("area=='TR' and scenario=='c1' and regola=='E'").iloc[0]
def txt(x,y,s,c=navy,size=11,bold=0,ha='left'):
    fig.text(x,y,s,ha=ha,va='center',color=c,fontsize=size,weight='bold' if bold else 'normal')
def pct(x):return ('%+.2f%%'%x).replace('.',',').replace('-','−')
txt(.06,.966,'PERSEO    /    F23                                     TRADE REPUBLIC     •     BASE A UNA SEDUTA',teal,11,1)
txt(.06,.930,'Cambiare ETF nei mercati poco mobili',navy,24,1)
txt(.06,.901,'E consente di attendere in calma o in stallo. La verifica X, aggiunta dopo il test, richiede entrambe le condizioni.',gray,10.8)
for x,k,desc in zip([.06,.35,.645],colors,['Z  ·  riferimento','E  ·  prova principale','X  ·  calma e stallo']):
    fig.add_artist(Line2D([x,x+.044],[.868,.868],transform=fig.transFigure,lw=3,color=colors[k]))
    txt(x+.058,.868,desc,colors[k],11.7,1)
def graf(bot,he,start,end,cuts,labels,ticks,ylim):
    a=mo[start];b=mo[end];ax=fig.add_axes([.09,bot,.75,he])
    ax.set_yscale('log');ax.set_ylim(*ylim);ax.set_xlim(days[a],days[b])
    ax.yaxis.set_major_locator(FixedLocator(ticks));ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:str(round(x))))
    ax.set_xticks(days[mo[cuts]],labels)
    ax.grid(axis='y',color=light);ax.tick_params(length=0,pad=8);ax.axhline(100,color=gray,lw=1,ls='--')
    if end==82:ax.axvspan(days[mo[24]],days[mo[60]],color='#e8f1f5',zorder=-2)
    if end==60:ax.axvspan(days[mo[47]],days[mo[48]],color='#faeacd',zorder=-2)
    values={}
    for k in ['X','Z','E']:
        sl=slice(a,b+1);v=100*V[k][sl]/V[k][a];values[k]=v[-1]
        ax.plot(days[sl],v,color=colors[k],lw=1.5 if k=='Z' else 1.3,alpha=.93,ls=(0,(4,2)) if k=='E' else '-')
    last=-1
    for k in sorted(colors,key=lambda t:values[t]):
        v=values[k];f=(np.log(v)-np.log(ylim[0]))/np.log(ylim[1]/ylim[0])
        loc=max(last+.096,f);last=loc
        ax.annotate(k+'  '+pct(v-100),(days[b],v),xycoords='data',xytext=(1.03,loc),textcoords='axes fraction',
            color=colors[k],weight='bold',size=10.4,va='center',arrowprops=dict(arrowstyle='-',color=colors[k],lw=.85))
    return ax
txt(.06,.825,'01    Storico intero  ·  gennaio 2020 – ottobre 2026',navy,14,1)
ax=graf(.64,.163,0,82,[0,12,24,36,48,60,72],range(2020,2027),[80,100,150,200,300,500,800,1000],(73,1620))
ax.text(days[mo[42]],890,'2022–24',ha='center',color=gray,size=10,weight='bold')
txt(.06,.591,'02    Il triennio  ·  gennaio 2022 – dicembre 2024',navy,14,1)
ax=graf(.427,.142,24,60,[24,30,36,42,48,54,60],['gen 22','lug 22','gen 23','lug 23','gen 24','lug 24','gen 25'],[90,100,125,150,200,250,300],(83,344))
ax.text(days[mo[47]-9],217,'Dicembre 2023',ha='right',va='center',fontsize=10,color=gold,weight='bold')
txt(.06,.377,'03    Prima del balzo  ·  gennaio 2022 – novembre 2023',navy,14,1)
ax=graf(.224,.132,24,47,[24,30,36,42,47],['gen 22','lug 22','gen 23','lug 23','dic 23'],[90,95,100,105,110,115,120],(86,125))
txt(.06,.177,'04    Sedute in stallo e rendimento degli ordinari',navy,14,1)
for x,t in zip([.06,.348,.545,.75],['Regola','Stallo su 36 mesi','Stallo su 82 mesi','22 mesi ordinari']):
    txt(x,.149,t,gray,10,1)
for i,(k,l) in enumerate(zip('ZEXT',['Z  ·  riferimento','E  ·  prova principale','X  ·  calma e stallo','T  ·  confronto F22'])):
    z=y.loc[k]
    for x,v in zip([.06,.348,.545,.75],[l,str(z.stallo),str(z.stallo82),pct(z.ordinari)]):
        txt(x,.129-.017*i,v,colors.get(k,gold),11.1,1)
txt(.06,.058,'Capitale in scala logaritmica, base 100 a inizio finestra. I rendimenti finali sono cumulati. Costi inclusi, imposte escluse.',gray,9.3)
txt(.06,.041,'Lo stallo conta le sedute dal 63° giorno di borsa sotto il massimo storico. Gli ordinari escludono luglio 2022 a consuntivo.',gray,9.3)
txt(.06,.024,'Ultimo saldo al 2 novembre 2026. E e X coincidono fino al 2023. Simulazioni su periodi già esaminati, prive di conferma indipendente.',gray,9.3)
fig.savefig(Path(sys.argv[1]) if len(sys.argv)>1 else 'out/Perseo_F23_log.png',dpi=180)
