"""Chronological forecasts on future growth regularity and rank reversals."""
from piani09 import *
from scipy.stats import rankdata
BASE=['position','R21','R63','Vol','Stabilita']
PAIR=['pos','lg','close_gap','dv','ds','d21','d63','near_dv','near_ds','near_d21','near_d63']
TF=['future_G','positive3','return21']
TP=['error','delta']
BINARY={'error','positive3'}

def future(z,version):
    frames=[]
    for m,h in z.groupby('market'):
        a=d2.carica(m,base=version=='base')
        days=pd.DatetimeIndex(a['dates'])
        names=pd.Index(a['names'])
        loc=days.get_indexer(h.date)
        ti=names.get_indexer(h.ticker)
        assert loc.min()>=0 and ti.min()>=0
        stop=loc+21
        live=stop<=days.get_loc(D)
        idx=loc[:,None]+np.arange(4)[None,:]*7
        idx[~live]=0
        px=a['open'][idx,ti[:,None]]
        volume=a['volume'][idx,ti[:,None]]
        ok=live & np.isfinite(px).all(1)&np.isfinite(volume).all(1)&(px>0).all(1)&(volume>0).all(1)
        px[~ok]=np.nan
        r=np.diff(np.log(px),axis=1)
        frame=h[K+BASE+['G','G21','G63','G60','gaps']].copy()
        frame['end']=pd.to_datetime(np.where(live,days.values[idx[:,-1]],np.datetime64('NaT')))
        frame['complete']=ok
        frame['future_G']=[growth.growth(rv) if valid else np.nan for rv,valid in zip(r,ok)]
        frame['positive3']=np.where(ok,(r>0).all(axis=1).astype(float),np.nan)
        frame['return21']=px[:,-1]/px[:,0]-1.
        frame['valid']=frame.complete & frame.groupby(K).complete.transform('sum').ge(8)
        frames.append(frame)
    return pd.concat(frames,ignore_index=True)

def pairs(z,x):
    g=z.sort_values(K+['position'])
    v=g.groupby(K)[['G','R21','R63','G21','G63']].diff()
    p=g[K].assign(pos=g.position-1).join(v.rename(columns={'G':'dg','R21':'d21','R63':'d63','G21':'dg21','G63':'dg63'}))
    h=x.merge(p[p.pos>=1],on=K+['pos'],validate='1:1')
    h['lg']=np.log1p(h.gap)
    h['close_gap']=h.near.astype(int)
    for k in ['dv','ds','d21','d63','dg']:h['near_'+k]=h[k]*h.close_gap
    return h

def fit(t,f,y,w,cols):
    x=t[cols].to_numpy(float)
    mu=w@x
    sd=np.sqrt(w@((x-mu)**2))
    sd[sd<1.e-12]=1.
    x=(x-mu)/sd
    mean=w@y
    beta=np.linalg.solve((x.T*w)@x+.10*np.eye(x.shape[1]),(x.T*w)@(y-mean))
    return mean+((f[cols].to_numpy(float)-mu)/sd)@beta, beta

def predict(d,fields,added,targets,key):
    out=[];fold=[]
    for period,v in d[d.date.ge(B)].groupby(d.date.dt.to_period('Q')):
        cut=period.start_time
        t=d[d.valid&d.end.lt(cut)]
        n=t.groupby('market').date.nunique()
        assert len(n)==3 and n.min()>=12 and t.end.max()<cut
        weight=1/(3*t.market.map(n)*t.groupby(K).date.transform('size')).to_numpy()
        assert abs(weight.sum()-1)<1.e-10
        y=t[targets].to_numpy(float)
        assert np.isfinite(y).all()
        f=v[K+[key]].copy()
        f['latest']=t.end.max()
        local=t.groupby(K)[targets].mean().groupby('market').mean()
        for target in targets:f['Media_'+target]=v.market.map(local[target])
        for method,cols in [('Base',fields),('Estesa',fields+added)]:
            pred,beta=fit(t,v,y,weight,cols)
            for i,target in enumerate(targets):
                values=pred[:,i]
                if target in BINARY or target=='future_G':values=values.clip(0.,1.)
                f[method+'_'+target]=values
                fold.append(dict(cut=cut,latest=t.end.max(),target=target,method=method,**n,**dict(zip(cols,beta[:,i]))))
        out.append(f)
    return pd.concat(out,ignore_index=True),pd.DataFrame(fold)

