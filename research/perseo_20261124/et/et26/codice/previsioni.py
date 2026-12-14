from base import *
drivers=[('SPY',),('XSD','XLK'),('TLT','SHY'),('IWM','SPY'),('IE00B66F4759','IE00B3F81R35'),('XSD',)]
def sources():
    out=[]
    for m in ['USA','TR']:
        d,nm,c=raw(m)
        for group in drivers:
            if group[0] not in nm:continue
            val=c[:,nm.get_indexer(group)]
            ok=np.isfinite(val).all(1)
            px=np.log(val[ok])@np.array([1.,-1.][:len(group)])
            out.append((group,d[ok],px))
    return {k:(d,p) for k,d,p in out}
def external(m,d,src):
    parts=[];dates={'market':m,'date':d};ok=d>=pd.Timestamp('2019-01-01')
    for group in drivers:
        ts,p=src[group];end=ts.searchsorted(d)-1
        use=(end>=6)&((d-ts[end]).days<=5)
        ok&=use
        assert np.all(ts[end[use]]<d[use])
        for shift in range(2):
            idx=end-shift
            dates['_'.join(group)+'_'+str(shift)]=ts[idx].where(use)
            parts.append(np.stack([p[idx]-p[idx-h] for h in (1,5)],1))
        # Ricalcolo su un prefisso senza date future, comprese le festività.
        for t in np.flatnonzero(use)[::89]:
            pre=p[ts<d[t]]
            for sh in range(2):
                v=parts[-2+sh][t]
                np.testing.assert_array_equal(v,[pre[-1-sh]-pre[-1-sh-k] for k in (1,5)])
    dates['inclusa']=ok.astype(int)
    return np.column_stack(parts),ok,pd.DataFrame(dates)
def blocks(m,name):
    own=np.arange(17); idx=lambda i,sh=0: list(range(17+4*i+2*sh,19+4*i+2*sh))
    def add(i,sh=0):return [] if name in drivers[i] else idx(i,sh)
    def cross(sh):
        market=own.tolist()+add(0,sh)
        full=market+sum([add(i,sh) for i in range(1,5)],[])
        return market,full
    b,x=cross(0);b1,x1=cross(1)
    extra={'XLK':5,'SPY':4,'XLF':2,'XLU':2}.get(name)
    return [np.array(t) for t in [own,b,x]+[b+add(i) for i in range(1,5)]+[b1,x1,b+([] if extra is None else idx(extra))]]
def fit(g,idx):
    # Momenti delle sole origini mature. Intercetta libera.
    mu=g[-1,:-1]/g[-1,-1]
    cv=g[:-1,:-1]/g[-1,-1]-np.outer(mu,mu)
    s=np.maximum(cv.diagonal()[:-2],1.e-12)**.5
    C=cv[:-2,:-2]/np.outer(s,s)+np.eye(len(s))
    D=cv[:-2,-2:]/s[:,None]
    beta=np.zeros((len(s)+1,len(idx),2))
    for k,j in enumerate(idx):
        beta[j,k]=np.linalg.solve(C[np.ix_(j,j)],D[j])/s[j,None]
    out=beta.reshape(len(s)+1,-1)
    out[-1]=np.tile(mu[-2:],len(idx))-mu[:-2]@out[:-1]
    return out
def other(X,Y,v,ids):
    # Ricostruzione alternativa con QR/SVD e penalizzazione tramite righe aggiuntive.
    preds=[]
    for j in ids:
        x=X[:,j];mu=x.mean(0);s=np.maximum(x.std(0),1e-6)
        center=Y.mean(0);w=np.linalg.lstsq(np.vstack([(x-mu)/s,np.sqrt(len(x))*np.eye(len(j))]),
             np.vstack([Y-center,np.zeros((len(j),2))]),rcond=None)[0]
        preds.append(center+(v[j]-mu)/s@w)
    return np.array(preds)
