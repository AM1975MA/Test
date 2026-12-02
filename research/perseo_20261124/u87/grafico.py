"""Confronto dei drawdown giornalieri alle aperture, ricostruito dai tre conti netti."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd

HERE=Path(__file__).resolve().parent


def main():
    data=pd.read_csv(HERE/'NAV.csv.gz',parse_dates=['date'])
    fig,axes=plt.subplots(3,1,figsize=(11,7.4),sharex=True,sharey=True)
    styles=[('U75','#45474b','U75'),('settimanale','#d45925','Riserva controllata ogni settimana'),
            ('mensile','#0d7182','Riserva controllata ogni mese')]
    for ax,(code,title) in zip(axes,[('USA','USA'),('EU','Europa'),('TR','Trade Republic')]):
        for method,color,label in styles:
            nav=data.loc[(data.market==code)&(data.method==method)].set_index('date').nav.sort_index()
            ax.plot(nav.index,nav/nav.cummax()-1,lw=1.1,color=color,label=label)
        ax.set_title(title,loc='left',size=11,weight='bold',pad=2)
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.set_yticks([-.30,-.20,-.10,0]);ax.set_ylim(-.322,.008)
        ax.grid(axis='y',color='#d8dfe0',lw=.6)
        ax.spines[['left','right','top']].set_visible(False)
        ax.spines['bottom'].set_color('#9ca5a6');ax.tick_params(length=0,labelsize=9,pad=3)
        ax.margins(x=0)
    axes[-1].xaxis.set_major_locator(mdates.YearLocator());axes[-1].xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    fig.subplots_adjust(left=.085,right=.983,top=.835,bottom=.075,hspace=.38)
    fig.text(.085,.965,'Perseo · Drawdown rispetto al massimo precedente',fontsize=17,weight='bold')
    fig.text(.085,.922,'2 gennaio 2020 – 13 novembre 2026  |  NAV alle aperture locali, 15 pb per lato e ticket simulati',fontsize=10,color='#414d51')
    handles,labels=axes[0].get_legend_handles_labels();fig.legend(handles,labels,ncol=3,loc='upper left',bbox_to_anchor=(.08,.913),frameon=False,fontsize=9)
    fig.savefig(HERE/'DRAWDOWN.png',dpi=150,facecolor='white');plt.close(fig)


if __name__=='__main__':
    main()
