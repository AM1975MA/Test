from temi import *
import json,hashlib
def run():
    ar=np.load(PW/'conti.npz');df=pd.read_csv(PW/'conti.csv');loc=pd.read_csv(OH/'locali.csv')
    assert len(ar.files)==2*len(df)==1116 and len(loc)==36 and df.python.sum()==108
    for v in df.itertuples():
        k=v.gruppo+'_'+str(v.d)+v.lab
        assert abs(ar[k][-1]-v.saldo)<1e-5 and len(ar[k+'o'])==v.ordini
        assert abs(10000*np.prod(1+np.array([v.r22,v.r47,v.r13])/100)-v.saldo)<1e-5
    curves={}
    for zona,gs in [('TR',['FULL']),('media30',[f'{i:02}{j}' for i in range(1,16) for j in 'AB'])]:
        for lab in ['G6B','RQK','senzaAprile','spostato']:
            curves[zona+lab]=np.mean([ar[g+'_2'+lab] for g in gs],axis=0)
    for k in ['intero','esclusi']:
        for m in ['locale','singoli','gruppi']:
            tag=k+'_'+m;curves[tag]=np.load(PW/(tag+'.npz'))['G6B2']
    rows=[]
    for tag,y in curves.items():
        p=PW/'tc'/(tag+'.json');z=PW/'tc'/(tag+'_out.json')
        r=np.diff(y)/y[:-1];req=json.loads(p.read_bytes());rep=json.loads(z.read_bytes());assert not rep.get('isError',False)
        assert req==dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
        b=json.loads(rep['content'][0]['text'])
        est=dict(n=len(r),annualized_return=(y[-1]/y[0])**(252/len(r))-1,annualized_volatility=np.std(r,ddof=1)*np.sqrt(252),max_drawdown=np.min(y/np.maximum.accumulate(y)-1),sharpe_annualized_naive=r.mean()/r.std(ddof=1)*np.sqrt(252))
        err=max(abs(b[t]-v) for t,v in est.items());assert err<1e-9
        rows.append(dict(curva=tag,ritardo=2,release=b['_method']['release'],**est,errore=err,richiesta=hashlib.sha256(p.read_bytes()).hexdigest(),risposta=hashlib.sha256(z.read_bytes()).hexdigest()))
    assert len(rows)==14
    pd.DataFrame(rows).to_csv(OH/'tc.csv',index=False,float_format='%.12g')
    print(len(df),df.python.sum(),df.err.max(),df.ordini.sum(),len(loc),loc.errore_cpp.count(),loc.errore_cpp.max(),loc.ordini.sum(),max(a['errore'] for a in rows))
if __name__=='__main__':run()
