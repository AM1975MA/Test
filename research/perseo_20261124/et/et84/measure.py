from study import *
from scipy.stats import rankdata
def evaluate():
    db=setup()
    d=read('decisions').set_index(['market','month','model'])
    r={(m,p):f.sort_values('pos') for (m,p),f in read('forecast').groupby(['market','month'])}
    monthly=[];details=[];ranks=[];reg=[];excluded=[]
    for k in sorted(r):
        t=db[k];m,mo=k
        g=r[k].iloc[:10]
        assert list(g.ticker)==list(t.ix[:10])
        info=dict(market=m,month=mo,date=t.dt)
        row=dict(**info,end=t.end,native=t.native,ready=t.ready,archive=t.arch)
        good=t.V[:10]
        if t.fit and good.sum()>=8:
            y=t.y[:10];mean=t.y[t.V].mean()
            for group,mask in [('ten',good),('first',good&(np.arange(10)<2)),('rest',good&(np.arange(10)>=2))]:
                if not mask.sum():continue
                yy=y[mask]-mean;preds={model:g[model].values[mask] for model in ['ridge','aug','past']}
                preds['zero']=np.zeros_like(yy)
                err={model:np.mean((yy-val)**2) for model,val in preds.items()}
                reg.append(dict(**info,group=group,n=mask.sum(),**err))
                if group=='ten':row['mse']=err['ridge']-err['aug']
            if good.all():
                rank=dict(**info)
                true=rankdata(y)
                for name,p in [('orig',t.x[:10,0]),('ridge',g.ridge.values),('aug',g.aug.values)]:
                    a,b=np.argsort(-p,kind='stable')[:2]
                    rank['ic_'+name]=np.corrcoef(rankdata(p),true)[0,1]
                    rank['precision_'+name]=np.mean(true[[a,b]]>=9.)
                    rank['pair_'+name]=np.mean(y[[a,b]])
                    rank[name+'_1']=t.ix[a];rank[name+'_2']=t.ix[b]
                for ctrl in ['orig','ridge']:
                    pair=[rank[ctrl+'_1'],rank[ctrl+'_2']]
                    new=[rank['aug_1'],rank['aug_2']]
                    rank['different_'+ctrl]=set(pair)!=set(new)
                    rank['reversed_'+ctrl]=pair==new[::-1]
                    rank['delta_'+ctrl]=rank['pair_aug']-rank['pair_'+ctrl]
                ranks.append(rank)
        if not t.ready:
            reason='no_end' if pd.isna(t.end) else 'coverage' if not t.fit else 'unavailable_incumbent' if not t.has else 'no_swap' if not len(t.sw) else 'missing_outcome'
            excluded.append(dict(**info,reason=reason))
        else:
            assert t.V[t.u].all()
            a=t.z.reset_index(drop=True).copy();ch,inc=t.sw.T
            a['i']=np.r_[-1,ch];a['j']=np.r_[-1,inc]
            a['price']=np.r_[0.,(t.y[ch]-t.y[inc])*a.weight.values[1:]]
            a['net']=a.price-a.cost
            best=a[~a.veto].net.max()
            group=t.g.gruppo.fillna('').values
            vol=t.g.VOL.rank(pct=True).values
            def specific(label):
                return label not in ('','INDICE_AMPIO','WORLD_OPPORTUNITY') and 'UNRESOLVED' not in label
            for name in ['ridge','aug']:
                choice=d.loc[m,mo,name]
                s=a[a.action==choice.pick].iloc[0];i=int(s.i);j=int(s.j)
                assert choice.pick and s.challenger==choice.challenger and s.old==choice.inc
                assert abs(s.cost-choice.cost)<1e-12 and bool(s.veto)==bool(choice.veto)
                yes=bool(choice.accept); allowed=not s.veto
                value=s.net if yes else 0.
                row[name]=value;row[name+'_act']=choice.pick if yes else 0
                row[name+'_pick']=choice.pick
                if name!='aug':continue
                b=a[(a.slot==s.slot)&(~a.veto)&(a.action>0)].copy()
                ids=b.i.to_numpy(dtype=int);ids=ids[abs(vol[ids]-vol[j])<=.20]
                fine=[k for k in ids if specific(group[j]) and group[k]==group[j] and t.g.macro.iat[k]==t.g.macro.iat[j]]
                def gap(ids):return float(t.y[j]-t.y[ids].mean()) if len(ids) else np.nan
                rec=dict(**info,matched=len(ids),fine=len(fine),gap_risk=gap(ids),gap_fine=gap(fine),
                    group=group[j],macro=t.g.macro.iat[j],inc=s.old,challenger=s.challenger,
                    w=s.weight,accept=yes,allowed=allowed,status=choice.status,price=s.price,cost=s.cost,net=s.net,
                    net_win=s.net>0,benefit=value,always=s.net if allowed else 0.,regret=best-value,
                    binary_regret=(max(s.net,0)-value) if allowed else 0.,
                    avoided=max(-s.net,0) if allowed and not yes else 0.,missed=max(s.net,0) if allowed and not yes else 0.,
                    earned=max(s.net,0) if yes else 0.,lost=max(-s.net,0) if yes else 0.)
                def peer(ix):
                    neigh=t.ixp[ix];neigh=neigh[neigh>=0]
                    if len(neigh) and t.V[neigh].all():return t.y[neigh].mean()
                    return np.nan
                rec['peer']=s.weight*(peer(i)-peer(j))
                rec['residual']=s.weight*((t.y[i]-peer(i))-(t.y[j]-peer(j)))
                if np.isfinite(rec['peer']):assert abs(rec['residual']+rec['peer']-s.price)<1.e-12
                if allowed and pd.notna(choice.prob):
                    target=int(s.net>0)
                    rec['forecast']=choice.prob;rec['expected']=choice.freq
                    rec['brier']=(target-choice.prob)**2;rec['freq']=(target-choice.freq)**2
                    row['brier']=rec['freq']-rec['brier']
                details.append(rec)
            row['decision']=row['aug']
            row['added']=row['aug']-row['ridge']
            row['diff_act']=row['aug_act']!=row['ridge_act']
            row['diff_pick']=row['aug_pick']!=row['ridge_pick']
        monthly.append(row)
    for name,l in [('events',details),('ranking',ranks),('loss',reg),('monthly',monthly),('excluded',excluded)]:write(l,name)
