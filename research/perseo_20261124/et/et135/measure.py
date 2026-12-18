"""ET135 matched rankings and joint inference, run after committing lock/."""
from ranks import *
INDEX=['market','month']
disc=1/np.log2(2+np.arange(10))
w=disc[:2]/disc[:2].sum()
pairs='D-R G-R F-R DG-R DF-R GF-R DGF-R DI-I X-R D-X D-I D-ORIG D-L07 DGF-I DGF-ORIG DI-ORIG'.split()
def contrasts():
    effects={}
    for c in pairs:
        k,h=c.split('-');effects[c]={k:1.,h:-1.}
    for flag in 'DGF':
        effects['avg'+flag]={k:(1 if flag in k else -1)/4 for k in ['R','D','G','F','DG','DF','GF','DGF']}
    return effects
def arrays():
    a=base();f=rd(KDIR/'orders.csv.gz')
    assert np.array_equal(a.row,f.row)
    a=a.merge(f,on='row',validate='1:1')
    y=many('outcome')
    ids=KEY+['ticker']
    assert a[ids].equals(y.iloc[a.row][ids].reset_index(drop=True))
    a=a.merge(y[ids+['end','complete','valid','up','dn']],on=ids,validate='1:1')
    assert not ((a.up|a.dn)&~a.valid).any()
    return a
def read_parent():
    v=rd('et134/out/monthly.csv');i=rd('et134/b/monthly_I.csv')
    b=pd.concat([v[v.model.isin(BASE)],i],ignore_index=True)
    return b.set_index(INDEX+['model'],verify_integrity=True)
def eval_months():
    a=arrays();clock=rd(KDIR/'clock.csv').set_index(KEY)
    parent=read_parent();cov=rd('et134/out/coverage.csv').set_index(INDEX)
    rows=[];access=[];sens=[];dates=[];counts=[];parity=[]
    for (m,t),g in a.groupby(KEY):
        month=t[:7];g=g.reset_index(drop=True)
        par=cov.loc[m,month];K=clock.loc[m,t].K
        b=dict(market=m,month=month,K=K,n=len(g))
        assert g.complete.nunique()==1
        if not g.complete.all():
            assert par.status=='incomplete'
            dates.append(dict(**b,status='incomplete'));continue
        y=g.up.to_numpy(int);dn=g.dn.to_numpy(int);v=g.valid.to_numpy();z=y-dn
        pos={k:np.argsort(g[k].to_numpy())[:10] for k in ALL}
        ok2={k:v[ix[:2]].all() for k,ix in pos.items()}
        ok10={k:v[ix].all() for k,ix in pos.items()}
        two=all(ok2.values()); full=(par.status=='full' and all(ok10.values()))
        info=(0<y.sum()<v.sum());assert info==par['info']
        assert not full or two
        dates.append(dict(**b,status='full' if full else 'missing',full=full,parent_full=par.status=='full',two=two,info=info,late=par.late,
             missing2='|'.join(k for k in ALL if not ok2[k]),missing10='|'.join(k for k in ALL if not ok10[k])))
        ideal=disc[:min(y.sum(),10)].sum()
        e=g.ET90.to_numpy();o=g.ORIG.to_numpy()
        weights={}
        for k,ix in pos.items():
            top=ix[:2];u=pos['R'][:2];orig_out=(o<=2)&(e>20)
            weights[k]=np.zeros(len(g));weights[k][top]=w
            t2=z[top]@w if ok2[k] else np.nan
            ndcg=y[ix]@disc/ideal if info and ok10[k] else np.nan
            if (m,month,k) in parent.index:
                p=parent.loc[m,month,k]
                assert p.up2==y[top].sum() and p.down2==dn[top].sum()
                err=abs(t2-p.t2)
                if p.full and info:err=max(err,abs(ndcg-p.ndcg10))
                assert np.isfinite(err) and err<1e-12
                parity.append(dict(market=m,month=month,model=k,error=err))
            if not two:continue
            rec=dict(**b,model=k,full=full,info=info,late=par.late,t2=t2,ndcg10=ndcg if full else np.nan,
                     up2=y[top].sum(),down2=dn[top].sum(),up10=y[ix].sum() if full else np.nan,down10=dn[ix].sum() if full else np.nan)
            if full:
                for n in (2,10):
                    r=pos['R'][:n];s=ix[:n]
                    added=np.setdiff1d(s,r);lost=np.setdiff1d(r,s)
                    assert len(added)==len(lost)
                    counts.append(dict(market=m,month=month,model=k,depth=n,changed=int(not np.array_equal(s,r)),
                        entered=len(added),added_up=y[added].sum(),added_down=dn[added].sum(),lost_up=y[lost].sum(),lost_down=dn[lost].sum()))
                if k in NEW+['R','I']:
                    bound=len(g) if k=='X' else K if 'D' in k else 20
                    allowed=(e<=bound)|((o<=2)&('G' in k))
                    assert np.array_equal(g[k].to_numpy()<=allowed.sum(),allowed)
                    acc=dict(market=m,month=month,model=k,out20=orig_out.sum(),allowed=(allowed&orig_out).sum(),pool=allowed.sum())
                    for n in (2,10):
                        hit=orig_out&(g[k].to_numpy()<=n)
                        assert v[hit].all()
                        for tag,val in [('hit',hit.sum()),('up',y[hit].sum()),('down',dn[hit].sum())]:acc[tag+str(n)]=val
                    access.append(acc)
            rows.append(rec)
        # One unknown outcome per row shared by methods, even when it occupies a different place.
        for c,co in contrasts().items():
            adj=sum(wt*weights[k] for k,wt in co.items())
            center=adj@z;rad=abs(adj[~v]).sum()
            sens.append(dict(market=m,month=month,contrast=c,low=center-rad,high=center+rad,unknown=int(rad>1e-12)))
    assert len(dates)==174 and len(parity)==len(parent)
    print('ET134',len(parity),'max err',max(t['error'] for t in parity))
    write(parity,OUT/'parity.csv');write(dates,OUT/'coverage.csv')
    df=pd.DataFrame(rows);write(df,OUT/'monthly.csv')
    for records,file,idx in [(counts,'moves',['market','model','depth']),(access,'access',['market','model'])]:
        raw=pd.DataFrame(records);write(raw,OUT/(file+'_month.csv'))
        raw=raw[raw.month>='2024']
        agg=raw.groupby(idx,as_index=False).sum(numeric_only=True)
        if file=='access':agg['pool_mean']=agg.pool/raw.groupby(idx).size().to_numpy()
        write(agg,OUT/(file+'.csv'))
    u=pd.DataFrame(sens);write(u,OUT/'bounds_month.csv')
    write(u[u.month>='2024'].groupby(['market','contrast'],as_index=False).agg(months=('month','size'),unknown=('unknown','sum'),low=('low','mean'),high=('high','mean')),OUT/'bounds.csv')
    return df
