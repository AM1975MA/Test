from predict import *
import os,hashlib,io,zipfile
def bars(m):
    q=Path(os.environ.get('PERSEO_Q','inputs/ETF/Perseo_Q_Ricerca_20261213.zip'))
    assert hashlib.sha256(q.read_bytes()).hexdigest()=='471e5d18a6345011ade99afd95a7310bcfb863fd8f9ec456bfa41ec9f6e7d424'
    with zipfile.ZipFile(q) as z:
        a=np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
        dates=pd.DatetimeIndex(a['dates']);tick=pd.Index(a['names']);c=a['open'].copy();vol=a['volume'].copy()
        if m!='USA':
            t,u=[pd.read_csv(io.BytesIO(z.read('prova/data/'+n+'.csv')),float_precision='round_trip') for n in ('d_variazioni','d_ottobre_locale')]
            v=pd.concat([t,u[u.market.eq('TR')]]).query("market==@m and uso=='scambi'")
            i=dates.get_indexer(pd.to_datetime(v.day));j=tick.get_indexer(v.ticker)
            assert min(i)>=0 and min(j)>=0
            c[i,j]=v.open.values;vol[i,j]=v.volume.values
    return dates,tick,c,vol
def panel():
    a=readset().set_index(key);f=read('forecast');y=read('outcome')
    f['row']=f.index
    f[['end','valid','up','dn']]=y[['end','valid','up','dn']]
    f=f[f.ok&f.rep].copy()
    assert len(f)==58030 and not f.duplicated(key+['family_id']).any()
    f['R']=f.index.isin(pd.read_csv('et137/pairs.csv').sel)
    f['gain']=np.nan
    for m in markets:
        dates,tick,c,vol=bars(m)
        for d,g in f[(f.market==m)&f.valid].groupby('date'):
            i=dates.get_loc(pd.Timestamp(d));k=dates.get_loc(pd.Timestamp(g.end.iloc[0]));j=tick.get_indexer(g.ticker)
            assert min(j)>=0 and min(vol[i,j])>0 and min(vol[k,j])>0 and min(c[i,j])>0 and min(c[k,j])>0
            f.loc[g.index,'gain']=c[k,j]/c[i,j]-1
    assert np.isfinite(f.gain).equals(f.valid)
    f['vrank']=f.rep_vol/f.groupby(key).row.transform('size')
    return f.join(a[['mean_logit','dispersion','complete','target']],on=key)
features=['p','down','sign','pvol','vrank','mean_logit','dispersion']
def fit(g,v):
    x=g[features].values;z=v[features].values
    w=10/g.groupby('date').row.transform('size').values
    mu=np.average(x,axis=0,weights=w);sd=np.sqrt(np.average((x-mu)**2,axis=0,weights=w))
    norm=lambda b:np.clip((b-mu)/np.where(sd<1e-10,1,sd),-3,3)
    X=norm(x);Z=norm(z);out=[]
    for y in [g.up,g.gain>0]:
        if y.nunique()<2:out.append(np.full(len(z),.5));continue
        model=LogisticRegression(C=.25,tol=1e-10,max_iter=500).fit(X,y,sample_weight=w)
        out.append(model.predict_proba(Z)[:,1])
    H=np.c_[np.ones(len(X)),X];V=np.c_[np.ones(len(Z)),Z]
    b=np.linalg.solve((H.T*w)@H+np.diag([0]+[4]*len(features)),H.T@(w*g.gain.values))
    return np.array(out+[V@b]).T
def run():
    f=panel();log=[];group=[]
    for m in markets:
        a=f[f.market==m]
        for d,g in a.groupby('date'):
            hist=a[a.complete&a.valid&(a.end<d)&(a.date<d)]
            assert hist.date.nunique()*10==hist.R.sum()
            assert g.R.sum()==10
            if d>='2024':
                res=pd.DataFrame({'row':g.row.values})
                for k,v in [('all',hist),('ten',hist[hist.R])]:
                    res[[k+'_'+n for n in ('up','pos','gain')]]=fit(v,g)
                avg=hist.assign(pos=hist.gain>0).groupby('date')[['up','pos','gain']].mean().mean()
                for n in avg.index:res['hist_'+n]=avg[n]
                group.append(res)
                log.append([m,d,len(hist),int(hist.R.sum()),hist.end.max(),len(g),hashlib.sha256(res.to_csv(index=False).encode()).hexdigest()])
    pd.DataFrame(log,columns=key+['train','train_R','last','eligible','digest']).to_csv(D/'panel_lock.csv',index=False)
    return pd.concat(group).set_index('row')
if __name__=='__main__':
    a=run()
    a.to_csv(D/'panel.tmp.gz',compression='gzip')
    print(a.shape)