def bands():
    a=read('monthly')
    acct=read('months').pivot(index=['market','month'],columns='key',values='log').reset_index()
    for name in ['UNICA','F7']:acct['log_'+name]=12*(acct.aug_base-acct[name+'_base'])
    a=a.merge(acct,on=['market','month'],how='outer',validate='1:1')
    assert len(a)==174
    rows=[];sens=[]
    for fam,metrics in [('reg',['mse']),('decision',['decision']),('prob',['brier']),('account',['log_UNICA','log_F7'])]:
        grid=a.pivot(index='month',columns='market',values=metrics)
        assert grid.index.tolist()==pd.period_range('2022-01','2026-10',freq='M').astype(str).tolist()
        n=len(grid);same=grid.notna().all(axis=1).to_numpy();count=same.sum()
        for k,m in grid.columns:
            col=grid[k,m]
            for label,seq in [('own',col),('common',col[same]),('since24',col[col.index>='2024-01'])]:
                x=seq.dropna().to_numpy()
                sens.append(dict(metric=k,market=m,sample=label,n=len(x),point=np.mean(x),median=np.median(x),
                    no_best=np.sort(x)[:-1].mean(),no_three=np.sort(x)[:-3].mean()))
        mu=grid[same].mean().values
        for b in [6,3,12]:
            rng=np.random.default_rng(20261212)
            i=((rng.integers(n,size=(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
            denom=same[i].sum(1)
            raw=grid.fillna(0.).to_numpy()*same[:,None]
            vals=raw[i].sum(1)[denom>0]/denom[denom>0,None]
            sd=vals.std(0,ddof=1);ok=sd>1.e-14
            crit=np.quantile(np.abs((vals[:,ok]-mu[ok])/sd[ok]).max(1),.95) if ok.any() else np.nan
            for j,(k,m) in enumerate(grid.columns):
                w=crit*sd[j] if ok[j] and count>=24 else np.nan
                rows.append(dict(family=fam,metric=k,market=m,n=count,block=b,point=mu[j],lo=mu[j]-w,hi=mu[j]+w,replicates=len(vals)))
    write(rows,'bands');write(sens,'sensitivity')
if __name__=='__main__':evaluate();bands()
