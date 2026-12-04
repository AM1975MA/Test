"""Europa: confrontare capitale e drawdown su identiche aperture locali."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from panel import HERE,OUT

def run():
    nav=pd.read_csv(OUT/'nav_standard.csv.gz',parse_dates=['date']).query("market=='EU'").set_index('date')
    fig,(wealth,risk)=plt.subplots(2,1,sharex=True,figsize=(10,6.1),height_ratios=[1.6,1],layout='constrained')
    styles=[('MENSILE_INDICE','STOXX Europe 600 · EXSA','#777d83'),
            ('NATIVO_CONTROLLO','Perseo U93','#ad542c'),
            ('NATIVO_ROSA_SECONDA','Coppia per famiglie · U94','#006b66')]
    for name,label,color in styles:
        v=nav[name]
        wealth.plot(v.index,v/10000,color=color,lw=1.6,label=label)
        risk.plot(v.index,100*(v/v.cummax()-1),color=color,lw=1.3)
    for ax in (wealth,risk):
        ax.spines[['top','right']].set_visible(False)
        ax.axvline(pd.Timestamp('2024-01-02'),color='#969ca4',ls='--',lw=.8)
        ax.grid(axis='y',color='#d9dee1',lw=.6)
    wealth.legend(frameon=False,ncol=3,loc='upper left',fontsize=9)
    wealth.set_ylabel('Capitale iniziale = 1')
    risk.set_ylabel('Drawdown (%)')
    risk.xaxis.set_major_locator(mdates.YearLocator())
    risk.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    fig.suptitle('Europa  |  Stesso universo negoziabile, stesse aperture',fontsize=16,fontweight='bold',x=.08,ha='left')
    fig.savefig(HERE/'europa.png',dpi=145)
    plt.close(fig)

if __name__=='__main__':run()
