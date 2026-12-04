"""Compare two ex-ante matched European ETFs and the subsequent analog fan."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter,MaxNLocator
import numpy as np
import pandas as pd
from trajectories import HERE,HORIZONS


def render(cache,work,out):
    inputs=pd.read_csv(work/'analoghi_eu.csv',parse_dates=['date','origin','end'])
    origin=inputs.date.iloc[0]
    forecasts=pd.read_pickle(work/'EU_forecast.pkl')
    frame=forecasts[(forecasts.method=='FORMA') & (forecasts.date==origin)].set_index('ticker')
    with np.load(cache/'EU.npz') as data:
        opening=pd.DataFrame(data['open'],index=pd.DatetimeIndex(data['dates']),columns=data['names'])
    def path(ticker,day):
        t=opening.index.get_loc(day)
        p=opening[ticker].iloc[t:t+64].to_numpy()
        return p/p[0]-1
    colors=['#006a75','#9d4622']
    fig,axes=plt.subplots(2,2,figsize=(10,6.6),sharex='col',sharey='col')
    rows=[]
    for i,(ticker,g) in enumerate(inputs.groupby('ticker',sort=True)):
        past=np.load(work/(ticker+'_past.npy'))-1
        future=path(ticker,origin)
        observed=np.array([path(r.analog,r.origin) for r in g.itertuples()])
        q=np.nanquantile(observed,[.1,.5,.9],axis=0)
        np.testing.assert_allclose(q[1,HORIZONS],frame.loc[ticker,[f'q50_{h}' for h in HORIZONS]].to_numpy(float))
        axes[i,0].plot(np.arange(-63,1),past,color=colors[i],lw=2.2)
        axes[i,0].set_ylabel(ticker,fontweight='bold')
        axes[i,1].fill_between(np.arange(64),q[0],q[2],color='#c4dce0',label='10°–90° percentile')
        axes[i,1].plot(q[1],color='#325968',ls='--',lw=1.6,label='Mediana analoghi')
        axes[i,1].plot(future,color=colors[i],lw=2.2,label='Percorso realizzato')
        for h in HORIZONS:
            j=frame.loc[ticker]
            rows.append(dict(ticker=ticker,date=origin.date(),return63=j.return63,vol63=j.vol63,
                past_maxdd=((1+past)/np.maximum.accumulate(1+past)-1).min(),day_min=int(np.argmin(past)-63),
                rank_forecast=j.score,horizon=h,median=j[f'q50_{h}'],lower=j[f'q10_{h}'],
                upper=j[f'q90_{h}'],actual=future[h]))
    for ax in axes.flat:
        ax.spines[['right','top']].set_visible(False)
        ax.tick_params(length=0,pad=5)
        ax.axhline(0,color='#68777c',lw=.8)
        ax.grid(axis='y',alpha=.18)
        ax.yaxis.set_major_formatter(PercentFormatter(1,0))
        ax.yaxis.set_major_locator(MaxNLocator(6))
    axes[0,0].set_title('63 sedute conosciute alla decisione',loc='left',fontsize=12)
    axes[0,1].set_title('63 sedute dall’apertura di acquisto',loc='left',fontsize=12)
    axes[1,0].set_xlabel('Sedute rispetto all’ultima chiusura')
    axes[1,1].set_xlabel('Sedute dopo l’apertura del 3 agosto')
    axes[1,1].legend(loc='lower left',fontsize=8,frameon=False)
    fig.suptitle('Europa  |  Due rialzi del 12–13% con storie diverse',fontsize=17,fontweight='bold',x=.08,ha='left')
    fig.text(.08,.917,'Decisione del 3 agosto 2026. A sinistra ogni curva parte dalla stessa base. A destra la base riparte dall’apertura.',fontsize=9)
    fig.subplots_adjust(hspace=.16,wspace=.25,top=.835,left=.1,right=.97,bottom=.1)
    fig.savefig(HERE/'traiettorie_eu.png',dpi=150,bbox_inches='tight',facecolor='white')
    plt.close(fig)
    pd.DataFrame(rows).to_csv(out/'esempio_eu.csv',index=False)
    inputs.to_csv(out/'analoghi_eu.csv',index=False)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('cache',type=Path)
    args.add_argument('work',type=Path)
    args.add_argument('--out',type=Path,default=HERE/'results')
    opt=args.parse_args()
    render(opt.cache,opt.work,opt.out)
