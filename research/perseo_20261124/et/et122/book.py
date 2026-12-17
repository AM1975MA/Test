"""ET125. Adapted from ET117. Reconcile every account and recheck all reference fills."""
from lock import *
from operations import diagnostics
import sys
sys.path.insert(0,str(H.parent/'et96'))
import predict96 as prior
c=prior.c
from collections import Counter
import itertools
from engine96 import data,Observe
from book96 import pathmeta

def one(m):
    p=get('plans').query('market==@m')
    ref=read(102,'nav_'+m+'.csv.gz')
    ordref=read(102,'orders_'+m+'.csv.gz')
    signal=p.set_index('date')
    def policy(dt,fees,val,rule):
        return signal.loc[dt,rule]
    reference=prior.get('predictions').query('market==@m')
    result=[];checked=[];obs=[];nav=[];orders=[];dec=[];episodes=[];execution=[];annual=[]
    target=prior.get('targets').query('market==@m and scope=="native"')
    valid=set(target[target.valid].date)
    with data(m) as h:
        meta=pathmeta(h,reference)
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
                expected=signal[rule]
                decisions['common']=decisions.date.map(expected)
                assert len(decisions)==58 and not decisions.common.isna().any()
            if sc=='base' and rule!='F7':
                ep,ex=diagnostics(h,q,o,v,l,signal,rule,decisions,c.CASES[sc][0],c.START)
                episodes.extend(ep);execution.extend(ex)
            result.append(dict(market=m,rule=rule,key=key,scenario=sc,omit='|'.join(omit),why=why,orders=len(a),
                       trades=decisions.trade.sum() if ob else 0,diff=(decisions.choice!=decisions.common).sum() if ob else 0,
                       stops=a.kind.eq('STOP').sum(),reentry=int(out['book']['risk_trace'][v.index>=c.START,5].sum()),
                       fees=a.fee.sum(),turnover=(a.notional.abs()/v.loc[a.date].values).sum()/value['years'],
                       vol_daily=seg.pct_change().std()*np.sqrt(252),exposure=exposure[v.index[1:]>=c.START].mean(),underwater=under.mean(),longest=duration,error=err,**value))
            if not why:
                cols=['date','ticker','kind','notional','fee']
                if rule in ['UNICA','F7']:
                    diff=max(abs(v.values-ref[key].values));assert diff<1.e-7
                    assert np.array_equal(v.index.strftime('%Y-%m-%d'),ref.date)
                    orig=ordref[ordref.key==key][cols].copy()
                    orig.date=pd.to_datetime(orig.date)
                    pd.testing.assert_frame_equal(o[cols].reset_index(drop=True),orig.reset_index(drop=True),rtol=0,atol=1.e-7)
                    checked.append(dict(market=m,key=key,orders=len(orig),max_error=diff))
                if ob:
                    d=decisions[K+['choice','common','reason','prevalue']].merge(p[K+['amount','buy','sell','side']],on=K,validate='1:1')
                    d['shift']=d.amount*d.choice.abs()
                    assert (d.choice.abs()<=1).all()
                    dec.append(d.assign(key=key))
                nav.append(v.rename(key));orders.append(o[cols].assign(key=key))
                monthly=seg.groupby(seg.index.to_period('M')).first()
                assert len(monthly)==59
                for d,x,y in zip(monthly.index,monthly.values,monthly.values[1:]):
                    obs.append(dict(market=m,key=key,month=str(d),log=np.log(y/x),ret=y/x-1))
                for yr,b in seg.groupby(seg.index.year):
                    prev=seg.loc[:b.index[0]]
                    start=prev.iloc[-2] if len(prev)>1 else b.iloc[0]
                    annual.append(dict(market=m,key=key,year=yr,ret=b.iloc[-1]/start-1,days=len(b)))
            return v,o,value['cagr'],decisions
        for sc in c.CASES:
            for rule in ['UNICA','F7']+rules:
                out=run(rule,sc)
        put(pd.concat(nav,axis=1).rename_axis('date').reset_index(),'nav_'+m)
        put(pd.concat(orders,ignore_index=True),'orders_'+m)
        put(pd.concat(dec,ignore_index=True),'choices_'+m)
    return dict(accounts=result,controls=checked,months=obs,annual=annual,episodes=episodes,execution=execution)
if __name__=='__main__':
    a=[]
    for m in markets:
        a.append(one(m));print(m,'reconciled',flush=True)
    for k in a[0]:
        g=pd.DataFrame(sum([x[k] for x in a],[]))
        if k=='accounts':
            for j in ['UNICA','F7']:
                ctrl=g[g.rule==j][['market','scenario','cagr','maxdd']].rename(columns={'cagr':'b','maxdd':'d'})
                g=g.merge(ctrl,on=['market','scenario'],validate='m:1')
                g['vs_'+j]=100*(g.cagr-g.pop('b'));g['dd_'+j]=100*(g.maxdd-g.pop('d'))
            assert len(g)==72
        put(g,k)
