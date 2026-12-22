"""Verifica ET196 dai movimenti e dal NAV, senza collegamento al broker.
Eseguire da lab con python -B et196/revisione/revisore.py
"""
from indicatori import *
from grezzi import olc,cashflows,check_volume
def verify(data,days,months,valid,capital,case):
    source=np.load('tmp/prices_TR.npz')
    op,lo,pc,obs,lobs,dist=[source[x] for x in ('O','L','PC','observed','low_observed','dist')]
    p=np.load('tmp192/piani_TR.npz')
    alerts=p['alert'];ix=p['ix']
    sizes,nav,actions,orders=[data[k] for k in ('sizes','nav','azioni','fills')]
    first=int(data['start'])
    nominal=case in ('grezzo','capienza')
    if nominal:
        raw=olc(days,obs,first)
        raw.remaining=np.cumsum(raw.div[::-1],axis=0)[::-1]-raw.div
        op[:,raw.ix]=raw.price;lo[:,raw.ix]=raw.lo;pc[:,raw.ix]=raw.pc
        obs[:,raw.ix]=raw.execute;lobs[:,raw.ix]=raw.execute
        credit=data['credit'];info=data['info'];volume_rows=[]
        nav=nav-credit
    assert np.array_equal(data['models'],keys) and np.array_equal(data['r'],p['r'])
    assert np.array_equal(data['dates'],days.values) and np.array_equal(data['mesi'],months)
    assert np.array_equal(sizes.shape,(91,5,4)) and sizes.sum()==len(orders)
    assert np.array_equal(nav.shape,actions.shape) and np.all(nav[...,first]==capital)
    assert np.all(np.nan_to_num(nav[...,:first])==0.) and np.all(actions[...,:first]==0)
    assert np.allclose(orders['qty'],np.rint(orders['qty']),atol=1.e-9,rtol=0.)
    assert np.isin(orders['stop'],[0,1]).all() and (orders['qty']!=0).all()
    assert np.all((orders['day']>=first)&(orders['day']<len(days)-1))
    T=len(days)-first
    errors=np.zeros(3);i=0
    count=np.zeros((*sizes.shape,7))
    for j,b,s in np.ndindex(sizes.shape):
        f=orders[i:i+sizes[j,b,s]]
        i+=len(f)
        k=f['day'].astype(int);t=k-first;a=f['id'].astype(int)
        q=np.rint(f['qty'])
        stop=f['stop']==1
        lag=s//2
        assert np.all(valid[j,a]) and np.all(obs[k,a]) and np.all(q[stop]<0)
        # 0 vendite, 1 acquisti, 2 stop.
        phase=np.where(stop,2,(q>0).astype(int))
        assert np.all(np.diff(k*3+phase)>=0)
        px=op[k,a].copy()
        barrier=pc[k,a]*(1-(.055 if b in [0,1,3] else dist[k-lag,a]))
        slip=.002 if s==3 else .001
        assert np.all((~stop)|(px<=barrier)|(lobs[k,a]&(lo[k,a]>0)&(lo[k,a]<=barrier)))
        px[stop]=np.minimum(px[stop],barrier[stop])*(1-slip)
        cost=1+abs(q*px)*(.003 if s%2 else .0015)
        errpx=np.max(abs(f['price']-px))
        errcost=np.max(abs(f['fee']-cost))
        assert errpx<1e-8 and errcost<1e-8,(j,b,s,errpx,errcost)
        flows=q*px+cost
        cash=capital-np.cumsum(flows)
        assert np.min(cash)>=-1.e-6 and np.min(cash-.05*np.maximum(q*px,0))>=-1.e-6
        # Saldi a fine seduta. La valutazione del mattino successivo precede i nuovi ordini.
        balances=capital-np.bincount(t,weights=flows,minlength=T).cumsum()
        ids,pos=np.unique(a,return_inverse=True)
        units=np.zeros((T,len(ids)))
        np.add.at(units,(t,pos),q)
        units=np.cumsum(units,axis=0)
        assert units.min()>=0 and np.all(units[t[stop],pos[stop]]==0)
        assert np.max((units!=0).sum(-1))<=2
        check=np.r_[capital,balances[:-1]+np.sum(units[:-1]*op[first+1:,ids],axis=1)]
        if nominal:
            summary=cashflows(raw,case,credit[j,b,s],k,a,q,first,days,units,ids,check)
            if s==0:
                cut=info[j,b,s,8] if case=='capienza' else 0
                volume_rows.append(['catalogo' if j==90 else 'panieri',keys[b],*summary[:4],cut,*summary[4:]])
        err=np.max(abs(check-nav[j,b,s,first:]))
        assert err<1.e-6,(j,b,s,err)
        errors=np.maximum(errors,[err,errpx,errcost])
        # Nessuna posizione residua può avere incrociato la barriera dopo il ribilanciamento.
        d,x=np.nonzero(units[:-1]);d+=first
        mid=ids[x]
        lim=pc[d,mid]*(1-(.055 if b in [0,1,3] else dist[d-lag,mid]))
        hits=(op[d,mid]<=lim)|(lobs[d,mid]&(lo[d,mid]>0)&(lo[d,mid]<=lim))
        assert not np.any(obs[d,mid]&hits)
        ac=actions[j,b,s];active=np.flatnonzero(ac)
        if b in [1,2]:
            assert np.all(np.diff(active)>=20) and not np.isin(active-lag,ix).any()
            assert np.array_equal(ac[active],alerts[j,b-1,active-lag])
        else: assert len(active)==0
        count[j,b,s]=[len(f),sum(stop),cost.sum(),len(active),len(np.unique(k)),np.isin(active,k).sum(),np.mean(balances[:-1]/check[:-1])]
    np.testing.assert_allclose(data['info'][...,[0,1,3,4,5,6]],count[...,[0,1,2,3,4,6]],atol=1.e-8,rtol=0)
    print('Ordini',i,'stop',orders['stop'].sum(),'massimi scarti NAV, prezzo, commissioni',errors,flush=True)
    if nominal:check_volume(case,volume_rows)
    return count