def summary(f,preds,targets,key,ver):
    d=f.query('date>=@B').merge(preds,on=K+[key],validate='1:1')
    assert d.latest.lt(d.date.dt.to_period('Q').dt.start_time).all()
    d['common']=common(d)
    series={};rows=[]
    for m,h in d.groupby('market'):
        for target in targets:
            for tag,v in ([('all',h),('near',h[h.near])] if key=='pos' else [('all',h)]):
                v=v[v.valid]
                for a,b in ([('Estesa','Base')] if key=='pos' else [('Base','Media'),('Estesa','Base')]):
                    s=v[['date','common']].copy()
                    s['left']=(v[target]-v[a+'_'+target])**2
                    s['right']=(v[target]-v[b+'_'+target])**2
                    by=s.groupby('date')[['left','right']].mean()
                    by.index=by.index.strftime('%Y-%m')
                    series[m,target,tag,a,b]=by.right-by.left
                    for sample,mask in [('own',s.common.notna()),('common',s.common),('since23',s.common&s.date.dt.year.ge(2023))]:
                        sub=s[mask]
                        avg=sub.groupby('date')[['left','right']].mean()
                        u,cost=avg.mean()
                        rows.append(dict(market=m,version=ver,sample=sample,target=target,scope=tag,arm=a,ref=b,
                            months=len(avg),n=len(sub),loss=u,baseline=cost,benefit=cost-u,reduction=1-u/cost))
    save(ver+('_coppie' if key=='pos' else '_singoli'),d,True)
    return pd.DataFrame(rows),family(series,['market','target','scope','arm','ref'],ver),d

def summaries(d,v,ver):
    result=[];audit=[]
    for m,k in d[d.common].groupby('market'):
        for label,p in [('tutte',k),('vicine',k[k.near]),('vicine_complete',k[k.near&k.complete])]:
            for name,ids in [('secondo',p.dg>EPS),('primo',p.dg<-EPS),('pari',p.dg.abs()<=EPS),
                            ('secondo_accordo',(p.dg>EPS)&(p.dv>EPS)&(p.ds>EPS)),('avviso',(p.dv>EPS)&(p.ds>EPS))]:
                h=p[ids]
                result.append(dict(version=ver,market=m,sample=label,signal=name,n=len(h),months=h.date.nunique(),
                    overtakes=h.error.sum(),rate=h.error.mean(),delta=h.delta.mean(),dd_saved=h.dd.mean(),dd_n=h.dd.count()))
    for m,k in v[v.common].groupby('market'):
        z=k.copy()
        z['p']=(z.groupby('date').G.rank(method='average')-1)/(z.groupby('date').G.transform('size')-1)
        for group,mask in [('alto',z.p.ge(.75)),('basso',z.p.le(.25)),('tutti',z.p.notna())]:
            a=z[mask]
            b=a.groupby('date')[TF].mean()
            audit.append(dict(version=ver,market=m,group=group,n=len(a),months=len(b),**b.mean().to_dict()))
    return pd.DataFrame(result),pd.DataFrame(audit)

def run():
    z=pd.read_pickle('tmp/quality.pkl')
    tables=[]
    for ver in ['base','D2']:
        singles=future(z,ver)
        x,o,y=v8.outcomes(ver)
        y.to_pickle('tmp/y_'+ver+'.pkl')
        p=pairs(z,x)
        if ver=='base':
            singles.to_pickle('tmp/single.pkl');p.to_pickle('tmp/pair.pkl')
            pred,fold=predict(singles,BASE,['G'],TF,'position')
            pp,fp=predict(p,PAIR,['dg','near_dg'],TP,'pos')
            save('fit_singoli',fold);save('fit_coppie',fp)
        a,b,v=summary(singles,pred,TF,'position',ver)
        c,e,d=summary(p,pp,TP,'pos',ver)
        r=v8.rank_eval(o,ver)
        tables.append((a,b,c,e)+r+summaries(d,v,ver))
    for name,p in zip(['errori_singoli','bande_singoli','errori_coppie','bande_coppie','top2','bande_top2','bande_calo','sorpassi','fasce'],zip(*tables)):
        save(name,pd.concat(p,ignore_index=True))
if __name__=='__main__':run()
