from common154 import *
from sklearn.linear_model import LogisticRegression,Ridge
import zipfile,io
def build():
    raw=pd.concat([rd(p) for p in sorted(Path('et119/out').glob('forecast*.gz'))],ignore_index=True)
    b=rd('et132/b/orders.csv.gz').set_index('row');o=rd('et132/lock/orders.csv.gz').set_index('row')
    f=raw.loc[b.index].join(b[['R']]).join(o[['ORIG']]).rename(columns={'market':'m'})
    assert len(f)==58030 and (f.rep&f.ok).all() and not f.duplicated(['m','date','family_id']).any()
    f=f.merge(rd('et153/events.csv').query('plan')[['m','date','end']],on=['m','date'],validate='m:1')
    assert len(f)==58030
    parts=[]
    for m in M:
        d=np.load('et148/'+m+'_daily.npz');a,j=np.nonzero(d['valid']&(d['fam']>=0))
        v=np.load('et151/'+m+'_scores.npy')
        assert hashlib.sha256(v).hexdigest()==rd('et151/lock.csv').set_index('m').loc[m,'digest']
        reg=pd.Index(d['tick']);dates=pd.Index(d['day'])
        with zipfile.ZipFile(os.environ['PERSEO_Q']) as z:
            p=np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')))
            op=p['open'].astype(float);c=p['close'].astype(float);vol=p['volume'];ds=pd.DatetimeIndex(p['dates']);tick=pd.Index(p['names'])
            if m!='USA':
                q,u=[rd(io.BytesIO(z.read('prova/data/'+n+'.csv'))) for n in ('d_variazioni','d_ottobre_locale')]
                y=pd.concat([q,u[u.market.eq('TR')]]).query('market==@m')
                c[ds.get_indexer(pd.to_datetime(y.day)),tick.get_indexer(y.ticker)]=y.close
                y=y[y.uso=='scambi'];ii=ds.get_indexer(pd.to_datetime(y.day));jj=tick.get_indexer(y.ticker)
                op[ii,jj]=y.open;vol[ii,jj]=y.volume
        for dt,g in f[f.m==m].groupby('date'):
            t=dates.get_loc(dt)-1;g=g.copy()
            pos=reg.get_indexer(g.ticker);assert pos.min()>=0
            s=pd.DataFrame(v[a==t][:,[0,4]],index=j[a==t],columns=['mag','up']).reindex(pos)
            s.index=g.index;g=g.join(s);g['missing']=g.mag.isna().astype(int)
            i,k=ds.get_indexer([dt,g.end.iloc[0]]);cols=tick.get_indexer(g.ticker)
            assert i>=64 and i<k and min(cols)>=0 and (t<0 or dates[t]==str(ds[i-1].date()))
            g['prior']=str(ds[i-1].date())
            close=c[i-64:i,cols];close[close<=0]=np.nan
            for n in [5,21,63]:g['r'+str(n)]=close[-1]/close[-1-n]-1
            g['vol63']=np.nanstd(np.diff(np.log(close),axis=0),axis=0)
            g['draw']=close[-1]/np.nanmax(close,axis=0)-1
            g['ret']=np.where((op[i,cols]>0)&(op[k,cols]>0)&(vol[i,cols]>0)&(vol[k,cols]>0),op[k,cols]/op[i,cols]-1,np.nan)
            g['rankR']=g.R/len(g);g['rankO']=g.ORIG/len(g)
            parts.append(g)
    x=pd.concat(parts);assert len(x)==58030 and (x.prior<x.date).all()
    return x
cols='p down pvol sign rankR rankO mag up missing r5 r21 r63 vol63 draw'.split()
def scale(a,b):
    mu=a.mean().fillna(0);sd=a.std(ddof=0).replace(0,1).fillna(1)
    return [((x.fillna(mu)-mu)/sd).clip(-4,4).values for x in [a,b]]
def proba(x,y,z,n):
    out=np.zeros((len(z),n));classes=np.unique(y)
    if len(classes)==1:out[:,classes[0]]=1
    else:
        model=LogisticRegression(C=.1,max_iter=400,tol=1e-7).fit(x,y)
        out[:,classes]=model.predict_proba(z)
    return out
def fit(g):
    rows=[]
    for dt,z in g.groupby('date'):
        h=g[(g.end<dt)&g.ret.notna()]
        if h.date.nunique()<4:continue
        x,b=scale(h[cols],z[cols]);y=h.ret.values
        lab=np.select([y<=-.08,y<0,y<.08],[0,1,2],default=3)
        w=z[['m','date','ticker','end','ret','prior','vol63','rankO','rankR','mag','up']].copy()
        w['last']=h.end.max();w['n']=len(h);w['avg']=y.mean()
        w[['bigloss','smallloss','smallwin','bigwin']]=proba(x,lab,b,4)
        w['winner']=proba(x,(y>=.08).astype(int),b,2)[:,1]
        w['protected']=w.winner.rank(ascending=False,method='first')<=np.ceil(len(w)/4)
        w['prob']=proba(x,(y>=0).astype(int),b,2)[:,1]
        for k,mask in [('gain',y>=0),('loss',y<0)]:
            w[k]=np.maximum(0,Ridge(alpha=20).fit(x[mask],abs(y[mask])).predict(b))
        w['expected']=w.prob*w.gain-(1-w.prob)*w.loss
        rows.append(w)
    return pd.concat(rows)
if __name__=='__main__':
    f=build();x=pd.concat([fit(g) for _,g in f.groupby('m')])
    assert (x['last']<x.date).all()
    x.to_csv(Z/'panel.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.15g')
    save(f[['m','date','ticker','end','ret']],'universe')
    print(x[x.date>='2024'].groupby('m').ret.agg(['count','size']))
