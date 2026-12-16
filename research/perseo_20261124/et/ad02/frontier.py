"""AD02B. Exact simplex faces at the frozen E14 risk budget."""
from accounts import *
from itertools import combinations
from evaluate import read,bands
from functools import lru_cache
EXTRA=['C2','CLibera']
@lru_cache(maxsize=24)
def faces(n):
    return [np.array([(0,*s) for s in combinations(range(1,n),width)]) for width in range(1,n)]
def solve(S,base,allowed):
    # At an interior maximum on a face, move from its minimum variance
    # portfolio in the precision-weighted direction toward the first asset.
    # Boundary maxima occur on smaller faces, all examined separately.
    cov=S[np.ix_(allowed,allowed)]/(base@S@base)
    if cov[0,0]<=1.+1e-12:
        ans=np.zeros_like(base);ans[0]=1.
        return ans,False
    best=None
    for ids in faces(len(allowed)):
        sub=cov[ids[:,:,None],ids[:,None,:]]
        A=np.linalg.inv(sub)
        u=A.sum(2);var=1./u.sum(1)
        w0=u*var[:,None]
        direction=A[:,:,0]-u[:,0,None]*w0
        norm=direction[:,0]
        if not (norm>0).all():raise ArithmeticError('singular frontier')
        w=w0+np.sqrt(np.maximum(0,(1.-var)/norm))[:,None]*direction
        ok=(var<=1+1e-11)&(w.min(1)>=-1e-10)
        if not ok.any():continue
        j=np.where(ok,w[:,0],-1.).argmax()
        if best is None or w[j,0]>best[0]+1e-12:
            best=np.zeros_like(base);best[np.asarray(allowed)[ids[j]]]=w[j]
    if best is None:return base,True
    best[best<1e-6]=0.;best/=best.sum()
    if best@S@best>(1+1.e-6)*(base@S@base) or best[0]<base[0]-1.e-6:
        return base,True
    return best,False
def propose():
    votes=read('votes')
    rows=[]
    for m in MARKETS:
        c=D.setup(m)
        for i,b in enumerate(c.blocks):
            date=c.days[b.k];s=votes[(votes.market==m)&(votes.date==str(date.date()))]
            assert list(s.ticker)==list(c.q['tickers'][b.li])
            allowed=list(np.flatnonzero(s.eligible))
            assert allowed[:2]==[0,1]
            base=native(b,2);ref=base@b.cov@base
            lower=base[0]
            for rule,ids in zip(EXTRA,([0,1],allowed)):
                w,failed=solve(b.cov,base,ids)
                assert w[0]>=lower-1.e-6 and abs(w.sum()-1)<1.e-10 and min(w)>=0
                assert w@b.cov@w<=ref*(1.+1e-6)
                lower=w[0];sel=w>0
                f,vol,vref=mix(b,w,True)
                rows.append(dict(market=m,date=date,month=MONTHS[b.mi],main=(not i or b.mi!=c.blocks[i-1].mi),
                    rule=rule,k=sel.sum(),material=(w>=.01).sum(),failed=failed,
                    names='|'.join(c.q['tickers'][np.array(b.li)[sel]]),weights='|'.join(format(p,'.17g') for p in w[sel]),
                    roles='|'.join(map(str,np.flatnonzero(sel)+1)),factor=f,risk_before=vol*np.sqrt(252),
                    risk_ref=vref*np.sqrt(252),effective=1/(w@w),cor_equiv=1/(w@b.cor@w),
                    favorite=w[0],second=w[1],outside=w[2:].sum(),fav_base=base[0]))
    t=save(rows,'plans_b')
    print('AD02B',len(t),'plans. Fallbacks',t.failed.sum(),flush=True)
def simulate_all():
    import multiprocessing as mp
    for m in MARKETS:D.setup(m)
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:
        a=list(pool.map(run,[(m,r) for r in EXTRA for m in MARKETS]))
    save([row for x,_ in a for row in x],'accounts_b')
    save([row for _,x in a for row in x],'months_b')
def evaluate():
    x=pd.concat([read('accounts'),read('accounts_b')])
    mo=pd.concat([read('months'),read('months_b')])
    contrasts=[];years=[];tags=[];sample=[]
    for m in MARKETS:
        s=x[x.market==m].set_index(['rule','scenario']).sort_index()
        p=mo[mo.market==m].pivot(index='month',columns='rule',values='logret').loc[MONTHS]
        assert p.notna().all().all() and len(p)==58
        for r in EXTRA:
            for y,v in p[r].groupby(p.index.str[:4]):
                years.append(dict(market=m,rule=r,year=y,n=len(v),return_pct=100*np.expm1(v.sum()),
                                  vs_e14_log_pp=100*(v-p.E14.loc[v.index]).sum()))
            g=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-01-03')).days/365.2425
            assert abs(np.expm1(p[r].sum()/g)-s.loc[(r,'base')].cagr)<1.e-10
        for r,c in [(r,k) for r in EXTRA for k in ['E14','SoloCap','UNICA']]+[('CLibera','C2')]:
            pair=dict(market=m,rule=r,ref=c)
            h=s.loc[r];z=s.loc[c];assert h.index.equals(z.index) and len(h)==6
            cg=(h.cagr-z.cagr)*100;dd=(h.mdd-z.mdd)*100
            v=(p[r]-p[c])*100
            tags.append(pair);sample.append(12*v)
            no3=v.sum()-v.nlargest(3).sum()
            stress=cg.drop('base')
            contrasts.append(dict(**pair,cagr_pp=cg.base,mdd_pp=dd.base,worst_stress=stress.idxmin(),
                stress_min_pp=stress.min(),worst_mdd_pp=dd.min(),log_total=v.sum(),annual_log=12*v.mean(),
                early_log=v[:24].sum(),late_log=v[24:].sum(),win_months=(v>1e-8).sum(),best=v.idxmax(),worst=v.idxmin(),
                no1=v.sum()-v.max(),no3=no3,no_worst=v.sum()-v.min(),no_worst3=v.sum()-v.nsmallest(3).sum(),
                partial_screen=cg.base>=.5 and stress.min()>=0 and dd.min()>=-1 and no3>0))
    save(contrasts,'comparisons_b');save(years,'years_b')
    bands(sample,tags,'bands_b')
    z=read('plans_b')
    rows=[]
    for (m,r),h in z[z.main].groupby(['market','rule']):
        rows.append(dict(market=m,rule=r,k=h.k.mean(),material=h.material.mean(),K1=sum(h.k==1),
             K2=sum(h.k==2),K3plus=sum(h.k>=3),Kmax=h.k.max(),Kchanges=sum(np.diff(h.k)!=0),
             effective=h.effective.mean(),equiv=h.cor_equiv.mean(),favorite=h.favorite.mean(),outside=h.outside.mean(),
             favorite_prior=h.fav_base.mean(),fallback=h.failed.sum(),changed=sum((h.favorite-h.fav_base).abs()>1.e-6)))
    print(save(rows,'allocations_b').round(3).to_string(index=False))
if __name__=='__main__':
    if len(sys.argv)==1 or sys.argv[1]=='plans':propose()
    if len(sys.argv)==1 or sys.argv[1]=='accounts':simulate_all();evaluate()
