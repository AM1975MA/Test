"""Riscontro indipendente delle metriche e del confronto sul capitale assegnato."""
import pandas as pd,numpy as np,hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
q=p/'privato'
df=pd.read_csv(q/'universi.csv.gz')
b=pd.read_csv(q/'universiB.csv.gz')
events=pd.read_csv(q/'omissioni.csv.gz')
cal=pd.read_csv(p/'calibrazione.csv')
assert len(df)==93*119 and len(b)==93*25 and len(cal)==372
assert not df.duplicated(['area','gruppo','scenario','metodo']).any()
metadata=json.loads((p/'modelli.json').read_text())
assert len(metadata)==3
def test(v,y,expected):
    a=np.log(v[:,-1]/10000)
    assert np.all(v[:,0]==10000) and (v>0).all()
    g=100*np.expm1(a*365.2425/y)
    dd=100*np.expm1(np.min(np.log(v)-np.maximum.accumulate(np.log(v),axis=1),axis=1))
    s=np.diff(v,axis=1)/v[:,:-1]
    st=s.sum(1)*np.sqrt(252/s.shape[1])/np.sqrt(np.sum((s*(s<0))**2,axis=1))
    for k,calc in [('CAGR',g),('maxDD',dd),('Calmar',-g/dd),('Sortino',st)]:
        np.testing.assert_allclose(calc,expected[k],atol=2e-8,rtol=0)
n=0;ordini=0;fits=0
for (m,g),v in df.groupby(['area','gruppo']):
    with np.load(q/f'run_{g}_{m}.npz') as ar:
        dates=pd.DatetimeIndex(ar['dates']);years=(dates[-1]-dates[0]).days
        assert dates.min()==pd.Timestamp('2020-01-02') and dates.max()==pd.Timestamp('2026-11-02')
        assert all(pd.Timestamp(x['dal'])>dates[-1] for x in metadata)
        for j,(sc,c) in enumerate(v.groupby('scenario',sort=False)):
            vv=ar['v'+str(j)];r=ar['r'+str(j)]
            test(vv[r],years,c);n+=len(c)
            if 'b'+str(j) in ar:
                idx=ar['b'+str(j)];f=ar['f'+str(j)]
                for i,x in zip(r,c.itertuples()):
                    h=f[idx[i]:idx[i+1]]
                    assert len(h)==x.ordini and abs(h['fee'].sum()-x.costi)<1e-6
                    assert hashlib.sha256(vv[i].tobytes()+h.tobytes()).hexdigest()==x.impronta
                    ordini+=1
        weights=ar['pesi']
        for k,r in [(-2,-1),(-5,-4)]:
            assert np.max(abs(weights[k].sum(1)-weights[r].sum(1)))<1e-12
    with np.load(q/f'cal_{g}_{m}.npz') as ar:
        fit=ar['log'];assert (fit[:,1]-fit[:,2]>=5).all()
        w=b[(b.area==m)&(b.gruppo==g)]
        for j,(s,c) in enumerate(w.groupby('scenario',sort=False)):
            test(ar['v'+str(j)],years,c);n+=len(c)
    with np.load(q/f'fit_{g}_{m}.npz') as ar:
        log=ar['log'];assert (log[:,0]-log[:,1]>=5).all()
        fits+=len(log)
        assert np.all(np.diff(ar['ix'])>0)
    k=events[(events.area==m)&(events.gruppo==g)]
    for x in ['Calmar','Sortino','maxDD','CAGR']:
        primary=v[(v.scenario=='cap_rit')&(v.metodo=='INSIEME')][x].iloc[0]
        np.testing.assert_allclose(k[x]+k['contributo_'+x],primary,rtol=0,atol=1.e-8)
print('Conti verificati',n,'ordini e saldi con impronte ricostruite',ordini,'cicli',fits,'omissioni con livelli distinti',len(events))
