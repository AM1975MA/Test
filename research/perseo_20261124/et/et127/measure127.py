from sim import *
import itertools
def measure():
    plans=rd(out/'plans.csv')
    old=rd('et121b/out/months.csv')
    common=old.pivot(index='month',columns=['market','rule'],values='valid').eq(2).all(1)
    common=common.index[common];assert len(common)==50
    outcomes=pd.concat([rd(k) for k in sorted(Path('et119/out').glob('outcome_*.gz'))])
    old=old[old.month.isin(common)]
    contrasts=[];pool=[];sums=[];effects=[];transitions=[];tail=[]
    for m in M:
        acts=rd(out/f'targets_{m}.csv')
        a=rd(out/f'accounts_{m}.csv').set_index('key')
        mo=rd(out/f'months_{m}.csv')
        opening=rd(out/f'opening_{m}.csv.gz')
        assert len(opening)==57*58
        assert set(opening.date)==set(acts.date)
        t=mo.pivot(index='month',columns='key',values='log')*1e4
        assert len(t)==58 and t.notna().all().all()
        def gap(u='mv',flag='on',sel='O'):
            return t['P'+sel+'_'+u+'_'+flag+'_base']-t['O'+sel+'_'+u+'_'+flag+'_base']
        primary=t.PO_mv_on_base
        for label,x in [('UNICA',primary-t.UNICA_on_base),('OO',gap()),('VO',primary-t.VO_mv_on_base),('PP',primary-t.PP_mv_on_base),('selector',gap()-gap(sel='P')),('size',gap()-gap('slot')),('stop',gap()-gap(flag='off'))]:
            contrasts.append((m,label));pool.append(x.to_numpy())
        for code,r in a.iterrows():
            sc=code.split('_')[-1];base='UNICA_on_'+sc;w=t[code]-t[base]
            z=mo[mo.key==code];q=opening[opening.key==code]
            assert abs(w.sum()/1e4-np.log(r.final/a.loc[base,'final']))<1e-8
            sums.append(dict(market=m,key=code,**r.to_dict(),delta_cagr=r.cagr-a.loc[base,'cagr'],delta_dd=r.dd-a.loc[base,'dd'],
                        wins=int((w>1.e-6).sum()),minus3_log_pct=w.nsmallest(55).sum()/100,net_bp=z.net.mean()*1e4,
                        fee_bp=z.fee.mean()*1e4,gross_fixed_bp=z.gross_fixed.mean()*1e4,
                        held=q.held.sum() if len(q) else np.nan,requested=q.requested.sum() if len(q) else np.nan))
        o=outcomes.query('market==@m').set_index(['date','ticker'])
        ref=acts.query("rule=='OO'").set_index('date')
        for rule,b in acts.groupby('rule'):
            changes=0;uni=0;obs=[]
            for row in b.itertuples():
                rr=ref.loc[row.date]
                changes+=int({row.a,row.b}!={rr.a,rr.b});uni+=int({row.a,row.b}!={row.uni_a,row.uni_b})
                if row.date[:7] not in common:continue
                h=o.loc[[(row.date,row.a),(row.date,row.b)]]
                assert h.valid.all()
                assert row.target>0
                for size,f in [('slot',row.slot_a/row.target),('equal',.5),('mv',row.mv_a/row.target)]:
                    weight=np.array([f,1-f])
                    obs.append([size,weight@h.up,weight@h.dn,int(min(weight)<1e-8)])
            v=pd.DataFrame(obs,columns=['size','up','down','single'])
            for size,g in v.groupby('size'):
                assert len(g)==50
                u=100*g.up.mean();d=100*g.down.mean()
                if size=='equal':
                    f=old[(old.market==m)&(old.rule==rule)]
                    assert abs(f.up.sum()-u)<1e-8 and abs(f.dn.sum()-d)<1e-8
                transitions.append(dict(market=m,rule=rule,size=size,changed_oo=changes,changed_unica=uni,up=u,down=d,balance=u-d,single=g.single.sum()))
        for size in ['slot','equal','mv']:
            for flag in ['on','off']:
                for sel in 'OPS':
                    g=gap(size,flag,sel);prefix=sel+'_'+size+'_'+flag+'_base'
                    effects.append(dict(market=m,size=size,stop=flag,selector=sel,delta_log_bp=g.mean(),
                       delta_cagr=a.loc['P'+prefix,'cagr']-a.loc['O'+prefix,'cagr'],wins=(g>1e-6).sum(),minus3=g.nsmallest(55).mean()))
        for k in ['PO_equal_on_base','PO_equal_off_base','PO_mv_on_base','PO_slot_on_base']:
            for b in ['UNICA_on_base',k.replace('PO','OO'),k.replace('PO','VO')]:
                x=t[k]-t[b]
                tail.append(dict(market=m,key=k,control=b,delta_log_bp=x.mean(),minus3_bp=x.nsmallest(55).mean(),best3=','.join(x.nlargest(3).index),
                  since24_bp=x.loc['2024':].mean(),wins=(x>1e-6).sum()))
    mat=np.array(pool).T;mu=mat.mean(0);bands=[]
    for size in (6,3,12):
        n=len(mat);rng=np.random.default_rng(20261212)
        i=(rng.integers(n,size=(12000,-(-n//size),1))+np.arange(size))%n
        err=mat[i.reshape(12000,-1)[:,:n]].mean(axis=1)-mu
        sd=err.std(axis=0,ddof=1);assert sd.min()>0
        q=np.quantile((abs(err)/sd).max(axis=1),.95)
        for (m,k),v,r in zip(contrasts,mu,q*sd):
            bands.append(dict(market=m,contrast=k,block=size,mean_bp=v,lo=v-r,hi=v+r))
    for name,l in [('bands',bands),('all',sums),('effects',effects),('tails',tail),('weighted',transitions)]:
        write(pd.DataFrame(l),name)
if __name__=='__main__':measure()
if __name__=='__main__':
    for m in M:
        path=out/f'months_{m}.csv'
        path.with_suffix('.csv.gz').write_bytes(gzip.compress(path.read_bytes(),mtime=0))
