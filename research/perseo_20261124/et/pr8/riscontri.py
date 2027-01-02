"""Ricalcolo indipendente e confronto delle stesse finestre. Nessuna scelta di modello ex post."""
from temi import *
import ctypes as ct,json
def conto(p,x,d):
    f=ct.CDLL(str((ROOT/'priv5/b5.so').resolve())).run
    f.argtypes=[ct.c_int]*4+[ct.c_double]*4+[ct.c_void_p]*23;f.restype=ct.c_int
    n,N=p['x_op'].shape
    ar=[np.ascontiguousarray(p['x_'+k],np.uint8 if k=='ok' else float) for k in 'op lo pc ok conf med div vol'.split()]
    gap=(pd.DataFrame(p['open'])/pd.DataFrame(p['close']).ffill().shift()-1).fillna(0.).values[229:]
    ar+=[np.ascontiguousarray(gap,float)]
    ar+=[np.ascontiguousarray(x[k],'i' if k=='j' else float) for k in 'ud1 uneg recovery cooldown_rule j w mode'.split()]
    ar+=[np.full((n,N),.055)]+[np.ascontiguousarray(x[k],float) for k in 'cap shock q'.split()]
    assert [a.shape for a in ar]==[(n,N)]*4+[(n-2,N)]+[(n,N)]*4+[(n,)]*4+[(n,2)]*2+[(n,),(n,N),(n,),(n,),(n,2)]
    y=np.zeros(n);o=np.empty((16*n,6));cnt=np.full((n,4),-1.);cnt[:,2:]=0.
    num=f(n,N,int(x['bm']),d,1.,.0015,.001,.01,*[z.ctypes.data for z in ar+[y,o,cnt]])
    k='G6B'+str(d);orders=x[k+'o']
    assert num==len(orders) and orders['id'].max()<N
    np.testing.assert_allclose(o[:num],np.column_stack([orders[field] for field in orders.dtype.names]),rtol=0,atol=2.e-8)
    np.testing.assert_allclose(y,x[k],atol=2.e-8,rtol=0)
    return abs(y-x[k]).max()
def run():
    bs=pd.read_csv(PW.parent/'priv6/mesi.csv').iloc[:82].blocco.to_numpy()
    u=labels();fn=ref();mois=[];rows=[]
    for panel in ['intero','esclusi']:
        p=dict(np.load(PW/(panel+'.npz')))
        for lab in ['locale','singoli','gruppi']:
            tag=panel+'_'+lab;x=dict(np.load(PW/(tag+'.npz')))
            sub=u.set_index('ticker').loc[x['names']].reset_index()
            days=x['days'].astype('datetime64[M]').astype(str);mo=x['mo']
            np.testing.assert_array_equal(x['days'],np.load(PW.parent/'priv6/calcolo.npz')['days'])
            np.testing.assert_array_equal(x['names'],p['names'])
            assert len(info(sub))==(3 if panel=='intero' else 0)
            assert np.all(x['audit8'][:,3]<x['audit8'][:,1])
            picks=np.where((x['w']>0)&(x['q'][:,0,None]>0),x['j'],-1)
            for tema,m,t,s,pat in eventi:
                orig=ids(u,t)
                win=(days==m)&(fn==orig).any(1)
                tematico=campo(sub,pat);alt=sub.symbol.eq(s).to_numpy()
                main=sub.symbol.eq(t).to_numpy();assert main.sum()==int(panel=='intero')
                def choice(mask):return np.isin(picks,np.flatnonzero(mask)).any(1)
                held=np.zeros((len(days),len(sub)),int);o=x['G6B2o']
                np.add.at(held,(o['day'],o['id']),o['qty'].astype(int))
                held=held.cumsum(0);assert held.min()>=0
                actual=(held[2:,tematico]>0).any(1)
                mois.append(dict(pannello=panel,selettore=lab,tema=tema,mese=m,sedute=win.sum(),
                    originale=choice(main)[win].sum(),tema_attivo=choice(tematico)[win].sum(),sostituto=choice(alt)[win].sum(),
                    tema_mese=choice(tematico)[days==m].sum(),detenuto_ritardo2=actual[win[:-2]].sum()))
            for d in [2,1,0]:
                err=conto(p,x,d)
                for k in ['G6B','Z']:
                    key=k+str(d);y=x[key];o=x[key+'o']
                    assert o['id'].max()<len(sub) and y[0]==10000
                    r=np.diff(np.log(y[mo]));ret={'r'+str(b):100*np.expm1(r[bs==b].sum()) for b in [22,47,13]}
                    assert abs(y[-1]-10000*np.prod(1+np.array(list(ret.values()))/100))<1e-6
                    rows.append(dict(pannello=panel,n=len(sub),selettore=lab,regola=k,ritardo=d,saldo=y[-1],**ret,calo=100*(y/np.maximum.accumulate(y)-1).min(),ordini=len(o),errore_cpp=err if k=='G6B' else None,fit64=x.get('fit64',0).item() if 'fit64' in x else 0))
                    if k=='G6B' and d==2:
                        (PW/'tc'/(tag+'.json')).write_text(json.dumps(dict(returns=(np.diff(y)/y[:-1]).tolist(),benchmark_sharpe=0,mar=0,periods_per_year=252)))
    pd.DataFrame(rows).to_csv(OH/'locali.csv',index=False,float_format='%.12g')
    pd.DataFrame(mois).to_csv(OH/'finestre.csv',index=False)
if __name__=='__main__':run()
