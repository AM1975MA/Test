"""Esame esplorativo della fedeltà a parità di date per le famiglie G1."""
from base import *
def controls(m,g,e,f,raw,div):
    d=read(m,g); v=dict(np.load(Q/f'{m}_{g}_G1.npz'));a=links(m,g)
    h=v['h'];u=v['u'];c=v['dest'];N=d['X'][u,c,32]
    def pick(i,j,t):
        ix=a['ids'][i,a['labels'][i]==j];r=raw[t-65:t-5,ix]
        r=r-r.mean(0);other=(r.sum(1,keepdims=True)-r)/(len(ix)-1)
        sd=r.std(0);den=sd*other.std(0)
        rho=(r*other).mean(0)/np.maximum(den,1.e-16)
        return ix[[sd.argmin(),abs(sd-np.median(sd)).argmin(),rho.argmax()]]
    picks=np.array([pick(i,j,t) for i,j,t in zip(u,c,h)])
    names=['L','C','D','min_vol','med_vol','correlazione']
    js=np.column_stack([v[k+'_b'] for k in names[:3]]+[picks])
    op=e['op'];ok=e['ok'];y=d['Y'];rows=[]
    for lag in (1,2):
        t=h[:,None]+lag;end=t+5
        avail=ok[t,js]&ok[end,js]
        err=np.abs((op[end,js]+div[end,js]-div[t,js])/op[t,js]-1-y[u,c,lag-1,None])*1e4*N[:,None]/(N[:,None]-1)
        use=v['D_want']&avail.all(1)
        er=err[use]
        diff=er-er[:,1,None]
        l,r,p=simband(diff) if g=='FULL' else (np.full(6,np.nan),)*3
        for j,k in enumerate(names):
            rows.append(dict(area=m,gruppo=g,lag=lag,n=use.sum(),linea=k,mae=er[:,j].mean(),mediana=np.median(er[:,j]),
                  delta_C=diff[:,j].mean(),inf=l[j],sup=r[j],p=(p[j] if j!=1 else np.nan)))
    return rows
if __name__=='__main__':
    rows=[]
    for m in ['TR','USA','EU']:
        e,f,t=data(m);raw,turn=panel(e);div=e['div'].cumsum(0)
        for g in groups:rows.extend(controls(m,g,e,f,raw,div))
    save(rows,'semplici')
    tab=pd.DataFrame(rows)
    full=tab.query('gruppo=="FULL"').copy()
    a=tab.query('gruppo!="FULL"').groupby(['area','lag','linea']).delta_C.agg(lambda x:(x>0).sum()).reset_index().rename(columns={'delta_C':'C_migliore'})
    save(full.merge(a,on=['area','lag','linea']),'riferimenti')
