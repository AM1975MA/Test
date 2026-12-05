from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from valuta import paired,read,audit_prefix

def check(full,prefix,central,out):
    choice=json.loads((out/'scelta_analoghi.json').read_text());rule=f"curva{choice['finestra']}_k{choice['vicini']}"
    comparisons=[];checks=[];summary=[]
    for m in ['EU','USA','TR']:
        d=read(full,m,'analoghi_origini.csv.gz');orig=read(central,m,'origini.csv.gz')
        base=d.query("metodo=='storico_totale'").reset_index(drop=True)
        other=orig.query("metodo=='storico_totale'").reset_index(drop=True)
        assert base.origine.equals(other.origine) and np.allclose(base.errore,other.errore,atol=1e-10)
        for metric in ['errore','errore_forma']:
            for alt in ['storico_totale','inversa']:
                comparisons.append((m,rule,alt,metric,*paired(d,metric,rule,alt)))
        for model,g in d.groupby('metodo'):
            summary.append((m,model,len(g),g.famiglie.sum(),g.con_archivio.sum(),g.errore.mean(),g.errore_forma.mean(),g.direzione21.mean()))
        checks.extend(audit_prefix(m,full,prefix,['analoghi_origini.csv.gz','analoghi_impronte.csv']))
    pd.DataFrame(comparisons,columns='mercato modello controllo misura riduzione lim_inf lim_sup'.split()).to_csv(out/'analoghi_appaiati.csv',index=False)
    pd.DataFrame(summary,columns='mercato metodo date esempi con_archivio errore errore_forma direzione21'.split()).to_csv(out/'conferma_analoghi.csv',index=False)
    pd.DataFrame(checks,columns='mercato file righe_identiche'.split()).to_csv(out/'verifica_prefisso_analoghi.csv',index=False)

def plot(full,out,cache):
    from dati import History
    hist=History('EU',cache,'2026-11-02');j=hist.tickers.get_loc('EXSA.DE')
    length=json.loads((out/'scelta_analoghi.json').read_text())['finestra']
    path=read(full,'EU','analoghi_EXSA.csv.gz');origin=path.origine.max()
    current=hist.dates.get_loc(pd.Timestamp(origin))
    near=read(full,'EU','precedenti_EXSA.csv.gz')
    near=near[near.origine==origin]
    near.to_csv(out/'precedenti_esempio_EXSA.csv',index=False)
    ts=[hist.dates.get_loc(pd.Timestamp(x)) for x in near.precedente]
    log=hist.log[:,j];target_scale=max(.002,np.std(np.diff(log[current-63:current+1]),ddof=1))
    steps=np.arange(-length,1);tau=np.arange(22)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,(left,right)=plt.subplots(1,2,figsize=(10,4.6),layout='constrained')
    def shape(t):
        values=log[t-length:t+1];v=max(.002,np.std(np.diff(log[t-63:t+1]),ddof=1))
        return (values-np.linspace(values[0],values[-1],len(values)))/(v*np.sqrt(length))
    for k,t in enumerate(ts):
        left.plot(steps,shape(t),color='#9bc1d1',alpha=.5,lw=.8,label='Precedenti selezionati' if k==0 else None)
        v=max(.002,np.std(np.diff(log[t-63:t+1]),ddof=1))
        delta=(log[t:t+22]-log[t])/v*target_scale
        right.plot(tau,np.expm1(delta),color='#9bc1d1',alpha=.45,lw=.8,label='Esiti dei precedenti' if k==0 else None)
    left.plot(steps,shape(current),color='#194768',lw=2.3,label='Forma corrente')
    g=path[(path.origine==origin)&path.metodo.str.startswith('curva')].sort_values('h')
    right.plot(tau,np.r_[0,g.previsto],color='#9d3d13',lw=2,ls='--',label='Previsione dagli analoghi')
    right.plot(tau,np.r_[0,g.realizzato],color='#194768',lw=2.4,label='Esito realizzato')
    left.set(xlabel='Sedute rispetto alla previsione',ylabel='Scostamento standardizzato dalla retta',title='Forma passata, tolta la pendenza')
    right.set(xlabel='Sedute successive',ylabel='Variazione alla scala corrente',title='Continuazioni degli stessi precedenti')
    right.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    for ax in [left,right]:
        ax.axhline(0,color='#737881',lw=.6);ax.grid(axis='y',alpha=.18);ax.legend(loc='lower left',fontsize=8)
    fig.suptitle(f'EXSA.DE  ·  {len(ts)} precedenti dello stesso ETF al {pd.Timestamp(origin):%d/%m/%Y}',fontsize=14,fontweight='bold')
    fig.savefig(out.parent/'analoghi_EXSA.png',dpi=180);plt.close(fig)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('full','prefix','central','out','cache'):a.add_argument(arg,type=Path)
    p=a.parse_args();check(p.full,p.prefix,p.central,p.out);plot(p.full,p.out,p.cache)
