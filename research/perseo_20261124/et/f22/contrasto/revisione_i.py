"""Verifica di I sul percorso proprio e su quello di P secondo INDICE.md.

I primi 9 campi dell'evento definiscono lo stato osservabile al selettore.
I confronti a parità di stato applicano entrambi i filtri alle stesse righe,
separatamente sul percorso P e su quello I. L'identità delle date da sola
non garantisce l'identità delle proposte. La prima scelta diversa deve
precedere ogni divergenza dei saldi e degli eseguiti. Le colonne con
suffisso 36 riguardano il periodo 2022–24. Gli altri conteggi riguardano
il percorso intero di 82 mesi oppure il riavvio breve, tenuto separato.
"""
import os,sys,csv
from pathlib import Path
from contextlib import ExitStack
from collections import defaultdict
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'revisione'))
from riesame import osserva,scarto,frazioni,controlla_scelte_p
from stallo import AREE,GRUPPI,SCENARI,distanza
assert __debug__

def incrocio(state,pred):
    p=frazioni(state,pred)[:,-1]
    # Regola I diretta. Si parte dal punteggio e si aggiungono soltanto i
    # requisiti obbligatori, senza usare il risultato di P per decidere.
    valid=state[:,3].astype(bool)
    stalled=state[:,1].astype(bool)
    calm=state[:,6].astype(bool)
    eligible=valid & (stalled|calm) & (state[:,2]==0) & np.isfinite(pred).all(axis=1)
    i=np.ones(len(p))
    for j in np.flatnonzero(eligible):
        scores={1.:0.}
        if pred[j,1]>0:scores[.5]=pred[j,5]
        if pred[j,0]>0:scores[0.]=pred[j,4]
        best=max(scores.values())
        i[j]=max(a for a,s in scores.items() if s>=best-1.e-12)
    np.testing.assert_array_equal(i,np.where(stalled|calm,p,1.))
    delta=i!=p
    assert np.all((state[delta,7]==1)&(~calm[delta])&(~stalled[delta])&(i[delta]==1.))
    return p,i

def analizza(e,age,raw,lag,sc,f,r,name):
    x,hints=osserva(e,raw[:,:9],age,lag,sc.startswith('s'))
    t=np.digitize(raw[:,0],e['mo'])-1
    pred=np.einsum('np,npy->ny',x,f['coef'][t])
    pred[f['count'][t,0]<12]=np.nan
    r['max_stato']=max(r['max_stato'],scarto(hints,np.c_[raw[:,10:16],raw[:,22:24]]))
    r['max_stima']=max(r['max_stima'],scarto(pred,raw[:,16:22]))
    p,i=incrocio(hints,pred)
    np.testing.assert_array_equal(raw[:,9],i if name=='I' else p)
    use=(raw[:,1]>=e['mo'][24])&(raw[:,1]<e['mo'][60])
    r['proposte_'+name]+=len(p)
    r['cambi_filtro_su_'+name]+=int((p!=i).sum())
    r['cambi_filtro_su_'+name+'_36']+=int(((p!=i)&use).sum())
    if name=='I':
        for suffix,mask in [('',np.ones(len(i),bool)),('_36',use)]:
            for tag,amount in [('fermo',0.),('meta',.5),('intero',1.)]:
                r[tag+suffix]+=int((mask&(i==amount)).sum())
    return p,i

