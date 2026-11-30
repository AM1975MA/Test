"""Conto economico separato sulle 34 rotazioni confrontabili con U44."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from studio import OUT,PROJECT,U72
sys.path.insert(0,str(PROJECT/'u70'))
from conti import replay,prices,measures,drawdown


def run(inputs,tr_file,out):
    old=pd.read_csv(PROJECT/'u70/results/CONFRONTO_U44.csv').query("candidato_U69 and period=='34_MESI'").set_index('market')
    summaries=[];monthly=[]
    for market in ('USA','EU','TR'):
        print(market,flush=True)
        if market=='TR':
            with np.load(tr_file) as book:
                dates=pd.DatetimeIndex(book['dates']);ids=book['names'];execution=close=book['close']
        else:
            dates,ids,execution,close=prices(market,inputs,Path('cache_tr'))
        rows=pd.read_csv(out/f'MESI_{market}.csv.gz',parse_dates=['date','end'])
        local=pd.read_csv(U72/f'MESI_{market}.csv.gz',parse_dates=['date','end']).query("model=='RIF_U69'")
        rows=pd.concat([rows,local],ignore_index=True)
        rows=rows[(rows.lag==0)&(rows.date>='2024-01-01')].rename(columns={'a':'A','b':'B','cluster_a':'cluster_A','cluster_b':'cluster_B'})
        for model,plan in rows.groupby('model'):
            plan=plan.sort_values('date').copy();assert len(plan)==34
            if (plan.known!=2).any():
                summaries.append(dict(market=market,model=model,status='ESITO_O_POSIZIONE_MANCANTE'))
                continue
            names=pd.Index(sorted(set(plan.A)|set(plan.B)))
            positions=pd.Index(ids).get_indexer(names);assert (positions>=0).all()
            op=execution[:,positions];cl=close[:,positions];plan['active']=plan['complete']=True
            def gross(r):
                ii=dates.get_loc(r.date);jj=dates.get_loc(r.end);cols=names.get_indexer([r.A,r.B])
                return np.mean(op[jj,cols]/op[ii,cols])-1
            plan['pair_return']=[gross(r) for r in plan.itertuples()]
            daily,mon=replay(market,dates,names,op,cl,plan,15,0)
            econ=measures(daily,'34_MESI');ref=old.loc[market]
            execdd=drawdown(daily.pre.to_numpy())
            if model=='RIF_U69':
                np.testing.assert_allclose([econ['cagr'],execdd],[ref.cagr,ref.dd_native_pre],atol=2.e-10)
            if model=='U72':
                saved=pd.read_csv(U72/'ECONOMIA_U44.csv').set_index(['market','model']).loc[(market,'FINALE100')]
                np.testing.assert_allclose([econ['cagr'],execdd],[saved.cagr,saved.dd_native_pre],atol=2.e-10)
            summaries.append(dict(market=market,model=model,status='COMPLETO',**econ,dd_native_pre=execdd,
                        cagr44=ref.cagr_u44,dd44=ref.dd_u44_open,delta_cagr44=econ['cagr']-ref.cagr_u44,delta_dd44=execdd-ref.dd_u44_open))
            monthly.append(mon.assign(market=market,model=model))
    pd.DataFrame(summaries).to_csv(out/'ECONOMIA_U44.csv',index=False,float_format='%.10g')
    pd.concat(monthly).to_csv(out/'CONTO_MENSILE.csv.gz',index=False,float_format='%.12g',compression={'method':'gzip','mtime':0})


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path);cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=OUT,type=Path)
    a=cli.parse_args();run(a.inputs,a.tr_prezzi,a.out)
