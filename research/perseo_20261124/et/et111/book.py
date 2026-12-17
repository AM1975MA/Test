"""ET113. D2 with a temporary third position. Observed-fill and cash checks remain binding."""
from inputs111 import *
import inspect,types
def extend(fn,before,after):
    # Local private archive only. Require exactly the expected guard.
    src=inspect.getsource(fn)
    assert src.count(before)==1
    env=dict(fn.__globals__)
    exec(compile(src.replace(before,after),'<third-name audit>','exec'),env)
    return env[fn.__name__]
check3=extend(engine.equity_check,"j in (q['d1'][0,k],q['d2'][0,k])",
              "j in (q['d1'][0,k],q['d2'][0,k],q['_third'][k]) and book['targets'][k,j]>0")
run3=types.FunctionType(engine.run_native.__code__,dict(engine.run_native.__globals__,equity_check=check3))
reconcile3=extend(engine.reconcile,"sum(1) > 2","sum(1) > 3")

class Partial(engine.PathObserver):
    def __init__(self,h,scenario,plan,omit):
        super().__init__(h,'R01',scenario,omit=frozenset(omit))
        self.plan=plan;self.split=0.
    def choose(self,k,state):
        h=self.h
        frame,pairs=h.scores[k];day=h.days[k]
        f=0. if day in self.omit else self.plan.get(day,0.)
        assert f in FR
        self.split=f
        if f>0:
            assert len(pairs)==2 and not frame.veto.iat[1]
            self.slot=int(frame.slot.iat[1]);self.old=h.base[k][self.slot];self.new=pairs[1][self.slot]
            assert self.old!=self.new
        self.decisions.append(dict(date=day,scheduled=h.days[k+self.lag],fraction=f,
                 action=0 if f==0 else frame.action.iat[1],omitted=day in self.omit))
        self.active=self.decisions[-1]['action']
        return pairs[int(f>.5)]
    def step(self,k,*state):
        h=self.h;n=k+self.lag
        if k==0:self.q['_third']=np.full(len(h.days),-1,int)
        if n>=len(h.days):return
        if h.events[k] or self.pair is None:self.split=0.
        super().step(k,*state)
        if not 0<self.split<1:return
        f=self.split
        assert h.base[k][self.slot]==self.old
        keep=h.base[k][1-self.slot]
        p=self.tape[n];w=p[self.old]+p[self.new]
        p[self.old]=w*(1-f);p[self.new]=w*f
        self.q['_third'][n]=self.old if f>.5 else self.new
        score=h.r5[k,keep]+(1-f)*h.r5[k,self.old]+f*h.r5[k,self.new]
        ok=h.good2[k] and score>0
        self.q['recovery'][n]=ok;self.q['cooldown_rule'][n]=2 if ok else 0
        assert abs(p[self.old]+p[self.new]-h.ref[k,self.old])<1e-10
        assert abs(p[keep]-h.ref[k,keep])<1e-10
        assert p.sum()<=1+1e-10 and p.min()>=0

def play(h,scenario,plan,omit=()):
    obs=Partial(h,scenario,plan,omit)
    out=run3(h.pk,h.ref,scenario,obs)
    out['decisions']=pd.DataFrame(obs.decisions)
    assert len(out['decisions'])==58
    return out

