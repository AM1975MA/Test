"""Riscontro separato di campione, previsioni, ranghi e concordanza."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
assert __debug__
P=Path('esiti6');Q=Path('privati6')
s=pd.read_csv(P/'segnali.csv')
b=pd.read_csv(P/'bande.csv')
w=pd.read_csv('esiti5/finestre_prob.csv')
assert (w.separazione>=21).all() and (w.inizio-w.fine_esiti>=21).all()
assert len(s)==48 and len(b)==384 and len(pd.read_csv(P/'criteri.csv'))==16
assert (pd.read_csv(P/'rumore.csv').Holm>.05).all()
def check(a,b):
    np.testing.assert_allclose(a,b,rtol=1.e-9,atol=1.e-10,equal_nan=True)
def ranks(a,b):
    u=rankdata(a,axis=1,nan_policy='omit');v=rankdata(b,axis=1,nan_policy='omit')
    avg=(np.isfinite(u).sum(1)[:,None]+1)/2.
    u=np.nan_to_num(u-avg);v=np.nan_to_num(v-avg)
    den=np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1)
    return np.divide((u*v).sum(1),den,out=np.full(len(u),np.nan),where=den>0)
out=[]
for m in ('TR','USA','EU'):
    days=pd.read_parquet(Q/f'{m}_giorni.parquet')
    for h in (5,21):
        a=pd.read_parquet(Q/f'{m}_{h}.parquet')
        assert not a.duplicated(['data','j']).any() and a.adv.min()>=1.e6
        a=a[a.valido].copy()
        n=a.groupby('data').j.transform('size')
        check(a.groupby('data').p.rank().gt(n-n//5),a.alto)
        assert np.isfinite(a.verso).all()
        # Decisione ricostruita prima di rimuovere esiti mancanti.
        a=a[a.y.notna().groupby(a.data).transform('all')]
        assert a.data.nunique()>=days[(h,'verso','IC')].count()
        keep=a[a.alto]
        x=keep.pivot(index='data',columns='j',values=['verso','y','anno'])
        u=x.verso.to_numpy();v=x.y.to_numpy()
        ic=ranks(u,v);anno=ranks(x.anno.to_numpy(),v)
        use=days[h]['verso'].reindex(x.index)
        check(ic[use.IC.notna()],use.IC.dropna())
        check(anno[use.IC.notna()],use.anno[use.IC.notna()])
        ids=np.flatnonzero(use.IC.notna())
        sample=np.unique(ids[np.linspace(0,len(ids)-1,37).astype(int)])
        i,j=np.triu_indices(u.shape[1],1)
        p0=u[sample];p1=v[sample]
        val=np.nanmean((1+np.sign((p0[:,i]-p0[:,j])*(p1[:,i]-p1[:,j])))/2,axis=1)
        check(val,use.coppie.iloc[sample])
        for k in s.segnale.unique():
            z=days[h][k]
            assert (z.index.to_series().is_monotonic_increasing and z.index.is_unique)
            r=s[(s.area==m)&(s.H==h)&(s.segnale==k)].iloc[0]
            check([z.IC.mean(),z.delta.mean(),z.delta_anno.mean(),z.delta_coppie.mean(),z.IC.count()],
                  [r.IC,r.delta,r.delta_anno,r.delta_coppie,r.date])
            check(z.delta,z.IC-z.universo)
            check(z.delta_coppie,z.coppie-z.coppie_tutte)
        out.append(dict(area=m,H=h,date_IC=len(ids),verifiche_coppie=len(sample),segnali=8,embargo_min=w[(w.area==m)&(w.H==h)].separazione.min(),esito='OK'))
pd.DataFrame(out).to_csv(P/'riscontro.csv',index=False)
print(pd.DataFrame(out))
