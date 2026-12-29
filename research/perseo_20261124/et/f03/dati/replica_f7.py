"""Riscontro delle sole formazioni F7 e dei collegamenti con ET12."""
from pathlib import Path
import numpy as np,pandas as pd,sys
D=Path('rebuild')
F=Path('inputs/Perseo_F29/frozen').resolve()
sys.path.insert(0,str(F))
import regenerate_f7 as r
s=r.syn
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
q=pd.read_pickle(D/'full/pairs.pkl')
prefix=pd.read_pickle(D/'prefix/pairs.pkl')
fields=['market','date','known','a','b','active','pr','pd']
pd.testing.assert_frame_equal(q.loc[q.date<=s.CUT,fields].reset_index(drop=True),prefix[fields],atol=1.e-10,rtol=0)
fits=[]
for k in ['full','prefix']:
    pair=pd.read_pickle(D/k/'pairs.pkl')
    assert (pair.known<pair.date).all()
    for model,path,time,stamp in [
        ('M4',f'W09/ridge_{k}.csv.gz','month','last_maturity'),
        ('M5',f'W09/list_{k}.csv','mese','ultima'),
        ('M6',D/k/'coef.csv','month','max_maturity')]:
        table=pd.read_csv(path)
        gap=(pd.to_datetime(table[time])-pd.to_datetime(table[stamp])).dt.days
        assert gap.min()>0 and gap.notna().all()
        fits.append([k,model,len(table),gap.min(),len(pair) if model=='M6' else None,pair.pr.count() if model=='M6' else None])
pd.DataFrame(fits,columns='periodo modello righe_stima distanza_min_giorni coppie stime'.split()).to_csv(out/'filiera.csv',index=False)
def select(t,cut):
    x=s.calibrate(s.proposals(t,cut))
    assert (x.last_maturity.isna()|(x.last_maturity<x.date.dt.to_period('M').dt.start_time)).all()
    return s.choose(x,cut)[0],x
plans,x=select(q,s.END)
cuts=[s.CUT,s.CUT2,pd.Timestamp('2026-02-02')]
for cut in cuts:
    t=prefix.copy() if cut==s.CUT else q[q.date<=cut].copy()
    t.loc[t.end>cut,['y','dd']]=np.nan
    got,_=select(t,cut)
    for m in s.M:
        for arm in s.ARMS:
            pd.testing.assert_frame_equal(plans[m][arm].loc[:cut],got[m][arm],check_dtype=False)
rows=[]
for m in s.M:
    a=pd.read_csv(f'W09/{m}_piani.csv',parse_dates=['date','known','known_nuovo']).set_index('date')
    assert a.ordine.all() and a.data_ok.all() and (a.known<a.index).all()
    base,op,cl=r.native.reconstruct(m)
    base=base.loc[:'2026-11-01']
    pd.testing.assert_frame_equal(a[['a','b','known']],base[['a','b','known']].dropna(),check_dtype=False)
    v,g=s.native_variants(m,{'F7':plans[m]['CAL_MEAN_DD0'].loc[:'2026-11-01']},base,op,cl)
    z=v['F7']
    ref=pd.read_csv(F/'plans'/f'{m}_F7.csv',parse_dates=['date','known']).set_index('date').loc[:'2026-11-01']
    pd.testing.assert_frame_equal(z[ref.columns],ref,check_dtype=False,atol=1.e-10,rtol=1.e-10)
    tgt=pd.read_csv('et12/dati/piani.csv',parse_dates=['date','known']).query("market==@m and date<'2026-11-02'").set_index('date')
    pd.testing.assert_frame_equal(z[['a','b','known']],tgt[['a','b','known']],check_dtype=False)
    pd.testing.assert_frame_equal(base[['a','b']].rename(columns={'a':'origin_a','b':'origin_b'}),tgt[['origin_a','origin_b']],check_dtype=False)
    ch=(z[['a','b']].fillna('')!=base[['a','b']].fillna('')).any(axis=1)
    np.testing.assert_array_equal(ch,tgt.changed)
    t=x[(x.market==m)&(x.kind=='DD0')]
    rows.append([m,len(tgt),len(a),len(a.loc[:s.CUT]),len(t),int(t.calibrated.sum()),int(ch.sum()),' '.join(ch[ch].index.strftime('%Y-%m-%d')),0,len(cuts)])
res=pd.DataFrame(rows,columns='area piani U109_attivi U109_prefisso proposte calibrate cambi_F7 date_cambio scarti_ET12 tagli_f7'.split())
res.to_csv(out/'u109_f7.csv',index=False)
print(res.to_string(index=False))
