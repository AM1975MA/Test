"""Descriptive diagnostics, no refitting or choices."""
from forecast import *
for f in ['locked','input','test']:subprocess.run(['sha256sum','--quiet','-c','p6/'+f+'.sha256'],check=True)
res=[];summ=[];dest=[];con=[];detail=[];persist=[]
for m in areas:
    a=dict(np.load('priv6/'+m+'.npz'));r=dict(np.load('priv2/'+m+'.npz'));u=dict(np.load('priv4/'+m+'.npz'))
    month=r['X'][:,-1].astype(int);fam=r['X'][:,2].astype(int);p=u['prev'];day=u['day'];gr=a['mapping']
    y=np.load('priv3/y'+m+'.npy');ex=abs(y)>=.03;S=a['calls'][:,0];prop=a['calls'][:,4];recent=a['calls'][:,7]
    T=pd.read_csv('p6/months_'+m+'.csv');dat=pd.read_csv('p6/events_'+m+'.csv')
    for ticker,df in dat.groupby('ticker'):
        for label in ('signal','control'):
            w=df[df[label]==1]
            persist.append(dict(m=m,ticker=ticker,condition=label,n=len(w),all3=int(w[['changed5','changed10','changed20']].all(axis=1).sum())))
    for g in ['A2_dec','cat']:
        sel=(r['bits'][-1]&(1<<list(r['groups']).index(g)))!=0
        pair=sel&(p>=0)&sel[p]&ex[p]&ex
        rev=pair&(y*y[p]<0)
        orig=rev&(y*S>0)&(y[p]*S[p]>0)
        hit=rev&(y*prop>0)&(y[p]*prop[p]>0)
        loss=orig&~hit;gain=~orig&hit
        firstloss=loss&(S==prop)
        if g=='A2_dec':assert not firstloss.any()
        assert (S[p[firstloss]]!=prop[p[firstloss]]).all()
        impact=loss&~firstloss
        prior_impact=np.zeros_like(loss);prior_impact[p[firstloss]]=True
        for k,dt in enumerate(r['dates']):
            here=month==k;t=T.iloc[k]
            assert dt==t.date
            for i in np.unique(gr[here&sel&(prop!=S)]):
                v=here&sel&(gr==i)&(prop!=S);symb=sym[m][i] if i>=0 else 'NA_group'
                dest.append(dict(m=m,g=g,date=dt,dest=symb,edits=v.sum(),lost_second=(impact&v).sum(),lost_first=(prior_impact&v).sum(),up_second=(impact&v&(y>0)).sum(),down_second=(impact&v&(y<0)).sum(),families_second=len(set(fam[v&impact])),C=t.C,L=t.L))
            if g=='A2_dec':
                for z in np.flatnonzero(loss&here):
                    detail.append(dict(m=m,date=dt,ticker=r['names'][int(r['X'][z,1])],family=fam[z],prior=y[p[z]],actual=y[z],dest=sym[m][gr[z]] if gr[z]>=0 else 'NA_group',S=S[z],Prop=prop[z],Recent=recent[z]))
                con.append(dict(m=m,date=dt,n=(sel&here).sum(),edits=sum(sel&here&(prop!=S)),diff_C=sum(sel&here&(prop!=recent)),C=t.C,L=t.L,before=t.before,after=t.after,truth=t.turn,lost=sum(loss&here),gained=sum(gain&here),inside=int(t.n)))
            closed=here&sel&(p>=0)&sel[p]&ex[p]&np.isfinite(y)&(day[p]+19<day)
            for e in dat[dat.date==dt].itertuples():
                if not e.signal and not e.control:continue
                i=sym[m].index(e.ticker);d=1 if e.start=='up' else -1
                take=closed&(gr>=0)&(gr!=i)&(y[p]*d>0)&~np.isin(fam,fam[here&(gr==i)])
                for scope,b in [('all',take),('extreme',take&ex)]:
                    if not b.any():continue
                    flip=y[b]*d<0;idx=np.unique(fam[b],return_inverse=True,return_counts=True)
                    rate=np.average(flip,weights=1/idx[2][idx[1]])
                    res.append(dict(m=m,g=g,ticker=e.ticker,date=dt,signal=e.signal,scope=scope,n=b.sum(),flips=flip.sum(),families=len(idx[0]),rate=rate))
df=pd.DataFrame(res)
for key,t in df.groupby(['m','g','ticker','scope','signal']):
    summ.append(dict(zip(['m','g','ticker','scope','signal'],key),months=len(t),n=t.n.sum(),flips=t.flips.sum(),avg=t.rate.mean()))
for name,rows in [('targets',summ),('destination',dest),('concentration',con),('persistence',persist)]:save(rows,'p6/'+name+'.csv')
save(res,'priv6/by_date.csv');save(detail,'priv6/lost.csv')
print('EXTRA_OK')
