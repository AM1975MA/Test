"""ET98. Reprice each action on its own path and reconcile balances from fills."""
from predict96 import *
from collections import Counter
import itertools
def pathmeta(h,p):
    meta={}
    for row in p[p.side==1].itertuples():
        k=h.days.get_loc(row.date)
        j=h.names.get_indexer([row.buy,row.sell])
        assert h.q['events'][k] and min(j)>=0
        np.testing.assert_allclose(h.tape[k,j],[row.buy0,row.sell0],atol=1.e-14)
        meta[k]=dict(date=row.date,j=j,ok=row.eligible)
    return meta
def one(m):
    p=get('predictions').query('market==@m')
    ref=old.unpack('nav_'+m)
    ordref=old.unpack('orders_'+m)
    result=[];checked=[];obs=[];nav=[];orders=[];dec=[];episodes=[];annual=[]
    target=get('targets').query('market==@m and scope=="native"')
    valid=set(target[target.valid].date)
    with data(m) as h:
        meta=pathmeta(h,p)
        policy=Policy(p)
        def run(rule,sc='base',omit=(),why=''):
            key=rule+'_'+sc
            pk,tape=h.ctrl['F7' if rule=='F7' else 'UNICA']
            ob=None
            if rule not in ['UNICA','F7']:
                ob=Observe(h,meta,policy,rule,sc,omit)
            out=c.run_native(pk,tape,sc,ob)
            q=out['q'];v=out['nav'];o=out['fills']
            l=c.reconcile(pd.DataFrame(q['O'],index=v.index,columns=q['tickers']),o,c.CASES[sc][0])
            err=max(abs(v-l['nav']));assert err<1.e-7
            seg=v.loc[c.START:];a=o[o.date>=c.START]
            value=c.summary(seg)
            under=seg/seg.cummax()-1 < -1e-12
            duration=max([len(list(z)) for u,z in itertools.groupby(under) if u]+[0])
            exposure=(l['quantity'][:-1]*q['O'][1:]).sum(axis=1)/v.values[1:]
            decisions=None
            if ob:
                decisions=pd.DataFrame(ob.decisions).query('side==1').copy()
                decisions['trade']=decisions.choice!=0
                expected=p.query('side==1').set_index('date')[rule]
                decisions['common']=decisions.date.map(expected)
                assert len(decisions)==58 and not decisions.common.isna().any()
            result.append(dict(market=m,rule=rule,key=key,scenario=sc,omit='|'.join(omit),why=why,orders=len(a),
                       trades=decisions.trade.sum() if ob else 0,diff=(decisions.choice!=decisions.common).sum() if ob else 0,
                       stops=a.kind.eq('STOP').sum(),reentry=int(out['book']['risk_trace'][v.index>=c.START,5].sum()),
                       fees=a.fee.sum(),turnover=(a.notional.abs()/v.loc[a.date].values).sum()/value['years'],
                       exposure=exposure[v.index[1:]>=c.START].mean(),underwater=under.mean(),longest=duration,error=err,**value))
            if not why:
                cols=['date','ticker','kind','notional','fee']
                if not ob:
                    diff=max(abs(v.values-ref[key].values));assert diff<1.e-7
                    assert np.array_equal(v.index.strftime('%Y-%m-%d'),ref.date)
                    orig=ordref[ordref.key==key][cols].copy()
                    orig.date=pd.to_datetime(orig.date)
                    pd.testing.assert_frame_equal(o[cols].reset_index(drop=True),orig.reset_index(drop=True),rtol=0,atol=1.e-7)
                    checked.append(dict(market=m,key=key,orders=len(orig),max_error=diff))
                else:
                    d=pd.DataFrame(ob.decisions)
                    d=d.merge(p[ID+[rule,'gross','recipient','amount','buy','sell','cost']].rename(columns={rule:'common','cost':'common_cost'}),on=ID,validate='1:1')
                    d['hurdle']=d.cost.clip(lower=0)+.003*d.amount+2/d.prevalue
                    d['residual']=d.gross-d.hurdle
                    dec.append(d.assign(key=key))
                nav.append(v.rename(key));orders.append(o[cols].assign(key=key))
                monthly=seg.groupby(seg.index.to_period('M')).first()
                assert len(monthly)==59
                for d,x,y in zip(monthly.index,monthly.values,monthly.values[1:]):
                    obs.append(dict(market=m,key=key,month=str(d),log=np.log(y/x)))
                for yr,b in seg.groupby(seg.index.year):
                    prev=seg.loc[:b.index[0]]
                    start=prev.iloc[-2] if len(prev)>1 else b.iloc[0]
                    annual.append(dict(market=m,key=key,year=yr,ret=b.iloc[-1]/start-1,days=len(b)))
            return v,o,value['cagr'],decisions
        for sc in c.CASES:
            for rule in ['UNICA','F7','full','only','free','smaller']:
                out=run(rule,sc)
                if sc=='base' and rule=='full':base,bo,rate,choice=out
                if sc=='base' and rule=='UNICA':control=out[2]
        trades=choice[choice.trade].merge(p[['date','side','sell','buy']],left_on=['date','choice'],right_on=['date','side'],validate='1:1')
        for row in trades.itertuples():
            dt=row.date
            v,o,mu,_=run('full',omit=[dt],why='one')
            assert max(abs((v-base).loc[:dt]))<1.e-7
            after=h.days[(h.days>dt)&h.q['events']]
            def during(f):
                t=f[f.date>=dt]
                if len(after):t=t[t.date<after[0]]
                return t[['date','ticker','kind','notional']].reset_index(drop=True)
            a=during(bo);b=during(o)
            same=a.iloc[:,:3].equals(b.iloc[:,:3]) and np.allclose(a.notional,b.notional,rtol=0,atol=1.e-7)
            episodes.append(dict(market=m,date=dt,sell=row.sell,buy=row.buy,side=row.choice,changed=not same,
                valid=dt in valid,with_orders=len(a),without_orders=len(b),delta_without=100*(mu-control),impact=100*(rate-mu)))
        if episodes:
            run('full',omit=[x['date'] for x in sorted(episodes,key=lambda z:-z['impact'])[:3]],why='three')
            miss=[x['date'] for x in episodes if not x['valid']]
            if miss:run('full',omit=miss,why='unscored')
            freq=Counter(trades.buy.tolist()+trades.sell.tolist())
            popular=sorted(freq,key=lambda k:(-freq[k],k))[0]
            dates=[x['date'] for x in episodes if popular in (x['buy'],x['sell'])]
            run('full',omit=dates,why='ticker_'+popular)
        pack(pd.concat(nav,axis=1).rename_axis('date').reset_index(),'nav_'+m)
        pack(pd.concat(orders,ignore_index=True),'orders_'+m)
        pack(pd.concat(dec,ignore_index=True),'choices_'+m)
    return dict(accounts=result,controls=checked,months=obs,episodes=episodes,annual=annual)
if __name__=='__main__':
    a=[]
    for m in M:
        a.append(one(m));print(m,'reconciled',flush=True)
    for k in a[0]:
        g=pd.DataFrame(sum([x[k] for x in a],[]))
        if k=='accounts':
            for j in ['UNICA','F7','only','free','smaller']:
                ctrl=g[(g.rule==j)&(g.why=='')][['market','scenario','cagr','maxdd']].rename(columns={'cagr':'b','maxdd':'d'})
                g=g.merge(ctrl,on=['market','scenario'],validate='m:1')
                g['vs_'+j]=100*(g.cagr-g.pop('b'));g['dd_'+j]=100*(g.maxdd-g.pop('d'))
            print(g.query("rule=='full' and why==''")[['market','scenario','trades','diff','cagr','maxdd','vs_UNICA','vs_F7']].round(5).to_string(index=False))
        put(g,k)
