"""Controfattuale isolato per proposta, con lo stato completo di Z alla stessa apertura."""
from base import *
import inspect,multiprocessing as mp
def instrument(m):
    # Si salvano le variabili che possono modificare gli ordini. Non si azzerano cassa o blocchi.
    fields="watch cost impediti memo cash pending urgent pos gates cd last last_f last_cash acc force".split()
    src=Path('x3/motore.py').read_text()
    old='        for k in range(start,end+1):'
    body='        if restart is not None:\n            '+','.join(fields)+' = snapshot[restart]\n'
    for k in fields:
        if k not in 'cash cd last_f last_cash acc force'.split():body+='            '+k+'='+k+'.copy()\n'
    body+='        for k in range(start,end+1):\n            if restart is None:\n                snapshot[k]=('+','.join(v+'.copy()' if v not in 'cash cd last_f last_cash acc force'.split() else v for v in fields)+')'
    assert src.count(old)==1 and src.count('h<start:')==1
    src=src.replace(old,body).replace('h<start:', 'h<0:')
    ts=inspect.getsource(tc.markets)
    assert ts.count("Path('x3/motore.py').read_text()")==1
    ts=ts.replace("Path('x3/motore.py').read_text()","codice").replace("env={'capital':10000.}","env={'capital':10000.,'snapshot':{},'restart':None}").replace('cap,start' ,'cap,start').replace('start,len(idx)-1,','start,env.get("end",len(idx)-1),').replace('quote,run\n','quote,run,env\n')
    env=dict(vars(tc),codice=src);exec(ts,env)
    *_,run,state=env['markets'](m)
    return run,state
def branch(sc):
    run,state=instrument(m)
    lag=tc.S[sc][0]
    nav,o,*_=run(u.j,sc,'Z',0,u.cap)
    with np.load(f'p09/{m}_conti.npz') as z:
        np.testing.assert_array_equal(nav,z['2020_'+sc+'_Z'])
        np.testing.assert_array_equal(o,z['2020_'+sc+'_Z_ordini'])
    err,mc,_=tc.audit(u.e,o,0,nav,sc,u.cap)
    assert err<1e-6 and mc>=-1e-6
    out=[];tests=0;direct=0
    for cnt,(t,h,j) in enumerate(tasks):
        a=t+lag;b=a+h+2
        if b>=len(nav):
            out.append((np.nan,)*4);continue
        state.update(restart=a,end=b)
        if cnt%59==0:
            yn,on,*_=run(u.j,sc,'Z',a,u.cap)
            np.testing.assert_array_equal(yn,nav[a:b+1])
            np.testing.assert_array_equal(on,o[(o['day']>=a)&(o['day']<b)])
            tests+=1
        ids=plan(u,[(t,j)],h)
        yy,oo,*_=run(ids,sc,'Z',a,u.cap)
        assert yy[0]==nav[a] and (yy>0).all()
        if cnt%787==0:
            ry,ro,*_=u.run(ids,sc,'Z',0,u.cap)
            np.testing.assert_array_equal(yy,ry[a:b+1])
            np.testing.assert_array_equal(oo,ro[(ro['day']>=a)&(ro['day']<b)])
            direct+=1
        spread=1e4*(yy[-1]-nav[b])/nav[a]*u.fx[a]/u.fx[b]
        up=nav[a+h]/nav[a]*u.fx[a]/u.fx[a+h]-1
        loss=max(0.,-spread) if up>=(.05 if h==5 else .10) else 0.
        fees=(oo['fee'].sum()-o['fee'][(o['day']>=a)&(o['day']<b)].sum())/nav[a]*1e4
        out.append([spread,loss,up,fees])
    print(m,sc,'ok',tests,direct,flush=True)
    return sc,np.array(out),dict(area=m,scenario=sc,controlli_Z=tests,controlli_cambio=direct,scarto_nav=0,scarto_ordini=0,errore=err)
if __name__=='__main__':
    m=sys.argv[1];u=market(m)
    s=pd.read_parquet(P/f's_{m}.parquet')
    tasks=s[['t','h','j']].values.tolist()
    rows=[]
    with mp.get_context('fork').Pool(int(os.getenv('X9_WORKERS','2'))) as pool:
        for sc,res,check in pool.imap(branch,tc.S):
            rows.append(check)
            s[['d_'+sc,'loss_'+sc,'up_'+sc,'fee_'+sc]]=res
    for k in 'cs':
        for c in ('d_','loss_','fee_'):s[c+k]=(s[c+k+'1']+s[c+k+'2'])/2
    s['known']=s.t+s.h+4
    s.to_parquet(P/f'y_{m}.parquet',index=False)
    save(rows,'audit_'+m)
