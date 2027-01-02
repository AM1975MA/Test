import libero as lib
from libero import *
from criteri5 import TAG,PROVE
def tc():
    rows=[]
    for sc,ar,keys in [('n2','TR_FULL_N.npz',MODELLI),('v2','TR_full.npz',TAG)]:
        a=load(U/ar)
        for k in keys:
            name=sc+k if sc=='n2' else k
            y=a[sc+k];r=np.diff(y)/y[:-1]
            p=U/'tc'/(name+'.json');z=U/'tc'/(name+'_out.json')
            req=json.loads(p.read_bytes());rep=json.loads(z.read_bytes());assert not rep['isError']
            assert req==dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
            b=json.loads(rep['content'][0]['text'])
            est=dict(n=len(r),annualized_return=(y[-1]/y[0])**(252/len(r))-1,annualized_volatility=np.std(r,ddof=1)*np.sqrt(252),max_drawdown=np.min(y/np.maximum.accumulate(y))-1,sharpe_annualized_naive=r.mean()/r.std(ddof=1)*np.sqrt(252))
            err=max(abs(b[t]-v) for t,v in est.items());assert err<1e-9
            rows.append(dict(sc=sc,mod=k,release=b['_method']['release'],**est,errore=err,richiesta=hashlib.sha256(p.read_bytes()).hexdigest(),risposta=hashlib.sha256(z.read_bytes()).hexdigest()))
    save5(rows,'tc')
def meta():
    a=pd.read_csv(U/'parti_N.csv');assert len(a)==1620 and a.err.max()<1e-6
    rows=[]
    for (m,s,g),t in a.groupby(['area','sc','mod']):
        assert len(t)==30
        pair=t.groupby(t.gruppo.str[:2])
        rows.append(dict(area=m,sc=s,mod=g,saldo_piu=(t.vs_G6B>1e-8).sum(),saldo_meno=(t.vs_G6B< -1e-8).sum(),saldo_mediano=t.vs_G6B.median(),r22_mediano=t.r22.median(),r22_positivi=(t.r22>0).sum(),piu22=(t.d22>1e-8).sum(),piu47=(t.d47>1e-8).sum(),migliora_due=((t.d22>1e-8)&(t.d47>1e-8)).sum(),obiettivi=t.obiettivo.sum(),coppie_saldo=(pair.vs_G6B.min()>1e-8).sum(),coppie_obiettivo=pair.obiettivo.min().sum()))
    save5(rows,'meta')
def blocchi():
    a=load(U/'TR_FULL_N.npz');rng=np.random.default_rng(20270102)
    ix=((rng.integers(82,size=(4999,14,1))+np.arange(6))%82).reshape(4999,-1)[:,:82]
    rows=[];dates=[]
    for sc,db,base,seq in [('n2',a,'G6B',MODELLI[1:]),('n1',a,'G6B',MODELLI[1:]),('v2',load(U/'TR_full.npz'),'WB',PROVE)]:
        cat=lambda k:db[sc+k+'r']
        X=np.stack([cat(k)-cat(base) for k in seq],axis=1)
        sims=X[ix].sum(1);mu=X.sum(0);se=sims.std(0,ddof=1)
        valid=se>1.e-10
        q=np.quantile(np.max(abs(((sims-mu)[:,valid])/se[valid]),axis=1),.95)
        for j,k in enumerate(seq):
            pct=lambda x:100*np.expm1(x)
            rows.append(dict(sc=sc,base=base,mod=k,distinti=np.unique(X.T,axis=0).shape[0],scarto=pct(mu[j]),basso=pct(mu[j]-q*se[j]),alto=pct(mu[j]+q*se[j]),quantile=q))
            for lab,mask in zip([22,47,13,82],[M22,M47,M13,np.ones(82,bool)]):
                i=np.flatnonzero(mask);ii=i[np.argsort(X[i,j])];z=cat(base);x=cat(k)
                dates.append(dict(sc=sc,base=base,mod=k,blocco=lab,positivi=(x[i]>0).sum(),meglio=(X[i,j]>1.e-10).sum(),peggio=(X[i,j]<-1.e-10).sum(),d_pp=perf(x[i])-perf(z[i]),migliore=months[ii[-1]],dmax=100*(np.exp(x[ii[-1]])-np.exp(z[ii[-1]])),d_senza1=perf(x[ii[:-1]])-perf(z[ii[:-1]]),d_senza3=perf(x[ii[:-3]])-perf(z[ii[:-3]])))
    save5(rows,'blocchi');save5(dates,'contributi')
def taglie():
    rows=[]
    e=area('TR');a=load(U/'TR_FULL_N.npz')
    for sc in ['n2','n1','c2','v2']:
        for k in MODELLI:
            o=a[sc+k+'o'];sel=o[o['qty']<0];v=-sel['qty']*sel['price']
            j=sel['id'].astype(int);d=sel['day'].astype(int)
            vol=e['vol'][d,j];med=e['med'][d,j];pos=np.isfinite(vol)&(vol>0)
            rows.append(dict(sc=sc,mod=k,vendite=len(sel),mediana=np.median(v),p90=np.quantile(v,.9),massimo=v.max(),entro2000=(v<=2000).sum(),entro5000=(v<=5000).sum(),senza_volume=(~pos).sum(),oltre_volume_noto=(-sel['qty'][pos]>vol[pos]).sum(),oltre_uno_pct=(-sel['qty']>np.floor(.01*np.minimum(vol,med))).sum()))
    save5(rows,'importi')
if __name__=='__main__':tc();meta();blocchi();taglie()
