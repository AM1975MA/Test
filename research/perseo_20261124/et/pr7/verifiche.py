"""Riconcilia TradingCalc, prospetti, rischio e famiglie di confronto."""
from quando import *
import json,hashlib
def run():
    rows=[];old=np.load('priv6/calcolo.npz')
    for typ,labels in [('voti',['voto','pari']),('proxy',['simile','simileC','tolti'])]:
        mat=np.load(PV/(typ+'.npz'))
        for label in labels:
            for zona,gs in [('TR',G[:1]),('media30',G[1:])]:
                if label.startswith('simile') and zona=='TR':continue
                tag=zona+label
                y=np.mean([mat[g+'_'+label+'2'] for g in gs],axis=0);r=np.diff(y)/y[:-1]
                p=PV/'tc'/(tag+'.json');z=PV/'tc'/(tag+'_out.json')
                req=json.loads(p.read_bytes());rep=json.loads(z.read_bytes());assert not rep.get('isError',False)
                assert req==dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
                b=json.loads(rep['content'][0]['text'])
                est=dict(n=len(r),annualized_return=(y[-1]/y[0])**(252/len(r))-1,annualized_volatility=np.std(r,ddof=1)*np.sqrt(252),max_drawdown=np.min(y/np.maximum.accumulate(y)-1),sharpe_annualized_naive=r.mean()/r.std(ddof=1)*np.sqrt(252))
                err=max(abs(b[t]-v) for t,v in est.items());assert err<1e-9
                rows.append(dict(curva=tag,ritardo=2,release=b['_method']['release'],**est,errore=err,richiesta=hashlib.sha256(p.read_bytes()).hexdigest(),risposta=hashlib.sha256(z.read_bytes()).hexdigest()))
    assert len(rows)==8
    save(rows,'tc')
    aud=[]
    for typ,name in [('incroci','conti'),('voti','voti'),('proxy','proxy')]:
        ar=np.load(PV/(typ+'.npz'));df=pd.read_csv(PV/(name+'.csv'))
        assert len(ar.files)==2*len(df)
        for r in df.itertuples():
            key=(r.gruppo+'_'+str(r.ritardo)+'_'+r.prova) if name=='conti' else (r.gruppo+'_'+r.prova+str(r.ritardo))
            y=ar[key];o=ar[key+('_o' if name=='conti' else 'o')]
            assert abs(y[-1]-r.saldo)<1.e-5 and len(o)==r.ordini
            assert np.isclose(y[-1]/10000,np.prod(1+np.array([r.r22,r.r47,r.r13])/100),rtol=0,atol=1.e-8)
            if r.prova in ['G6B','RQK']:
                s=r.gruppo+'n'+str(r.ritardo)+r.prova
                np.testing.assert_array_equal(o,old[s+'o']);np.testing.assert_allclose(y,old[s],atol=1.e-8,rtol=0)
        aud.append(dict(fase=typ,conti=len(df),riscontri_python=df.python.sum(),errore_massimo=df.errore.max(),eseguiti=df.ordini.sum()))
    save(aud,'riscontri')
if __name__=='__main__':run()
