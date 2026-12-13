"""One common shadow state. Quote the two alternative vectors before the opening, including a return proxy."""
from valore import *
from concurrent.futures import ProcessPoolExecutor
import conto as c
from azioni import budgets,restrictions

def read_fc():
    return pd.read_csv('results/previsioni.csv',float_precision='round_trip',parse_dates=['date'])

def charge(nav,current,target):
    new,fee,n=budgets(np.array([nav]),current[None,:],target[None,:])
    assert abs(nav-new[0]-fee[0])<1.e-6
    return new[0],fee[0],n[0]

def quote(s,weight_h):
    a,b=s['a'],s['b']
    pair=[a,b]
    mass=s['A']+s['B']
    row=dict(mass=mass,eligible=False)
    if a==b or min(s['A'],s['B'])<=1.e-10:return dict(row,reason='one_leg')
    assert abs(max(s['A'],s['B'])/mass-weight_h)<1.e-12
    names=pair+sorted(set(s['holdings'])-set(pair))
    if any(not(np.isfinite(s['prices'][n]) and s['prices'][n]>0) for n in names):
        return dict(row,reason='no_quote')
    old=np.array([s['holdings'].get(n,0.)*s['prices'][n] for n in names])
    value=s['cash']+old.sum()
    assert value>0
    weights=np.array([[s['A'],s['B'],max(0.,1-mass)],[mass/2,mass/2,max(0.,1-mass)]])
    gap=np.array([s['gaps'][n] for n in pair]+[0.])
    locked=np.array([n in s['locked'] for n in pair]+[False])
    recovery=bool(s['recovery'] and s['r5'][a]+s['r5'][b]>0)
    tar,f,_=restrictions(weights,np.tile(gap,(2,1)),s['ud1'],s['uneg'],s['cap'],s['cd'],recovery,np.tile(locked,(2,1)))
    row.update(f_plan=f[0],f_equal=f[1],capital=value)
    if locked.any():return dict(row,reason='locked')
    if min(f)<=0:return dict(row,reason='no_exposure')
    if abs(f[0]-f[1])>1.e-12:return dict(row,reason='different_defence')
    prev=s['executed']
    prior=np.array([prev.get(n,0.) for n in pair+['CASH']])
    must=s['force'] or any(n not in pair+['CASH'] and abs(w)>1.e-12 for n,w in prev.items())
    reb=(np.max(abs(tar-prior),axis=1)>1.e-12)|(abs(f-s['executed_f'])>1.e-12)|must
    desired=np.pad(tar[:,:2]*f[:,None],((0,0),(0,len(names)-2)))
    assert np.isclose(desired[0].sum(),desired[1].sum())
    _,plan,n0=charge(value,old,desired[0]) if reb[0] else (value,0.,0)
    net,equal,n1=charge(value,old,desired[1]) if reb[1] else (value,0.,0)
    equal_hold=net*desired[1] if reb[1] else old
    _,restore,n2=charge(net,equal_hold,desired[0])
    row.update(eligible=True,reason='ok',exposure=desired[0].sum(),reb_plan=reb[0],reb_equal=reb[1],
               n_plan=n0,n_equal=n1,n_restore=n2,fee_plan=plan,fee_equal=equal,fee_restore=restore,
               entry=(equal-plan)/value,cost=(equal-plan+restore)/value)
    return row

class Observer(c.PathObserver):
    def __init__(self,history,pred):
        super().__init__(history,'UNICA','base')
        self.rows=[]
        self.pred=pred.set_index('date')
    def step(self,k,*args):
        d=self.h.days[k]
        if d not in self.pred.index:return
        s=self.state(k,*args)
        r=quote(s,self.pred.at[d,'weight_h'])
        self.rows.append(dict(market=self.h.market,date=d,**r))

def one(m):
    fc=read_fc()
    ctrl=c.controls(m)
    history=c.History(ctrl,pd.DataFrame(),trail=False)
    ob=Observer(history,fc[fc.market==m])
    replay=c.run_native(history.pk,history.ref,'base',ob)
    v=pd.read_pickle('tmp/base_'+m+'_nav.pkl').query('arm=="UNICA" and scenario=="base"').set_index('date').nav
    j=pd.read_pickle('tmp/base_'+m+'_eseguiti.pkl').query('arm=="UNICA" and scenario=="base"')
    t=replay['fills']
    err=abs(replay['nav']-v).max()
    assert err<1.e-7 and np.array_equal(t[['date','ticker','kind']].values,j[['date','ticker','kind']].values)
    ef=abs(t[['notional','fee']].to_numpy()-j[['notional','fee']].to_numpy()).max()
    assert ef<1.e-7 and len(ob.rows)==52
    return pd.DataFrame(ob.rows),dict(market=m,n=len(v),orders=len(t),max_nav=err,max_fill=ef)

def decisions(f,quotes):
    d=f.merge(quotes,on=K,validate='1:1')
    d['pari_prob']=d.p_vol>.5
    for a in EVAL:
        change=-d.exposure*d['ev_'+a]
        d['benefit_'+a]=change-d.cost
        d['pari_'+a]=d.eligible&(d['benefit_'+a]>0)
        d['no_return_'+a]=d.eligible&(change>d.entry)
        d['free_'+a]=d.eligible&(change>0)
    return d

def main():
    with ProcessPoolExecutor(3) as pool:
        out=list(pool.map(one,M))
    quotes=pd.concat([x[0] for x in out],ignore_index=True)
    save(pd.DataFrame([x[1] for x in out]),'parita_preventivo',False)
    d=decisions(read_fc(),quotes)
    base=pd.read_csv(PRIOR/'segnali.csv',parse_dates=['date'])
    s=base[K].merge(d[K+SIG],how='left',on=K,validate='1:1')
    assert len(s)==174 and len(d)==156 and s[SIG].isna().all(axis=1).equals(s.date<START)
    s[SIG]=s[SIG].eq(True)
    assert s.pari_prob.equals(base.pari_vol)
    a=d[d.eligible]
    assert np.isfinite(a.cost).all() and (a.exposure>0).all() and a.exposure.le(1+1.e-12).all()
    save(quotes,'preventivi',False)
    save(d[K+['eligible','reason','cost','exposure']+SIG+sum([['benefit_'+a,'no_return_'+a,'free_'+a] for a in EVAL],[])],
         'decisioni',False)
    print(d.groupby(['market','reason']).size())
    print(s.groupby('market')[SIG].sum())
    print(d.assign(ch=d.pari_mix!=d.pari_vol).groupby('market').ch.sum())
    print(a.groupby('market')[['entry','cost']].mean()*10000)
    save(s,'segnali',False)

if __name__=='__main__':main()
