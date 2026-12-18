"""Measure only after the orders have been locked."""
from predict import *
from scipy.stats import spearmanr
disc=1/np.log2(2+np.arange(10))
w=disc[:2]/disc[:2].sum()
idx=['market','month']
comparisons='A-R A-I A-U A-Q A-P A-T A-B A-random Q-R P-R T-R B-R U-R B-Q I-R'.split()
def core():
    out,f,y,a=load()
    orders=rd(L/'orders.csv.gz').set_index('row',verify_integrity=True)
    prev=rd('et135/out/monthly.csv').set_index(idx+['model'])
    cov=rd('et135/out/coverage.csv').set_index(idx)
    stored=rd(L/'clock.csv').set_index(KEY)
    for m in M:
        mature(out,f,y,a,m,[t for (market,t),b in out.items() if m==market and b['end']])
    rows=[];coverage=[];parity=[];labels=[];moves=[];ext=[]
    for (m,t),b in out.items():
        month=t[:7];p=cov.loc[m,month]
        old=p.status=='full'
        rec=dict(market=m,month=month,et135=old,late=b['late'])
        h=orders.loc[b['rows']]
        assert digest(b['tail'].astype('<i4'))==stored.loc[m,t]['tail']
        assert np.array_equal(h.R,b['R']) and np.array_equal(h.I,b['I'])
        for k in METHODS:
            assert np.array_equal(np.sort(h[k].to_numpy()),np.arange(1,11))
        if not b['end'] or not b['valid']:
            assert not old
            coverage.append(dict(**rec,status='unsettled' if not b['end'] else 'missing10'));continue
        g=a[(a.market==m)&(a.date==t)]
        lab=y.iloc[g.row];ngood=int(lab.up.sum());valid=lab.valid.sum()
        info=0<ngood<valid
        assert p['info']==info
        raw=y.iloc[b['rows']]
        up=raw.up.to_numpy(int);dn=raw.dn.to_numpy(int)
        assert raw.valid.all()
        rank=b['rank'];i=b['i'];j=b['j'];comp=b['comp']
        assert rank.std()>0 and np.isclose(rank.sum(),55.)
        applicable=comp!=0;sim=applicable&b['near']
        opposite=sim&(((up[i]*dn[j])+(up[j]*dn[i]))>0)
        np.testing.assert_array_equal(np.sign(rank[j]-rank[i]),comp)
        ideal=disc[:min(ngood,10)].sum()
        common=dict(**rec,info=info,n_pairs=applicable.sum(),n_near=sim.sum(),n_opp=opposite.sum())
        coverage.append(dict(**common,status='ok',ties=45-applicable.sum(),in10_up=up.sum(),in10_dn=dn.sum()))
        labels.extend([dict(row=row,realized_rank=r,credit2=c,credit1=u) for row,r,c,u in zip(b['rows'],rank,b['top'],b['first'])])
        for k in METHODS:
            v=h[k].to_numpy()
            ix=np.argsort(v);top=ix[:2]
            correct=(np.sign(v[j]-v[i])==comp)
            rho=float(np.corrcoef(v,rank)[0,1])
            hit=float(b['top'][top].sum()/2)
            result=dict(**common,model=k,rho=rho,mae=abs(v-rank).mean(),hit2=hit,first=b['first'][top].sum(),future2=rank[top].mean(),
                 t2=(up-dn)[top]@w,up2=up[top].sum(),down2=dn[top].sum(),ndcg10=up[ix]@disc/ideal if info else np.nan,
                 pairs=correct[applicable].mean(),near=correct[sim].mean() if sim.any() else np.nan,opp=correct[opposite].mean() if opposite.any() else np.nan)
            rows.append(result)
            if k in ['R','I'] and (m,month,k) in prev.index:
                u=prev.loc[m,month,k]
                diff=max(abs(u[c]-result[c]) for c in ('up2','down2','t2'))
                if old and info:diff=max(diff,abs(u.ndcg10-result['ndcg10']))
                assert diff<1e-12
                parity.append(dict(**rec,model=k,error=diff))
            for ref in ('R','I'):
                other=h[ref].to_numpy();added=(v<=2)&(other>2);lost=(v>2)&(other<=2)
                assert added.sum()==lost.sum()
                moves.append(dict(market=m,month=month,model=k,ref=ref,changed=int((v!=other).any()),
                    changed_head=int((v[top]!=other[top]).any()),events=added.sum(),new_up=up[added].sum(),old_up=up[lost].sum(),
                    new_dn=dn[added].sum(),old_dn=dn[lost].sum(),new_winner=b['top'][added].sum(),old_winner=b['top'][lost].sum()))
        rows.append(dict(**common,model='random',rho=0.,mae=np.abs(np.arange(1,11)[:,None]-rank).mean(),hit2=.2,
                    first=.2,future2=5.5,t2=(up-dn).mean(),up2=up.sum()/5,down2=dn.sum()/5,
                    ndcg10=up.mean()*disc.sum()/ideal if info else np.nan,pairs=.5,near=.5 if sim.any() else np.nan,opp=.5 if opposite.any() else np.nan))
        og=g.nsmallest(10,'ORIG').row.to_numpy();oglab=y.iloc[og]
        if oglab.valid.all():
            ou=oglab.up.to_numpy(int);od=oglab.dn.to_numpy(int)
            for k in ['ORIG','A','R','I']:
                if k=='ORIG':u1=ou;d1=od
                else:
                    order=np.argsort(h[k].to_numpy());u1=up[order];d1=dn[order]
                ext.append(dict(market=m,month=month,model=k,ndcg10=u1@disc/ideal if info else np.nan,t2=(u1-d1)[:2]@w,up2=u1[:2].sum(),down2=d1[:2].sum()))
    assert len(coverage)==174
    for data0,path in ((parity,'parity'),(coverage,'coverage'),(labels,'realized'),(moves,'moves_month'),(rows,'monthly'),(ext,'orig_month')):
        write(data0,O/(path+'.csv'))
    print('ET135 rows checked',len(parity),'max err',max(q['error'] for q in parity))
    z=pd.DataFrame(moves);write(z[z.month.ge('2024')].groupby(['market','model','ref'],as_index=False).sum(numeric_only=True),O/'moves.csv')
    ext=pd.DataFrame(ext);write(ext[ext.month.ge('2024')].groupby(['market','model'],as_index=False).agg(months=('t2','size'),t2=('t2','mean'),up2=('up2','sum'),down2=('down2','sum'),n10=('ndcg10','count'),ndcg10=('ndcg10','mean')),O/'orig.csv')
    return pd.DataFrame(rows)
