from frog import *
def compute(lock):
    alloc=read('formation.csv.gz')
    rows=[];clocks=[]
    for m in M:
        a=data(m);fm=pd.factorize(a.f)[0]
        for tm,g in alloc[(alloc.market==m)&(alloc['mode']=='full')].groupby('month'):
            t=pd.Period(tm,'M')
            s,e,u,n,r,x,j=signals(a,t,a.c[:first(a,t)])
            assert np.array_equal(j,g.j)
            vol=np.nanstd(a.c[s+1:e+1,j]/a.c[s:e,j]-1,axis=0,ddof=1)*np.sqrt(252)
            q=g.pret_q.values
            I=[];J=[]
            for b in range(1,6):
                h=np.where(q==b)[0]
                i,k=h[np.triu_indices(len(h),1)[0]],h[np.triu_indices(len(h),1)[1]]
                l=j[i];p=j[k]
                ok=(fm[l]!=fm[p])&(r[l]*r[p]>0)&(np.abs(r[l]-r[p])<=.05)&(np.abs(vol[i]-vol[k])<=.05)&(x[l]!=x[p])
                I.extend(np.where(x[l]<x[p],l,p)[ok]);J.extend(np.where(x[l]<x[p],p,l)[ok])
            i=np.asarray(I,dtype=int);k=np.asarray(J,dtype=int)
            for tag,mask in [('all',np.ones(len(i),bool)),('positive_Q5',np.isin(i,j[q==5])&(r[i]>0))]:
                left,right=i[mask],k[mask]
                sig=np.sign(r[left])
                meta=dict(market=m,month=tm,scope=tag,n=len(left),digest=sha(np.c_[left,right].astype('<i4')))
                clocks.append(meta)
                if lock:continue
                for horizon in [6,1]:
                    v=first(a,t+horizon)
                    if v>=len(a.d):continue
                    y=100*sig*(returns(a,left,u,v)-returns(a,right,u,v))
                    y=y[np.isfinite(y)]
                    rows.append(dict(**meta,h=horizon,valid=len(y),usable=len(left)>0 and len(y)>=.9*len(left),
                                pret_gap=100*np.mean((r[left]-r[right])*sig) if len(left) else np.nan,
                                diff=y.mean() if len(y) else np.nan,hit=(.5+.5*np.sign(y)).mean() if len(y) else np.nan))
    if lock:save(clocks,'peers_lock.csv')
    else:
        pd.testing.assert_frame_equal(pd.DataFrame(clocks),read('peers_lock.csv'))
        save(rows,'peers_months.csv')
        f=pd.DataFrame(rows)
        save(f[f.usable].groupby(['scope','h','market']).agg(n=('month','size'),pairs=('valid','sum'),med=('valid','median'),
          residual=('pret_gap','mean'),diff=('diff','mean'),hit=('hit','mean'),trim=('diff',lambda x:x.sort_values()[:-3].mean())).reset_index(),'peers_summary.csv')
if __name__=='__main__':
    import sys
    compute(sys.argv[1]=='form')
