"""Static assets for a Markdown report on GitHub."""
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parent
mpl.rcParams.update({'svg.hashsalt':'perseo-ad02','svg.fonttype':'none','font.family':'DejaVu Sans','font.size':11,
                     'text.color':'#122e44','ytick.color':'#3e5a6e','xtick.color':'#3e5a6e','axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.bottom':False,'axes.spines.left':False})
blue='#165991';amber='#af4b03';green='#00776d';faint='#d7e1e9';slate='#6d8397'
markets=['USA','EU','TR']
def savefig(fig,file):
    fig.savefig(ROOT/(file+'.svg'),metadata={'Date':None})
    plt.close(fig)
def label(x):return f'{x:+.1f}'.replace('.',',').replace('-','−')
a=pd.concat([pd.read_csv(ROOT/'out'/(f'accounts{suffix}.csv')) for suffix in ('','_b')])
a=a[a.scenario=='base'].set_index(['market','rule'])
fig,axs=plt.subplots(1,3,figsize=(11.5,5.25))
fig.subplots_adjust(left=.245,right=.925,bottom=.22,top=.75,wspace=.25)
fig.text(.032,.907,'Il favorito da solo guadagna di più, ma aumenta il rischio',weight='bold',size=18)
fig.text(.032,.827,'Differenza di crescita annua composta rispetto a E14, in punti percentuali',size=12)
names=['Solo','SoloCap','C2','CLibera','KOnly','V80']
labs=['Solo favorito','Favorito e liquidità','Massimo due','Fino a dieci','Varia solo il numero','Scelta per voti']
for i,(ax,m) in enumerate(zip(axs,markets)):
    v=100*(a.loc[m].loc[names].cagr-a.loc[(m,'E14')].cagr)
    y=np.arange(len(v))[::-1]
    ax.set_xlim(-56,16);ax.set_xticks([-50,-25,0]);ax.tick_params(length=0,pad=24 if i==0 else 6,axis='y')
    ax.tick_params(length=0,pad=6,axis='x')
    ax.set_yticks(y,labs if i==0 else ['']*len(y))
    ax.set_ylim(-.6,len(v)-.4)
    ax.set_title(m if m!='TR' else 'Trade Republic',weight='bold',pad=6,fontsize=13,color='#102f48')
    ax.axvline(0,color=slate,linewidth=1,zorder=1)
    ax.grid(axis='x',color=faint,linewidth=.7,zorder=0)
    ax.barh(y,v,height=.36,color=[green if x>=0 else amber for x in v],zorder=2)
    for j,x in zip(y,v):
        ax.text(x+(1.45 if x>0 else -1.45),j,label(x),va='center',ha='left' if x>0 else 'right',size=10,weight='bold',clip_on=False)
fig.text(.032,.09,'Con il solo favorito, il calo massimo peggiora di 6,94 punti negli USA, 2,44 in Europa e 4,13 su TR.',size=11,color='#123650')
fig.text(.032,.038,'Gennaio 2022 – ottobre 2026   /   15 punti base per lato e 1 per ordine   /   Simulazioni prima delle imposte',size=10,color='#3e5a6e')
savefig(fig,'crescita')
a=pd.concat([pd.read_csv(ROOT/'out'/('plans'+s+'.csv')) for s in ('','_b')])
a=a[a.main]
fig,axs=plt.subplots(3,1,figsize=(10.5,6.8))
fig.subplots_adjust(left=.1,right=.90,top=.735,bottom=.125,hspace=.6)
fig.text(.035,.925,'Quanti ETF entrano nel piano mensile?',size=19,weight='bold')
fig.text(.035,.86,'Candidati fino a dieci. Le barre mostrano il numero di ETF scelti prima delle difese.',size=12)
for i,(ax,m) in enumerate(zip(axs,markets)):
    for r,lab,col,dx in [('V80','Voti (80%)',blue,-.21),('CLibera','Favorito e altri ETF (CLibera)',green,.21)]:
        v=a[(a.rule==r)&(a.market==m)].sort_values('month')
        assert len(v)==58
        ax.bar(np.arange(58)+dx,v.k,width=.39,color=col,label=lab,zorder=2)
    ax.set_title(m if m!='TR' else 'Trade Republic',loc='left',size=12,weight='bold',color='#123650',pad=2)
    ax.set_xlim(-.65,57.65);ax.set_ylim(0,7.7)
    ax.set_yticks([0,2,4,6]);ax.tick_params(length=0,pad=4)
    ax.set_xticks(np.arange(0,58,12),[str(k) for k in range(2022,2027)] if i==2 else ['']*5)
    ax.grid(axis='both',color=faint,linewidth=.7,zorder=0)
axs[0].legend(frameon=False,ncol=2,loc='lower center',bbox_to_anchor=(.5,1.24),fontsize=11)
fig.text(.035,.027,'58 piani per mercato. In TR le 20 revisioni aggiuntive entrano nel conto e sono escluse dal grafico.',size=10,color='#3e5a6e')
savefig(fig,'numero')
