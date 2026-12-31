"""Stessa decisione W, cambiano solo le ipotesi di esecuzione."""
from esegui import *
def run():
    f,checker=build();rows=[];tests=[];qa=[];details=[];evts=[]
    for m in ['TR','USA','EU']:
        e=area(m);market(e);mo=e['mo']
        fast,inp,audit,ids,w,q,h,end=f(e,'FULL');a=load(file(e,'FULL','liq'));z=load(file(e,'FULL','exec'))
        b=getclosurevars(audit).nonlocals;new=a['alternative'];inp[-6]=np.ascontiguousarray(new,'i')
        data={};metrics={};info={}
        for tok,c in conditions(True).items():
            if tok[0]!='A':continue
            S[tok]=c[:4];y,o,_=fast(tok)
            v=checker(e,tok,0,new,w,q,b['br'],b['cp'],b['dist'],y,o)
            lag,frac,bp,slip,_=c
            sc=('c' if frac==.1 else 's')+str(lag)
            if S[sc]==c[:4]:verify(y,o,a[sc+'W'],a[sc+'Wo'])
            del S[tok]
            info[tok]=y;info[tok+'o']=o
            qa.append(dict(area=m,caso=tok,**{i:v[i] for i in ['saldi','ordini','cassa_min','margine_min','errore_max']}))
            r=monthly(y,mo);ref=monthly(z[tok],mo)
            for k,mask in periods().items():
                gap=r[mask]-ref[mask]
                metrics[(lag,frac,bp,slip,k)]=100*gap.sum()
                rows.append(dict(area=m,lag=lag,volume=frac,pb=bp,stop=slip,periodo=k,Z=perf(ref[mask]),W=perf(r[mask]),vantaggio_log=100*gap.sum(),
                                    senza3_log=100*np.sort(gap)[:-3].sum()))
        np.savez(P/(m+'_incrocio.npz'),**info)
        for (lag,frac,bp,slip,k),val in metrics.items():
            if frac!=.01:continue
            ctrl=metrics[lag,.1,bp,slip,k]
            tests.append(dict(area=m,lag=lag,pb=bp,stop=slip,periodo=k,effetto_1=val,effetto_10=ctrl,differenza=val-ctrl))
        for g in G:
            a=load(file(e,g,'liq'));ev=a['eventi'];swap=ev[ev[:,6]>=0];err=[]
            for row in swap:
                t,j,d=map(int,row[[0,1,6]])
                r=e['r'][t+1:t+22,[j,d]]
                if len(r)!=21 or not np.isfinite(r).all():continue
                err.append([np.sqrt(np.mean((r[:,0]-r[:,1])**2)),np.sum(r[:,1]-r[:,0]),row[9]])
            errors=np.array(err).reshape(-1,3)
            details.append(dict(area=m,gruppo=g,ingressi=len(ev),stretti=ev[:,4].sum(),cambi=len(swap),stessa_famiglia=swap[:,10].sum(),
                    osservati=len(err),rmse_prima_pb=np.median(errors[:,2])*10000 if len(err) else np.nan,
                    rmse_dopo_pb=np.median(errors[:,0])*10000 if len(err) else np.nan,
                    scarto_ass_mediano21_pb=np.median(abs(errors[:,1]))*10000 if len(err) else np.nan))
        print(m,flush=True)
    write(rows,'fattoriale');write(tests,'capienza');write(qa,'controlli_W');write(details,'copertura')
if __name__=='__main__':run()
