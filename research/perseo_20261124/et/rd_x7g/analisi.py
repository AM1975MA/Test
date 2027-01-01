from prova import *
from panel import load, verify,features
from study import band
from scipy.stats import spearmanr
import json
assert (Q/'ok').read_text()=='128' and (Q/'ok512').read_text()=='512'
summary=[];annual=[];periods=[];phases=[];bounds=[];health=[];cases=[];counts=[];freq=[];changes=[]

def report(df,method):
    v=df.dropna(subset=['ic'+method,'F','M','icR'])
    if len(v)==0:return dict(n=0)
    sel=v[method]>0;ic=v['ic'+method]
    d=v.D
    return dict(n=len(v),dal=v.index[0].date(),al=v.index[-1].date(),nF=sel.sum(),
        nM=(~sel).sum(),quotaF=sel.mean(),ic=ic.mean(),icir=ic.mean()/ic.std() if ic.std()>0 else np.nan,
        positivo=(ic>0).mean(),F=v.F.mean(),M=v.M.mean(),R=v.icR.mean(),
        inversa=(v.F+v.M-ic).mean(),vsF=(ic-v.F).mean(),vsM=(ic-v.M).mean(),vsR=(ic-v.icR).mean(),
        D_se_F=d[sel].mean(),D_se_M=d[~sel].mean(),differenza=d[sel].mean()-d[~sel].mean(),
        parziale=v.parziale.mean(),parziale_se_F=v.parziale[sel].mean(),parziale_se_M=v.parziale[~sel].mean(),
        n_parziale=v.parziale.count(),quota_giusta=np.where(d.abs()<=1.e-12,.5,(d>0)==sel).mean(),
        top_vs_F_pb=(v['top'+method]-v.topF).mean()*1e4,
        top_vs_M_pb=(v['top'+method]-v.topM).mean()*1e4,
        top_vs_R_pb=(v['top'+method]-v.topR).mean()*1e4,
        mse_modello=((d-v[method])**2).mean(),
        mse_storia=((d-v.storica)**2).mean() if method=='K' else np.nan)
def decompose(m,h,k,z):
    # La ricomposizione impiega medie dell'anno base. Non entra nella previsione.
    v=z.dropna(subset=['ic'+k,'parziale'])
    a=v[v.index.year==2025];b=v[v.index.year==2026]
    if min(len(a),len(b))==0:return
    g=a[k]>0;u=b[k]>0
    diff=b.parziale.mean()-a.parziale.mean()
    mix=(u.mean()-g.mean())*(a.parziale[g].mean()-a.parziale[~g].mean())
    changes.append(dict(area=m,H=h,regola=k,n25=len(a),n26=len(b),quota25=g.mean(),quota26=u.mean(),IC25=a.parziale.mean(),
      IC26=b.parziale.mean(),calo=diff,mix=mix,interno=diff-mix,osservati25_F=g.sum(),osservati26_F=u.sum()))
