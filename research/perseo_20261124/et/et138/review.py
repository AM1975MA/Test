from freeze import *
from scipy.stats import rankdata
x=pd.read_csv(D/'locked.csv',float_precision='round_trip')
y=read('outcome')
ref=pd.read_csv(D/'monthly.csv').query("group=='all'").set_index(key+['method'])
history=pd.read_csv(D/'history.csv').set_index(key)
rows=[]
for m,p in x.groupby('market'):
    seen=[]
    for d,g in p.groupby('date'):
        z=y.loc[g.row]
        if not z.valid.all():continue
        prior=[v for end,v in seen if end<d]
        rate=(sum(sum(v) for v in prior)+1)/(sum(map(len,prior))+2)
        assert np.isclose(rate,history.loc[(m,d),'freq'])
        mask=(z.up|z.dn).values
        labels=z.up.values[mask].astype(float)
        seen.append((z.end.iloc[0],labels))
        if not len(labels):continue
        n=labels.sum();k=len(labels)-n
        for model in scores+['freq','coin']:
            vals=g[model].values[mask] if model in scores else np.full(len(labels),rate if model=='freq' else .5)
            auc=(rankdata(vals)@labels-n*(n+1)/2)/(n*k) if n*k else np.nan
            r=ref.loc[(m,d,model)]
            assert np.isclose(auc,r.auc,equal_nan=True)
            if model in ['R','I','VOL']:continue
            err=vals-labels
            common=err.mean()**2;within=err.var()
            assert np.isclose(common+within,r.brier)
            if d>='2024':rows.append([m,d,model,'mixed' if n*k else 'up' if n else 'down',int(n+k),common,within,common+within])
a=pd.DataFrame(rows,columns='market date method type events common within total'.split())
a.to_csv(D/'decomposition.csv',index=False)
b=a.groupby(['market','method'])[['common','within','total']].mean()
print(b.loc['TR'].round(6))
print(a.query("method=='P'").groupby(['market','type']).agg({'events':['size','sum'],'total':'mean'}))
print((b.loc[(slice(None),'coin'),:].droplevel(1)-b.loc[(slice(None),'P'),:].droplevel(1)).round(6))
