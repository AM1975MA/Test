"""Ricostruzione delle date USA usate dai massimali con controllo alla vigilia e a una seduta in più."""
from pathlib import Path
import numpy as np,pandas as pd,sys
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:]]
F=a/'inputs/Perseo_F29/frozen'
sys.path[:0]=[str(F/'project'/k) for k in ('u93','u24','u23','u92')]
import market
q=Path('base109')
us=market.macro(Path('donatori04'),q)
summaries=[];traces=[]
for m in ['EU','TR','USA']:
    with np.load(b/f'D2/tmp/prices_{m}.npz') as raw:
        g,g7,days=raw['g'],raw['g7'],pd.DatetimeIndex(raw['dates'])
        ud,un=raw['ud1'],raw['uneg']
    with np.load(q/(m+'.npz')) as bars:
        ds=pd.DatetimeIndex(bars['dates'])
        cl=pd.DataFrame(bars['close'],columns=bars['names'],index=ds)
        op=pd.DataFrame(bars['open'],columns=bars['names'],index=ds)
    # A ogni giorno corrispondono le sedute strettamente precedenti, anche dopo festività asimmetriche.
    ii=ds.get_indexer(days)-1; jj=us.index.searchsorted(days)-1
    assert min(ii.min(),jj.min())>0 and (ds[ii]<days).all() and (us.index[jj]<days).all()
    def above(ref):
        y=cl.notna()&ref.notna()
        return ((cl.gt(ref)&y).sum(1)/y.sum(1)).to_numpy()[ii]
    short=above(cl.shift(21));long=above(cl.shift(63))
    ma63=above(cl.rolling(63,min_periods=40).mean());ma126=above(cl.rolling(126,min_periods=80).mean())
    def gross(f):
        weak=np.column_stack([f.market<-.025,long<.40,ma126<.40,f.credit<0,f.vol>.20]).sum(axis=1)
        severe=(f.market<-.08)&(short<.32)&(ma63<.32)&(f.vol>.24)
        return np.select([severe,weak>=4],[.66,.945],default=1.)
    actual=gross(us.iloc[jj])
    np.testing.assert_array_equal(actual,market.native_gross(cl,us).loc[days])
    np.testing.assert_array_equal(actual,g7)
    active=lambda x:np.where(x==.945,1.,x)
    np.testing.assert_array_equal(active(actual),g)
    slow=gross(us.iloc[jj-1])
    neutral=gross(us.iloc[jj]*0)
    # Le ampiezze sono misurate all'apertura e leggibili dal motore come shock solo dalla seduta successiva.
    gap=(op/cl.ffill().shift()-1).loc[days]
    def share(level):return (gap.lt(level).sum(1)/gap.notna().sum(1)).fillna(0.).to_numpy()
    a1,a2=share(-.01),share(0)
    ds1=np.abs(a1-ud)>1.e-12;ds2=np.abs(a2-un)>1.e-12
    trace=pd.DataFrame(dict(area=m,data=days,seduta_locale=ds[ii],seduta_USA=us.index[jj],precedente_USA=us.index[jj-1],sfasate=us.index[jj]!=ds[ii],riduzione_attiva=g<1.,riduzione_con_ritardo=active(slow)<1.,differenze_presegnale=(slow!=actual),differenze_ritardo=(active(slow)!=g),differenze_neutro=(active(neutral)!=g),differenze_apertura=ds1|ds2))
    traces.append(trace)
    summaries.append(dict(area=m,sedute=len(days),sfasate=trace.sfasate.sum(),USA_piu_recente=(us.index[jj]>ds[ii]).sum(),USA_piu_remota=(us.index[jj]<ds[ii]).sum(),massimo_giorni=(days-us.index[jj]).days.max(),scarti_g=0,scarti_g7=0,aperture_diverse=(ds1|ds2).sum(),limiti_attivi=(g<1).sum(),diverse_se_USA_neutra=(active(neutral)!=g).sum(),diverse_se_USA_ritardata=(active(slow)!=g).sum()))
pd.concat(traces).to_csv(out/'date_rischio.csv',index=False)
for regione, quadro in pd.concat(traces).groupby('area'):quadro.to_csv(out/f'date_rischio_{regione}.csv', index=False)
v=pd.DataFrame(summaries)
print(v.to_string(index=False),flush=True)
v.to_csv(out/'rischio.csv',index=False)
