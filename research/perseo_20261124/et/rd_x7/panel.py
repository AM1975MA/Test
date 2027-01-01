from model import *
import hashlib,sys
def verify():
    folder=ROOT.parent/'prev'
    files=(folder/'CONTENUTI.sha256').read_text().splitlines()
    for line in files:
        h,f=line.split('  ',1)
        assert hashlib.sha256((folder/f).read_bytes()).hexdigest()==h,f
    assert pd.read_csv(OUT/'nulla.csv').holm.min()>.05
def features(a,dates,seed=7017):
    # Nessun input di esito, nessuna maschera costruita con y.
    assert not {'y','comune','residuo'}.intersection(a.columns)
    assert not a.duplicated(['data','j']).any() and a.adv.min()>=1.e6
    v=a[a.valido]
    eligible=(v.alto&np.isfinite(v[['anno','freq','mom','beta','vol']]).all(axis=1))
    u=v[eligible].sort_values(['data','j'])
    pos=dates.get_indexer(u.data);assert pos.min()>=0
    j=u.groupby('data').cumcount().to_numpy()
    shape=(len(dates),int(j.max()+1))
    def grid(col):
        z=np.full(shape,np.nan);z[pos,j]=u[col];return z
    ids=grid('j');w=np.isfinite(ids)
    breadth=(v.mom21>0).groupby(v.data).mean().where(v.mom21.notna().groupby(v.data).all()).reindex(dates).to_numpy()
    volbar=v.groupby('data').vol.median().reindex(dates).to_numpy()
    mom,vol,beta,freq,short,old=map(grid,['mom','vol','beta','freq','mom21','anno'])
    x,states,ok=prepare(mom,vol,beta,freq,short,w,breadth,volbar,seed)
    varia=(w.sum(1)>=3)&np.isfinite(stdrank(old,w)).all(1)&np.isfinite(x[:,:,[0,3]]).all((1,2))
    return dict(x=x,w=w,states=states,ok=ok&varia,ids=ids,rows=u.index.to_numpy(),pos=pos,j=j,varia=varia,raw=[mom,vol,beta,freq])
def answers(a,dates,p,h):
    y=np.full(p['w'].shape,np.nan)
    y[p['pos'],p['j']]=a.loc[p['rows'],'y']
    good=(~a.valido|a.y.notna()).groupby(a.data).all().reindex(dates,fill_value=False).to_numpy()
    complete=good&(np.arange(len(dates))+1+h<len(dates))
    y[~complete]=np.nan
    return y,complete
def load(m,h):
    path=ROOT.parent/'prev'/'privati6'
    a=pd.read_parquet(path/f'{m}_{h}.parquet')
    b=pd.read_parquet(path/f'{m}_{h}_b.parquet')
    for k in ['data','j','alto','valido']:assert a[k].equals(b[k])
    a=a[['data','j','adv','alto','valido','anno','mom21','y']].join(b[['freq','mom','beta','vol']])
    z=pd.read_parquet(path/f'{m}_giorni_b.parquet')[h]
    dates=z.index
    assert dates.is_unique and dates.is_monotonic_increasing
    p=features(a.drop(columns='y'),dates)
    y,complete=answers(a,dates,p,h)
    w=p['w'];x=p['x'];tr=stdrank(y,w);tr[~complete]=np.nan
    ic=partial(x[:,:,:4],tr,w)
    direct=dot(x[:,:,3]-x[:,:,0],tr,w.sum(1))
    ic[~p['varia']]=np.nan;direct[~p['varia']]=np.nan
    for new,k in [(ic,'parziale'),(direct,'delta')]:
        np.testing.assert_allclose(new,z[k],atol=1.e-9,rtol=0,equal_nan=True,err_msg=m+str(h)+k)
    p.update(y=y,dates=dates,ic=ic,direct=direct,complete=complete,a=a)
    return p
if __name__=='__main__':
    verify()
    rows=[]
    for m in ['USA','TR','EU']:
        for h in [5,21]:
            p=load(m,h)
            n=len(p['dates']);mature=np.arange(n)+h+1<n
            rows.append(dict(area=m,H=h,calendario=n,prima=p['dates'][0].date(),ultima=p['dates'][-1].date(),
                giorni_X6B=np.isfinite(p['direct']).sum(),parziali_X6B=np.isfinite(p['ic']).sum(),
                possibili=p['ok'].sum(),incomplete=(mature&p['ok']&~p['complete']).sum(),
                non_mature=(~mature&p['ok']).sum(),valutabili=(p['ok']&p['complete']).sum(),
                data_fine_valutabile=p['dates'][p['ok']&p['complete']][-1].date(),ADV_min=p['a'].adv.min()))
    save(rows,'copertura')
    print(pd.DataFrame(rows).to_string(index=False))
