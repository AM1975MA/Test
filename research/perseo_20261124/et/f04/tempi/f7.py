"""Calendario EU anticipato alla rosa U94 e ricalibrazione F7 con verifica separata dei tempi."""
from pathlib import Path
import pandas as pd,numpy as np,sys,warnings
from unittest.mock import patch
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:]]
F=a/'inputs/Perseo_F29/frozen'
sys.path[:0]=[str(F),str(F/'m6')]
import regenerate_f7 as r
s=r.syn
warnings.filterwarnings('ignore',category=RuntimeWarning)
DD='CAL_MEAN_DD0';M=s.M
dest=Path('privato').resolve();(dest/'m5').mkdir(exist_ok=True,parents=True)
chg=pd.read_csv('privato_calendario_F29_EU.csv',parse_dates=['date']).set_index('date')
for m in M:
    y=pd.read_csv(F/'m5'/f'plan_{m}.csv',parse_dates=['date']).set_index('date')
    if m=='EU':
        assert np.array_equal(y.loc[chg.index,['a','b']].values,chg[['a_old','b_old']].values)
        y.loc[chg.index,['a','b']]=chg[['a','b']]
    y.to_csv(dest/'m5'/f'plan_{m}.csv')
pairs=pd.read_pickle(a/'rebuild/full/pairs.pkl')
eval5=pd.read_pickle(a/'rebuild/full/m5.pkl')
# M4 e M5 LIST non impiegano l'identità delle posizioni. Le sole variazioni sono su date senza pannello M5.
for x in [pairs,eval5]:assert not (x.market.eq('EU')&x.date.isin(chg.index)).any()
def calibrate(changed):
    s.R=r.native.R=dest if changed else F
    p=s.calibrate(s.proposals(pairs))
    plans,aa=s.choose(p)
    ans={}
    for m in M:
        base,op,cl=r.native.reconstruct(m)
        selected=plans[m][DD]
        got,_=s.native_variants(m,{'F7':selected},base,op,cl)
        x=got['F7']
        ans[m]=x[['a','b','known']].join(base[['a','b']].rename(columns={'a':'origin_a','b':'origin_b'}))
    return ans,p
base,old=calibrate(False)
alt,new=calibrate(True)
tgt=pd.read_csv(a/'et12/dati/piani.csv',parse_dates=['date','known'],float_precision='round_trip')
rows=[]
for m in M:
    z=base[m].loc[:'2026-11-01']
    ix=tgt.market.eq(m)&tgt.date.lt('2026-11-02')
    ref=tgt[ix].set_index('date')[z.columns]
    pd.testing.assert_frame_equal(z,ref,check_dtype=False)
    updated=alt[m].loc[z.index]
    changed=(z[['a','b']].fillna('')!=updated[['a','b']].fillna('')).any(axis=1)
    for k in updated.columns:tgt.loc[ix,k]=updated[k].to_numpy()
    flag=(updated[['a','b']].fillna('').to_numpy()!=updated[['origin_a','origin_b']].fillna('').to_numpy()).any(axis=1)
    tgt.loc[ix,'changed']=flag
    rows.append(dict(area=m,rotazioni=len(z),piani_cambiati=changed.sum(),cambi_F7=flag.sum(),cambi_fuori_dal_taglio=int(changed[~changed.index.isin(chg.index)].sum())))
tgt.to_csv(dest/'piani_ricalibrati.csv',index=False)
pd.DataFrame(rows).to_csv(out/'innesto.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False),flush=True)
new.to_csv(dest/'nuova_calibrazione.csv',index=False)
print('proposte precedenti e nuove',len(old),len(new),flush=True)
# Ripeti ogni calibrazione su sole date mature. Confronta anche con stime che escludono le altre aree.
z=old[old.kind.eq('DD0')].copy()
values=[]
for row in z.itertuples():
    cut=row.date.to_period('M').start_time
    fit=z[z.end.lt(cut)&z.net.notna()]
    home=fit[fit.market.eq(row.market)]
    assert len(fit)==row.n_pool_train and len(home)==row.n_local_train
    ok=fit.date.dt.to_period('M').nunique()>=12 and len(home)>=8
    assert row.calibrated==ok
    chosen=local=False
    if ok:
        assert fit.end.max()==row.last_maturity and fit.end.max()<cut
        f,g=s.fit(fit),s.fit(home)
        net=row.pred+.5*(f['bias']+g['bias'])
        prob=.5*(f['prob']+g['prob'])
        np.testing.assert_allclose([net,prob],[row.mean,row.prob],atol=1.e-12,rtol=0)
        chosen=net>0 and prob>.5
        local=row.pred+g['bias']>0 and g['prob']>.5
    values.append(dict(area=row.market,data=row.date.date(),dati_al=row.known.date(),taglio=cut.date(),ultima_maturazione=fit.end.max().date() if len(fit) else '',locali=len(home),altre_aree=len(fit)-len(home),calibrata=ok,accettata=chosen,diversa_solo_locale=chosen!=local))
pd.DataFrame(values).to_csv(out/'calibrazione.csv',index=False)
