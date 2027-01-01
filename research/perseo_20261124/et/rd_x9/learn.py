"""Stime ad espansione mensile. Nessuna etichetta dell'intervallo in previsione."""
from base import *
def reg(x,y,w,z):
    w=w/w.sum()
    mu=w@x;std=np.sqrt(w@(x-mu)**2)
    std=np.where(std<1e-10,1.,std)
    x=np.clip((x-mu)/std,-3,3);z=np.clip((z-mu)/std,-3,3)
    y0=w@y;x0=w@x
    x=x-x0
    xt=x.T*w
    return y0+(z-x0)@np.linalg.solve(xt@x+.1*np.eye(x.shape[1]),xt@(y-y0))
def estimates(s,d):
    y=s[['d_c','loss_c','d_s','loss_s']].values
    x=s[[c for c in s if c.startswith('x')]].values
    t=s.t.values;known=s.known.values
    result=[]
    for first in np.flatnonzero(~d.to_period('M').duplicated()):
        if d[first].year<2022:continue
        test=np.flatnonzero((s.date.dt.to_period('M')==d[first].to_period('M')).values)
        if not len(test):continue
        train=np.flatnonzero(known<first)
        dates,inv,n=np.unique(t[train],return_inverse=True,return_counts=True)
        if len(dates)<126:continue
        assert np.isfinite(y[train]).all() and known[train].max()<min(t[test])
        w=1/n[inv]
        pred=reg(x[train],y[train],w,x[test])
        B=max(2,round(len(dates)/63))
        reps=[]
        for i in range(B):
            mask=(inv*B//len(dates))!=i;rows=train[mask]
            reps.append(reg(x[rows],y[rows],w[mask],x[test]))
        se=np.std(reps,axis=0)*np.sqrt(B-1)
        z=s.iloc[test][['t','date','h','src','j','second21']].copy()
        z['dates_train']=len(dates);z['ultimo_esito']=known[train].max()
        for idx,c in [(0,'c'),(2,'s')]:
            z['EV_'+c]=pred[:,idx]
            z['tail_'+c]=np.maximum(pred[:,idx+1],0)
            z['se_'+c]=se[:,idx]
        result.append(z)
    p=pd.concat(result)
    assert (p.ultimo_esito<p.t).all()
    return p
def pick(p,c):
    v=p['EV_'+c];e=p['se_'+c];l=p['tail_'+c];z=v-e-l
    d={'X':z,'S':(z-e).where(p.second21<=0),'V':v,'G':z.where((p.src&1)>0)}
    r=[]
    for k,f in d.items():
        t=p.assign(margin=f)
        t=t[t.margin>0].sort_values(['t','margin','j'],ascending=[True,False,True]).drop_duplicates('t').copy()
        t['regola']=k;t['costo']=c
        assert (t['EV_'+c]>0).all() and t.t.is_unique
        r.append(t)
    return pd.concat(r)
def run(m):
    s=pd.read_parquet(P/f'y_{m}.parquet')
    with np.load(f'p09/{m}_piani.npz') as z:d=pd.DatetimeIndex(z['date'])
    diag=[];preds=[];dec=[];tests=[]
    for h in (5,21):
        t=s[s.h==h].copy()
        p=estimates(t,d)
        # Troncamento X e permutazione delle etichette non osservabili.
        for start in ('2023-01-01','2025-01-01'):
            ix=d.searchsorted(start);cut=t[t.t<ix].copy()
            cut.loc[cut.known>=ix,['d_c','loss_c','d_s','loss_s']]=1e6
            assert p[p.t<ix].equals(estimates(cut,d[:ix]))
            tests.append(dict(area=m,H=h,taglio=start,controllate=(p.t<ix).sum(),diverse=0))
        preds.append(p)
        for c in 'cs':
            selections=pick(p,c)
            dec.append(selections)
            for reg in methods:
                w=selections[selections.regola==reg]
                b=w.join(t[['d_'+c,'fee_'+c,'loss_'+c,'d_'+c+'1','d_'+c+'2']])
                for per in ('2022-24','2025-26','2022-26'):
                    lo,hi=periods[per];a=b[(b.date>=lo)&(b.date<hi)].copy()
                    g=a.dropna(subset=['d_'+c])
                    v=g['d_'+c]
                    n=p.loc[(p.date>=lo)&(p.date<hi),'t'].nunique()
                    diag.append(dict(area=m,H=h,costi=c,metodo=reg,periodo=per,opportunita=n,cambi=len(a),maturi=len(g),
                        ev_pb=g['EV_'+c].mean(),esito_pb=v.mean(),mediana_pb=v.median(),c1_pb=g['d_'+c+'1'].mean(),c2_pb=g['d_'+c+'2'].mean(),
                        commissioni_pb=g['fee_'+c].mean(),vincenti=(v>1e-8).sum(),perdenti=(v< -1e-8).sum(),invariati=(v.abs()<=1e-8).sum(),
                        rischio_pb=g['tail_'+c].mean(),danno_pb=g['loss_'+c].mean(),da_X7=((a.src&1)>0).sum()))
    pd.concat(preds).to_parquet(P/f'previsioni_{m}.parquet',index=False)
    pd.concat(dec).to_parquet(P/f'scelte_{m}.parquet',index=False)
    return diag,tests
if __name__=='__main__':
    a=[];b=[]
    for m in areas:
        u,v=run(m);a+=u;b+=v
    save(a,'diagnosi');save(b,'cronologia')
    print(pd.DataFrame(a).query('periodo=="2022-24" and metodo=="X" and costi=="c"').round(2).to_string(index=False))
