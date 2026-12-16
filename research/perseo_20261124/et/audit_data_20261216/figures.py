"""Static figures for the GitHub Markdown review."""
from audit import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
mpl.rcParams.update({'svg.hashsalt':'perseo-ad01','svg.fonttype':'none','font.family':'DejaVu Sans','font.size':11,
                     'text.color':'#122e44','ytick.color':'#3e5a6e','xtick.color':'#3e5a6e','axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.bottom':False,'axes.spines.left':False})
blue='#165991';amber='#ab4900';green='#00776d';faint='#d7e1e9'
def savefig(fig,file):
    fig.savefig(HERE/(file+'.svg'),metadata={'Date':None})
    plt.close(fig)
def label(x):return f'{x:+.2f}'.replace('.',',').replace('-','−')
a=pd.read_csv(OUT/'months.csv').query("model=='E14' and ref=='UNICA'")
fig,axs=plt.subplots(3,1,figsize=(11,7.5))
fig.subplots_adjust(left=.1,right=.88,top=.81,bottom=.115,hspace=.46)
fig.text(.035,.937,'Tre mesi spiegano gran parte del vantaggio di E14',weight='bold',size=20)
fig.text(.035,.892,'Scarto cumulato rispetto a UNICA in punti logaritmici. Ogni pannello ha una scala propria.',size=12)
for i,(ax,m) in enumerate(zip(axs,MARKETS)):
    t=a[a.market==m].set_index('month').loc[M]
    y=np.r_[0,t.log_pp.cumsum()];v=np.r_[0,t.log_pp.where(~t.top3,0).cumsum()]
    ax.grid(axis='y',color=faint,linewidth=.7)
    ax.axhline(0,color='#899fab',lw=.8)
    ax.plot(y,color=blue,lw=2.6,label='Tutti i mesi')
    ax.plot(v,color=amber,lw=2.1,ls='--',label='Senza i tre scarti migliori per paniere')
    j=np.where(t.top3)[0]+1;ax.scatter(j,y[j],s=42,zorder=4,c=blue,edgecolor='white')
    ax.set_xticks(np.arange(0,58,12),[str(k) for k in range(2022,2027)] if i==2 else ['']*5)
    ax.set_xlim(0,59);ax.margins(y=.1);ax.yaxis.set_major_locator(MaxNLocator(4))
    ax.tick_params(length=0,pad=6)
    ax.set_title(m if m!='TR' else 'Trade Republic',loc='left',size=13,pad=3,fontweight='bold',color='#122e44')
    for s,c in [(y,blue),(v,amber)]:ax.text(59.3,s[-1],label(s[-1]),ha='left',va='center',color=c,weight='bold',size=12)
axs[0].legend(frameon=False,ncol=2,loc='lower center',bbox_to_anchor=(.5,1.08),fontsize=11)
fig.text(.035,.025,'Gennaio 2022 – ottobre 2026    /    Omissione contabile dei differenziali, a operazioni invariate.',size=10,color='#3e5a6e')
savefig(fig,'concentrazione')
f=pd.read_csv(OUT/'sensitivity_bands.csv').query('block==6')
fig,axs=plt.subplots(1,2,figsize=(11.2,4.45))
fig.subplots_adjust(left=.094,right=.972,top=.66,bottom=.245,wspace=.23)
fig.text(.035,.897,'Il vantaggio della coppia e quello del favorito',weight='bold',size=19)
fig.text(.035,.814,'51 mesi comuni  ·  Differenze medie fra rendimenti semplici, in punti percentuali per piano',size=12)
for j,(ax,k,heading,c) in enumerate(zip(axs,['pair_excess_pp','gap_pp'],['Coppia 50/50 meno media della rosa','Favorito meno secondo ETF'],[green,blue])):
    sub=f[f.metric==k].set_index('market').loc[list(MARKETS)]
    ax.set_title(heading,loc='left',weight='bold',size=12,pad=13,color='#122e44')
    ax.axvline(0,color='#758897',ls='--',lw=1.3);ax.set_xlim(-5,10);ax.set_ylim(-.48,2.6)
    ax.set_xticks([-5,0,5,10]);ax.set_yticks([2,1,0],MARKETS)
    ax.grid(axis='x',color=faint,linewidth=.7);ax.tick_params(length=0,pad=6)
    for i,(_,r) in enumerate(sub.iterrows()):
        y=2-i;v=r['mean'];ax.plot([r.low,r.high],[y,y],color=c,lw=2.5)
        ax.scatter([v],[y],c=c,s=70,zorder=3,edgecolor='white')
        ax.text(v,y+.18,label(v),size=11,color=c,weight='bold',ha='center')
fig.text(.035,.081,'Bande simultanee al 95% sui sei confronti. Blocchi di sei mesi. Controllo retrospettivo D2 senza costi né stop.',size=10)
savefig(fig,'coppia')