def study(m):
    arrays=[];labels=[]
    for h in (5,21):
        p=load(m,h)
        x,w,dt,st,ok,y=[p[k] for k in ['x','w','dates','states','varia','y']]
        z,logs=calc(x,w,ok,st,y,h,True)
        z.index=dt
        src=pd.read_parquet('private7/date_'+m+'_'+str(h)+'.parquet')
        assert src.index.equals(dt)
        np.testing.assert_allclose(z.D,src.direct,equal_nan=True,atol=1.e-9)
        np.testing.assert_allclose(p['ic'],src.partial,equal_nan=True,atol=1.e-9)
        z['parziale']=p['ic']
        n0=len(z)
        z['fase']=np.arange(n0)%h
        z['esito_disponibile']=pd.Series(dt,index=dt).shift(-h-1)
        z['ultima_ammessa']=pd.Series(dt,index=dt).shift(h+22)
        z['fine_ammessa']=pd.Series(dt,index=dt).shift(21)
        z['sceltaL']=np.where(z.L.isna(),'',np.where(z.L>0,'F','M'))
        z['sceltaK']=np.where(z.K.isna(),'',np.where(z.K>0,'F','M'))
        z.to_parquet(Q/f'{m}_{h}.parquet')
        pd.DataFrame(logs,columns=['t','n_train','ultimo','embargo']).to_csv(Q/f'finestre_{m}_{h}.csv',index=False)
        # Ricalcolo su un campione di date con il metodo diretto di SciPy.
        eligible=np.flatnonzero(z.D.notna())
        for i in np.unique(eligible[np.linspace(0,len(eligible)-1,37).astype(int)]):
            for ix,key in [(3,'F'),(0,'M')]:
                ic=spearmanr(x[i,w[i],ix],y[i,w[i]]).statistic
                np.testing.assert_allclose(ic,z[key].iloc[i],atol=1e-10)
        # Sulle date di taglio rifare anche il pannello e le previsioni con archivio troncato.
        for end in (int(.6*n0),int(.82*n0),n0-10):
            sub=p['a'][p['a'].data<=dt[end-1]].drop(columns='y')
            small=features(sub,dt[:end])
            yy=y[:end,:small['w'].shape[1]].copy()
            yy[-1-h:]=np.nan
            q,_=calc(small['x'],small['w'],small['varia'],small['states'],yy,h)
            np.testing.assert_allclose(q[['L','K','S','R','storica']],z[['L','K','S','R','storica']].iloc[:end],atol=1e-9,rtol=0,equal_nan=True)
        for k in ['L','S','K']:
            who=dict(area=m,H=h,regola=k)
            use=z[k].notna();good=z['ic'+k].notna()
            health.append(dict(**who,previste=use.sum(),valutate=good.sum(),non_mature=(use&z.esito_disponibile.isna()).sum(),
                altre_escluse=(use&~good&z.esito_disponibile.notna()).sum(),n_IC=src.direct.count(),n_parziale=src.partial.count(),
                adv_min=p['a'].adv.min(),prefissi=3,rank_verificati=74,finestre_K=len(logs),embargo_min=min([t[3] for t in logs],default=21)))
            summary.append(dict(**who,**report(z,k)))
            decompose(m,h,k,z)
            for year,v in z.groupby(z.index.year):
                if v['ic'+k].notna().any():annual.append(dict(**who,anno=year,**report(v,k)))
            for nom,lo,hi in [('2022-24',2022,2024),('2025-26',2025,2026)]:
                periods.append(dict(**who,periodo=nom,**report(z[(dt.year>=lo)&(dt.year<=hi)],k)))
            for ix in range(h):phases.append(dict(**who,fase=ix,**report(z.iloc[ix::h],k)))
            if k=='S' or good.sum()<252:continue
            val=z['ic'+k]
            def add(metric,a,b=None):
                a=np.asarray(a);b=np.where(np.isfinite(a),0.,np.nan) if b is None else np.asarray(b)
                n1,n2=np.isfinite(a).sum(),np.isfinite(b).sum()
                if min(n1,n2)<63 or (metric!='separazione' and np.nanstd(a-b)<1.e-12):return
                arrays.extend([a,b])
                labels.append(dict(H=h,regola=k,misura=metric,n1=n1,n2=n2))
            add('IC',val)
            for other in ['F','M','icR']:add('vs'+other[-1],val-z[other])
            if k=='K':add('riduzione_mse',(z.D-z.storica)**2-(z.D-z.K)**2)
            add('separazione',z.D.where(good&(z[k]>0)),z.D.where(good&(z[k]<=0)))
        if m=='USA' and h==5:
            f=z.loc[z.icL.notna()&(z.fase==0)]
            placebo=f.topF.to_numpy().copy()
            np.random.default_rng(9071).shuffle(placebo)
            req=dict(event_returns=f.topL.tolist(),placebo_returns=placebo.tolist(),seed=9071,n_permutations=10000)
            (Q/'tc_in.json').write_text(json.dumps(req))
            for k in ['L','K']:
                v=z.loc[z['ic'+k].notna()&(dt.year>=2025)]
                for month,b in v.groupby(v.index.to_period('M')):
                    cases.append(dict(mese=str(month),regola=k,**report(b,k)))
    if labels:band(m,arrays,labels,bounds)

if __name__=='__main__':
    verify()
    for m in ['USA','TR','EU']:study(m)
    b=pd.DataFrame(bounds)
    b['t']=b.media/b.se
    for m in ['USA','TR','EU']:
        for h in [5,21]:
            for k in ('L','K'):
                sub=b[(b.area==m)&(b.H==h)&(b.regola==k)&(b.misura!='separazione')]
                needed=8 if k=='L' else 10
                counts.append(dict(area=m,H=h,regola=k,richieste=needed,verificate=len(sub),
                    sopra_zero=(sub.inf>0).sum(),passa=len(sub)==needed and (sub.inf>0).all() and (sub[sub.misura=='IC'].t>2).all()))
    for v,n in [(summary,'sintesi'),(b,'bande'),(annual,'anni'),(periods,'periodi'),(phases,'fasi'),(health,'copertura'),
                (counts,'criteri'),(cases,'mesi_USA_5'),(changes,'scomposizione')]:save(v,n)
    print('controlli completati')
