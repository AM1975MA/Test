from accounts import *
from reentry_signals import RE
def config(c,f):
    c.cut=reduced(c)
    c.switch=masks(c)
    for rule in RE:
        active=np.zeros(c.n,bool)
        g=f[f.market==c.m]
        t=g.t.to_numpy()
        valid=(t+1<c.n-1)&(c.mi[t+1]==c.mi[t])
        active[t[valid]+1]=g.loc[valid,rule].to_numpy(bool)
        c.switch[rule]=active
        assert (active<=c.switch['Live']).all()
        assert np.array_equal(np.diff(active.astype(int))==1,np.diff(c.switch['Live'].astype(int))==1)
    assert (c.switch['Rientro']<=c.switch['Pari']).all()
def main():
    f=get('reentry_decisions')
    for m in M:config(C.load(m),f)
    RULES.extend(RE)
    res=[];months=[];changes=[];episodes=[]
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:
        for m in M:
            nav=[];orders=[]
            c=C.load(m)
            for a,b,ch,n,o,ac in pool.map(one,[(m,r) for r in RE]):
                res.extend(a);months.extend(b);changes.extend(ac)
                nav.append(n);orders.append(o)
            save(pd.concat(nav),'nav_back_'+m+'.csv.gz')
            save(pd.concat(orders),'orders_back_'+m+'.csv.gz')
            allnav=pd.concat(nav+[get('nav_ref_'+m+'.csv.gz',True),get('nav_ad04c_'+m+'.csv.gz',True)])
            for i,mo in enumerate(MONTH[24:],24):
                s,e=c.bound[i:i+2]
                if not c.switch['Live'][s+5]:continue
                row=dict(market=m,month=mo,cut_date=c.days[s+5],end=c.days[e])
                for name in RE+['Live','E14']:
                    if name in RE:
                        k=s+5+int(c.switch[name][s:e].sum())
                        row[name+'_days']=k-s-5
                        row[name+'_back']=c.days[k] if k<e else None
                    v=allnav[allnav.rule==name].base.to_numpy()
                    row[name+'_net']=v[e]/v[s+5]-1
                episodes.append(row)
    assert len(episodes)==41
    save(episodes,'reentry_episodes')
    save(res,'reentry_accounts')
    save(months,'reentry_monthly.csv.gz')
    save(changes,'reentry_changes')
if __name__=='__main__':main()
