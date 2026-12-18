"""Measure L04 only. Match on information available before the return, score ex post."""
from freeze import *
from scipy.special import expit,logit
MODELS=['P','N','neutral','O','V','E','noA','H','D']
def main():
    a=panel();p=many('et131/lock/prob_*.csv.gz')
    assert np.array_equal(a.row[a.ok],p.row)
    a.loc[a.ok,['P','H','D']]=p[['P','H','D']].to_numpy()
    a=a.merge(history(),on=ID,validate='1:1')
    index=rd(L/'matches.csv').set_index(key+['sample'])
    old=rd('et122/out/paired.csv').query("scope=='all' and case=='main'").set_index(key)
    e=rd('et130/out/diagnosi.csv').query("item=='pair_auc'").set_index(['market','month'])
    months=[];coverage=[];indiv=[];recovered=[]
    for (m,t),g in a[a.ok].groupby(key,sort=False):
        g=g.reset_index(drop=True)
        s=pairs(g)
        for k,(i,j) in s.items():
            r=index.loc[m,t,k]
            assert len(i)==r.pairs and digest(np.c_[i,j].astype('<i4'))==r.sha256
        if not g.complete.all():continue
        obs=g.valid.to_numpy()
        y=g.up.to_numpy(int)-g.dn.to_numpy(int)
        assert np.all(obs[y!=0])
        main_i,main_j=s['main']
        I,J=orient(main_i,main_j,y)
        used=disjoint(I,J,g,np.arange(len(g)))
        s['once']=(I[used],J[used])
        meta=dict(market=m,month=t[:7])
        forecast={k:g[k].to_numpy() for k in MODELS}
        for k,v in forecast.items():assert np.isfinite(v).all() and (v>0).all() and (v<1).all()
        # Probabilities on single ETFs, separately from the question about discordant pairs.
        for group,idx in [('extreme',np.flatnonzero(y)),('opposite',np.unique(np.r_[I,J])),
                          ('matched',np.intersect1d(np.unique(np.r_[main_i,main_j]),np.flatnonzero(y)))]:
            if len(idx):
                sign=y[idx]>0
                for model,vv in forecast.items():
                    v=vv[idx]
                    right=.5+.5*np.sign((v-.5)*y[idx])
                    indiv.append(dict(**meta,group=group,model=model,n=len(idx),up=sign.sum(),pred=v.mean(),
                             rate=sign.mean(),hit=right.mean(),brier=np.square(v-sign).mean(),
                             non_neutral=(v!=.5).sum()))
        for k,(i,j) in s.items():
            u,v=orient(i,j,y)
            n=len(u)
            ids=np.unique(np.r_[u,v])
            cnt=np.bincount(np.r_[u,v],minlength=len(g))
            coverage.append(dict(**meta,sample=k,eligible=len(i) if k!='once' else np.nan,
                  valid=(obs[i]&obs[j]).sum() if k!='once' else np.nan,
                  both_extreme=np.sum((y[i]!=0)&(y[j]!=0)) if k!='once' else np.nan,
                  pairs=n,involved=len(ids),up=len(np.unique(u)),dn=len(np.unique(v)),
                  families=g.family_id.iloc[ids].nunique(),reuse=cnt.max(),
                  dvol=np.expm1(abs(g.lv.to_numpy()[u]-g.lv.to_numpy()[v])).mean() if n else np.nan,
                  dprob=abs(g.A.to_numpy()[u]-g.A.to_numpy()[v]).mean() if n else np.nan))
            if not n:continue
            if k=='main':
                assert n==old.loc[m,t].pairs
                recovered.append((m,t))
            if k=='blind':assert g.family_id.iloc[ids].nunique()==2*n
            if k=='once':assert len(ids)==2*n
            models=dict(forecast)
            if k=='reps':models['ORIG']=-g.position.to_numpy()
            for model,pred in models.items():
                diff=pred[u]-pred[v];hit=.5+.5*np.sign(diff)
                if model=='ORIG':prob=np.full(n,np.nan)
                else:prob=expit(logit(pred[u])-logit(pred[v]))
                base=np.sign(forecast['N'][u]-forecast['N'][v])
                use=(np.sign(diff)!=base)
                months.append(dict(**meta,sample=k,model=model,pairs=n,hit=hit.mean(),
                     brier=np.mean((1-prob)**2),ties=(diff==0).sum(),confidence=np.maximum(prob,1-prob).mean(),
                     changes=use.sum(),wins=(use&(diff>0)).sum(),losses=(use&(diff<0)).sum()))
                if k=='main':
                    if model in ['N','V','O','noA']:assert abs(old.loc[m,t][model]-hit.mean())<1.e-12
                    if t>='2024' and model=='E':assert abs(e.loc[m,t[:7]]['new']-hit.mean())<1.e-12
    assert set(recovered)==set(old.index)
    save(months,O/'monthly.csv');save(coverage,O/'coverage.csv');save(indiv,O/'individual.csv')
    b=pd.DataFrame(months)
    print(b[(b['sample']=='main')&(b.month>='2024')].groupby(['market','model']).agg({'pairs':['size','sum'],'hit':'mean','brier':'mean','changes':'sum'}))
if __name__=='__main__':main()
