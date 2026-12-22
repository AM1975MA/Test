from ciclo import *
def ordered(f):
    return np.array([np.lexsort((names,-row)) for row in f])
def run():
    old=np.load('tmp03/stime.npz')
    r=o[ix[test]+21]/o[ix[test]]-1
    np.testing.assert_array_equal(r,old['Y'][test])
    D=dates[ix[test]]
    N=len(D)
    windows=dict(tutto=np.ones(N,bool))
    windows.update({str(y):D.year==y for y in (2024,2025,2026)})
    rng=np.random.default_rng(20261222)
    idx=((rng.integers(0,N,(10000,(N+2)//3,1))+np.arange(3))%N).reshape(10000,-1)[:,:N]
    def ci(x,n=None):
        if n is None:n=np.ones(N)
        z=x[idx].sum(axis=1)/n[idx].sum(axis=1)
        return dict(delta=x.sum()/n.sum(),low=np.quantile(z,.025),high=np.quantile(z,.975))
    data=np.load(tmp/'input.npz')
    P=data['P'][test]
    seq=data['phase'];when=data['when']
    pairs=pd.read_csv('eq02/out/A/coppie.csv')
    g=pd.Index(names).get_indexer(pairs[['a','b']].values.ravel()).reshape(-1,2)
    assert (g>=0).all() and (pd.to_datetime(pairs.piano)==D).all()
    rank={'EQ02':g}
    stats=[];detail=[];scores=[];quality={};result={};effects=[];examples=[]
    oldr=np.load('tmp03/graduatorie.npz')
    for s in ['TCM']+modes:
        if s=='TCM':
            p=old['pred'][7,test];mu=old['means'][test]
        else:
            a=np.load(tmp/(s+'.npz'))
            p=a['prob'];mu=a['means']
            np.testing.assert_allclose(mu,old['means'][test],atol=1e-12)
        np.testing.assert_allclose(p.sum(axis=2),1,atol=1e-12)
        rank[s]=ordered((p*mu[:,None,:]).sum(axis=2))
        np.testing.assert_array_equal(rank[s],oldr['TCM'] if s=='TCM' else a['rank'])
        for h in (1,2,3):
            down=p[:,:,:4-h].sum(axis=2);up=p[:,:,3+h:].sum(axis=2)
            move=abs(r)>=h/10
            for key,est,obs,sel in [('verso',up/(up+down),r>0,move),
                    ('ampiezza',up+down,move,np.ones_like(move)),('rialzo',up,r>=h/10,np.ones_like(move)),
                    ('ribasso',down,r<=-h/10,np.ones_like(move))]:
                err=sel*(est-obs)**2
                quality[s,h,key]=(err.sum(axis=1),sel.sum(axis=1))
                for period,mask in windows.items():
                    use=mask[:,None]&sel
                    scores.append(dict(model=s,task=key,threshold=h*10,period=period,n=use.sum(),
                        brier=err[use].mean(),forecast=est[use].mean(),observed=obs[use].mean()))
    for s,indices in rank.items():
        for k in ([2] if s=='EQ02' else [1,2,5,10,20,50]):
            selected=indices[:,:k]
            y=np.take_along_axis(r,selected,axis=1)
            rv=result[s,k]=y.mean(axis=1)
            matched=np.array([len(set(x)&set(z))/k for x,z in zip(selected,rank['L'][:,:k])])
            for period,mask in windows.items():
                sample=rv[mask];market=r[mask].mean(axis=1)
                high=sample.argmax()
                stats.append(dict(model=s,k=k,period=period,n=len(sample),mean=sample.mean(),median=np.median(sample),
                    market=market.mean(),over_market=(sample>market).sum(),up=(sample>0).sum(),min=sample.min(),
                    max=sample.max(),best=D[mask][high],omit_best=np.delete(sample,high).mean(),overlap_L=matched[mask].mean()))
            if k in [2,10]:
                for t,v in enumerate(rv):
                    detail.append(dict(model=s,k=k,date=D[t],end=dates[ix[test[t]]+21],r21=v,overlap_L=matched[t]))
        if s in ['EQ02','L','W']:
            for t,day in enumerate(D):
                for i in indices[t,:2]:
                    w=seq[when[:,0]==test[t],i,:]
                    record=dict(model=s,date=day,ticker=names[i],r21=r[t,i])
                    for l,key in enumerate('TCM'):
                        record[key]='-'.join(str(int(x)+1) for x in w[:,l])+'>'+str(int(P[t,i,l])+1)
                    examples.append(record)
    for a1,b1 in [('W','L'),('WT','L'),('WC','L'),('WM','L'),('W','TCM'),('L','TCM')]:
        for h in [1,2,3]:
            for key in ['verso','ampiezza']:
                val,count=quality[a1,h,key]
                effects.append(dict(model=a1,ref=b1,task=key+str(h*10),**ci(val-quality[b1,h,key][0],count)))
        for k in (1,2,5,10,20,50):
            x=result[a1,k]-result[b1,k]
            effects.append(dict(model=a1,ref=b1,task='top'+str(k),**ci(x)))
    summary=[]
    for s in ['W','WT','WC','WM']:
        for k in [2,10]:
            x=result[s,k];y=result['L',k];delta=x-y
            diff=np.array([not np.array_equal(np.sort(j),np.sort(l)) for j,l in zip(rank[s][:,:k],rank['L'][:,:k])])
            loo=(delta.sum()-delta)/(len(delta)-1)
            summary.append(dict(model=s,k=k,changed=diff.sum(),wins=(delta>1e-10).sum(),
                losses=(delta< -1e-10).sum(),delta=delta.mean(),min_loo=loo.min(),max_loo=loo.max(),
                omit_best_delta=np.delete(delta,x.argmax()).mean(),outperform_years=sum(delta[mask].mean()>0 for period,mask in windows.items() if period!='tutto')))
    save(scores,'probabilita');save(detail,'piani');save(stats,'graduatorie')
    save(summary,'sensibilita');save(effects,'differenze');save(examples,'coppie')
    np.savez_compressed(tmp/'rank.npz',**rank)
    print('OK',len(effects),len(stats))
if __name__=='__main__':run()
