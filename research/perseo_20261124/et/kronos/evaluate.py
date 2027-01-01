"""Model scoring, without tuning. Replays frozen private predictions offline."""
import pandas as pd,numpy as np
from metrics import areas,hs,models,targets,core,combine,rank,corr
from pathlib import Path
from scipy.stats import spearmanr,rankdata
from itertools import product
def scores():
    z=pd.read_parquet('private/target.parquet')
    kr=np.load('private/kronos.npy').astype(float)
    ch=np.load('private/chronos.npy').astype(float)
    tf=np.load('private/times.npy').astype(float)
    assert kr.shape==ch.shape==(7074,8,22) and tf.shape==(7074,22,10)
    assert np.isfinite(kr).all() and (kr>0).all() and np.isfinite(ch).all() and np.isfinite(tf).all()
    results=[]
    for h in hs:
        r=z[z.H==h].copy()
        np.testing.assert_array_equal(r.id,np.arange(len(kr)))
        for model,x in zip(models,[kr[:,:,h]/kr[:,:,0]-1,(1+ch[:,:,1:h+1]).prod(2)-1,((1+tf[:,1:h+1,0]).prod(1)-1)[:,None]]):
            r[model]=x.mean(1);r[model+'_risk']=abs(x).mean(1)
            if x.shape[1]>1:
                for lab,s in zip(('a','b'),(x[:,:4],x[:,4:])):
                    r[model+'_'+lab]=s.mean(1)
                    r[model+'_'+lab+'_risk']=abs(s).mean(1)
                r[model+'_sd']=x.std(1,ddof=1)
        results.append(r)
    v=pd.concat(results,ignore_index=True)
    v.to_parquet('private/previsioni.parquet',index=False)
    return v[v.misura].copy()
def stats_one(u):
    y=u.y.values; v=u.vol21.values;c=u.continuita.values;mom=u.anno.values
    P=u[models].to_numpy().T;R=u[[m+'_risk' for m in models]].to_numpy().T
    s=core(P,R,y,c,v)
    q={'n':len(y),'zero':(y==0).sum(),'up':(y>0).sum(),'down':(y<0).sum(),
       'ic_cont':corr(c,y),'ic_annuo':corr(mom,y),'ic_vol':corr(v,abs(y))}
    p=core(np.stack([c,mom]),np.stack([v,v]),y,c,v)
    for name,i in [('cont',0),('anno',1)]:
        q[name+'_up']=p[i,0];q[name+'_down']=p[i,1]
    for i,m in enumerate(models):
        for j,k in enumerate(['up','down','pos','neg','ic','delta','incremento_rischio']):q[m+'_'+k]=s[i,j]
        q[m+'_ic_ampiezza']=q['ic_vol']+s[i,6]
        q[m+'_ic_blend']=q['ic_cont']+s[i,5]
        q[m+'_correlazione']=corr(P[i],c)
        q[m+'_frazione_long']=(P[i]>0).mean()
        q[m+'_mae']=abs(P[i]-y).mean()
        q[m+'_mae_zero']=abs(y).mean()
        if m!='TimesFM':
            q[m+'_split']=corr(u[m+'_a'],u[m+'_b'])
            q[m+'_split_rischio']=corr(u[m+'_a_risk'],u[m+'_b_risk'])
            q[m+'_split_segno']=np.mean(np.sign(u[m+'_a'])==np.sign(u[m+'_b']))
            q[m+'_ic_sd']=corr(u[m+'_sd'],abs(y))
    return {k:float(v) for k,v in q.items()}
def daily(z):
    rows=[]
    for (m,h,date),u in z.groupby(['area','H','data']):
        rows.append(dict(area=m,H=h,data=date,**stats_one(u)))
    f=pd.DataFrame(rows)
    f.to_csv('private/per_data.csv',index=False)
    return f
