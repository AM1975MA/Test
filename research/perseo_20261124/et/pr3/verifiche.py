from prova import *
def meta():
    a=pd.read_csv(D/'parti.csv');assert len(a)==4860
    rows=[]
    for (m,k),v in a.groupby(['area','mod']):
        for sc in SC+['c12','v12','s12']:
            t=v[v.sc.isin([sc[0]+l for l in sc[1:]])].copy()
            t['su']=t.delta_saldo_pct>1e-8;t['piu22']=t.d22>1e-8;t['piu47']=t.d47>1e-8
            w=t.groupby('gruppo')[['su','piu22','piu47','passa2']].min()
            assert len(w)==30 and len(t)==30*(len(sc)-1)
            rows.append(dict(area=m,mod=k,sc=sc,**w.sum().to_dict(),coppie=w.passa2.groupby(w.index.str[:2]).min().sum(),mediana_saldo_pct=t.groupby('gruppo').delta_saldo_pct.min().median()))
    csv(rows,'meta')
def fam():
    a=load(D/'TR_full.npz');rng=np.random.default_rng(20270102)
    seq=[(s,k) for s in ('c1','c2') for k in ALT]
    X=100*np.stack([a['FULL'+s+k]-a['FULL'+s+'G6B'] for s,k in seq],axis=1)
    assert X.shape==(82,12)
    ix=((rng.integers(82,size=(4999,14,1))+np.arange(6))%82).reshape(4999,-1)[:,:82]
    sims=X[ix].sum(1);mu=X.sum(0)
    # Massimo standardizzato delle deviazioni sulla famiglia completa.
    se=sims.std(0,ddof=1);assert se.min()>0
    q=np.quantile(np.max(abs((sims-mu)/se),axis=1),.95)
    def pct(x):return 100*np.expm1(x/100)
    rows=[]
    for j,(s,k) in enumerate(seq):
        rows.append(dict(sc=s,mod=k,log_pct=mu[j],saldo_pct=pct(mu[j]),basso95=pct(mu[j]-se[j]*q),alto95=pct(mu[j]+se[j]*q),q=q,perc_ricampioni_sopra=100*(sims[:,j]>0).mean(),distinti=np.unique(X,axis=1).shape[1]))
    csv(rows,'blocchi')
def tc():
    a=load(D/'TR_full.npz');rows=[]
    for sc in ['c1','c2']:
        for k in ALL[:7]:
            y=a[sc+k];r=np.diff(y)/y[:-1]
            p=PR/'tc'/(sc+k+'.json');z=PR/'tc'/(sc+k+'_out.json')
            req=json.loads(p.read_bytes());rep=json.loads(z.read_bytes());assert not rep['isError']
            assert req==dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
            b=json.loads(rep['content'][0]['text'])
            est=dict(n=len(r),annualized_return=(y[-1]/y[0])**(252/len(r))-1,annualized_volatility=np.std(r,ddof=1)*np.sqrt(252),max_drawdown=np.min(y/np.maximum.accumulate(y))-1,sharpe_annualized_naive=r.mean()/r.std(ddof=1)*np.sqrt(252))
            err=max(abs(b[t]-v) for t,v in est.items());assert err<1e-9,(err,b['max_drawdown'])
            rows.append(dict(sc=sc,mod=k,release=b['_method']['release'],**est,errore=err,richiesta=hashlib.sha256(p.read_bytes()).hexdigest(),risposta=hashlib.sha256(z.read_bytes()).hexdigest()))
    csv(rows,'tc')
if __name__=='__main__':meta();fam();tc()
