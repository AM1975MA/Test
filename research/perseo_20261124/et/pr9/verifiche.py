from sintesi import *
import json,hashlib
def run():
    x=np.load(P/'storico.npz');z=np.load(P/'monte_intero.npz')
    for f in ['j','q','o0','o1','o2','y0','y1','y2']:np.testing.assert_equal(x[f],z[f])
    assert abs(x['w']-z['w']).max()<1e-14
    curves={k:np.load(P/(k+'.npz'))['y2'] for k in cases+extra+['salta_'+t for t in ['2022-12-09','2024-01-04','2024-09-11','2026-08-11']]}
    iso=np.load(P/'isolamenti.npz')
    for side in ['titoli_','gestione_']:
        for name in ['no_F7','monte','mensile']:
            k=side+name;curves[k]=iso[k+'2']
    rows=[]
    for tag,y in curves.items():
        p=P/'tc'/(tag+'.json');z=P/'tc'/(tag+'_out.json')
        r=np.diff(y)/y[:-1];req=json.loads(p.read_bytes());rep=json.loads(z.read_bytes());assert not rep.get('isError',False)
        assert req==dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
        b=json.loads(rep['content'][0]['text'])
        est=dict(n=len(r),annualized_return=(y[-1]/y[0])**(252/len(r))-1,annualized_volatility=np.std(r,ddof=1)*np.sqrt(252),max_drawdown=np.min(y/np.maximum.accumulate(y)-1),sharpe_annualized_naive=r.mean()/r.std(ddof=1)*np.sqrt(252))
        err=max(abs(b[t]-v) for t,v in est.items());assert err<1e-9
        rows.append(dict(curva=tag,ritardo=2,release=b['_method']['release'],**est,errore=err,richiesta=hashlib.sha256(p.read_bytes()).hexdigest(),risposta=hashlib.sha256(z.read_bytes()).hexdigest()))
    assert len(rows)==29
    save(rows,'tc')
    print(len(rows),max(a['errore'] for a in rows))
    for f,n in [('incroci',30),('brevi',69),('confronto',63),('revisioni',69)]:
        df=pd.read_csv(O/(f+'.csv'))
        assert len(df)==n
        assert np.allclose((1+df[['r22','r47','r13']].to_numpy()/100).prod(1)*10000,df.saldo,atol=.000001,rtol=0)
        print(f,len(df),df.ordini.sum())
if __name__=='__main__':run()
