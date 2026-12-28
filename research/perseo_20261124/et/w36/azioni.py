"""Audit dopo la generazione delle decisioni. Gli esiti non rientrano nella stima."""
import inspect
import stima as st
from stima import *
def check(job):
    g,m=job
    with np.load(prev.q/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
    end=z['mo'][-1]
    bankm=bank[m];L,ap,pc,med=bankm
    # Verifica di tutte le alternative, anche per i titoli non in portafoglio.
    trail=[]
    def audit(t,k,ridge,nnet,valid,alt,week):
        if t+5>end or not week:return
        open0=ap[t,k];r2=ap[t+2,k]/open0-1;r5=ap[t+5,k]/open0-1
        actual=np.stack([-.5*r5-.0015-2/4750,-r5-fee,-.5*(r5-r2)-.0015-2/4750,-r2-fee],1)
        good=valid&np.isfinite(actual).all(1)&(open0>0)
        if not good.any():return
        for model,y in enumerate([ridge,nnet,(ridge+nnet)*.5]):
            for h in range(5):
                if h==4:
                    if alt<0:continue
                    a=np.flatnonzero(k==alt)[0]
                    if not good[a]:continue
                    real=r5[a]-r5-2*fee;pred=y[a,1]-y[:,1]-2*fee
                    mask=good&(k!=alt)
                else:
                    real=actual[:,h];pred=y[:,h+12];mask=good
                chosen=mask&(pred>0)
                trail.append([t,model,h,mask.sum(),chosen.sum(),real[mask].mean(),np.where(chosen[mask],real[mask],0.).mean(),
                           real[chosen].sum(),(real[chosen]>0).sum(),np.mean((pred[mask]-real[mask])**2),np.mean(real[mask]**2)])
    mark='            if weeks[t]:pending.append'
    txt=inspect.getsource(st.fit)
    assert txt.count(mark)==1
    env=dict(st.__dict__,audit=audit)
    exec(txt.replace(mark,'                audit(t,k,r[tr.pick[0]].copy(),r[4+tr.pick[1]].copy(),ok.copy(),results["alt"][i],weeks[t])\n'+mark),env)
    a=env['fit'](z,bankm,end)
    with np.load(Q/f'fit_{g}_{m}.npz') as ar:
        for key,x in a.items():np.testing.assert_equal(x,ar[key])
    u=pd.DataFrame(trail,columns='seduta modello azione validi scelti passivo attivo somma utili mse mse0'.split())
    u.to_csv(Q/f'azioni_{g}_{m}.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    rows=[]
    for (model,h),v in u.groupby(['modello','azione']):
        rows.append([m,g,['Ridge','Rete','Media'][model],['META','USCITA','ATTESA','RIENTRO','CAMBIO'][h],len(v),v.validi.sum(),v.scelti.sum(),v.utili.sum(),
            100*v.passivo.mean(),100*v.attivo.mean(),100*v.somma.sum()/max(1,v.scelti.sum()),100*(1-v.mse.mean()/v.mse0.mean())])
    print(g,m,len(u),flush=True)
    return rows
if __name__=='__main__':
    bank={m:mercato(m) for m in aree}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        rows=sum(pool.map(check,[(g,m) for g in gruppi for m in aree],chunksize=1),[])
    salva('azioni',rows,'area gruppo modello azione settimane casi accettate utili sempre_pp solo_se_positivo_pp media_accettate_pp miglioramento_mse_pct'.split())
