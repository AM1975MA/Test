"""Soglia di maggioranza e controllo di riduzione proporzionale con identico budget attivo."""
from incroci import *
def richieste(tag,y):
    (PV/'tc'/(tag+'.json')).write_text(json.dumps(dict(returns=(np.diff(y)/y[:-1]).tolist(),benchmark_sharpe=0,mar=0,periods_per_year=252)))
def valuta(Y,lab,zona,d,ix):
    # Le colonne del confronto sono la stessa metà con la stessa regola temporale.
    A=np.stack(Y[0]);B=np.stack(Y[1])
    a=np.diff(np.log(A[:,ix['mo']]),axis=1);b=np.diff(np.log(B[:,ix['mo']]),axis=1)
    assert a.shape[1]==82
    def val(o):return np.exp(o.sum(-1)).mean(-1)
    ref=A[:,-1];new=B[:,-1];rng=ix['rng']
    v=[]
    for start in range(0,len(rng),100):
        p=rng[start:start+100]
        v.extend(100*(val(b.T[p].transpose(0,2,1))/val(a.T[p].transpose(0,2,1))-1))
    row=dict(paniere=zona,ritardo=d,prova=lab,prima=ref.mean(),saldo=new.mean(),scarto=(new-ref).mean(),vince=(new>ref+1e-7).sum(),n=len(new),pct=100*(new.mean()/ref.mean()-1),p025=np.quantile(v,.025),p975=np.quantile(v,.975))
    for label,mask in zip(['22','47','13'],[M22,M47,M13]):
        x=100*np.expm1(a[:,mask].sum(1));y=100*np.expm1(b[:,mask].sum(1))
        row['r'+label]=y.mean();row['d'+label]=(y-x).mean();row['vince'+label]=(y>x+1e-8).sum()
    return row,np.array(v)
def main():
    lib.init();e=area('TR');mo=e['mo']
    u,A,j,w,q,av,same,bw=leggi()
    old=np.load('priv6/calcolo.npz')
    out={};rows=[];ex=[];sint=[];meas=[];sim=[]
    # Voto per ISIN, contare solo metà ammesse. Escludere la propria metà quando è il conto in esame.
    voters=np.zeros((len(w[0]),len(u)+2),int)
    for k in range(1,len(G)):
        for a in range(2):
            voters[np.arange(len(voters)),j[k,:,a]]+=(w[k,:,a]>0)
    assert voters.max()<=15
    for h,g in enumerate(G):
        fn,t,_,_,Q=lib.PRE(e,g,lib.F[0])
        score=voters[np.arange(len(voters))[:,None],j[h]]-int(h>0)
        if h==0:np.testing.assert_array_equal(score[w[0]>0],same.sum(0)[w[0]>0])
        poor=2*score<(15-int(h>0))
        ws=w[h]*np.where(poor,.5,1.)
        s=w[h].sum(1)
        wc=w[h]*np.divide(ws.sum(1),s,where=s>0,out=np.zeros_like(s))[:,None]
        np.testing.assert_allclose(ws.sum(1),wc.sum(1),atol=1.e-12)
        for label,ww in [('voto',ws),('pari',wc)]:
            for d in [2,1,0]:
                py=h in (0,1,2,29,30)
                y,o,c,err=execute(fn,t['Z'],Q,j[h],ww,'n'+str(d),py)
                if h:assert (A[h-1,o['id']]|(o['id']==int(e['bm']))).all()
                name=g+'_'+label+str(d);out[name]=y;out[name+'o']=o
                count=((ww!=w[h])&(bw[h]>0)).any(1)[:-d-1].sum()
                rows.append(dict(gruppo=g,ritardo=d,prova=label,**metrics(y,mo),**trace(e,y,o),errore=err,python=int(py),sedute=count))
    save(rows,'voti',True);np.savez_compressed(PV/'voti.npz',**out)
    rng=np.random.default_rng(20270102)
    ix=dict(mo=mo,rng=((rng.integers(82,size=(4999,14,1))+np.arange(6))%82).reshape(4999,-1)[:,:82])
    data=pd.DataFrame(rows)
    for zona,gs in [('TR',G[:1]),('media30',G[1:])]:
        for d in [2,1,0]:
            base=[old[g+'n'+str(d)+'G6B'] for g in gs]
            for label in ['voto','pari']:
                nav=[out[g+'_'+label+str(d)] for g in gs]
                src=data[(data.ritardo==d)&(data.prova==label)&(data.gruppo.isin(gs))]
                r,v=valuta((base,nav),label,zona,d,ix)
                r.update(src[['sedute','vol','calo','spese','ordini','cassa']].mean().to_dict(),errore=src.errore.max(),controlli_python=src.python.sum(),duplicato=int(all(np.array_equal(out[g+'_voto'+str(d)],out[g+'_pari'+str(d)]) for g in gs)))
                sint.append(r);sim.append(v)
                if d==2:richieste(zona+label,np.mean(nav,axis=0))
    stat=pd.DataFrame(sint);V=np.array(sim)
    se=np.std(V,axis=1,ddof=1);q95=np.quantile(np.max(np.abs((V-stat.pct.to_numpy()[:,None])/np.maximum(se[:,None],1e-12)),axis=0),.95)
    stat['basso']=stat.pct-q95*se;stat['alto']=stat.pct+q95*se
    save(stat,'conferma')
if __name__=='__main__':main()
