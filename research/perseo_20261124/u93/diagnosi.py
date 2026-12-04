"""Path attribution and loss episodes for the control and the two different objectives."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from market import HERE, MARKETS, OUT
from run import save


def run():
    nav=pd.read_csv(OUT/'nav_giornaliero_standard.csv.gz',parse_dates=['date'])
    orders=pd.read_csv(OUT/'ordini_standard.csv.gz')
    colors={'CONTROLLO':'#334155','VOL_STOP':'#00796f','TREND':'#ac4e17'}
    labels={'CONTROLLO':'Controllo','VOL_STOP':'Stop adattivo','TREND':'Filtro di tendenza'}
    episodes=[]
    fig,axes=plt.subplots(2,3,figsize=(11.6,5.6),sharex='col',layout='constrained')
    for col,market in enumerate(MARKETS):
        g=nav[nav.market.eq(market)].set_index('date')
        top,bot=axes[:,col]
        for rule,color in colors.items():
            wealth=g[rule]
            draw=wealth/wealth.cummax()-1
            trough=draw.idxmin();peak=wealth.loc[:trough].idxmax()
            cycles=wealth.loc[trough:];recovered=cycles[cycles>=wealth.loc[peak]]
            episodes.append(dict(market=market,method=rule,peak=peak,trough=trough,maxdd=draw.min(),
                                   recovered=recovered.index[0] if len(recovered) else pd.NaT))
            top.plot(g.index,wealth/10000,color=color,label=labels[rule],lw=1.15)
            bot.plot(g.index,draw*100,color=color,lw=1.05)
        for ax in (top,bot):
            ax.grid(axis='y',color='#e1e4e6',lw=.6)
            ax.axvline(pd.Timestamp('2024-01-02'),color='#76818b',ls='--',lw=.75)
            ax.spines[['top','right']].set_visible(False)
            ax.xaxis.set_major_locator(mdates.YearLocator(2))
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        top.set_ylim(.45,5.25);bot.set_ylim(-50,2)
        top.set_title({'EU':'Europa','TR':'Trade Republic','USA':'USA'}[market],loc='left',fontweight='bold')
    axes[0,0].set_ylabel('Capitale iniziale = 1')
    axes[1,0].set_ylabel('Drawdown (%)')
    axes[0,0].legend(frameon=False,fontsize=8,loc='upper left')
    fig.suptitle('Perseo U93  |  Stesse coppie di ETF, tre regole di gestione',fontsize=15,fontweight='bold')
    fig.savefig(HERE/'capitale_drawdown.png',dpi=135)
    plt.close(fig)
    save(pd.DataFrame(episodes),OUT/'episodi.csv')
    # Compare actual stop dates, and locate months that account for the difference.
    scope=orders[orders.method.isin(['CONTROLLO','VOL_STOP']) & orders.kind.eq('STOP')]
    events=scope.pivot(index=['market','date','ticker'],columns='method',values='price').reset_index()
    save(events,OUT/'eventi_stop.csv')
    m=pd.read_csv(OUT/'rendimenti_mensili.csv.gz').query('bps==15 and lag==0 and slip==0').copy()
    m['log_relative']=np.log1p(m.VOL_STOP)-np.log1p(m.CONTROLLO)
    m['year']=m.date.str.slice(0,4)
    records=[]
    for (market,year),s in m.groupby(['market','year']):
        hi=s.loc[s.log_relative.idxmax()];lo=s.loc[s.log_relative.idxmin()]
        records.append(dict(market=market,year=year,months=len(s),return_control=np.prod(1+s.CONTROLLO)-1,
            return_adaptive=np.prod(1+s.VOL_STOP)-1,log_relative=s.log_relative.sum(),best_month=hi.date,
            best_log_delta=hi.log_relative,worst_month=lo.date,worst_log_delta=lo.log_relative))
    save(pd.DataFrame(records),OUT/'contributo_annuale.csv')


if __name__=='__main__':run()