def summary(df):
    now=df.month.ge('2024')
    common=df[now].groupby('month').market.nunique()
    groups={'main':now,'et135':now&df.et135,'dev':~now,'whole':df.month.ge('2022'),
            'known':now&~df.late,'common':df.month.isin(common[common==3].index)}
    for year in ['2024','2025','2026']:groups[year]=df.month.str.startswith(year)
    out=[]
    for name,use in groups.items():
        for (m,k),v in df[use].groupby(['market','model']):
            means=v[['rho','mae','hit2','first','future2','pairs','near','opp','t2','ndcg10']].mean()
            totals=v[['up2','down2','n_pairs','n_near','n_opp']].sum()
            out.append(dict(market=m,sample=name,model=k,months=len(v),**means.to_dict(),**totals.to_dict(),n10=v.ndcg10.count(),
                     months_near=v.near.count(),months_opp=v.opp.count()))
    s=pd.DataFrame(out);write(s,O/'summary.csv')
    print(s.query('sample=="main"')[['market','model','months','rho','mae','hit2','first','future2','pairs','near','opp','t2','ndcg10','up2','down2','n_near','n_opp']].round(5).to_string(index=False))
def joint(df):
    cal=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    vals=[];meta=[];raw=[]
    for m in M:
        sub=df[df.month.ge('2024')&df.market.eq(m)]
        for metric in ('rho','hit2'):
            tab=sub.pivot(index='month',columns='model',values=metric)
            assert not tab.isna().any().any()
            for c in comparisons:
                j,k=c.split('-')
                a=tab[j]-tab[k]
                meta.append(dict(market=m,metric=metric,contrast=c,months=len(a),delta=a.mean(),wins=(a>1.e-12).sum(),losses=(a< -1.e-12).sum(),omit3=a.nsmallest(len(a)-3).mean()))
                vals.append(a.reindex(cal).to_numpy())
                raw.extend(dict(market=m,metric=metric,contrast=c,month=t,delta=x) for t,x in a.items())
    write(raw,O/'diffs.csv')
    x=np.stack(vals,axis=1);assert x.shape==(34,90)
    valid=np.isfinite(x).astype(float);mu=np.nanmean(x,axis=0);x=np.nan_to_num(x)
    rng=np.random.default_rng(136);n=12000;out=[]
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
    write(out,O/'bands.csv')
    h=pd.DataFrame(out);print(h.query('block==6 and metric=="rho" and contrast in ["A-R","A-I","A-U","A-random"]').round(5).to_string(index=False))
    print(h[(h.lo>0)|(h.hi<0)].groupby(['metric','block']).size())
if __name__=='__main__':
    df=core();summary(df);joint(df)