def calc(u,model):
    b=u.mean(numeric_only=True)
    def ba(x):
        return .5*(b[x+'_up']/b.up+b[x+'_down']/b.down)
    s=dict(date=len(u),n=int(u.n.sum()),zeri=int(u.zero.sum()),inizio=u.data.min().date(),fine=u.data.max().date(),
           accuracy=(b[model+'_up']+b[model+'_down'])/(b.up+b.down),balanced=ba(model),
           sempre_su=b.up/(b.up+b.down),ba_cont=ba('cont'),ba_anno=ba('anno'),
           IC=b[model+'_ic'],IC_cont=b.ic_cont,IC_anno=b.ic_annuo,IC_mix=b[model+'_ic_blend'],
           aggiunta=b[model+'_delta'],IC_amp=b[model+'_ic_ampiezza'],IC_vol=b.ic_vol,rischio=b[model+'_incremento_rischio'],
           corr_cont=b[model+'_correlazione'],segnali_su=b[model+'_frazione_long'],
           MAE_pb=b[model+'_mae']*1e4,MAE_zero_pb=b[model+'_mae_zero']*1e4)
    for k in ['split','split_rischio','split_segno','ic_sd']:s[k]=b.get(model+'_'+k,np.nan)
    return s
def summarize(f):
    rows=[]
    for m,h,model in product(areas,hs,models):
        u=f[(f.area==m)&(f.H==h)]
        for label,r in [('intero',u),('pubblicati',u[u.data>='2025-11-14'])]+[(str(year),r) for year,r in u.groupby(u.data.dt.year)]:
            if len(r):rows.append(dict(area=m,H=h,modello=model,periodo=label,**calc(r,model)))
    a=pd.DataFrame(rows)
    a.to_csv('out/misure.csv',index=False)
    return a
def samp(u,model,w):
    cols=[model+'_'+k for k in ['up','down','pos','neg','ic','delta','incremento_rischio']]
    a=u[cols].to_numpy()
    a=np.where(np.isfinite(a),a,0.)
    return combine((w@a)/(w@np.isfinite(u.n.to_numpy()))[:,None])
def bounds(f,a):
    rows=[]
    for k,m in enumerate(areas):
        sub=f[f.area==m].copy()
        idx=np.sort(sub.data.unique())
        keys=list(product(hs,models))
        tables={h:sub[sub.H==h].set_index('data').reindex(idx) for h in hs}
        n=len(idx)
        for block in (5,10):
            g=np.random.default_rng(20270101+100*k+block)
            i=(g.integers(0,n,(4999,(n+block-1)//block,1))+np.arange(block))%n
            i=i.reshape(4999,-1)[:,:n]
            w=np.zeros((5000,n));w[0]=1
            np.add.at(w,(np.arange(1,5000)[:,None],i),1.)
            samples=np.concatenate([samp(tables[h],model,w) for h,model in keys],axis=1)
            assert np.isfinite(samples).all()
            mean=samples[0];sd=samples[1:].std(0,ddof=1)
            assert (sd>0).all()
            maxT=np.max(abs((samples[1:]-mean)/sd),axis=1)
            q=np.quantile(maxT,.95,method='higher')
            for j,((h,model),name) in enumerate(product(keys,targets)):
                u=a[(a.area==m)&(a.H==h)&(a.modello==model)].set_index('periodo')
                col='balanced' if name=='segno' else name
                offset=.5 if name=='segno' else 0
                point=mean[j];post=u.loc['pubblicati',col]-offset
                np.testing.assert_allclose(point,u.loc['intero',col]-offset,atol=1e-10)
                rows.append(dict(area=m,H=h,modello=model,metrica=name,blocco=block,effetto=point,
                    limite_inf=point-q*sd[j],limite_sup=point+q*sd[j],se=sd[j],critico=q,
                    p_maxT=(1+(maxT>=abs(point/sd[j])).sum())/5000,post=post))
    e=pd.DataFrame(rows)
    e.to_csv('out/intervalli.csv',index=False)
    e['supera']=(e.limite_inf>0)&(e.post>0)
    e['negativo']=(e.limite_sup<0)&(e.post<0)
    local=e.groupby(['modello','H','metrica','area'])[['supera','negativo']].all().reset_index()
    allm=local.groupby(['modello','H','metrica']).agg(aree_positive=('supera','sum'),aree_negative=('negativo','sum')).reset_index()
    allm['promuovere']=allm.aree_positive.eq(3)
    allm.to_csv('out/decisioni.csv',index=False)
    print(local.query('supera or negativo').to_string(index=False),flush=True)
    print(allm.groupby('modello').promuovere.sum())
def main():
    z=scores()
    assert len(z)==27709
    f=daily(z)
    a=summarize(f);bounds(f,a)
    print(a[(a.periodo=='intero')&(a.modello=='Kronos')][['area','H','balanced','IC','IC_cont','aggiunta','IC_amp','IC_vol']].round(5).to_string(index=False))
if __name__=='__main__':main()
