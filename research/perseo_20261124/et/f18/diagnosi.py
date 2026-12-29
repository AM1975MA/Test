"""Esiti delle graduatorie e delle otto sedute successive. Il file non alimenta il simulatore."""
from pathlib import Path
import numpy as np,pandas as pd
from criteri import G,S
assert __debug__
dest=Path("f18/risultati")
def salva(z,f):pd.DataFrame(z).to_csv(dest/(f+'.csv'),index=False,float_format='%.10g')
def media(x):
    x=np.array(x)
    return np.nanmean(x) if np.isfinite(x).any() else np.nan
def griglie(m,g,mask,mo,days):
    f=dict(np.load(f'sim18/{m}_{g}_fit.npz'))
    for t,b in enumerate(mo[:-1]):
        k=f['scelta'][t]
        a,z=f['ends'][t:t+2];y=f['y'][a:z]*100;score=f['scores'][a:z]
        r=y[np.isfinite(y)]
        def v(j):
            return y[np.argmax(score[:,j])] if f['top'][t,j]>=0 else np.nan
        p50,p90=np.percentile(r,[50,90]) if len(r) else [np.nan]*2
        q=f['qualita'][t,k];ic=f['ic'][t,k];pick=v(k)
        bm=f['benchmark'][t]*100
        yield dict(area=m,gruppo=g,t=t,mese=str(days[b])[:7],forte=int(mask[t]),ammessi=len(y),validi=len(r),
            mancanti=len(y)-len(r),positivi=100*np.mean(r>0) if len(r) else np.nan,mediana=p50,p90=p90,indice=bm,
            pronto=int(f['nval'][t]>=6),fiducia=f['fiducia'][t],breve=k,calo=f['calo'][t],ic=ic,qualita=q,
            icL=f['ic'][t,0],icB=f['ic'][t,1],qL=f['qualita'][t,0],qB=f['qualita'][t,1],
            topL=v(0),topB=v(1),topM=pick,extra=pick-bm,batte=float(pick>bm) if np.isfinite(pick+bm) else np.nan)
def estendi(m,op,days):
    with np.load(f'tmp8/data/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=np.where(raw['dates']==days[-1])[0][0];o=raw['open'][k:]
        date=raw['dates'][k:]
    assert len(date)==9 and str(date[-1])[:10]=='2026-11-12'
    for f,nomi in [('sim13r','Z'),('sim17r','g'),('sim18','P')]:
        with np.load(f'{f}/{m}_nav.npz') as nav,np.load(f'{f}/{m}_ordini.npz') as ordini:
            for g in G:
                for s in S:
                    kk=f'lungo_{g}_{s}_{nomi}';q=ordini[kk];v=nav[kk][-1]
                    w=np.bincount(q['id'].astype(int),q['qty'],minlength=o.shape[1])
                    assert w.min()>=0 and len(w)==o.shape[1]
                    use=w>0;reale=np.isfinite(o[:,use])&(o[:,use]>0)
                    align=np.allclose(op[-1,use],o[0,use],atol=1e-7,rtol=0)
                    val=np.nan
                    if align and reale.all():
                        val=100*((o[-1,use]-o[0,use])@w[use])/v
                    yield dict(area=m,gruppo=g,scenario=s,regola=nomi,allineamento=int(align),
                        mancanti=int((~reale).sum()),rendimento=val)
rows=[];ext=[];summ=[];msg=[]
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as x:days,op,mo=[x[k] for k in ('days','op','mo')]
    with np.load(f'sim3/{m}_nav.npz') as f:
        for g in G:
            h=f[f'lungo_{g}_c1_H'][mo]
            rows.extend(griglie(m,g,h[1:]/h[:-1]>=1.1,mo,days))
    ext.extend(estendi(m,op,days))
a=pd.DataFrame(rows);e=pd.DataFrame(ext)
salva(a[a.gruppo=='FULL'],'opportunita');salva(e[e.gruppo=='FULL'],'novembre')
for (m,s,k),d in e[e.gruppo!='FULL'].groupby(['area','scenario','regola']):
    msg.append(dict(area=m,scenario=s,regola=k,valide=d.rendimento.count(),mancato_allineamento=(1-d.allineamento).sum(),
          dati_assenti=(d.mancanti>0).sum(),mediana=d.rendimento.median()))
salva(msg,'novembre_panieri')
for (m,g),d in a.groupby(['area','gruppo']):
    ok=d.ic.notna();norm=d.forte==0
    for et,cond in [('22',norm&(d.t>=24)&(d.t<47)),('44',norm&(d.t<47)),('forti',~norm),('post24',d.t>=48),('tutti',d.t>=0)]:
        u=d[cond]
        for tag,l in [('tutte',u),('con',u[(u.pronto==1)&(u.fiducia==1)]),('senza',u[(u.pronto==1)&(u.fiducia==0)])]:
            if g!='FULL' and et not in ('22','tutti'):continue
            if g!='FULL' and et=='22' and tag!='tutte':continue
            v=l[l.ammessi>0];pred=l[l.ic.notna()]
            summ.append(dict(area=m,gruppo=g,fase=et,stato=tag,n=len(l),date_valide=len(v),ETF=media(v.ammessi),
               incompleti=v.mancanti.sum(),osservazioni=v.ammessi.sum(),previsioni=len(pred),
               fiducia=pred.fiducia.sum(),brevi=pred.breve.sum(),capi_validi=pred.topM.count(),indice_valido=pred.extra.count(),
               **{x:media(v[x]) for x in ('positivi','mediana','p90','indice')},
               **{x:media(pred[x]) for x in ('ic','qualita','icL','icB','qL','qB','topL','topB','topM','extra','batte')}))
d=pd.DataFrame(summ)
salva(d[d.gruppo=='FULL'],'graduatoria')
salva(d[d.gruppo!='FULL'].groupby(['area','fase','stato']).mean(numeric_only=True).reset_index(),'graduatoria_panieri')
print(e.groupby(['area','regola']).rendimento.count());print(d.query("area=='TR' and gruppo=='FULL' and fase in ['22','tutti']").round(4).to_string(index=False))
