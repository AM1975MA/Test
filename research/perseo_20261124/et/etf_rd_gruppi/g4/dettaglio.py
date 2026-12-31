"""Misura l'esposizione effettiva nella proposta che incide di più su TR s1."""
from attribuzione import *
a=load(path('TR','FULL'));r=load(U/'caso.npz');e=area('TR')
ix=int(a['top'][2,0]);v=a['ev'][ix];h,j,d=map(int,v[[0,1,6]])
end=np.flatnonzero((a['label']==ix).any(1))[-1]+1
stats=[];det=[]
for sc in S:
    lag=S[sc][0];t=h+lag
    for tag,x,y,o in [('senza',j,r[sc+'ridotto'],r[sc+'ordini']),('con',d,a[sc+'W'],a[sc+'Wo'])]:
        inv=inventory(e,y,o);pos=inv['lots'][:,np.where(inv['names']==x)[0][0]]
        ran=slice(t,end+lag)
        ratio=100*pos[t+1:end+lag+1]*e['op'][ran,x]/y[ran]
        ret=100*((e['op'][end+lag,x]+e['div'][t+1:end+lag+1,x].sum())/e['op'][t,x]-1)
        stats.append(dict(area='TR',scenario=sc,stato=tag,esposizione_iniziale=ratio[0],media=ratio.mean(),finale=ratio[-1],rendimento_strumento=ret))
        for b,f in enumerate(ratio):
            det.append(dict(scenario=sc,stato=tag,data=str(e['days'][t+b])[:10],esposizione=f,indice=100*e['op'][t+b,x]/e['op'][t,x]))
save(stats,'esempio')
pd.DataFrame(det).to_csv(U/'profilo.csv',index=False)
