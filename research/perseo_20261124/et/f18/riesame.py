"""Prima sostituzione a quota attiva positiva per mese. Solo diagnostica a posizioni costanti."""
from pathlib import Path
import numpy as np,pandas as pd
from criteri import G
assert __debug__
out=Path('f18/risultati');rows=[];res=[];reg=[]
def save(a,tag):pd.DataFrame(a).to_csv(out/(tag+'.csv'),index=False,float_format='%.10g')
def fasi(t,strong):
    return {'ord22':(t>=24)&(t<47)&~strong,'ord44':(t<47)&~strong,'dal24ord':(t>=48)&~strong,'forti':strong,'tutti':t>=0}
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        mo,op,div,ok,bm,days=[e[t] for t in ('mo','op','div','ok','bm','days')]
    with np.load(f'sim3/{m}_nav.npz') as H,np.load(f'sim13r/{m}_piani.npz') as z,np.load(f'sim18/{m}_piani.npz') as p:
        for g in G:
            h=H[f'lungo_{g}_c1_H'][mo]
            strong=h[1:]/h[:-1]>=1.1;t=np.arange(82)
            ctrl=z[g+'_Z_ids'][:,1];att=z[g+'_Z_q'][:,0]>0
            f=dict(np.load(f'sim18/{m}_{g}_fit.npz'))
            pick=f['scelta'];a=f['ic'][t,pick];b=f['qualita'][t,pick]
            for tag,mask in fasi(t,strong).items():
                use=mask&np.isfinite(a+b);n=use.sum()
                if n:reg.append(dict(area=m,gruppo=g,periodo=tag,n=n,IC=a[use].mean(),qualita=b[use].mean(),fiducia=f['fiducia'][use].mean(),breve=pick[use].mean()))
            for k in 'BMS':
                x=p[g+'_'+k+'_ids'][:,1];changed=(x!=ctrl)&att
                local=[]
                for j,u in enumerate(mo[:-1]):
                    end=mo[j+1]
                    cand=np.flatnonzero(changed[u:end])
                    if not len(cand):continue
                    v=u+cand[0];open_=v+1
                    old,new=ctrl[v],x[v];ix=np.array([old,new,int(bm)])
                    elig=f['ids'][slice(*f['ends'][j:j+2])]
                    assert new in elig and old!=new and min(ix)>=0 and max(ix)<op.shape[1]
                    good=ok[open_,ix]&ok[end,ix]&(open_<end)
                    r=np.where(good,100*((op[end,ix]+div[open_+1:end+1,ix].sum(0))/op[open_,ix]-1),np.nan)
                    local.append(dict(area=m,gruppo=g,regola=k,t=j,mese=str(days[u])[:7],forte=int(strong[j]),fuori=int(old not in elig),
                       proposte=len(cand),secondo=r[0],nuovo=r[1],indice=r[2],d_vs_secondo=r[1]-r[0],d_vs_indice=r[1]-r[2]))
                if not local:continue
                if g=='FULL':rows.extend(local)
                d=pd.DataFrame(local)
                for tag,mask in fasi(d.t,d.forte.astype(bool)).items():
                    v=d[mask];vv=v.dropna(subset=['secondo','nuovo','indice'])
                    res.append(dict(area=m,gruppo=g,regola=k,periodo=tag,n=len(v),fuori=v.fuori.sum(),validi=len(vv),
                       meglio_secondo=(vv.d_vs_secondo>0).sum(),meglio_indice=(vv.d_vs_indice>0).sum(),
                       **{q:vv[q].mean() for q in ['secondo','nuovo','indice','d_vs_secondo','d_vs_indice']}))
    print(m,flush=True)
save(rows,'sostituzioni')
for d,tag in [(pd.DataFrame(res),'contro_secondo'),(pd.DataFrame(reg),'periodi')]:
    save(d[d.gruppo=='FULL'],tag)
    ix=['area','periodo']+(['regola'] if 'regola' in d.columns else [])
    g=d[d.gruppo!='FULL'].groupby(ix)
    avg=g.mean(numeric_only=True)
    avg['gruppi']=g.size()
    if 'regola' in ix:
        avg['valutabili']=g.d_vs_secondo.count()
        avg['positivi']=g.d_vs_secondo.apply(lambda s:(s>0).sum())
    save(avg.reset_index(),tag+'_panieri')
print(pd.DataFrame(res).query("area=='TR' and gruppo=='FULL'").round(3).to_string(index=False))
