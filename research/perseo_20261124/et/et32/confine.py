from base import *
def case(m):
    c=load_m(m)
    a=target(c,static('Solo'));b=target(c,np.tile([0,.999,.001,0],(58,1)))
    single=a.copy()
    single[c.first:-1,:-2]*=.999
    single[c.first:-1,c.cash]=1.-single[c.first:-1,:-2].sum(1)
    pair=b.copy()
    ii=np.arange(c.first,c.n-1);j=c.legdays[:-1,0];h=c.legdays[:-1,1]
    pair[ii,j]=.999*c.factor[ii]*(b[ii,j]>0)
    pair[ii,c.cash]=1.-pair[ii,:-2].sum(1)
    alone=pair.copy();alone[ii,c.cash]+=alone[ii,h];alone[ii,h]=0
    mixed=single.copy();mixed[ii,h]=pair[ii,h];mixed[ii,c.cash]-=pair[ii,h]
    trials={'solo':a,'individuale':single,'coppia_cash':alone,'coppia':pair,'incrocio':mixed,'regola50':b}
    summary=[];trace=[];changes=[];stops=[]
    for rule,t in trials.items():
        x=simulate(c,t,c.dist)
        nav=x.nav[c.start:];z=nav/np.maximum.accumulate(nav)-1
        end=np.argmin(z);begin=np.argmax(nav[:end+1])
        summary.append(dict(market=m,rule=rule,peak=c.days[c.start+begin],low=c.days[c.start+end],**stats(x)))
        if rule=='individuale':ref=x
        if rule=='coppia_cash':cash=x
        if rule=='coppia':
            for k,f,t2 in zip(ii,j,h):
                tv=abs(x.t[k,f]-ref.t[k,f])
                ev=abs(ref.l[k,13]-x.l[k,13])
                diff=abs(cash.l[k,13]-x.l[k,13])
                if tv>1.e-6 or ev>.01 or diff>.01 or x.l[k,8] or ref.l[k,8]:
                    trace.append(dict(market=m,date=c.days[k],fav=c.q['tickers'][f],other=c.q['tickers'][t2],
                        target_ind=ref.t[k,f],target_pair=x.t[k,f],cap=c.q['g'][k],stop_ind=ref.l[k,8],stop_pair=x.l[k,8],
                        cooldown_ind=ref.l[k,10],cooldown_pair=x.l[k,10],invested_ind=ref.l[k,13],invested_pair=x.l[k,13],
                        invested_cash=cash.l[k,13],ind=ref.nav[k]/ref.nav[c.start],pair=x.nav[k]/x.nav[c.start],cash=cash.nav[k]/cash.nav[c.start]))
            for st in x.st:
                k=st['signal_index']
                if k<c.first:continue
                role='second' if st['ticker']==c.q['tickers'][c.legdays[k-c.first,1]] else 'first'
                stops.append(dict(market=m,date=c.days[k],ticker=st['ticker'],role=role,mode=c.q['risk_mode'][k],
                    cooldown=x.l[k,10],exposure=x.l[k,13],cash_exposure=cash.l[k,13]))
        if rule=='coppia_cash':
            for k in ii[abs(t[ii,j]-single[ii,j])>1.e-6]:
                changes.append(dict(market=m,date=c.days[k],fav=c.q['tickers'][c.legdays[k-c.first,0]],pair=alone[k,:-2].sum(),individual=single[k,:-2].sum()))
    return summary,trace,changes,stops
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        a=list(pool.map(case,M))
    for j,key in enumerate(['confine','divergenze','monitoraggio','stop_confine']):
        rows=sum([r[j] for r in a],[])
        if rows:save(rows,key)
        else:save([dict(market='nessuno',count=0)],key)
