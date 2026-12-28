"""Diagnosi descrittiva aggiuntiva. Elimina la sovrapposizione a 10 sedute per ETF e condizione."""
from confronto import *
def sintesi(m):
    _,ap=prev.loadmarket(m);rows=[]
    for g in gruppi:
        with np.load(q/f'run_{g}_{m}.npz') as u:
            end=u['mo'][-1];ids=u['ids'];w=u['pesi'][1];high=u['danger']
        with np.load(q/f'stime_{g}_{m}.npz') as a:
            ix=a['ix'];mix=a['mix'];f=a['f']
        vi=(ix[:,None]+10<=end)&(w[ix]>0)&np.isfinite(mix)
        for label,flag in [('tutte',vi),('scudo',high),('riduci',high&(mix<np.log(1.0035))),('alto',f[:,:,0]>=.25),('basso',f[:,:,0]<.10)]:
            last={};collect=[]
            for j,l in zip(*np.nonzero(flag&vi)):
                t=ix[j];k=ids[t,l]
                if t<last.get(k,-1):continue
                last[k]=t+10
                v=ap[t:t+11,k]
                if not (np.isfinite(v).all() and (v>0).all()):continue
                r=100*(v[1:]/v[0]-1)
                collect.append([min(r[:5])<=-4, max(0,-min(r)), r[-1],t])
            e=np.array(collect).reshape(-1,4)
            rows.append([m,g,label,len(e),len(set(e[:,3])),e[:,0].sum(),100*e[:,0].mean(),e[:,1].mean(),(e[:,2]>0).sum(),e[:,2].mean(),np.median(e[:,2]) if len(e) else np.nan,np.sort(e[:,2])[:-1].mean()])
    return rows
if __name__=='__main__':
    a=pd.DataFrame(sum([sintesi(m) for m in aree],[]),columns='area gruppo fascia casi date eventi perdita_pct calo_reale rialzi media10 mediana10 senza_migliore'.split())
    save('distanziati',a)
