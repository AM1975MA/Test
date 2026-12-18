"""Audit only ranking. Never replace an unobserved name or update L08."""
from base import *
disc=1/np.log2(2+np.arange(10))
def ap(y,x):
    if not y.any():return np.nan
    a=np.argsort(-x,kind='stable')
    e=np.where(np.r_[np.diff(x[a])!=0,True])[0]
    h=np.cumsum(y[a])[e]
    return (np.diff(np.r_[0,h])@(h/(e+1)))/y.sum()
def measure(a,more,folder):
    rows=[];flow=[];coverage=[]
    for (m,t),g in a.groupby(key):
        b=dict(market=m,month=t[:7]);g=g.reset_index(drop=True)
        methods=base+more
        z=scores(g)
        for k in more:z[k]=g['score_'+k].to_numpy()
        orders={k:g[k].to_numpy() for k in methods}
        for k,x in z.items():assert np.array_equal(order(x,g),orders[k])
        if not g.complete.all():
            coverage.append(dict(**b,status='incomplete',n=len(g)));continue
        y=g.up.to_numpy();dn=g.dn.to_numpy();ok=g.valid.to_numpy()
        assert not ((y|dn)&~ok).any()
        informative=0<y.sum()<ok.sum()
        missing={k:((x<=10)&~ok).sum() for k,x in orders.items()}
        full=max(missing.values())==0 and len(g)>=10
        main=full and informative
        coverage.append(dict(**b,n=len(g),valid=ok.sum(),up=y.sum(),down=dn.sum(),full=full,main=main,
               status='no_class' if not informative else ('missing' if not full else 'ok'),**missing))
        i,j=np.where(y[:,None]&dn[None,:])
        V,A,f=[g[k].to_numpy() for k in ['lv','A','family_id']]
        inc=(np.abs(V[i]-V[j])<=np.log1p(.05))&(np.abs(A[i]-A[j])<=.01)&(f[i]!=f[j])
        i,j=i[inc],j[inc]
        ideal=disc[:min(10,int(y.sum()))].sum()
        for k,r in orders.items():
            top=np.argsort(r)[:10];score=z[k]
            assert len(top)==10
            ndcg=y[top]@disc/ideal if ideal else np.nan
            rec=dict(**b,model=k,n=ok.sum(),main=main,full=full,informative=informative,miss=missing[k],
                  ndcg=ndcg,ap=ap(y[ok],score[ok]),auc=auc(y[ok],score[ok]),pairs=len(i),
                  pair=.5+.5*np.sign(score[i]-score[j]).mean() if len(i) else np.nan,
                  same_order=np.array_equal(r,orders['ET90']),same10=np.array_equal(r<=10,orders['ET90']<=10),
                  same_head=np.array_equal(r[top],orders['ET90'][top]))
            for n in [2,5,10]:
                for tag,lab in [('up',y),('down',dn)]:rec[tag+str(n)]=int(lab[top[:n]].sum())
                rec['net'+str(n)]=(rec['up'+str(n)]-rec['down'+str(n)])/n
            rows.append(rec)
            if main and k in ['L07']+more:
                for ref in (['ET90'] if not more else ['L07','ET90']):
                    u,v=[np.digitize(x,[3,11]) for x in [orders[ref],r]]
                    for tag,lab in [('up',y),('down',dn)]:
                        mat=np.bincount((u*3+v)[lab],minlength=9)
                        flow.append(dict(**b,model=k,ref=ref,event=tag,**{'n'+str(j//3)+str(j%3):p for j,p in enumerate(mat)}))
    df=pd.DataFrame(rows)
    save(df,folder/'monthly.csv');save(coverage,folder/'coverage.csv')
    f=pd.DataFrame(flow)
    save(f[f.month>='2024'].groupby(['market','model','ref','event'],as_index=False).sum(numeric_only=True),folder/'flows.csv')
    return df
def summarize(df,folder):
    out=[]
    test=df.month.ge('2024')
    common=df[df.main&test].groupby('month').market.nunique()
    sets={'main':test&df.main,'dev':~test&df.main,'whole':df.main,'sensitivity':test&df.informative,
          'common':df.month.isin(common[common==3].index),'complete10':df.full&test,'no_up':~df.informative&df.full&test}
    for y in ['2024','2025','2026']:sets[y]=df.main&df.month.str.startswith(y)
    for name,keep in sets.items():
        for (m,k),v in df[keep].groupby(['market','model']):
            r=dict(market=m,sample=name,model=k,months=len(v),ndcg=v.ndcg.mean(),auc=v.auc.mean(),ap=v.ap.mean(),
                    pairs=v.pairs.sum(),pair_months=v.pair.count(),pair=v.pair.mean(),miss=v.miss.sum(),same_order=v.same_order.sum(),
                    same10=v.same10.sum(),same_head=v.same_head.sum())
            for n in [2,5,10]:
                for tag in ['up','down']:r[tag+str(n)]=v[tag+str(n)].sum()
                r['net'+str(n)]=v['net'+str(n)].mean()
            out.append(r)
    s=pd.DataFrame(out);save(s,folder/'summary.csv')
    print(s.query("sample=='main'")[['market','model','months','ndcg','ap','auc','up2','down2','up10','down10','pairs','pair','same_head']].round(5).to_string(index=False))
def bands(df,contrasts,folder,seed):
    calendar=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    vals=[];desc=[]
    for m in M:
        sub=df[df.month.ge('2024')&df.main&df.market.eq(m)]
        v=sub.pivot(index='month',columns='model',values='ndcg')
        h=sub.pivot(index='month',columns='model',values='down10')
        for k,ref in contrasts:
            diff=v[k]-v[ref];assert diff.notna().all()
            vals.append(diff.reindex(calendar).to_numpy())
            desc.append(dict(market=m,model=k,ref=ref,months=len(diff),delta=diff.mean(),wins=(diff>1e-12).sum(),
                losses=(diff< -1e-12).sum(),omit3=diff.nsmallest(len(diff)-3).mean(),extra_down=int((h[k]-h[ref]).sum())))
    X=np.stack(vals,axis=1);mid=np.nanmean(X,0);rng=np.random.default_rng(seed);B=12000
    out=[]
    for l in [6,3,12]:
        draws=[]
        while sum(len(y) for y in draws)<B:
            starts=rng.integers(0,len(X),size=(B,(len(X)+l-1)//l))
            idx=((starts[:,:,None]+np.arange(l))%len(X)).reshape(B,-1)[:,:len(X)]
            a=X[idx];n=np.isfinite(a).sum(1);valid=(n>0).all(1)
            draws.append(np.nansum(a[valid],axis=1)/n[valid])
        boots=np.vstack(draws)[:B]
        se=boots.std(0,ddof=1);active=se>=1e-12
        crit=np.quantile((abs(boots[:,active]-mid[active])/se[active]).max(axis=1),.95)
        for j,r in enumerate(desc):
            out.append(dict(**r,block=l,se=se[j],critical=crit,constant=not active[j],
                            lo=mid[j]-crit*se[j] if active[j] else np.nan,hi=mid[j]+crit*se[j] if active[j] else np.nan))
    save(out,folder/'bands.csv')
    print(pd.DataFrame(out).query('block==6')[['market','model','ref','delta','omit3','lo','hi','extra_down']].round(5).to_string(index=False))
if __name__=='__main__':
    df=measure(joined(),[],O);summarize(df,O)
    bands(df,[('L07','ET90'),('L07','VOL'),('L07','ORIG'),('ET90','VOL'),('ET90','ORIG')],O,132)
