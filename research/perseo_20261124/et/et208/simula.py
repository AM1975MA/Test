from conto.motore import run,simulate,targets,dates,mo,test,names,n
import pandas as pd,numpy as np
from pathlib import Path
from multiprocessing import get_context
R=Path('et208')
P=dict(np.load(R/'piani.npz'));H=dict(np.load(R/'f7/coppie.npz'))
np.testing.assert_array_equal(P['rep'],test);np.testing.assert_array_equal(test,H['r'])
fold=pd.read_csv(R/'fold.csv');o=fold.query('scelta>=0').index[0];assert o==26
def cagr(nav,i=0,j=-1):
    return ((nav[j]/nav[i])**(365.2425/(dates[j]-dates[i]).days)-1)*100
def dd(nav):return 100*(1-nav/np.maximum.accumulate(nav)).max()
def variants(i):
    idx=test[i]
    for k in P:
        if k in ['rep','beta']:continue
        z=P[k];z=z[z[:,0]==idx]
        yield k,z[:,1],z[:,2:4],dict(confirm=z[:,4].astype(bool)),'P'
        if k=='NE1':
            yield 'NE1_A',z[:,1],z[:,2:4],dict(confirm=z[:,4].astype(bool)),'A'
            yield 'NE1_C',z[:,1],z[:,2:4],dict(confirm=z[:,4].astype(bool)),'C'
            yield 'NE1_nofam',z[:,1],z[:,2:4],dict(confirm=np.zeros(len(z),bool)),'P'
    for k in ['A','C']:
        j=H[k+'_ix']
        for pre in ['pre','post']:
            mask=H[k+'_mensile']
            for sub in ([False,True] if k=='C' else [False]):
                u=mask if sub else np.ones(len(j),bool)
                key=k+('M' if sub else '')+('_noF7' if pre=='pre' else '')
                z=H[k+'_'+pre][i,u];info=dict(info=H[k+'_'+pre+'_info'][i,u])
                yield key,j[u],z,info,k
                if not sub and pre=='post':yield k+'_P',j[u],z,info,'P'
def worker(i):
    metrics=[];rows=[];orders=[];equity={}
    for key,j,z,kwargs,ramo in variants(i):
        sign=targets(j,z,**kwargs)
        for model in ['U-A','UNICA']:
            for sc in (['base','costi','ritardo','insieme','stress'] if key in ['NE1','NL0','ML0','A','C','ME1','NE0','NL1'] else ['base']):
                rec,nav,f=simulate(j,*sign,model,sc,ramo)
                info=dict(paniere=test[i],variante=key,modello=model,scenario=sc)
                navm=nav[mo];ext=mo[o]
                rec.update(info,piani=len(j),esterno=cagr(nav,ext),dd_esterno=dd(nav[ext:]),pre26=cagr(nav,ext,mo[72]),anno26=100*(nav[-1]/nav[mo[72]]-1),dal23=cagr(nav,mo[36]))
                metrics.append(rec)
                if sc=='base' or i==90:
                    rows.append([test[i],key,model,sc,*np.diff(np.log(navm))])
                if i==90:
                    equity[key+'_'+model+'_'+sc]=nav.copy()
                    if sc=='base':
                        t=pd.DataFrame(f);t['data']=dates[f['day']];t['isin']=names[f['id']];t['variante']=key;t['modello']=model;orders.append(t)
    return metrics,rows,orders,equity
if __name__=='__main__':
    with get_context('fork').Pool(3) as pool:a=list(pool.imap(worker,range(91)))
    w=pd.DataFrame(sum([x[0] for x in a],[]));w.to_csv(R/'conti.csv',index=False)
    pd.DataFrame(sum([x[1] for x in a],[]),columns=['paniere','variante','modello','scenario']+list(dates[mo[:-1]].strftime('%Y-%m'))).to_csv(R/'mesi_log.csv.gz',index=False)
    pd.concat(a[-1][2]).to_csv(R/'ordini.csv.gz',index=False);np.savez_compressed(R/'patrimonio.npz',**a[-1][3])
    print(w.query('paniere==0 and scenario=="base" and modello=="U-A"')[['variante','piani','cagr','calo','esterno','dd_esterno','pre26','anno26','volume_zero']].round(2).to_string(index=False))
