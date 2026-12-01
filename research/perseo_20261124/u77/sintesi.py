"""Compute paired ranking evidence, net account performance and its monthly attribution."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from studio import HERE
from run76 import measure


def intervals(series):
    a=series.to_numpy(dtype=float);finite=np.isfinite(a)
    if finite.sum()<2:return np.nan,np.nan
    rng=np.random.default_rng(7712);n=len(a)
    start=rng.integers(0,n,(5000,(n+5)//6))
    ix=((start[:,:,None]+np.arange(6))%n).reshape(5000,-1)[:,:n]
    samples=a[ix];valid=np.isfinite(samples).any(axis=1)
    return tuple(np.nanquantile(np.nanmean(samples[valid],axis=1),[.025,.975]))


def diagnostics(months):
    rows=[]
    for (m,model),g in months.groupby(['market','mode'],sort=False):
        g=g.sort_values('day').reset_index(drop=True)
        time=g.index[g.ready]
        span=g.iloc[time[0]:].copy() if len(time) else g.iloc[:0].copy()
        span=span[span.maturity.notna()]
        for kind,prefix in [('PROPOSTA','shadow_'),('APPLICATA','')]:
            marks=span.ready
            row=dict(market=m,mode=model,version=kind,months=len(g),ready_completed=int(marks.sum()),
                     activated_completed=int((marks & span.active).sum()),changed_top2_completed=int(span.changed_top2.sum()))
            for field in ['ic','top1','top2','pair']:
                x=span[prefix+field+'_base'].where(marks)
                y=span[prefix+field+'_new'].where(marks)
                valid=x.notna()&y.notna()
                delta=(y-x).where(valid)
                row[field+'_base']=x.where(valid).mean();row[field+'_new']=y.where(valid).mean()
                row[field+'_delta']=delta.mean();row[field+'_n']=int(valid.sum())
                row[field+'_low'],row[field+'_high']=intervals(delta)
            row['orth_ic']=span.orth_ic.where(marks).mean()
            row['orth_low'],row['orth_high']=intervals(span.orth_ic.where(marks))
            rows.append(row)
    return pd.DataFrame(rows)


def account_summary(root):
    rows=[];effects=[];checks=[]
    for directory in sorted(root.glob('*/*')):
        mode,market=directory.parent.name,directory.name
        base=HERE.parent/'u76/results'/market
        path=directory/'CONTROLLO.csv'
        if not path.exists():raise FileNotFoundError(path)
        checks.append(pd.read_csv(path))
        fields=['date','nav','method','bps']
        orig=pd.read_csv(base/'NAV.csv.gz',usecols=fields,parse_dates=['date']).query("method=='U76'")
        new=pd.read_csv(directory/'NAV.csv.gz',usecols=fields,parse_dates=['date']).query("method=='U76'")
        for bps in [15,30]:
            c=orig[orig.bps==bps].set_index('date').nav
            s=new[new.bps==bps].set_index('date').nav
            assert c.index.equals(s.index)
            dates=list(s.groupby(s.index.to_period('M')).head(1).index)+[s.index[-1]]
            delta=np.log(s.loc[dates]).diff()-np.log(c.loc[dates]).diff()
            for a,b,v in zip(dates[:-1],dates[1:],delta.iloc[1:]):
                effects.append(dict(mode=mode,market=market,bps=bps,start=a,end=b,log_delta=v))
            for label,start,stop in [('INTERO',None,None),('RECENTE','2026-07-01',None),('PRE_LUGLIO',None,'2026-07-01')]:
                ref=measure(c.loc[start:stop]);aug=measure(s.loc[start:stop])
                row=dict(market=market,mode=mode,bps=bps,period=label)
                for k in ['total','cagr','maxdd']:
                    row['u76_'+k]=ref[k];row[k]=aug[k];row['delta_'+k]=aug[k]-ref[k]
                rows.append(row)
    return pd.DataFrame(rows),pd.DataFrame(effects),pd.concat(checks,ignore_index=True)


def main(root,out):
    out.mkdir(exist_ok=True,parents=True)
    groups=[pd.read_csv(x) for x in sorted((root/'full').glob('*/MESI.csv'))]
    monthly=pd.concat(groups,ignore_index=True)
    summary,effects,checks=account_summary(root/'accounts')
    for table,name in [(monthly,'RANKING_MENSILE.csv.gz'),(diagnostics(monthly),'RANKING.csv'),
                       (summary,'CONTI.csv'),(effects,'ATTRIBUZIONE.csv.gz'),(checks,'ACQUISTI_VERIFICATI.csv')]:
        table.to_csv(out/name,index=False,float_format='%.12g',
                     compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)
    all_buys=[]
    for m in ['USA','EU','TR']:
        df=pd.read_csv(root/'accounts/JOINT'/m/'GIUSTIFICAZIONI.csv.gz')
        df.insert(0,'market',m);all_buys.append(df)
    pd.concat(all_buys).to_csv(out/'ACQUISTI_JOINT.csv.gz',index=False,float_format='%.12g',
                               compression={'method':'gzip','mtime':0})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('work',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();main(a.work,a.output)
