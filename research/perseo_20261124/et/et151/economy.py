from train import *
read=pd.read_csv
def weights(m):
    base=read(Z/'base.csv',index_col='row').query('market==@m')
    price=base.gain; dates=sorted(base.date.unique());assert len(dates)==33
    rank={};vote={}
    def add(prefix,f,keys=None):
        for k in (keys if keys is not None else f.columns):rank[prefix+'.'+k]=f[k].reindex(base.index)
    def timing(prefix,f,keys=None):
        h=f[f.market==m].groupby('date').first().loc[dates]
        for k in (keys if keys is not None else h.columns):vote[prefix+'.'+k]=h[k].values
    vote['140.always']=np.ones(33)
    f=read('et138/locked.csv',index_col='row');add('138',f,'P N O E R I VOL'.split())
    h=read('et139/'+m+'.csv',index_col='row');add('139',h,'P N E O R I B C BF'.split());timing('139',h,['A','F'])
    vote['138.freq']=vote['139.F']
    h=read('et140/'+m+'.csv',index_col='row');h['C']=h.J.where(h.keep);h['rest']=h.J.where(~h.keep);h['Pkeep']=h.P.where(h.keep)
    add('140',h,'P U A corrected J C rest Pkeep'.split());timing('140',h,'M X D T K B'.split())
    timing('140',read('et140/extra_lock.csv'),'dispersion disagreement square change outside_q gap_q'.split())
    for k in ['141','142']:
        v=read('et'+k+'/predictions.csv');timing(k,v,list(v.columns[2 if k=='141' else 4:]))
    v=read('et141/extra_lock.csv');timing('141',v,list(v.columns[5:]))
    v=read('et143/policy.csv');timing('143',v,'old freq S G L Gc ridge L1 EN ridgepool ENpool'.split())
    t=read('et143/tuning.csv');t['market']=v.market;t['date']=v.date;timing('143.tune',t,list(t.columns[:12]))
    v=v[v.market==m].reset_index(drop=True);h=read('et143/'+m+'.csv');assert v.date.is_monotonic_increasing
    h=pd.concat([v[['market','date']],h],axis=1);timing('143.fixed',h,list(h.columns[2:]))
    add('143.panel',read('et143/panel.tmp.gz',index_col='row'))
    for k,start in [('144','p'),('145','Raw'),('146','D'),('147s','linear_dn')]:
        h=read('et'+k+'/pred.csv.gz',index_col='row').loc[base.index]
        assert h.date.equals(base.date)
        h=h.loc[:,start:].copy()
        if k=='144':
            h['net']=h.AB-h.fall
            for col in ['fall','down','lose','base_lose','minus','base_minus']:h[col]*=-1
        if k=='147s':
            for c in ['linear','forest','extra','hist','lgb','avg']:
                h[c+'_net']=h[c+'_up']-h[c+'_dn'];h[c+'_dn']*=-1
        add(k,h)
    if m=='USA':
        h=read('et146/refit.csv.gz').pivot(index='row',columns='excluded',values='value');h.columns=h.columns.astype(str);add('146.excl',h)
    d=data(m);A=np.load(O/(m+'_alerts.npz'));B0=np.load(P/(m+'_archive.npz'))['alarms']
    y=np.load(Q/(m+'_alerts.npz'));names0=y['names'];old=y['alerts']
    idx=np.full_like(d['mask'],-1,int);idx[y['a'],y['b']]=np.arange(len(old))
    s=np.load(Z/(m+'_scores.npy'));s149=np.load(P/(m+'_scores.npy'),mmap_mode='r');s150=np.load(Q/(m+'_pred.npy'),mmap_mode='r')
    alarm={k:A[k] for k in A.files}
    random=np.load(Z/(m+'_random.npz'))
    rank=pd.DataFrame(rank);vote=pd.DataFrame(vote)
    tick=pd.Index(sorted(base.ticker.unique()));prev=None;monthly=[];audit=[]
    for h,(date,g) in enumerate(base.groupby('date')):
        W={};n=len(g);loc=tick.get_indexer(g.ticker);assert len(set(loc))==n
        def eq(k,flag):
            flag=np.asarray(flag,float);W[k]=flag/max(flag.sum(),1)
        def top(k,x):
            x=np.asarray(x,float);valid=np.isfinite(x);count=(valid.sum()+9)//10
            if count==0:W[k]=np.zeros(n);return
            cut=np.partition(x[valid],-count)[-count];above=x>cut;ties=x==cut
            W[k]=(above+ties*((count-above.sum())/ties.sum()))/count
        eq('137C.R',g.R);eq('137C.all',np.ones(n));assert g.R.sum()==10
        eq('137C.paired',g.index.isin(readpairs[(m,date)]))
        for k,x in rank.loc[g.index].items():top(k,x)
        for k in ['R','I']:eq('137C.'+k+'2',rank.loc[g.index,'138.'+k]>=-2)
        for k,x in vote.iloc[h].items():
            assert np.isfinite(x),k
            W[k]=W['137C.R']*(x>.5)
        t=np.searchsorted(d['day'],date)-1;assert d['day'][t+1]==date
        j=pd.Index(d['tick']).get_indexer(g.ticker);assert min(j)>=0
        ix=idx[t,j];ok=ix>=0
        pos=np.searchsorted(d['b'][d['edge'][t]:d['edge'][t+1]],j)+d['edge'][t]
        valid=d['valid'][t,j]&(d['fam'][t,j]>=0)
        assert np.all(d['b'][pos[valid]]==j[valid])
        audit.append([m,date,d['day'][t],n,valid.sum(),ok.sum(),g.gain.isna().sum()])
        def alerts(k,v):eq(k,ok&((v&31)>0)&((v&7936)==0))
        for k,v in alarm.items():alerts('148.h'+k,v[t,j])
        for l,k in enumerate(policies):alerts('149.alert.'+k,B0[t,j,l])
        for l,k in enumerate(names0):
            if k!='all':alerts('150.alert.'+k,old[ix,l])
        for prefix,values,labels in [('149',s149[ix],names),('150',s150[ix],['onset','early','joint'])]:
            for l,k in enumerate(labels):
                u=values[:,l,:]
                top(prefix+'.'+k,np.where(ok,u[:,3]-u[:,11],np.nan))
        u=s[np.minimum(pos,len(s)-1)]
        for k,x in zip(['mag','base','sequence','relative','full','two','direct','hard','gate'],[u[:,0],*u[:,1:5].T,u[:,0]*(2*u[:,4]-1),u[:,5]-u[:,6],u[:,7]-u[:,8],np.where(u[:,4]>.5,u[:,7]-u[:,8],np.nan)]):
            top('151.'+k,np.where(valid,x,np.nan))
        labels=list(W);w=np.stack(list(W.values()))
        r=g.gain.fillna(0).values
        if prev is None:prev=np.zeros((len(w),len(tick)))
        net=w@r;miss=w@g.gain.isna().values.astype(float)
        turnover=np.abs(w-prev[:,loc]).sum(1)+prev.sum(1)-prev[:,loc].sum(1)
        prev.fill(0);prev[:,loc]=w*(1+r)/(1+net[:,None])
        if h==32:turnover+=prev.sum(1)
        monthly.append(pd.DataFrame(dict(m=m,date=date,model=labels,gross=net,net=(1+net)*(1-.001*turnover)-1,stress=net-.10*miss,missing=miss,traded=turnover,invested=w.sum(1),holdings=(w>0).sum(1))))
    for k in ['U','H','P']:
        ids=random[k][:,:,:2 if k=='P' else 10];rr=price.reindex(ids.ravel()).values.reshape(ids.shape)
        gr=np.nan_to_num(rr).mean(2);st=gr-.10*np.isnan(rr).mean(2)
        for i,v in enumerate((np.prod(1+gr,axis=0)**(12/33)-1)):
            draws.append([m,k,i+1,v,np.prod(1+st[:,i])**(12/33)-1])
    return pd.concat(monthly),audit