def run(m,src):
    d,nm,_=raw(m);ext,ok,dates=external(m,d,src)
    a=panel(m);i,j,mo,ix=(a[t] for t in ('i','j','mo','ix'))
    assert np.array_equal(ix,np.flatnonzero((mo>=0)&(mo<len(MO))))
    sep=np.searchsorted(j,np.arange(len(nm)+1));cuts=np.searchsorted(d.to_period('M').asi8-MO[0].ordinal,np.arange(0,len(MO),3))
    tests=[];report=[]
    for h in (21,1,5,10):
        y=a[f'r{h}'];Y=np.column_stack([y>0,y]);known=np.isfinite(y)
        for k in range(2):
            pred=np.full((len(ix),len(models[k]),2),np.nan,dtype='f4')
            nt=np.zeros(len(ix),'i4');endtr=np.full(len(ix),-1,'i4')
            for n,name in enumerate(nm):
                l,r=sep[n:n+2]
                if r==l:continue
                rows=np.arange(l,r)
                if k:rows=rows[ok[i[rows]]]
                if not len(rows):continue
                X=a['x'][rows]
                if k:
                    X=np.column_stack([X,ext[i[rows]]]);ids=blocks(m,name)
                else:
                    ids=[np.arange(8)]+[np.r_[0:8,z:17:3] for z in [8,9,10]]+[np.arange(17)]
                assert np.isfinite(X).all()
                ii=i[rows];ends=np.searchsorted(ii,cuts-h)
                er=np.searchsorted(mo[rows],list(range(0,len(MO),3))+[len(MO)])
                g=np.zeros((X.shape[1]+3,)*2)
                for q,stop in enumerate(ends):
                    start=ends[q-1] if q else 0
                    tr=np.flatnonzero(known[rows[start:stop]])+start
                    if len(tr):
                        last=ii[tr[-1]]+h
                        z=np.column_stack([X[tr],Y[rows[tr]],np.ones(len(tr))]);g+=z.T@z
                    left,right=er[q:q+2]
                    if left>=right or g[-1,-1]<252:continue
                    assert last<cuts[q]<=ii[left]
                    pos=rows[left:right];dest=np.searchsorted(ix,pos)
                    assert np.array_equal(ix[dest],pos)
                    nt[dest]=g[-1,-1];endtr[dest]=last
                    w=fit(g,ids)
                    f=(X[left:right]@w[:-1]+w[-1]).reshape(len(pos),-1,2)
                    if (n%137==0 or name in case) and q in [0,8,19]:
                        tr=np.flatnonzero((ii+h<cuts[q])&known[rows])
                        assert len(tr)==g[-1,-1] and last==ii[tr[-1]]+h
                        val=other(X[tr],Y[rows[tr]],X[left],ids)
                        diff=np.max(abs(f[0]-val));assert diff<2e-7,(m,n,h,k,diff)
                        tests.append([m,name,h,k+26,d[ii[left]],d[last],len(tr),len(ids)*2,diff])
                    f[:,:,0]=np.clip(f[:,:,0],.01,.99)
                    pred[dest]=f
            assert np.isfinite(pred[nt>0]).all() and np.isnan(pred[nt==0]).all()
            assert np.all(endtr[nt>0]<cuts[mo[ix[nt>0]]//3])
            diff=np.nan
            if k==0:
                with np.load(IN25/f'{m}_{h}.npz') as prev:
                    for col,val in [('train',nt),('endtr',endtr)]:np.testing.assert_array_equal(prev[col],val)
                    L=prev['singolo'][:,0,:2];diff=np.nanmax(abs(L-pred[:,-1,:]))
                    assert diff<1e-6,(m,h,diff)
            if k:pred[~nm[j[ix]].isin(case),-1]=np.nan
            np.savez(OUT/f'{m}_{k+26}_{h}.npz',fo=pred,nt=nt,end=endtr)
            report.append([m,k+26,h,(nt>0).sum(),((nt>0)&known[ix]).sum(),diff])
            print(report[-1],flush=True)
    return dates,pd.DataFrame(tests,columns='market ticker h test origine ultima_scadenza n valori errore_max'.split()),pd.DataFrame(report,columns='market test h emesse valutate errore_max_L'.split())
if __name__=='__main__':
    src=sources()
    for m in MK:
        for t,file in zip(run(m,src),['date','controlli','conteggi']):save(t,OUT/f'{m}_{file}.csv')
    for file in ('date','controlli','conteggi'):
        tab=pd.concat([pd.read_csv(OUT/f'{m}_{file}.csv') for m in MK],ignore_index=True)
        save(tab,RES/(file+('.csv.gz' if file=='date' else '.csv')))
