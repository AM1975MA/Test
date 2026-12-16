"""ET59–62. Cross proposal availability with calibration history, never with acceptance."""
from common59 import *
import pairs55 as pa
syn=pa.syn
def valid(n):
    q=read55(n)
    v=(q.active&q.pr.notna()&q.pd.notna()&q.date.lt(END)).groupby([q.market,q.date]).all()
    return v[v].index
def adjust(p,h,mode):
    # Aggregates over earlier mature proposals, including rejected ones.
    h=h[h.net.notna()].sort_values(KEY)
    hm=h.date.dt.to_period('M')
    rows=[]
    for d,g in p.groupby(p.date.dt.to_period('M')):
        past=h.end.lt(d.start_time)
        t=h[past];months=hm[past].nunique()
        if len(t):assert t.end.max()<d.start_time
        bias=(t.net-t.pred).values;wins=(t.net>0).values
        def stat(mask):
            n=int(mask.sum())
            return np.array([bias[mask].mean(),(1+wins[mask].sum())/(2+n)]) if n else np.full(2,np.nan)
        pooled=stat(np.ones(len(t),bool))
        masks={m:t.market.to_numpy()==m for m in M}
        stats={m:stat(a) for m,a in masks.items()}
        for m,c in g.groupby('market'):
            nt=int(masks[m].sum())
            vals={'MIX':(stats[m]+pooled)/2,'OUT':stat(~masks[m]),'LOCAL':stats[m],'BAL':np.mean(list(stats.values()),axis=0)}
            bias_hat,prob=vals[mode]
            ok=bool(nt>=8 and months>=12 and np.isfinite(prob))
            z=c.copy()
            z['calibrated']=ok;z['n_local_train']=nt;z['n_pool_train']=len(t)
            z['n_months']=months;z['last_maturity']=t.end.max()
            z['mean']=z.pred+bias_hat if ok else np.nan;z['prob']=prob if ok else np.nan
            z['accepted']=ok&(z['mean']>0)&(z.prob>.5)
            rows.append(z)
    return pd.concat(rows).sort_values(KEY).reset_index(drop=True)
def experiment():
    allrows=[];validity=[];checks=[]
    def add(name,p,h=None,mode='MIX',ref=None):
        h=p if h is None else h
        r=adjust(p,h,mode)
        assert not r.duplicated(KEY).any() and r.known.lt(r.date).all()
        assert (r.last_maturity.isna()|r.last_maturity.lt(r.date.dt.to_period('M').dt.start_time)).all()
        if ref:
            a=props55(ref)
            cols=KEY+AB+['calibrated','n_pool_train','n_local_train','n_months','last_maturity','mean','prob']
            pd.testing.assert_frame_equal(r[cols],a[cols],atol=1.e-10,rtol=0.)
            checks.append(dict(rule=name,target=ref,rows=len(r),error=(r['mean']-a['mean']).abs().max()))
        for cut in (pa.m6.CUT,pa.m6.CUT2):
            # Realized outcomes after a cutoff must not change earlier forecasts/decisions.
            hp=h.loc[h.date<=cut].copy();hp.loc[hp.end>cut,'net']=np.nan
            pp=p.loc[p.date<=cut].copy();pp.loc[pp.end>cut,'net']=np.nan
            pc=adjust(pp,hp,mode)
            cols=KEY+AB+['accepted','calibrated','mean','prob','last_maturity']
            pd.testing.assert_frame_equal(r.loc[r.date<=cut,cols].reset_index(drop=True),pc[cols],atol=1.e-10,rtol=0.)
        allrows.append(r.assign(rule=name))
    data={}
    for n in ('159','191'):
        f='F'+n;d='D'+n
        a0=valid(n);a1=valid(d)
        both=a0.union(a1)
        validity.append(both.to_frame(index=False).assign(universe=n,F=both.isin(a0),D=both.isin(a1)))
        for tag,ref in [(f,n),(d,d)]:
            p=props55(ref).loc[:,:'n_pool'].copy()
            data[tag]=p
            add(tag,p,ref=ref)
            for mode in ('LOCAL','OUT','BAL'):add(tag+'_'+mode,p,mode=mode)
        q=data[d];mask=pd.MultiIndex.from_frame(q[KEY]).isin(a0)
        first=a0.to_frame(index=False).groupby('market').date.min()
        for i,p in enumerate([q[mask],q]):
            for j,h in enumerate([q[mask],q[q.date>=q.market.map(first)],q]):
                add(d+'_A%dH%d'%(i,j),p,h,ref=d if i==1 and j==2 else None)
    for name in TESTS:add(name,pd.read_pickle(TMP/(name+'.prop')))
    for name in ['CAT','RANK','PAIR']:
        p=data['F191'] if name=='PAIR' else pd.read_pickle(TMP/(name+'.prop'))
        add(name,p,data['F159'])
    z=pd.concat(allrows,ignore_index=True)
    save59(pd.concat(validity),'availability');save59(checks,'parity_calibration')
    z=z[['rule']+list(z.columns[:-1])]
    z.to_pickle(TMP/'adjusted.pkl');export(z,'proposals')
    for m in M:save59(z[z.market.eq(m)],'proposals_'+m)
    print(len(z),z.rule.nunique(),flush=True)
