"""AD05C: ranking controls and symmetric lower boundary, no fitted parameters."""
from score import *
from forecast import ID

def auc_kernel(g,h):
    w=weights(g).to_numpy()
    a=np.eye(len(DATES))[pd.Index(DATES).get_indexer(g.month)]*w[:,None]
    yes=g.recover.to_numpy()==1
    s=g[h].to_numpy()
    pos=a[yes];neg=a[~yes]
    concordance=(1+np.sign(s[yes,None]-s[None,~yes]))/2
    return pos.T@concordance@neg,np.outer(pos.sum(0),neg.sum(0))

def diagnostic():
    d=readall('forecasts').merge(readall('outcomes'),on=ID,validate='1:1')
    d=d.merge(readall('features')[ID+['lnvol']],on=ID,validate='1:1')
    d=d[(d.balance<0)&(d.span>0)].copy()
    d['scaled']=np.log1p(d.balance)/np.exp(d.lnvol)
    # Minimum and maximum from execution. No dependence on prices before the action.
    d['mirror']=((1+d.at_u)*(1-d.depth)<=(1+d.balance)**2).astype(int)
    assert (((1+d.at_u)*(1+d.rise)>=1).astype(int)==d.recover).all()
    for col in ['finish','cut','back']:d['positive_'+col]=(d[col]>0).astype(int)
    rankings=['balance','scaled','Stato_recover','Percorso_recover']
    rows=[];ci=[];info=[]
    for scope,g in [('daily',d),('full',d[d.span==5]),('not_yet_back',d[d.at_u<0])]:
        for m in M:
            z=g[g.market==m]
            wt=weights(z)
            for name in ['recover','mirror','positive_finish','positive_cut','positive_back']:
                hs=rankings if name in ['recover','mirror','positive_finish'] else []
                extra=[] if not name.startswith('positive') else ['Percorso_'+name.split('_')[-1]]
                for h in hs+extra:
                    auc=roc_auc_score(z[name],z[h],sample_weight=wt)
                    rows.append(dict(scope=scope,market=m,n=len(z),plans=z.month.nunique(),endpoint=name,
                        observed=np.average(z[name],weights=wt),score=h,auc=auc))
            if scope=='daily':
                x,den=auc_kernel(z,'Percorso_recover')
                y,_=auc_kernel(z,'balance')
                for num,h in [(x,'Percorso_recover'),(y,'balance')]:
                    assert abs(num.sum()/den.sum()-roc_auc_score(z.recover,z[h],sample_weight=wt))<1e-12
                info.append((x-y,den))
    for k in (3,6,12):
        W=blocks(k)
        estimates=[];dist=[]
        for a,b in info:
            estimates.append(a.sum()/b.sum())
            den=((W@b)*W).sum(1)
            dist.append(((W@a)*W).sum(1)/np.where(den>0,den,np.nan))
        for m,mu,v in zip(M+['equal'],estimates+[np.mean(estimates)],dist+[np.mean(dist,axis=0)]):
            lo,hi=np.nanquantile(v,[.025,.975])
            ci.append(dict(market=m,block=k,point=mu,low=lo,high=hi,valid=np.isfinite(v).sum()))
    save(rows,'distance')
    save(ci,'distance_boot')
if __name__=='__main__':diagnostic()
