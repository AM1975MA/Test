"""Reproduce the performance and timing comparisons from the saved account paths."""
from pathlib import Path
import numpy as np,pandas as pd
O=Path('out');D=Path('private')
A=['TR','USA','EU']
def save(x,f):
    pd.DataFrame(x).to_csv(O/(f+'.csv'),index=False,float_format='%.12g')
def comp(z):
    return 100*np.expm1(z.sum()) if len(z) else np.nan
def main():
    tabs=[];months=[]
    c=pd.read_csv(D/'calendario.csv');t=pd.read_csv(O/'esecuzione.csv')
    for m in A:
        raw=pd.read_parquet(D/(m+'_nav.parquet')).query("data>='2024-07-01'").copy()
        ref=raw.query("base=='Z' and scenario=='c1' and regola=='Base'").sort_values('data')
        d=pd.DatetimeIndex(ref.data);mo=np.flatnonzero(~d.to_period('M').duplicated())
        assert len(mo)==29 and mo[-1]==len(d)-1
        z=np.diff(np.log(ref.nav.to_numpy()[mo]))
        strong=z>=np.log(1.1);idx=d[mo[:-1]].strftime('%Y-%m')
        best=np.isin(np.arange(len(z)),np.argsort(z)[-3:])
        f=c[c.area==m].sort_values('mese')
        assert np.array_equal(f.mese,idx)
        for (base,sc,k),u in raw.groupby(['base','scenario','regola'],sort=False):
            u=u.sort_values('data')
            assert np.array_equal(d,u.data)
            key=dict(area=m,base=base,scenario=sc,regola=k)
            y=u.nav.to_numpy();r=np.diff(np.log(y[mo]))
            assert np.isclose(y[-1]/y[0],np.exp(r.sum()))
            months.extend(dict(**key,mese=idx[i],forte=int(strong[i]),top3=int(best[i]),r_pct=100*np.expm1(v),riduci=int(f.K.iloc[i]<0),disponibile=int(np.isfinite(f.K.iloc[i]))) for i,v in enumerate(r))
            run=np.maximum.accumulate(y)
            stall=np.arange(len(y))-np.maximum.accumulate(np.where(y>=run,np.arange(len(y)),0))
            dd=y/run-1
            g=np.diff(y)/y[:-1]
            peak=np.argmax(y[:np.argmin(dd)+1])
            past=d.searchsorted('2025-12-01')
            post=y[past:]
            tabs.append(dict(**key,inizio=d[0].date(),fine=d[-1].date(),totale_pct=comp(r),cagr_pct=100*np.expm1(r.sum()*365.2425/(d[-1]-d[0]).days),
              dd_pct=100*dd.min(),picco=d[peak].date(),minimo=d[np.argmin(dd)].date(),stallo_max=stall.max(),stallo63=(stall>=63).sum(),
              n_forti=strong.sum(),forti_pct=comp(r[strong]),n_ord=(~strong).sum(),ordinari_pct=comp(r[~strong]),top3_pct=comp(r[best]),
              vol_pct=100*g.std(ddof=1)*np.sqrt(252),sharpe=g.mean()/g.std(ddof=1)*np.sqrt(252),
              dopo_pct=100*(post[-1]/post[0]-1),dd_dopo_pct=100*(post/np.maximum.accumulate(post)-1).min()))
    a=pd.DataFrame(tabs).merge(t,on=['area','base','scenario','regola'],validate='one_to_one')
    assert len(a)==240 and len(months)==240*28
    np.testing.assert_allclose(100*(a.saldo_eur/a.inizio_eur-1),a.totale_pct,atol=1e-6)
    save(a,'conti');save(months,'mesi')
    print(a.query("scenario=='c1' and base=='Z' and regola in ['Base','K75','Inv75','Media','K50','Fisso']")[['area','regola','totale_pct','dd_pct','stallo_max','n_forti','forti_pct','ordinari_pct','top3_pct','dopo_pct']].round(2).to_string(index=False))
if __name__=='__main__':main()
