"""Confronta le due pubblicazioni OLC100 su tutte le linee condivise, prima e dopo il raccordo."""
from pathlib import Path
from zipfile import ZipFile
import pandas as pd,numpy as np,sys
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:]]
cat=pd.read_csv(a/'W17/privato/universo.csv')
d=Path('donatori04')
rows=[]
with ZipFile(next(d.glob('OLC100_2026*zip'))) as x,ZipFile(next(d.glob('OLC100_CAPTURE*zip'))) as y:
    for m in ['EU','USA']:
        c=cat[(cat.market==m)&(cat.origine!='AGGIUNTO')]
        with np.load(Path('base109')/(m+'.npz')) as file:
            names=pd.Index(file['names']);dates=pd.DatetimeIndex(file['dates'])
            before={k:file[k] for k in ('open','close','volume')}
        after={k:v.copy() for k,v in before.items()}
        for name in c.ticker:
            key=f'quotes/{m}_{name}.csv'
            v,w=[pd.read_csv(j.open(key),parse_dates=['date']).set_index('date') for j in (x,y)]
            ix=dates.get_indexer(v.index);use=(ix>=0)&(v.index<='2026-11-02')
            jj=names.get_loc(name)
            oldOpen=before['open'][ix[0],jj] if ix[0]>=0 else np.nan
            def values(z):
                factor=(z.adj_close/z.Close)*z.bridge_scale_only
                op=z.Open*factor.ffill().shift().fillna(oldOpen/z.Open.iloc[0])
                cl=(z.adj_close*z.bridge_scale_only).where(z.Volume>0)
                return dict(open=op,close=cl,volume=z.Volume.where(z.Volume>0))
            one,two=values(v),values(w)
            for field in one:
                direct=one[field].values[use]
                target=before[field][ix[use],jj]
                np.testing.assert_allclose(direct,target,atol=1.e-11,rtol=0,equal_nan=True)
                after[field][ix[use],jj]=two[field].values[use]
        z=dates.searchsorted(pd.Timestamp('2026-07-02'))
        a0=dates.searchsorted(pd.Timestamp('2026-11-02'),side='right')
        for field in ['open','close','volume','rendimenti']:
            first,second=[np.diff(np.log(q['close']),axis=0,prepend=np.nan) if field=='rendimenti' else q[field] for q in (before,after)]
            delta=np.abs(first-second)[z:a0]
            assert np.array_equal(np.isnan(first),np.isnan(second))
            if field!='rendimenti':delta=delta/first[z:a0]
            valid=np.isfinite(delta)
            bad=delta>0
            rows.append(dict(area=m,campo=field,linee_OLC100=len(c),osservazioni=np.isfinite(first[z:a0,c.index.to_numpy()-cat[cat.market==m].index[0]]).sum(),diverse=bad.sum(),linee_diverse=bad.any(0).sum(),oltre_1e_10=(delta>1.e-10).sum(),massimo=np.nanmax(delta),prima=dates[z+np.where(bad)[0][0]].date() if bad.any() else ''))
        np.savez_compressed('versione2_'+m+'.npz',**after)
result=pd.DataFrame(rows)
result.to_csv(out/'revisioni.csv',index=False)
print(result.to_string(index=False))