def summary(df):
    now=df.month.ge('2024');main=now&df.full
    common=df[main].groupby('month').market.nunique()
    ci=df[main&df['info']].groupby('month').market.nunique()
    masks={'main':main,'two':now,'dev':~now&df.full,'whole':df.full,'known':main&~df.late,
           'common':main&df.month.isin(common[common==3].index),'common_info':main&df.month.isin(ci[ci==3].index)}
    for year in ['2024','2025','2026']:masks[year]=main&df.month.str.startswith(year)
    out=[]
    for name,use in masks.items():
        for (m,k),v in df[use].groupby(['market','model']):
            out.append(dict(market=m,sample=name,model=k,months=len(v),t2=v.t2.mean(),up2=v.up2.sum(),down2=v.down2.sum(),
                     n10=v.ndcg10.count(),ndcg10=v.ndcg10.mean(),up10=int(v.up10.sum()),down10=int(v.down10.sum()),full10=v.full.sum()))
    s=pd.DataFrame(out);write(s,OUT/'summary.csv')
    print(s.query('sample=="main"').round(5).to_string(index=False))
    h=df[main&df.model.eq('R')].groupby('market',as_index=False).agg(months=('K','size'),nmin=('n','min'),nmax=('n','max'),
        kmin=('K','min'),kmedian=('K','median'),kmax=('K','max'),below20=('K',lambda x:(x<20).sum()),above20=('K',lambda x:(x>20).sum()))
    write(h,OUT/'depth.csv');print(h.to_string(index=False))
def joint(df):
    cal=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    vals=[];meta=[];raw=[]
    for m in M:
        sub=df[df.month.ge('2024')&df.full&df.market.eq(m)]
        for metric in ('ndcg10','t2'):
            tab=sub.pivot(index='month',columns='model',values=metric).dropna(how='all')
            assert not tab.isna().any().any()
            for c,co in contrasts().items():
                a=sum(tab[k]*val for k,val in co.items())
                meta.append(dict(market=m,metric=metric,contrast=c,months=len(a),delta=a.mean(),wins=(a>1.e-12).sum(),losses=(a< -1.e-12).sum(),omit3=a.nsmallest(len(a)-3).mean()))
                vals.append(a.reindex(cal).to_numpy())
                raw.extend(dict(market=m,metric=metric,contrast=c,month=t,delta=x) for t,x in a.items())
    write(raw,OUT/'diffs.csv')
    x=np.stack(vals,axis=1);assert x.shape==(34,114)
    valid=np.isfinite(x).astype(float);mu=np.nanmean(x,axis=0);x=np.nan_to_num(x)
    rng=np.random.default_rng(135);n=12000;out=[]
    for l in [6,3,12]:
        bs=[]
        while sum(len(y) for y in bs)<n:
            starts=rng.integers(0,34,size=(n,(34+l-1)//l))
            j=((starts[:,:,None]+np.arange(l))%34).reshape(n,-1)[:,:34]
            times=np.zeros((n,34))
            np.add.at(times,(np.arange(n)[:,None],j),1)
            den=times@valid;ok=(den>0).all(1)
            bs.append((times[ok]@x)/den[ok])
        b=np.concatenate(bs)[:n];se=b.std(0,ddof=1);active=se>=1e-12
        q=np.quantile((abs(b[:,active]-mu[active])/se[active]).max(axis=1),.95)
        for i,r in enumerate(meta):
            out.append(dict(**r,block=l,se=se[i],critical=q,constant=not active[i],
                     lo=mu[i]-q*se[i] if active[i] else np.nan,hi=mu[i]+q*se[i] if active[i] else np.nan))
    write(out,OUT/'bands.csv')
    h=pd.DataFrame(out);print(h.query('block==6 and contrast in ["D-R","D-X","avgD","avgG","avgF"]')[['market','metric','contrast','delta','omit3','lo','hi']].round(5).to_string(index=False))
    print(h[(h.lo>0)|(h.hi<0)].groupby(['metric','block']).size())
if __name__=='__main__':
    df=eval_months();summary(df);joint(df)
