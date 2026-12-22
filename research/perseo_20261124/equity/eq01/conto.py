"""EQ01. Esecuzione D2 con broker ET193 e controlli di quadratura indipendenti."""
from types import SimpleNamespace as NS
from passivi import T,OUT,d,first,m,metric,anni,np,pd
import sys
sys.path.insert(0,"et193")
import motore as br
from broker import _Fill,Broker
br.T.mkdir(exist_ok=True)
br.recipes["E0414"]=NS(brake=True)
keys=['UNICA','UNICA+O_7','DIN+difese','E0414']
def run():
    q={k:np.ascontiguousarray(v) if v.ndim else v for k,v in np.load(T/'q.npz').items()}
    p=dict(np.load(T/'pesi.npz'))
    rk=dict(np.load(T/'rank.npz'))
    N=len(rk['tickers'])
    assert N==1000 or all(x.startswith('SIM') for x in rk['tickers'])
    mask=rk['mask']
    assert np.array_equal(d.values,q['dates']) and first==int(p['start'])
    n=len(d)
    st=d.get_loc('2022-01-03')
    months=np.flatnonzero(~d.to_period("M").duplicated())
    months=months[months>=st]
    assert np.array_equal(p['mesi'],months[24:]) and len(months)==59
    assert np.array_equal(p['ix'],m[:-1]+1)
    z=NS(q=q,n=n,start=st,months=months,days=d,y=(d[-1]-d[st]).days/365.2425,fixed=np.full((n,2),.055),original=Broker(q,'SPY'),cap=q['g'].copy())
    q2={**q}
    for k in ['ud1','uneg']:
        q2[k]=q[k].copy()
        q2[k][:first-1]=0
    z.cap[:first]=1.
    z.protected=Broker(q2,'SPY')
    plan=np.isin(np.arange(n),p['ix']).astype('u1')
    buf=(_Fill*(6*n))()
    arr=np.ctypeslib.as_array(buf)
    shape=(len(mask),len(keys),4)
    nav=np.empty((*shape,n))
    actions=np.zeros_like(nav,dtype='i4')
    logs=[]; checks=[];fills=[];counts=[];rows=[]
    for j,b,sc in np.ndindex(*shape):
        tag=dict(paniere=j,strategia=p['nomi'][b],scenario=br.SC[sc])
        path=NS(z=z,mode=np.ascontiguousarray(p['mode'][j,b],'u1'))
        ids=np.ascontiguousarray(p['ids'][j,b],'i8')
        w=np.ascontiguousarray(p['w'][j,b],'f8')
        al=np.ascontiguousarray(p['alert'][j,b],'i4')
        assert not w[:first].any() and not np.any((ids>=N)&(w>0))
        _,daily,ac,f=br.compute(z,path,keys[b],j+1,ids,w,sc,al,plan,buf,arr)
        assert np.all(daily[:first+2]==10000.) and f['day'].min()>first and f['id'].max()<N
        audit=br.check(z,keys[b],j+1,sc,f,daily,mask)
        checks.append(dict(**tag,**dict(zip('n errore_nav errore_costi errore_prezzo cassa_min quota_min'.split(),audit))))
        nav[j,b,sc]=daily;actions[j,b,sc]=ac
        counts.append(len(f)); fills.append(f)
        rows.append(dict(**tag,**metric(daily),ordini=len(f),costi=f['fee'].sum(),stop=np.count_nonzero(f['stop']),titoli=len(np.unique(f['id'])),riesami=np.count_nonzero(ac),rotazione_usd=np.sum(abs(f['price']*f['qty']))/anni))
        if j==0 and sc==0:
            for a in f:
                logs.append(dict(**tag,data=str(d[a['day']].date()),ticker=q['tickers'][a['id']],tipo='stop' if a['stop'] else 'ordine',verso='acquisto' if a['qty']>0 else 'vendita',valore_usd=a['price']*a['qty'],costi=a['fee']))
    np.savez_compressed(T/'conti.npz',nav=nav,attivazioni=actions,eseguiti=np.concatenate(fills),lunghezze=counts,nomi=p['nomi'],scenari=br.SC)
    pd.DataFrame(checks).to_csv(OUT/'quadratura.csv',index=False)
    pd.DataFrame(logs).to_csv(OUT/'movimenti.csv',index=False)
    a=pd.DataFrame(rows)
    a.to_csv(OUT/'conti.csv',index=False)
    print('Conti riconciliati',len(a),sum(counts),'ordini')
if __name__=='__main__':run()