def account(m):
    f=read('decisions').query("market==@m").copy()
    f.date=pd.to_datetime(f.date);f=f.set_index('date')
    paths=[];orders=[];dec=[];records=[];checks=[];months=[];yearly=[]
    oldnav=z.source('prova/out/e_nav.csv.gz').query('market==@m')
    oldorders=z.source('prova/out/e_eseguiti.csv.gz').query('market==@m')
    refa=previous('et108/out/accounts').query("market==@m and rule=='sym' and omit.isna()").set_index('scenario')
    end_map=previous('et108/out/events').query("market==@m").set_index('date').native_end.to_dict()
    def record(out,rule,scenario,omit='',why=''):
        key=rule+'_'+scenario+('_'+why+'_'+omit if omit else '')
        nav=out['nav'];o=out['fills'];q=out['q']
        px=pd.DataFrame(q['O'],index=nav.index,columns=q['tickers'])
        recon=reconcile3(px,o,engine.CASES[scenario][0])
        delta=np.max(abs(recon['nav']-nav))
        assert delta<1.e-7
        ns=0;active=0;part=0;both=0
        if rule in ['UNICA','F7']:
            a=oldnav.query("arm==@rule and scenario==@scenario")
            error=max(abs(nav.values-a.nav.values))
            assert list(a.date)==list(nav.index.strftime('%Y-%m-%d')) and error<2e-6
            match=oldorders.query('arm==@rule and scenario==@scenario')[engine.FILLS].reset_index(drop=True)
            match.date=pd.to_datetime(match.date)
            pd.testing.assert_frame_equal(match,o[engine.FILLS].reset_index(drop=True),atol=1.e-7,rtol=0.)
            checks.append(dict(market=m,rule=rule,scenario=scenario,orders=len(o),nav_error=error))
        else:
            d=out['decisions'].copy()
            if rule=='sym':
                d=d[['date','scheduled','action']].copy()
                d['fraction']=d.action.ne(0).astype(float);d['omitted']=False
            assert len(d)==58
            d['expected']=d.date.map(f.action)
            assert ((d.action==0)|(d.action==d.expected)).all()
            d['challenger']=d.date.map(f.challenger);d['old']=d.date.map(f.old)
            d['active_days']=0;d['together_days']=0;d['open_weight']=0.;d['mean_weight']=0.;d['until']=''
            for ix,t in d.loc[d.action>0].iterrows():
                start=nav.index.get_loc(t.scheduled)
                j=px.columns.get_loc(t.challenger);i=px.columns.get_loc(t.old)
                end=end_map[t.date.strftime('%Y-%m-%d')]
                stop=len(nav)-1 if pd.isna(end) else min(len(nav)-1,nav.index.get_loc(pd.Timestamp(end))+engine.CASES[scenario][1])
                assert stop>start
                d.loc[ix,'until']=nav.index[stop].strftime('%Y-%m-%d')
                units=recon['quantity'][start:stop]
                d.loc[ix,'active_days']=int((units[:,j]>1.e-7).sum())
                d.loc[ix,'together_days']=int(((units[:,j]>1e-7)&(units[:,i]>1e-7)).sum())
                weights=units[:,j]*px.iloc[start:stop,j].values/nav.iloc[start:stop].values
                d.loc[ix,'open_weight']=weights[0];d.loc[ix,'mean_weight']=weights.mean()
            ns=d.action.ne(0).sum();active=(d.active_days>0).sum()
            part=d.fraction.between(0,1,inclusive='neither').sum();both=(d.together_days>0).sum()
            dec.append(d.assign(key=key))
        paths.append(nav.rename(key))
        orders.append(o[engine.FILLS].assign(key=key))
        acts=o[o.date>=engine.START]
        v=nav.loc[engine.START:]
        daily=v.groupby(v.index.to_period('M')).first();assert len(daily)==59
        for dt,x,y in zip(daily.index,daily.values,daily.values[1:]):
            months.append(dict(market=m,key=key,month=str(dt),log=np.log(y/x)))
        pos=recon['quantity'][nav.index>=engine.START]
        count=(pos>1e-7).sum(1)
        assert count.max()<=(3 if rule in ['half','Bhalf','dynamic'] else 2)
        exp=(pos*px.loc[engine.START:].values).sum(1)/v.values
        assert np.min(exp)>-1e-7 and np.max(exp)<1.00001
        met=engine.summary(v)
        row=dict(market=m,rule=rule,scenario=scenario,key=key,omit=omit,why=why,decisions=ns,activated=active,
            partial=part,together=both,orders=len(acts),stops=acts.kind.eq('STOP').sum(),fees=acts.fee.sum(),
            gross_avg=exp.mean(),max_positions=count.max(),days3=(count==3).sum(),underwater=(v<v.cummax()).sum(),
            annual_turnover=(acts.notional.abs()/nav.loc[acts.date].values).sum()/met['years'],
            reentry=int(out['book']['risk_trace'][nav.index>=engine.START,5].sum()),err=delta,**met)
        if rule=='sym':
            for k in ['decisions','orders','stops','fees','cagr','maxdd','final']:
                assert abs(row[k]-refa.loc[scenario,k])<1e-7,(m,scenario,k,row[k],refa.loc[scenario,k])
        records.append(row)
        return row

    def compare(a,b,rule,sc):
        diff=(a['nav']-b['nav']).abs().max()
        assert diff<1e-7
        pd.testing.assert_frame_equal(a['fills'][engine.FILLS],b['fills'][engine.FILLS],atol=1.e-7,rtol=0.)
        checks.append(dict(market=m,rule=rule,scenario=sc,orders=len(a['fills']),nav_error=diff))

    with inputs(m) as (ctrl,h,s):
        for sc in engine.CASES:
            a=engine.run_native(*ctrl[0]['UNICA'],sc)
            record(a,'UNICA',sc)
            record(engine.run_native(*ctrl[0]['F7'],sc),'F7',sc)
            compare(a,play(h,sc,{}),'zero_endpoint',sc)
            b=engine.replay('R01',sc,s,history=h)
            record(b,'sym',sc)
            bplan=b['decisions'].set_index('date').action.ne(0).astype(float).to_dict()
            compare(b,play(h,sc,bplan),'full_endpoint',sc)
            for rule in MOD:
                plan=f[rule].to_dict()
                res=play(h,sc,plan)
                record(res,rule,sc)
                if rule=='dynamic' and sc=='base':
                    days=res['decisions'].query('action!=0').date.tolist()
                    def drop(dates,why):
                        o=play(h,sc,plan,dates)
                        assert max(abs(o['nav'].loc[:min(dates)]-res['nav'].loc[:min(dates)]))<1e-7
                        assert o['decisions'][o['decisions'].date.isin(dates)].action.eq(0).all()
                        return record(o,rule,sc,'|'.join(t.strftime('%Y-%m-%d') for t in dates),why)['final']
                    lost=[(drop([dt],'one'),dt) for dt in days]
                    if lost:drop([d for _,d in sorted(lost)[:3]],'best3')
                    omitted=pd.to_datetime(previous('et108/out/events').query("market==@m and status!='ok'").date)
                    bad=[d for d in days if d in set(omitted)]
                    if bad:drop(bad,'missing')
    pack(pd.concat(paths,axis=1).rename_axis('date').reset_index(),'nav_'+m)
    pack(pd.concat(dec,ignore_index=True),'actions_'+m)
    pack(pd.concat(orders,ignore_index=True),'orders_'+m)
    print(m,len(records),'done',flush=True)
    return records,checks,months
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:results=list(ex.map(account,M))
    a=pd.DataFrame(sum([x[0] for x in results],[]))
    for k in ['UNICA','F7','half','full','sym']:
        base=a[(a.rule==k)&(a.omit=='')].set_index(['market','scenario'])
        for col in ['cagr','maxdd']:
            a['delta_'+col+'_'+k]=[100*(getattr(v,col)-base.loc[(v.market,v.scenario),col]) for v in a.itertuples()]
    write(a,'accounts');write(sum([x[1] for x in results],[]),'controls');pack(pd.DataFrame(sum([x[2] for x in results],[])),'months')
    print(a.query('omit=="" and scenario=="base"')[['market','rule','decisions','orders','cagr','maxdd','delta_cagr_UNICA']])
