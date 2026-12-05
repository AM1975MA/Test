"""Fixed European example; choose the last complete EXSA.DE origin common to all runs."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

def chart(centre,curves,width,out,cache):
    c=pd.read_csv(centre/'EU/esempi_EXSA.csv.gz')
    k=pd.read_csv(curves/'EU/esempi_EXSA.csv.gz')
    w=pd.read_csv(width/'EU/ampiezza_EXSA.csv.gz')
    origin=max(set(c.origine)&set(k.origine)&set(w.origine))
    values=c[(c.origine==origin)&(c.metodo=='storico_totale')].sort_values('h')
    bend=k[(k.origine==origin)&k.metodo.str.startswith('curva_')].sort_values('h')
    assert len(values)==len(bend)==21
    envelope=w[(w.origine==origin)&(w.metodo=='vol21')].iloc[0]
    h=np.arange(22)
    upper=np.expm1(envelope.q*np.sqrt(h));lower=np.expm1(-envelope.q*np.sqrt(h))
    future=np.r_[0,values.realizzato]; forecast=np.r_[0,values.previsto]; other=np.r_[0,bend.previsto]
    pd.DataFrame({'origine':origin,'esito_a_21':envelope.fine,'seduta':h,'effettivo':future,'storico':forecast,'curvatura':other,'limite_inf':lower,'limite_sup':upper}).to_csv(out/'esempio_EXSA.csv',index=False)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    with np.load(cache/'EU.npz') as raw:
        i=pd.DatetimeIndex(raw['dates']).get_loc(pd.Timestamp(origin));j=pd.Index(raw['names']).get_loc('EXSA.DE')
        past=raw['close'][i-60:i+1,j]/raw['close'][i,j]-1
    fig,(left,ax)=plt.subplots(1,2,sharey=True,width_ratios=[1,1.8],figsize=(10,4.7),layout='constrained')
    left.plot(np.arange(-60,1),past,color='#172f46',lw=2)
    left.axhline(0,color='#87929e',lw=.8);left.grid(axis='y',alpha=.2)
    left.set(xlim=(-60,0),xticks=[-60,-40,-20,0],xlabel='Sedute prima della previsione',ylabel='Variazione rispetto alla chiusura iniziale')
    left.set_title('Traiettoria già osservata',loc='left',fontsize=11)
    fig.suptitle(f'EXSA.DE  ·  previsione alla chiusura del {pd.Timestamp(origin):%d/%m/%Y}',fontweight='bold',fontsize=15)
    ax.fill_between(h,lower,upper,color='#dcebf6',label='Fascia simultanea nominale 80%')
    ax.axhline(0,color='#87929e',lw=.8)
    ax.plot(h,future,color='#172f46',lw=2.4,label='Percorso realizzato')
    ax.plot(h,forecast,color='#bc542b',lw=2,label='Profilo storico per ETF')
    ax.plot(h,other,color='#815fa5',lw=1.6,linestyle='--',label='Profilo con curvatura')
    ax.set_title('Previsione e 21 chiusure successive',loc='left',fontsize=11)
    ax.set(xlabel='Sedute dalla previsione',xlim=(0,21),xticks=[0,5,10,15,21])
    ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0));ax.grid(axis='y',alpha=.2)
    ax.legend(loc='lower left',fontsize=8,ncol=2);fig.savefig(out.parent/'traiettoria_EXSA.png',dpi=180)
    plt.close(fig)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('centre','curves','width','out','cache'):a.add_argument(arg,type=Path)
    p=a.parse_args();chart(p.centre,p.curves,p.width,p.out,p.cache)
