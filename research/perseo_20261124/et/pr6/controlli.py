from confronta import *
def tc(a):
    rows=[]
    for field in ['FULL','MEAN']:
        for d in [2,1,0]:
            for k in NOMI:
                tag='n'+str(d)+k
                y=a[field+tag];r=np.diff(y)/y[:-1]
                p=PRV/'tc'/(field[0]+tag+'.json');z=PRV/'tc'/(field[0]+tag+'_out.json')
                req=json.loads(p.read_bytes());rep=json.loads(z.read_bytes());assert not rep['isError']
                assert req==dict(returns=r.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
                b=json.loads(rep['content'][0]['text'])
                est=dict(n=len(r),annualized_return=(y[-1]/y[0])**(252/len(r))-1,annualized_volatility=np.std(r,ddof=1)*np.sqrt(252),max_drawdown=np.min(y/np.maximum.accumulate(y))-1,sharpe_annualized_naive=r.mean()/r.std(ddof=1)*np.sqrt(252))
                err=max(abs(b[t]-v) for t,v in est.items());assert err<1e-9
                rows.append(dict(curva=field,ritardo=d,modello=k,release=b['_method']['release'],**est,errore=err,richiesta=hashlib.sha256(p.read_bytes()).hexdigest(),risposta=hashlib.sha256(z.read_bytes()).hexdigest()))
    csv(rows,'tc')
def bands(a):
    rng=np.random.default_rng(20270102)
    ix=((rng.integers(82,size=(4999,14,1))+np.arange(6))%82).reshape(4999,-1)[:,:82]
    # Per le metà ricampionare gli stessi mesi per tutti e poi fare la media dei 30 saldi.
    out=[]
    for field,sets in [('FULL',['FULL']),('MEDIA30',G[1:])]:
        z=[];sim=[]
        for d in [2,1,0]:
            x=np.array([[a[g+'n'+str(d)+k+'m'] for g in sets] for k in NOMI])
            obs=np.log(np.exp(x.sum(2)).mean(1));z.append(obs[1]-obs[0])
            draws=np.stack([np.log(np.mean(np.exp(mat[:,ix].sum(2)),axis=0)) for mat in x]);sim.append(draws[1]-draws[0])
        z=np.array(z);sim=np.array(sim).T;se=sim.std(0,ddof=1)
        q=np.quantile(np.max(abs((sim-z)/se),axis=1),.95)
        for j,d in enumerate([2,1,0]):
            out.append(dict(paniere=field,ritardo=d,delta_perc=100*np.expm1(z[j]),basso=100*np.expm1(z[j]-q*se[j]),alto=100*np.expm1(z[j]+q*se[j]),quantile=q))
    csv(out,'bande')
def omission(a):
    lib.init();e=area('TR');mo=e['mo']
    fk,t,ev,q,B=lib.PRE(e,'FULL',lib.F[1]);out=[];det=[];ar={}
    pick=ev['h'][e['days'][ev['h']]==np.datetime64('2022-04-04')].item()
    assert t['RQ'][ev['h']==pick].item()
    for d in [2,1,0]:
        s='n'+str(d);z=a['FULL'+s+'G6B'];v=a['FULL'+s+'RQK']
        y,o,c,err=fk(s,t['RQ'],py=True)
        verify(y,o,v,a['FULL'+s+'RQKo'])
        for i in np.flatnonzero(t['RQ']):
            skip=t['RQ'].copy();skip[i]=False
            yy,oo,*_=fk(s,skip,py=True)
            h=ev['h'][i]
            verify(yy[:h+d+1],oo[oo['day']<h+d],v[:h+d+1],o[o['day']<h+d])
            ar[s+str(i)]=yy;ar[s+str(i)+'o']=oo
            r=dict(ritardo=d,piano=e['days'][h],esecuzione_prevista=e['days'][h+d],attuato=int(c[h:ev['end'][i],2:].any()),G6B=z[-1],RQK=v[-1],margine_senza=yy[-1]-z[-1],euro=v[-1]-yy[-1],quota_delta=100*(v[-1]-yy[-1])/(v[-1]-z[-1]),**metrics(yy,mo))
            det.append(r)
            if h==pick:out.append(r)
    np.savez_compressed(PRV/'effetti.npz',**ar)
    csv(out,'aprile');csv(det,'omissioni',True)
def timing(a):
    # Le chiusure della vigilia servono a dimensionare. Confronto diagnostico senza sostituire i prezzi esistenti.
    e=area('TR');out=[]
    with np.load('tmp8/data/conto_TR/barre.npz') as z:
        close=z['raw'][:,:,3]
    for g in G:
        for k in NOMI:
            s=g+'n0'+k;o=a[s+'o'];t=o['day'].astype(int);j=o['id'].astype(int)
            assert t.min()>0
            prev=close[t-1,j]
            ok=np.isfinite(prev)&(prev>0)
            match=np.isclose(prev,e['pc'][t,j],rtol=1.e-6,atol=1.e-7)&ok
            out.append(dict(gruppo=g,modello=k,movimenti=len(o),chiusura_precedente=match.sum(),mancante=(~ok).sum(),diversa=(~match&ok).sum(),prezzo_apertura_osservato=e['ok'][t,j].sum()))
    csv(out,'prezzi')
if __name__=='__main__':
    a=load(PRV/'calcolo.npz');tc(a);bands(a);omission(a);timing(a)
