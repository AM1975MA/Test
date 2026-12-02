from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

HERE=Path(__file__).resolve().parent
nav=pd.read_csv(HERE/'NAV_STORIA.csv.gz',parse_dates=['date'])
fig,axes=plt.subplots(3,1,figsize=(10,7.3),sharex=True,sharey=True)
variants=[('U75','#25344a','U75'),('settimanale','#ba6932','Riserva settimanale'),('mensile','#08796e','Riserva mensile')]
for ax,(market,label) in zip(axes,[('USA','USA'),('EU','Europa'),('TR','Trade Republic')]):
    g=nav[nav.market==market].pivot(index='date',columns='method',values='nav')
    for key,color,legend in variants:
        dd=100*(g[key]/g[key].cummax()-1)
        ax.plot(dd.index,dd,lw=1,color=color,label=legend,alpha=.93)
    ax.set_title(label,loc='left',size=11,weight='bold')
    ax.set_ylim(-30,1)
    ax.set_yticks([-30,-20,-10,0],['−30%','−20%','−10%','0%'])
    ax.grid(axis='y',color='#d9dee4',lw=.6)
    ax.spines[['top','right','bottom','left']].set_visible(False)
    ax.tick_params(length=0)
axes[-1].xaxis.set_major_locator(mdates.YearLocator())
axes[-1].xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
axes[-1].set_xlim(nav.date.min(),nav.date.max())
fig.subplots_adjust(top=.85,bottom=.07,hspace=.38,left=.085,right=.97)
fig.text(.083,.95,'Perdita dal massimo precedente',fontsize=18,weight='bold')
fig.text(.083,.915,'Valore del conto alle aperture locali dal 2 gennaio 2020 al 13 novembre 2026',fontsize=10,color='#445369')
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper right',bbox_to_anchor=(.975,.902),ncol=3,frameon=False,fontsize=9)
fig.savefig(HERE/'DRAWDOWN_STORIA.png',dpi=150)
