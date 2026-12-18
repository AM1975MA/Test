from predict import *
from scipy.stats import rankdata
def load():
    a=pd.concat([pd.read_csv(D/(m+'.csv'),float_precision='round_trip') for m in ['USA','EU','TR']])
    x,y=inputs()
    a=a.merge(pd.read_csv('et136/out/realized.csv'),on='row',how='left',validate='1:1')
    a[['valid','up','dn']]=y.loc[a.row,['valid','up','dn']].values
    assert (a.groupby(K).valid.transform('all').astype(bool)==a.realized_rank.notna()).all()
    return a[a.realized_rank.notna()].copy()
def score(a):
    rows=[]
    for (m,d),g in a.groupby(K):
        u=g.up.to_numpy(bool);l=g.dn.to_numpy(bool);mask=u|l
        label=u[mask].astype(float);q=g.q.values
        assert len(g)==10 and not (u&l).any()
        for k in ['A','B','C','BF','P','N','E','O','F','coin','R','I']:
            x=np.full(10,.5) if k=='coin' else g[k].values
            rec=dict(market=m,date=d,method=k,up=u.sum(),dn=l.sum())
            if k not in ['B','R','I']:
                rec.update(up_err=np.mean((q*x-u)**2),dn_err=np.mean((q*(1-x)-l)**2))
                if mask.any():
                    quota=label.mean();level=np.average(x,weights=q)
                    rec.update(mse=(level-quota)**2,brier=np.mean((x[mask]-label)**2),quota=quota,level=level)
                    if quota!=.5:
                        rec['hit']=.5+.5*np.sign((level-.5)*(quota-.5))
                        rec['direction']=np.sign(level-.5)
                        rec['balance']=int(u.sum())-int(l.sum())
                    if u.any():rec['tp']=.5+.5*np.sign(x[u]-.5).mean()
                    if l.any():rec['tn']=.5-.5*np.sign(x[l]-.5).mean()
            if u.any() and l.any():rec['auc']=.5+.5*np.sign(x[u,None]-x[l]).mean()
            rank=rankdata(-x)
            rec['rho']=np.corrcoef(rank,g.realized_rank)[0,1] if np.ptp(rank) else 0
            cut=np.sort(x)[-2];top=(x>cut)+(x==cut)*((2-(x>cut).sum())/(x==cut).sum())
            rec['top']=top@g.credit2.values/2
            rows.append(rec)
    return pd.DataFrame(rows)
if __name__=='__main__':
    a=score(load())
    old=pd.read_csv('et138/monthly.csv').query("group=='all' and method in ['P','N','E','O','R','I']")
    z=old.merge(a,on=K+['method'],validate='1:1')
    assert len(z)==len(old)==len(a)//2
    for k in ['auc','brier','tp','tn']:
        assert np.allclose(z[k+'_x'],z[k+'_y'],equal_nan=True)
    a.to_csv(D/'monthly.csv',index=False)
    t=a[a.date>='2024'].copy()
    out=[]
    for period,v in [('main',t),('early',a[a.date<'2024']),*a.groupby(a.date.str[:4])]:
        for (m,k),g in v.groupby(['market','method']):
            out.append(dict(period=period,market=m,method=k,months=len(g),mixed=g.auc.count(),scored=g.brier.count(),votes=g.hit.count(),**g.mean(numeric_only=True).to_dict()))
    r=pd.DataFrame(out)
    r.to_csv(D/'summary.csv',index=False)
    print(r.query("period=='main' and method in ['A','B','P','E','F','C','BF']")[['market','method','votes','hit','mse','auc','rho','top','brier','tp','tn','up_err','dn_err']].round(5).to_string(index=False))
    voting=t[(t.method=='A')&t.hit.notna()].groupby(['market','direction']).agg(months=('hit','size'),accuracy=('hit','mean'),balance=('balance','mean'))
    voting.to_csv(D/'votes.csv')
    print(voting)
    t['month']=t.date.str[:7]
    h=t.pivot(index='month',columns=['market','method'],values=['mse','auc','brier']).reindex(pd.period_range('2024-01','2026-10',freq='M').astype(str))
    data={}
    for m in ['USA','EU','TR']:
        for k,metric,controls in [('A','mse',['F','coin']),('B','auc',['coin','P']),('C','brier',['P','E','F','A','BF'])]:
            for c in controls:data[m,k,c]=(h[metric,m,k]-h[metric,m,c])*(1 if k=='B' else -1)
    x=pd.DataFrame(data);rng=np.random.default_rng(139);rows=[]
    for length in (3,6,12):
        ids=(rng.integers(34,size=(12000,-(-34//length),1))+np.arange(length))%34
        b=np.nanmean(x.values[ids.reshape(12000,-1)[:,:34]],axis=1)
        mu=x.mean().values;se=b.std(0,ddof=1)
        assert np.isfinite(b).all() and (se>0).all()
        c=np.quantile(np.max(abs((b-mu)/se),axis=1),.95)
        for k,n,avg,r in zip(x.columns,x.count(),mu,se*c):rows.append([*k,length,n,avg,avg-r,avg+r])
    bands=pd.DataFrame(rows,columns='market step control block months diff low high'.split())
    bands.to_csv(D/'bands.csv',index=False)
    print(bands.query('low>0 or high<0').round(5))
