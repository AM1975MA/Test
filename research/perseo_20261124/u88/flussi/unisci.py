"""Consolida i tre conti nativi e verifica i conti e le differenze."""
from pathlib import Path
import numpy as np
import pandas as pd
from valuta import OUT

def collect(kind):
    return pd.concat([pd.read_csv(OUT/f'{kind}_{m}.csv.gz') for m in ['USA','EU','TR']],ignore_index=True)

def main():
    nav=collect('NAV')
    assert not nav.duplicated(['market','method','date']).any()
    assert nav.nav.gt(0).all()
    nav.to_csv(OUT/'NAV.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.15g')
    log=collect('DECISIONI')
    assert not log.duplicated(['market','method','date']).any()
    sig=pd.read_csv(OUT/'SEGNALI.csv')
    keys=['market','date','method']
    audit=log.merge(sig[keys+['n','covered','high','public_date']],on=keys,validate='one_to_one')
    assert len(log)==len(audit)==len(sig)
    veto=audit[audit.status.eq('veto')]
    assert veto.covered.all() and veto.high.all() and veto.n.ge(10).all()
    assert veto.selected.eq(veto.previous).all() and veto.selected.ne(veto.b).all()
    sec=audit[audit.method.eq('SEC') & audit.covered]
    assert (pd.to_datetime(sec.public_date)<pd.to_datetime(sec.date)-pd.Timedelta(days=1)).all()
    log.to_csv(OUT/'DECISIONI.csv',index=False)
    stress=collect('STRESS')
    base=stress[stress.method=='U75'].drop(columns=['method','orders'])
    stress=stress.merge(base,on=['market','bps','lag'],suffixes=('','_base'),validate='many_to_one')
    stress['delta_cagr']=stress.cagr-stress.cagr_base
    stress['delta_maxdd']=stress.maxdd-stress.maxdd_base
    stress.to_csv(OUT/'STRESS.csv',index=False)
    orders=collect('ORDINI')
    assert orders.price.gt(0).all() and orders.opening_observed.all()
    np.testing.assert_allclose(orders.fee,1.+.0015*orders.signed_notional.abs(),rtol=1.e-10,atol=1.e-8)
    orders.to_csv(OUT/'ORDINI.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.15g')
    np.testing.assert_array_equal(stress.query('bps==15 and lag==0').sort_values(['market','method']).orders,
                                orders.groupby(['market','method']).size().sort_index())

if __name__=='__main__':main()
