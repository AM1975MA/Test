from frontiera import *
def attribuisci():
    a,b=tutte()
    old=a[(a.scenario=='base')&(a.period=='tot')].set_index(['market','rule']).cagr.to_dict()
    winners=list(dict.fromkeys(leggi('esito.csv').rule[:3]))
    assert winners==['E0414','E0013']
    stats=[];trade=[];rows=[];events=[]
    for m in MARK:
        z=dati(m);k=rangeidx(z)
        rules=[a+f for a in ('U','T','F','E') for f in ('0000','0414','0013')]
        values={};orders={};tapes={}
        for rule in rules:
            t,d=nastro(m,rule);x=sim(m,rule,'base',t,d)
            metric=segment(x,k[0],k[-1])
            stats.append(dict(market=m,rule=rule,**metric));values[rule]=metric['cagr']
            if (m,rule) in old:assert abs(old[m,rule]-values[rule])<1e-12
            tr=C.fills(x).drop(columns='price')
            tr=tr[tr.date>=z.days[k[0]]].assign(market=m,rule=rule)
            trade.append(tr)
            orders[rule]=tr;tapes[rule]=t
        for r in winners:
            def val(s):
                return values[('E' if 'T' in s and 'F' in s else 'T' if 'T' in s else 'F' if 'F' in s else 'U')+(r[1:] if 'P' in s else '0000')]
            gains={k:[] for k in 'PTF'}
            for perm in itertools.permutations('PTF'):
                for j,q in enumerate(perm):gains[q].append(val(perm[:j+1])-val(perm[:j]))
            assert abs(sum(np.mean(x) for x in gains.values())-(values[r]-values[U]))<1.e-12
            for q,v in gains.items():
                rows.append(dict(rule=r,market=m,layer=q,shapley_pp=np.mean(v)*100,min_pp=min(v)*100,max_pp=max(v)*100,
                    last_pp=100*(val('PTF')-val('PTF'.replace(q,''))),total_pp=100*(values[r]-values[U]),
                    vsE_pp=100*(values[r]-values[E]),vsSolo_pp=100*(values[r]-old[m,S])))
            for i,(current,base) in enumerate(zip(piano(m,r),piano(m,E))):
                start=z.ix[i];end=z.ix[i+1] if i+1<len(z.ix) else z.u.n-1
                def log(rule):
                    tr=orders[rule];f=tr[(tr.date>=z.days[start])&(tr.date<z.days[end])]
                    return list(zip(f.date,f.ticker,f.kind,np.sign(f.notional)))
                changed=abs(current['weight']-base['weight'])>1.e-9
                actions=(abs(tapes[r][start:end]-tapes[E][start:end]).max(axis=1)>1.e-9)
                events.append(dict(**current,changed=changed,target=actions.any(),days=actions.sum(),
                    different_keys=log(r)!=log(E),orders=len(log(r)),ref_orders=len(log(E))))
    save(rows,'contributi.csv');save(stats,'fattori.csv');save(pd.concat(trade),'ordini_fattori.csv.gz','%.17g')
    e=save(events,'eventi.csv')
    print(pd.DataFrame(rows).pivot(index=['rule','market'],columns='layer',values='shapley_pp').round(3))
    print(e.groupby(['rule','market'])[['changed','target','different_keys']].sum())
if __name__=='__main__':attribuisci()
