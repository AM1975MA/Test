from base import *
from scipy.stats import rankdata
from functools import lru_cache
import sys
PRIM=['D2v','D3','D4']
@lru_cache(None)
def draws(n,b):
    rnd=np.random.default_rng(20261212); r=12000
    ofs=rnd.integers(n,size=(r,(n+b-1)//b))
    idx=((ofs[:,:,None]+np.arange(b))%n).reshape(r,-1)[:,:n]
    return np.bincount((idx+np.arange(r)[:,None]*n).ravel(),minlength=n*r).reshape(r,n).astype(float)
def bounds(t,blocks=(6,3,12)):
    # t: months x contrasts. max-t synchronized in each block scenario
    x=t.to_numpy(); est=x.mean(0); assert np.isfinite(x).all()
    all_b=[]
    for b in blocks:
        boot=draws(len(t),b)@x/len(t)
        all_b.append(ci(t.columns,est,boot,len(t),b))
    return pd.concat(all_b)
def ci(cols,est,boot,n,b):
    s=boot.std(0,ddof=1);ok=(s>1.e-13)&(n>=24)
    q=np.quantile(np.max(abs((boot[:,ok]-est[ok])/s[ok]),axis=1),.95) if ok.any() else np.nan
    w=np.where(ok,q*s,np.nan)
    r=cols.to_frame(index=False)
    r['months']=n;r['block']=b;r['delta']=est;r['l95']=est-w;r['u95']=est+w;r['se']=s;r['max_t']=q
    return r
def stats(g,names,group):
    p=g[names].to_numpy();raw=g.ret.to_numpy()[:,None];y=(raw>0);hit=(p>.5)==y
    br=((p-y)**2);neg=(~y).ravel();pos=y.ravel()
    auc=(rankdata(p,axis=0)[pos,:].sum(0)-pos.sum()*(pos.sum()+1)/2)/(pos.sum()*neg.sum()) if pos.any() and neg.any() else np.nan
    h1=hit[pos].mean(0) if pos.any() else np.nan;h0=hit[neg].mean(0) if neg.any() else np.nan
    f=np.clip(p,1.e-6,1-1.e-6)
    return pd.DataFrame(dict(**group,model=names,n=len(g),months=g.date.nunique(),br=br.mean(0),diff=br[:,[names.index('Q')]].mean()-br.mean(0),accuracy=hit.mean(0),balanced=(h1+h0)/2,auc=auc,tpr=h1,tnr=h0,up=y.mean(),called_dn=(p<=.5).mean(0),logloss=-np.where(y,np.log(f),np.log(1-f)).mean(0)))
def main(early=False):
    df=pd.read_csv(O/('prima.csv.gz' if early else 'previsioni.csv.gz'),parse_dates=['date','end','cut','latest'],dtype={'h':str},float_precision='round_trip')
    assert (df.latest<df.cut).all() and (df.cut<=df.date).all()
    names=['Locale']+[k[2:] for k in df if k.startswith('r_')]
    assert df[names].notna().all().all()
    df['mo']=df.date.dt.strftime('%Y-%m');df['year']=df.date.dt.year
    assert (df.groupby(['market','h','mo']).date.nunique()==1).all()
    common=sorted(set.intersection(*[set(g.mo) for _,g in df[df.valid].groupby(['market','h'])]))
    # greedy non-overlap across all markets and all horizons at once
    no=[];last={}
    for month in common:
        g=df[df.mo==month]
        if all(x.date.min()>=last.get(m,pd.Timestamp('2000-01-01')) for m,x in g.groupby('market')):
            no.append(month)
            for m,x in g.groupby('market'):last[m]=x.end.max()
    out=[];years=[];allint=[];months=[];summ=[]
    for scope,mask in [('ORIG',df.position>0),('Piano',df.slot.notna())]:
        d=df[mask&df.valid].copy()
        idx=['market','h','mo']
        assert d.groupby(idx).size().eq(10 if scope=='ORIG' else 2).all()
        scores=(d[names].sub((d.ret>0).astype(float),axis=0)**2).groupby([d[k] for k in idx]).mean()
        months.append(scores.reset_index().assign(scope=scope))
        diffs=-scores.sub(scores.Q,axis=0)
        tbl=diffs[PRIM].unstack(['h','market']).reindex(common);tbl.columns.names=['model','h','market']
        b=bounds(tbl).assign(scope=scope,family='primary')
        allint.append(b)
        if not early:
            sec=[k for k in names if k not in PRIM+['Q','Locale'] and '_' not in k]
            tb=diffs[sec].unstack(['h','market']).reindex(common);tb.columns.names=tbl.columns.names
            allint.append(bounds(tb).assign(scope=scope,family='others'))
            pairs={k+'-'+j:scores[j]-scores[k] for k,j in [('D2v','VR'),('D3','D2v'),('D3','Livelli3'),('D4','D3'),('Ampiezza','VU'),('D2v','V')]+[(a+str(i),c) for a in ['Scala1','Zero','Kal','Rob'] for i,c in zip([2,3,4],PRIM)]+[('Limitato','D3')]}
            tb=pd.DataFrame(pairs).unstack(['h','market']).reindex(common);tb.columns.names=tbl.columns.names
            allint.append(bounds(tb).assign(scope=scope,family='steps'))
            seeds=[]
            for k in PRIM:
                for seed in ['','_11','_37']:
                    seeds.append(dict(model=k,seed=seed[1:] or '20261213',series=(scores['Q'+seed]-scores[k+seed]).unstack(['market','h']).reindex(common)))
            for z in seeds:
                for (m,h),v in z['series'].mean().items():summ.append(dict(scope=scope,model=z['model'],seed=z['seed'],market=m,h=h,delta=v))
        for (m,h),g in d.groupby(['market','h']):
            s=dict(scope=scope,market=m,h=h)
            for t,x in [('Tutte',g),('Comuni',g[g.mo.isin(common)]),('Separate',g[g.mo.isin(no)]),('Archivio',g[g.mo.isin(common)&~g.archive_fallback]),('Dal2023',g[g.mo.isin(common)&(g.year>=2023)])]:
                out.append(stats(x,names,dict(**s,sample=t)))
            for a,x in g.groupby('year'):years.append(stats(x,['Q']+PRIM,dict(**s,year=a)))
            u=diffs.loc[(m,h),:].loc[common]
            best=(u.sum()-u.max())/(len(u)-1)
            for k in PRIM:
                b.loc[(b.model==k)&(b.market==m)&(b.h==h),'trim']=best[k]
    pr='' if not early else 'provv_'
    for f,l in [('accuratezza',out),('annuale',years),('intervalli',allint),('brier_mensile',months)]:
        save(pd.concat(l,ignore_index=True),pr+f+'.csv')
    if summ:save(pd.DataFrame(summ),'semi.csv')
    save(pd.DataFrame(dict(month=common,nonoverlap=[m in no for m in common])),pr+'mesi.csv')
    print('months',len(common),len(no))
    print(pd.concat(out).query('scope=="ORIG" and sample=="Comuni" and h in ["21","M"] and model in ["Q","D2v","D3","D4","Locale"]')[['market','h','model','br','diff','accuracy','balanced','auc','up']].round(5).to_string(index=False))
if __name__=='__main__':main(len(sys.argv)>1)
