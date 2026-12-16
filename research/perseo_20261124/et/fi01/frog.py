from common import *
def assign(x,code):
    idx=np.lexsort((code,x))
    q=np.empty(len(x),int)
    q[idx]=1+5*np.arange(len(x))//len(x)
    return q
def signals(a,t,c):
    s=first(a,t-13)-1; e=first(a,t-1)-1; u=first(a,t)
    assert s>=0 and s<e<u<=len(c)
    z=c[s:e+1]
    delta=np.diff(z,axis=0)
    n=np.isfinite(delta).sum(0)
    ret=z[-1]/z[0]-1
    ids=-np.sign(ret)*np.nansum(np.sign(delta),axis=0)/np.maximum(1,n)
    j=np.where(np.isfinite(ret+c[u-1])&(n*10>=9*(e-s)))[0]
    return s,e,u,n,ret,ids,j
def form():
    check()
    memberships=[];timing=[]
    for m in M:
        a=data(m)
        for t in MONTH[24:]:
            s,e,u,n,r,x,j=signals(a,t,a.c)
            small=signals(a,t,a.c[:u])
            for w,v in zip((s,e,u,n,r,x,j),small):np.testing.assert_equal(w,v)
            assert len(j)>=50
            for tag,k in [('full',j),('family',unique(j,a))]+([('EU159',j[j<159])] if m=='EU' else []):
                assert len(k)>=50
                q=assign(r[k],a.n[k])
                h=np.zeros(len(k),int)
                for b in range(1,6):
                    l=k[q==b];h[q==b]=assign(x[l],a.n[l])
                assert len(np.unique(10*q+h))==25
                code=np.stack([k,q,h],axis=1).astype('<i4')
                timing.append([m,str(t),tag,len(a.n),len(k),a.d[s].date(),a.d[e].date(),a.d[u-1].date(),a.d[u].date(),e-s,sha(code)])
                memberships.append(pd.DataFrame(dict(market=m,month=str(t),mode=tag,j=k,pret_q=q,id_q=h)))
    save(pd.concat(memberships),'formation.csv.gz')
    save(pd.DataFrame(timing,columns='market month mode catalog eligible start end last entry sessions digest'.split()),'clocks01.csv')
def score():
    alloc=read('formation.csv.gz')
    cells=[];rows=[]
    for m in M:
        a=data(m)
        for (tm,tag),g in alloc[alloc.market==m].groupby(['month','mode']):
            t=pd.Period(tm,'M')
            s,e,u,n,r,x,j=signals(a,t,a.c[:first(a,t)])
            k=g.j.to_numpy()
            for h in [6,1]:
                v=first(a,t+h)
                if v>=len(a.d):continue
                y=100*returns(a,k,u,v)
                ok=np.isfinite(y)
                z=pd.DataFrame(dict(q=g.pret_q.values,b=g.id_q.values,y=y,r=r[k]*100,x=x[k]))
                p=z.groupby(['q','b']).agg(n=('y','size'),valid=('y','count'),ret=('y','mean'),pret=('r','mean'),id=('x','mean'))
                p['share']=p.valid/p.n
                core=p.loc[[(1,1),(1,5),(5,1),(5,5)]]
                valid=(ok.mean()>=.9 and core.share.min()>=.8)
                meta=dict(market=m,month=tm,mode=tag,h=h,entry=a.d[u].date(),exit=a.d[v].date(),usable=valid)
                cells.append(p.reset_index().assign(**meta))
                w=p.ret[5,1]-p.ret[5,5];l=p.ret[1,1]-p.ret[1,5]
                X=np.c_[np.ones(len(k)),r[k],x[k],r[k]*x[k]]
                inter=np.linalg.lstsq(X[ok],y[ok],rcond=None)[0][-1] if valid else np.nan
                rows.append(dict(**meta,eligible=len(k),observed=ok.sum(),coverage=ok.mean(),min_cell=core.share.min(),
                       W=w,L=l,WL=w-l,continuous=p.ret[5,1]-p.ret[1,1],discrete=p.ret[5,5]-p.ret[1,5],
                       dPRET=p.pret[5,1]-p.pret[5,5],interaction=inter))
    save(pd.concat(cells),'cells.csv.gz');save(rows,'months01.csv')
    z=pd.DataFrame(rows);z=z[z.usable]
    save(z.groupby(['mode','h','market']).agg(n=('W','size'),W=('W','mean'),L=('L','mean'),WL=('WL','mean'),
            Wpos=('W',lambda v:(v>0).sum()),WLpos=('WL',lambda v:(v>0).sum()),pret_gap=('dPRET','mean'),interaction=('interaction','mean'),
            continuous=('continuous','mean'),discrete=('discrete','mean')).reset_index(),'summary01.csv')
    p=z[(z['mode']=='full')&(z.h==6)].copy()
    p['phase']=pd.PeriodIndex(p.month,freq='M').month%6
    save(p.groupby(['market','phase']).agg(n=('W','size'),W=('W','mean'),L=('L','mean'),WL=('WL','mean')).reset_index(),'phases.csv')
if __name__=='__main__':
    import sys
    {'form':form,'score':score}[sys.argv[1]]()
