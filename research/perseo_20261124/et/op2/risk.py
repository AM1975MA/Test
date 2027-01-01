from base import *
from predict import read,choose
from stats import group,periods
import multiprocessing as mp,os
def risk(job):
    m,g=job;tag=key(m,g)
    with np.load(f'data/sim8/{m}_mercato.npz') as u:d=pd.DatetimeIndex(u['days'])
    with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as u:names=u['names']
    with np.load(P/'previsioni'/f'{tag}.npz') as u:p=dict(u)
    _,a=read(m,g);rows=[];details=[];ctrl=[]
    for v in a:
        t=v['t'];date=d[t+1]
        if date.year<2022:continue
        z=lambda k:p[f'{t}_{k}']
        ids=v['j'];r=v['r'];cut=float(z('soglia'));n=len(r)
        score=z('score');selected=choose(ids,score[:,0])
        np.testing.assert_array_equal(ids[selected],z('R'))
        np.testing.assert_allclose(v['X']@z('beta').T,score,rtol=0,atol=1.e-12)
        np.testing.assert_array_equal(z('ids'),ids)
        excl=np.setdiff1d(np.arange(n),selected)
        ranks=v['X'][:,6:8];k=int(np.sqrt(len(excl)));near=[]
        meta=dict(area=m,gruppo=g,mese=date.strftime('%Y-%m'))
        for rankidx,i in enumerate(selected):
            dist=((ranks[excl]-ranks[i])**2).sum(1)
            nn=excl[np.lexsort((ids[excl],dist))[:k]]
            near.extend(nn)
            details.append(dict(**meta,ordine=rankidx+1,id=ids[i],nome=names[ids[i]],r=r[i],soglia=cut,vol_rango=100*(ranks[i,0]+.5),ingresso=v['entered'][i],uscita=v['ok'][i],
                             rendimento_vicini=r[nn].mean() if k else np.nan,quantita=v['qty'][i],attese=v['want'][i]))
        near=np.asarray(near,int);row=dict(**meta,n=n,k=k,soglia=cut)
        for label,jj in [('scelti',selected),('pari',near),('tutti',np.arange(n))]:
            if len(jj):
                row[label]=r[jj].mean()
                row['vol_'+label]=100*(ranks[jj,0].mean()+.5)
                for side,sign in [('piu',1),('meno',-1)]:row[side+'_'+label]=100*np.mean((sign*r[jj])>cut) if np.isfinite(cut) else np.nan
        rows.append(row)
    return rows,details
def main():
    rows=[];details=[]
    with mp.get_context('fork').Pool(int(os.getenv('OP2_WORKERS','5'))) as pool:
        for a,b in pool.imap(risk,[(m,g) for m in AREAS for g in G]):rows+=a;details+=b
    x=pd.DataFrame(rows);x.to_parquet(P/'rischio.parquet',index=False)
    save(x[x.gruppo=='FULL'],'rischio_mesi');save(details,'nomi',P)
    stats=[]
    for (m,g),a in x.groupby(['area','gruppo']):
        for per in periods:
            t=group(a,per);ok=t[t.k>0]
            rr=dict(area=m,gruppo=g,periodo=per,mesi=len(t),con_vicini=len(ok),con_soglia=ok.soglia.count())
            rr.update({k:ok[k].mean() for k in x.columns[6:]})
            for k in ['','piu_','meno_']:rr['delta_'+k+'pari']=(ok[k+'scelti']-ok[k+'pari']).mean()
            stats.append(rr)
    res=pd.DataFrame(stats);save(res[res.gruppo=='FULL'],'rischio')
    res.to_parquet(P/'sintesi_rischio.parquet',index=False)
    save(res[res.gruppo!='FULL'].groupby(['area','periodo']).agg(vantaggio=('delta_pari',lambda x:(x>0).sum()),piu=('delta_piu_pari',lambda x:(x>0).sum()),meno=('delta_meno_pari',lambda x:(x>0).sum()),mediana=('delta_pari','median')).reset_index(),'meta_rischio')
    ci=[]
    for per in ['2022-24','2025-26']:
        b=group(x[x.gruppo=='FULL'],per)
        for k in ['','piu_','meno_']:
            y=b.pivot(index='mese',columns='area',values=k+'scelti')[AREAS].to_numpy()-b.pivot(index='mese',columns='area',values=k+'pari')[AREAS].to_numpy()
            N=len(y)
            for l in [3,6]:
                rng=np.random.default_rng(20270101+l);ix=((rng.integers(N,size=(4999,(N+l-1)//l,1))+np.arange(l))%N).reshape(4999,-1)[:,:N]
                cen=np.nanmean(y,axis=0);draws=np.nanmean(y[ix],axis=1);se=draws.std(0,ddof=1)
                mult=np.quantile((abs(draws-cen)/np.maximum(se,1.e-12)).max(1),.95)
                for i,m in enumerate(AREAS):ci.append(dict(area=m,periodo=per,metrica=k.strip('_') or 'rendimento',blocco=l,stima=cen[i],inf=cen[i]-se[i]*mult,sup=cen[i]+se[i]*mult))
    save(ci,'intervalli_rischio')
if __name__=='__main__':main()
