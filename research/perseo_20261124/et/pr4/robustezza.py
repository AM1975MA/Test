from prova4 import *
def sottocataloghi():
    a=pd.read_csv(U/'parti.csv');assert len(a)==8100 and a.errore.max()<1e-6
    rows=[]
    for (m,s,g),t in a.groupby(['area','sc','mod']):
        assert len(t)==30
        pair=t.groupby(t.gruppo.str[:2])
        rows.append(dict(area=m,sc=s,mod=g,saldo_piu=(t.delta_saldo_pct>1e-8).sum(),saldo_meno=(t.delta_saldo_pct< -1e-8).sum(),saldo_mediano=t.delta_saldo_pct.median(),r22_mediano=t.r22.median(),r22_positivi=(t.r22>0).sum(),piu22=(t.d22>1e-8).sum(),piu47=(t.d47>1e-8).sum(),piu13=(t.d13>1e-8).sum(),migliora_due=((t.d22>1e-8)&(t.d47>1e-8)).sum(),obiettivi=t.obiettivo.sum(),coppie_saldo=(pair.delta_saldo_pct.min()>1e-8).sum(),coppie_obiettivo=pair.obiettivo.min().sum()))
    save4(rows,'meta')
def tc():
    a=load(U/'TR_full.npz');rows=[]
    for k in TAGS:
        y=a['v2'+k];r=np.diff(y)/y[:-1]
        p=U/'tc'/('v2'+k+'.json');z=U/'tc'/('v2'+k+'_out.json')
        req=json.loads(p.read_bytes());rep=json.loads(z.read_bytes());assert not rep['isError']
        assert req==dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
        b=json.loads(rep['content'][0]['text'])
        est=dict(n=len(r),annualized_return=(y[-1]/y[0])**(252/len(r))-1,annualized_volatility=np.std(r,ddof=1)*np.sqrt(252),max_drawdown=np.min(y/np.maximum.accumulate(y))-1,sharpe_annualized_naive=r.mean()/r.std(ddof=1)*np.sqrt(252))
        err=max(abs(b[t]-v) for t,v in est.items());assert err<1e-9
        rows.append(dict(sc='v2',mod=k,release=b['_method']['release'],**est,errore=err,richiesta=hashlib.sha256(p.read_bytes()).hexdigest(),risposta=hashlib.sha256(z.read_bytes()).hexdigest()))
    save4(rows,'tc')
def blocchi():
    a=load(U/'TR_full.npz');rng=np.random.default_rng(20270102)
    ix=((rng.integers(82,size=(4999,14,1))+np.arange(6))%82).reshape(4999,-1)[:,:82]
    def cat(k):return a['FULLv2'+k]
    rows=[]
    for seq in (MAIN,ALL4):
        for base in (['G6B'] if len(seq)==6 else ['G6B','RQK','W']):
            tags=[k for k in seq if k!=base]
            X=100*np.stack([cat(k)-cat(base) for k in tags],axis=1)
            sims=X[ix].sum(1);mu=X.sum(0);se=sims.std(0,ddof=1)
            assert se.min()>0
            q=np.quantile(np.max(abs((sims-mu)/se),axis=1),.95)
            def pct(x):return 100*np.expm1(x/100)
            for j,k in enumerate(tags):
                rows.append(dict(mod=k,base=base,n=len(tags),log_pct=mu[j],saldo_pct=pct(mu[j]),basso95=pct(mu[j]-se[j]*q),alto95=pct(mu[j]+se[j]*q),q=q,perc_ricampioni_sopra=100*(sims[:,j]>0).mean(),distinti=np.unique(X,axis=1).shape[1]))
    save4(rows,'blocchi')
def anni():
    a=load(U/'TR_full.npz');rows=[]
    for k in ['G6B','RQK','W','WB','WBK','WI','FB']:
        x=a['FULLv2'+k];b=a['FULLv2G6B']
        for year in range(2020,2027):
            mask=np.char.startswith(months.astype(str),str(year))
            rows.append(dict(mod=k,anno=year,mesi=mask.sum(),r=perf(x[mask]),d=perf(x[mask])-perf(b[mask]),d22_log=100*(x-b)[mask&M22].sum(),d47_log=100*(x-b)[mask&M47].sum(),d13_log=100*(x-b)[mask&M13].sum()))
    save4(rows,'anni')
if __name__=='__main__':tc();blocchi();anni();sottocataloghi()