if __name__=='__main__':
    readpairs=read('et137/pairs.csv').groupby(['market','date']).ctrl.apply(list).to_dict()
    draws=[];r=[weights(m) for m in markets];v=pd.concat([x[0] for x in r])
    pd.DataFrame(draws,columns='m control path gross stress'.split()).to_csv(Z/'random.csv',index=False)
    pd.DataFrame(sum([x[1] for x in r],[]),columns='market date previous n daily old available_missing'.split()).to_csv(Z/'calendar.csv',index=False)
    v.to_csv(Z/'returns.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.12g')
    keys=['m','model'];h=v.groupby(keys);assert h.size().eq(33).all()
    summary=(1+v[['gross','net','stress']]).groupby([v.m,v.model]).prod()**(12/33)-1
    summary['months']=h.invested.sum().round();summary['positions']=h.holdings.mean();summary['missing_weight']=h.missing.mean()
    summary['months_missing']=h.missing.apply(lambda s:(s>0).sum())
    summary['drawdown']=h.gross.apply(lambda s:(lambda a:(a/np.maximum.accumulate(a)-1).min())(np.r_[1,(1+s).cumprod()]))
    summary.to_csv(Z/'cagr.csv')
    summary.gross.unstack(0).to_csv(Z/'compare.csv')
    print(summary.groupby(level=0).size())
