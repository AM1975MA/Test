"""Exploratory HF08B. Count warnings first, then test only the same admissible changes."""
from verifica import *
from collections import defaultdict

def narrow():
    for name,digest in [('classifiche','77d6348d5b0ba4ad240d97ca0c74cd9bf8b6ed0b50d70eac4728d553d1b2e5ec'),('azioni','e0bdd9188b6f070cf9341eb434a77d1a3ecb37fe2af41319b3e04c1647eef3e4')]:
        assert hashlib.sha256(Path('results/'+name+'.csv.xz').read_bytes()).hexdigest()==digest
    s=pd.read_pickle('tmp/actions.pkl')
    valid=s.inside & s.position.eq(s.old_position+1)&s.agree&s.gap.abs().le(1+EPS)
    assert (s.loc[valid,'Sempre']>0).all()
    s['Avviso']=np.where(valid,s.Sempre,np.where(s.action.eq(0),0.,-1.))
    save('B_proposte',s.loc[valid,ID+['old_position','position','gap','weight','cost','veto','Avviso','missing64']])
    jobs=[(m,'Avviso',s[s.market==m].copy()) for m in M]
    with ProcessPoolExecutor(3) as pool:
        bag=list(pool.map(engine.worker,jobs))
    data={k:pd.concat([b[k] for b in bag],ignore_index=True) for k in bag[0]}
    assert data['prefissi'].err.max()<1.e-7 and data['riconciliazione'].max_nav.max()<1.e-7
    assert data['omissioni'].error.max()<1.e-7
    assert data['decisioni'].loc[lambda t:t.action.ne(0),ID].merge(s.loc[valid,ID],on=ID,how='left',indicator=True)._merge.eq('both').all()
    assert not c.check_sessions(data['eseguiti']).off_session.any()
    pd.to_pickle(data,'tmp/B.pkl')
    for k in ['metriche','mesi','prefissi','riconciliazione','omissioni','decisioni']:
        frame=data[k].drop(columns=['family','locked','a','b','proposed','challenger'],errors='ignore')
        save('B_'+k,frame,k in ['mesi','decisioni'])

def count_arrays(x):
    p=x.common&x.near&x.prefer.eq('secondo')
    h=x.assign(n_err=x.error*x.near,w_err=x.error*(~x.near),alert=p.astype(int),
               hit=p*x.error,return_on_alert=p*x.delta)
    assert x.groupby(K).near.sum().eq(5).all()
    vals=['n_err','w_err','alert','hit','return_on_alert']
    t=h[h.common].groupby(['market',h.date.dt.strftime('%Y-%m')])[vals].sum()
    return np.stack([t.loc[m].reindex(GRID).values for m in M],axis=1)

def ratios(groups):
    n,w,k,h,r=np.moveaxis(groups,-1,0)
    return np.stack([n/5-w/4,h/k-.5,h/k-(n-h)/(5-k),r/5],axis=-1)

def resample(arr,block):
    size=len(arr)
    idx=np.random.default_rng(20261212).integers(0,size,size=(12000,(size+block-1)//block))
    idx=((idx[:,:,None]+np.arange(block))%size).reshape(len(idx),-1)[:,:size]
    mask=np.isfinite(arr).all(axis=(1,2))
    arr[~mask]=np.nan
    counts=np.zeros((len(idx),size))
    np.add.at(counts,(np.arange(len(idx))[:,None],idx),1.)
    n=mask.sum()
    assert n>=24
    vals=arr[mask]
    estimate=ratios(vals.mean(axis=0))
    weights=counts[:,mask]
    sim=ratios(((weights@vals.reshape(n,-1))/weights.sum(axis=1,keepdims=True)).reshape(-1,3,5))
    assert np.isfinite(sim).all()
    np.testing.assert_allclose(sim[:25],ratios(np.nanmean(arr[idx[:25]],axis=1)),atol=1.e-12)
    sd=sim.std(axis=0,ddof=1)
    assert (sd>0).all()
    q=np.quantile(np.max(abs(sim-estimate)/sd,axis=(1,2)),.95)
    return [dict(market=m,metric=g,block=block,months=n,events=int(vals[:,i,2].sum()),hits=vals[:,i,3].sum(),
             estimate=estimate[i,j],se=sd[i,j],q=q,lo=estimate[i,j]-q*sd[i,j],hi=estimate[i,j]+q*sd[i,j])
            for i,m in enumerate(M) for j,g in enumerate(['vicini_meno_lontani','su_meta','su_altri','vantaggio'])]
def report():
    rows=[]; funnel=[]
    s=pd.read_pickle('tmp/actions.pkl')
    q=pd.read_pickle('tmp/quality.pkl')
    p=select_panel().query('date>=@B and in10')
    x=read('base_duelli',True)
    own=p[p.incumbent].set_index(K+['position'])
    links=x.rename(columns={'pos':'position'}).merge(own.reset_index()[K+['position','incumbent']],how='left',on=K+['position'],validate='1:1')
    valid=s[s.inside&s.position.eq(s.old_position+1)].copy()
    possible=valid.rename(columns={'position':'to','old_position':'position'})[K+['position','action']]
    links=links.merge(possible,on=K+['position'],how='left',validate='1:1')
    d=read('B_decisioni',True).query('scenario=="base"')[K+['action','buy_on_day']].rename(columns={'action':'taken'})
    links=links.merge(d,on=K,validate='m:1')
    for m,h in links.groupby('market'):
        for sample,sub in [('all',h),('common',h[h.common])]:
            candidates=sub[sub.near&sub.prefer.eq('secondo')]
            buy=candidates[candidates.taken.eq(candidates.action)]
            funnel.append(dict(market=m,sample=sample,n=len(sub),near=sub.near.sum(),warning=len(candidates),
                               held=candidates.incumbent.eq(True).sum(),possible=candidates.action.notna().sum(),
                               decisions=len(buy),buys=buy.buy_on_day.sum()))
    save('B_passaggi',pd.DataFrame(funnel))
    for ver in ['base','D2','terminale']:
        arr=count_arrays(read(ver+'_duelli',True))
        for first,start in [(0,'2022-01'),(12,'2023-01')]:
            for b in [6,3,12]:
                rows.extend(dict(r,version=ver,start=start) for r in resample(arr[first:].copy(),b))
    save('B_bande',pd.DataFrame(rows))
if __name__=='__main__':
    narrow()
    report()
