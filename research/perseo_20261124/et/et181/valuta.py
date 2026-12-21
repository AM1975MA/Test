from base import *
POLS=POL[:4]
MONTH=pd.period_range('2024-01','2026-10',freq='M').astype(str)
def mbb(columns,kind):
    keys=list(columns)
    val=np.stack(list(columns.values()),axis=1)
    assert np.isfinite(val).all() and len(val)==34
    n=len(val);avg=val.mean(0);out=[]
    for block in [6,3,12]:
        rng=np.random.default_rng(20261212)
        i=((rng.integers(n,size=(12000,(n+block-1)//block,1))+np.arange(block))%n).reshape(12000,-1)[:,:n]
        w=np.zeros((12000,n));np.add.at(w,(np.arange(12000)[:,None],i),1)
        draws=(w/n)@val
        sd=draws.std(axis=0,ddof=1);ok=sd>1.e-12
        crit=np.quantile(np.abs((draws[:,ok]-avg[ok])/sd[ok]).max(1),.95)
        for j,(m,r,p,c) in enumerate(keys):
            out.append(dict(family=kind,market=m,ref=r,policy=p,control=c,block=block,columns=len(keys),active=ok.sum(),threshold=crit,
                value=avg[j],sd=sd[j],low=avg[j]-sd[j]*crit if ok[j] else np.nan,high=avg[j]+sd[j]*crit if ok[j] else np.nan))
    return out
def local():
    df=inp('previsioni.csv').merge(inp('esiti.csv'),on=['market','date','i'],validate='one_to_one')
    assert df.valid.all() and df.eligible.all()
    cols={};rows=[];summary=[]
    for m,s in df.groupby('market'):
        a=s[s.test]
        def aggregate(x):return x.groupby(a.month).mean().reindex(MONTH).to_numpy()
        cols[m,'Brier','P','frequenza']=aggregate((a.win-a.p0)**2-(a.win-a.p)**2)
        cols[m,'MSE','V','zero']=aggregate(a.gain**2-(a.gain-a.v)**2)
        for pol in POLS:
            cols[m,'accuratezza',pol,'favorito']=aggregate(a[pol]*(2*a.win-1))
        for seg,q in [('tutto',s),('primi24',s[~s.test]),('test',a),('primi_piani',a[a['first']]),('senza_ultimo',a[~a.terminal])]:
            summary.append(dict(market=m,period=seg,n=len(q),fav_wins=(1-q.win).sum(),raw_edge=-q.spread.mean(),
                better_flip=(q.gain>1.e-10).sum(),same=(q.gain.abs()<=1.e-10).sum(),
                gross_net_disagree=((q.spread*q.gain<0)&(q.gain.abs()>1.e-10)).sum(),
                flip_return=q.gain.mean(),opportunity=q.gain.clip(lower=0).sum(),top3=q.gain.clip(lower=0).nlargest(3).sum(),
                win_cond=(-q.spread[q.spread<0]).mean(),loss_cond=q.spread[q.spread>0].mean()))
            if seg=='primi24':continue
            for p in POLS+['REF']:
                mask=q[p] if p!='REF' else pd.Series(False,index=q.index)
                r=q[mask]
                hit=(1-q.win)+mask*(2*q.win-1)
                edge=q.spread*(2*mask.astype(int)-1)
                rows.append(dict(market=m,period=seg,policy=p,n=len(q),correct=hit.sum(),rate=hit.mean(),wins=hit.sum()-(1-q.win).sum(),
                    monthly=hit.groupby(q.month).mean().mean(),mean_adv=edge.mean(),swaps=len(r),good=r.win.sum(),
                    net=(r.gain>1.e-10).sum(),net_equal=(r.gain.abs()<=1.e-10).sum(),mean_swap=r.gain.mean(),winner_payoff=r.gain[r.gain>1.e-10].mean(),
                    loser_payoff=r.gain[r.gain< -1.e-10].mean(),benefit=r.gain.clip(lower=0).sum(),loss=r.gain.clip(upper=0).sum()))
    assert len(cols)==18
    save(summary,'favorito.csv');save(rows,'accuratezza.csv')
    return mbb(cols,'locale')
def accounts():
    a=inp('conti.csv');q=a[a.period=='test'].set_index(['market','ref','policy','scenario']).sort_index()
    mo=inp('mesi.csv.gz');mo=mo[(mo.scenario=='base')&(mo.month>=MONTH[0])]
    h=mo.pivot(index='month',columns=['market','ref','policy'],values='log').reindex(MONTH)
    assert h.shape==(34,75)
    d=inp('azioni.csv.gz')
    assert d.shape[0]==111*24
    om=inp('omissioni.csv')
    cols={};rows=[]
    for m in MARK:
        for r in REF:
            for p in POL:
                v=q.loc[(m,r,p)]
                acts=d[(d.market==m)&(d.ref==r)&(d.policy==p)]
                for b in dict.fromkeys([r,U]):
                    ref=q.loc[(m,b,'REF')]
                    g=v.cagr-ref.cagr;dd=v.mdd-ref.mdd
                    dl=h[m,r,p]-h[m,b,'REF']
                    cols[m,r,p,b]=12*dl.to_numpy()
                    trim=dl.sort_values().iloc[:-3].sum()
                    best=dl.sort_values(ascending=False).index[:3]
                    f7=v.loc['base','cagr']-q.loc[(m,'F7','REF','base'),'cagr']
                    worst=g[SC[1:]].min()
                    x=om[(om.market==m)&(om.policy==p)] if r==E else pd.DataFrame()
                    rows.append(dict(market=m,ref=r,policy=p,control=b,cagr=v.loc['base','cagr'],mdd=v.loc['base','mdd'],delta=g['base'],dd=dd['base'],
                      vsF7=f7,cost=g['cost'],lag=g['lag'],joint=g['joint'],min_stress=worst,min_dd=dd.min(),
                      proposals=acts.proposal.sum(),targets=acts.changed.sum(),orders=v.loc['base','orders'],d_orders=v.loc['base','orders']-ref.loc['base','orders'],
                      trim=trim,top3='|'.join(best) if abs(dl).max()>1.e-12 else '',min_omit=(x.omit.min()-ref.loc['base','cagr']) if len(x) else np.nan,
                      point=g['base']>=.005-1e-12 and worst>=-1.e-12 and dd.min()>=-.010000000001 and f7>=-1.e-12 and trim>1.e-12))
    assert len(cols)==105
    bands=mbb(cols,'conto');b=pd.DataFrame(bands)
    joined=pd.DataFrame(rows).merge(b[b.block==6][['market','ref','policy','control','low','high','value']],on=['market','ref','policy','control'],validate='one_to_one')
    save(joined,'confronti.csv')
    print(joined[(joined.ref==E)&(joined.control==E)][['market','policy','delta','min_stress','min_dd','trim','min_omit']].round(5).to_string(index=False))
    status=[]
    for (r,p),f in joined.groupby(['ref','policy']):
        ok=all((v.low>0).any() and not (v.high<0).any() for b,v in f.groupby('control'))
        status.append(dict(ref=r,policy=p,point=f.point.all(),band=ok,eligible_for_review=f.point.all() and ok))
    save(status,'schermo.csv')
    return bands
def main():
    check();check('congelato.sha256')
    b=save(local()+accounts(),'bande.csv')
    print(b.groupby(['family','block']).agg(active=('active','max'),positivi=('low',lambda x:(x>0).sum()),negativi=('high',lambda x:(x<0).sum())))
if __name__=='__main__':main()