def check_csv(case,data,a,days,months):
    def assertrow(row,actual):
        np.testing.assert_allclose(row.to_numpy(float),actual,atol=2.e-11,rtol=6.e-11)
    tables={}
    for name,nkeys,size in [('filtri',3,60),('metriche',4,600),('mesi',2,68),('confronti',4,90)]:
        df=pd.read_csv(f'et196/out/{name}.csv',index_col=list(range(nkeys)))
        assert len(df)==size and df.index.is_unique
        tables[name]=df
    priv=pd.read_csv('tmp196/appaiati.csv',index_col=[0,1,2])
    assert len(priv)==1092 and priv.index.is_unique
    metric=np.concatenate([np.stack([a['cagr'],a['dd'],a['sharpe'],a['sortino'],data['nav'][...,-1],np.expm1(a['logs'].min(-1))],axis=-1),data['info']],axis=-1)
    g=a['cagr'];dd=a['dd'];logs=a['logs']
    f7=g[:,:,0]-g[:,[3],0]
    group={'catalogo':slice(90,None),'panieri':slice(90),'40':slice(30),'60':slice(30,60),'80':slice(60,90)}
    for nm,sl in group.items():
        med=np.median(metric[sl],axis=0)
        for b,key in enumerate(keys):
            for sc,scenario in enumerate(['base','costo','ritardo','congiunto']):
                assertrow(tables['metriche'].loc[case,nm,key,scenario],med[b,sc])
        for b in [1,2]:
            t=a['tests'][sl,b]
            masses=[a['delta'][sl,b,0],f7[sl,b],a['risk'][sl,b],a['stress'][sl,b],a['r3'][sl,b],a['vs_base'][sl,b]]
            assertrow(tables['filtri'].loc[case,nm,keys[b]],[len(t),*t.sum(0),a['passed'][sl,b].sum(),*np.median(masses,axis=1)])
        for b,p in [(1,0),(2,0),(2,1)]:
            dg=g[sl,b]-g[sl,p];dr=dd[sl,b]-dd[sl,p]
            ordered=np.sort(logs[sl,b,0]-logs[sl,p,0],axis=1)
            rem=[np.expm1(ordered[:,:-n].sum(1)+np.minimum(0.,ordered[:,-n:]).sum(1)) for n in (1,3)]
            win=dg[:,0]>eps;safer=dr[:,0]<-eps
            values=[len(win),med[b,0,0]-med[p,0,0],*np.median(dg,axis=0),np.median(dr[:,0]),np.median(dr.max(1)),*np.median(rem,axis=1),win.sum(),safer.sum(),(win&safer).sum(),np.all(dg>eps,axis=1).sum(),(rem[1]>eps).sum()]
            assertrow(tables['confronti'].loc[case,nm,keys[b],keys[p]],values)
    for b in [1,2]:
        if case=='base':
            for i,k in enumerate(months[:-1]):
                ratio=logs[-1,[0,b],0,i]
                assertrow(tables['mesi'].loc[keys[b],days[k].strftime('%Y-%m')],np.expm1([*ratio,ratio[1]-ratio[0]]))
        for r,num in enumerate(data['r']):
            values=[*a['delta'][r,b],*(dd[r,b]-dd[r,0]),a['r1'][r,b],a['r3'][r,b],f7[r,b],a['vs_base'][r,b],a['passed'][r,b]]
            assertrow(priv.loc[case,num,keys[b]],values)
    print(case,'CSV coerenti',flush=True)

def main():
    days,months,valid=check_inputs()
    for case,capital in [('grezzo',10000),('capienza',10000),('base',10000),('lungo',10000),('piccolo',2500),('grande',50000)]:
        data=np.load(f'tmp196/{case}.npz')
        first=0 if case=='lungo' else 24
        assert data['start']==months[first]
        a=diagnostics(data['nav'],days,months[first:])
        print(case,'catalogo',a['passed'][-1],'panieri',a['passed'][:-1].sum(0),flush=True)
        check_csv(case,data,a,days,months[first:])
        count=verify(data,days,months,valid,capital,case)
        if case=='base':
            print('Catalogo ordini, stop, costi, azioni, giorni con ordini, azioni con ordini, cassa media',count[-1,:,0],flush=True)

if __name__=='__main__': main()