def decisions(m,allp=None):
    extra=allp is not None
    if not extra:allp=pd.read_pickle(TMP/'adjusted.pkl')
    ans=[];baseplan=pd.read_csv(R/'m5'/f'plan_{m}.csv',parse_dates=['date','known']).set_index('date')
    meta=pa.prova.metadata
    for cat in (['191'] if extra else ['159','191']):
        plans={};details={}
        for rule,p in allp.groupby('rule'):
            if ('159' in rule)!=(cat=='159'):continue
            g=p[p.market.eq(m)].set_index('date')
            pl=baseplan[AB].copy()
            for dt,r in g[g.accepted].iterrows():
                i,j=pl.loc[dt]
                same={i,j}&{r.a,r.b};assert len(same)==1
                keep=next(iter(same));new=next(iter({r.a,r.b}-same))
                pl.loc[dt]=[keep,new] if i==keep else [new,keep]
            a=baseplan[['known','a','b']].rename(columns={'a':'u_a','b':'u_b'}).copy()
            a['proposal']=a.index.isin(g.index)
            for c in ['accepted','calibrated']:a[c]=a.index.isin(g.index[g[c]])
            a[['suggested_a','suggested_b']]=g[AB]
            a[['score','prob','pred','net']]=g[['mean','prob','pred','net']]
            plans[rule]=pl;details[rule]=a
        syn.CACHE=pa.gen.native.CACHE=OLD/cat/'m2_work/corrette'
        pa.prova.metadata=meta if cat=='159' else lambda x:meta(x) if x!='EU' else pd.concat([meta(x),catalog()[['family','isin']]])
        syn.market.metadata=pa.prova.metadata
        base,op,cl=pa.gen.native.reconstruct(m)
        pd.testing.assert_frame_equal(base[AB],baseplan[AB],check_dtype=False)
        final,guards=syn.native_variants(m,plans,base,op,cl)
        for rule,b in final.items():
            a=details[rule];a[AB]=b[AB]
            a['guard']=guards[guards.arm.eq(rule)].groupby('date').status.last() if len(guards) else np.nan
            a['changed']=(a[AB].fillna('')!=base[AB].fillna('')).any(axis=1)
            if rule in ('F'+cat,'D'+cat,'D'+cat+'_A1H2') or (rule=='CAT' and m!='EU'):
                ref='159' if rule=='CAT' else (cat if rule[0]=='F' else 'D'+cat)
                ref=pd.read_csv(O/f'plans_{ref}.csv',parse_dates=['date'])
                ref=ref[ref.market.eq(m)].set_index('date')
                cols=AB+['accepted','proposal','calibrated','score','prob']
                pd.testing.assert_frame_equal(a[cols],ref[cols],check_dtype=False,atol=1.e-10,rtol=0.)
            ans.append(a.reset_index().assign(rule=rule,market=m))
    d=pd.concat(ans,ignore_index=True)
    if extra:return d
    save59(d,'plans_'+m)
    print(m,len(d),d.changed.sum(),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='adjust':experiment()
    else:decisions(sys.argv[1])
