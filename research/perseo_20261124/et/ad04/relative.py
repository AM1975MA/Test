"""AD04B. Cross time, within-market ranks using only the parameters frozen at each date."""
from base04 import *
from scipy.special import expit
def rank(h,row,co,model):
    names=FEATURES if model=='Risk' else ['lnvol']
    q=co[(co.month==row.month)&(co.model==model)].set_index('feature')
    z=q.loc[names]
    r=h[h.market.eq(row.market)].copy()
    old=r[r.month<=row.last_train]
    now=r[r.month==row.month]
    assert len(old)==row.train_months and len(now)==1
    assert (old.date<row.date).all() and (now.cutoff<row.date).all()
    def score(a):
        u=((a[names]-z.center)/z.scale).fillna(0.).clip(-3,3).to_numpy()
        return u@z.logit.values+q.loc[row.market,'logit']
    p=score(now)[0];ref=score(old)
    assert abs(expit(p)-getattr(row,model+'_p'))<1.e-12
    return (ref<p).mean(),expit(np.sort(ref)[int(np.ceil(len(ref)*.75))-1])
def main():
    x=get('signals');c=get('coefficients');f=get('forecasts')
    rows=[]
    for r in f.itertuples():
        item=dict(month=r.month,market=r.market,date=r.date)
        ok=x.loc[(x.market==r.market)&(x.month==r.month),'lnvol'].notna().all()
        for model,k in [('Risk','Rel'),('Vol','RelVol')]:
            a,b=rank(x,r,c,model)
            u,v=rank(x[x.date<=r.date],r,c[c.month<=r.month],model)
            assert a==u and b==v
            item.update({k+'_rank':a,k+'_cut':b,k:bool(a>=.75 and ok)})
        rows.append(item)
    save(rows,'relative')
    print('AD04B verified on 174 prefixes',flush=True)
if __name__=='__main__':main()