def area(m):
    table={}
    with ExitStack() as stack:
        def get(src,item):return stack.enter_context(np.load(f'{src}/{m}_{item}.npz'))
        old=get('sim8','mercato')
        e={k:old[k] for k in ('op','pc','ok','med','mo','bm')}
        g=get('sim17r','nav')
        acts,nav,orders,rami=[get('sim22i',t) for t in ('azioni','nav','ordini','rami')]
        before,bnav,borders=[get('sim22',t) for t in ('azioni','nav','ordini')]
        assert len(acts.files)==128
        for group in GRUPPI:
            for lag in (1,2):
                age=distanza(g[f'lungo_{group}_c{lag}_g'])
                filename=f'{m}_{group}_c{lag}_fit.npz'
                with np.load(Path('sim22')/filename) as oldfit, np.load(Path('sim22i')/filename) as current:
                    f=dict(current)
                    for key in ('z','x','st','y','fees','rami','count','choice','coef','pred','test'):
                        np.testing.assert_array_equal(f[key],oldfit[key])
                    xx,st=osserva(e,f['z'],age,lag,False)
                    scarto(xx,f['x']);scarto(st,f['st'])
                    p,i=incrocio(st,f['pred'])
                    np.testing.assert_array_equal(i,f['azioni'][:,0])
                    np.testing.assert_array_equal(p,oldfit['azioni'][:,-1])
                for sc in [v for v in SCENARI if int(v[-1])==lag]:
                    for start in (['lungo','breve'] if group=='FULL' else ['lungo']):
                        tag=(m,sc,'catalogo' if group=='FULL' else 'metà',start)
                        r=table.setdefault(tag,defaultdict(int))
                        for fld in ['interni','diversi_interni','saldi_rami','max_spesa_ramo']:r[fld]+=0
                        if start=='lungo' and sc.startswith('c'):
                            r['interni']+=len(i)
                            r['diversi_interni']+=int((i!=p).sum())
                        key=f'{start}_{group}_{sc}_P'
                        u,v=acts[key],before[key]
                        r['conti']+=1
                        p_i,i_i=analizza(e,age,u,lag,sc,f,r,'I')
                        p_p,i_p=analizza(e,age,v,lag,sc,f,r,'P')
                        same,j,k=np.intersect1d(u[:,1],v[:,1],return_indices=True)
                        equal=(u[j,:9]==v[k,:9]).all(axis=1)
                        assert np.array_equal(p_i[j[equal]],p_p[k[equal]])
                        assert np.array_equal(i_i[j[equal]],i_p[k[equal]])
                        r['aste_comuni']+=len(same)
                        r['stati_uguali']+=int(equal.sum())
                        r['aste_comuni_stati_diversi']+=int((~equal).sum())
                        r['azioni_diverse_stesso_stato']+=int((equal&(i_i[j]!=p_p[k])).sum())
                        r['azioni_diverse_stati_diversi']+=int((~equal&(i_i[j]!=p_p[k])).sum())
                        det=np.flatnonzero(i_i!=p_i)
                        detp=np.flatnonzero(i_p!=p_p)
                        assert bool(len(det))==bool(len(detp))
                        if len(det):
                            assert det[0]==detp[0]
                            upto=det[0]+1
                            cut=int(u[det[0],1])
                        else:
                            assert len(u)==len(v)
                            upto=len(u);cut=e['mo'][-1]
                        r['conti_con_filtro_diverso']+=int(bool(len(det)))
                        np.testing.assert_array_equal(u[:upto,:9],v[:upto,:9])
                        end=cut+1-(e['mo'][48] if start=='breve' else 0)
                        np.testing.assert_array_equal(nav[key][:end],bnav[key][:end])
                        a,b=orders[key],borders[key]
                        np.testing.assert_array_equal(a[a['day']<cut],b[b['day']<cut])
                        if start=='lungo' and group=='FULL':
                            result=controlla_scelte_p(u,rami[key],rami[key+'_spesa'],nav[key],a)
                            r['saldi_rami']+=result['P_saldi_comuni']
                            r['max_spesa_ramo']=max(r['max_spesa_ramo'],result['scarto_spesa_P'])
    return [dict(area=m,scenario=sc,gruppo=gr,periodo=per,**r) for (m,sc,gr,per),r in table.items()]

def run(before=lambda m:None):
    results=[]
    for m in AREE:
        before(m)
        batch=area(m)
        print(m,batch[0],flush=True)
        results.extend(batch)
    assert sum(r['conti'] for r in results)==384
    with Path(__file__).with_name('scelte_i.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=results[0].keys(),lineterminator='\n')
        out.writeheader();out.writerows(results)
if __name__=='__main__':run()
