"""Secondary checks. Pandas rank and group operations, independent computation path."""
import numpy as np,pandas as pd
from metrics import models,areas,hs,x6
from itertools import product
def byday(x,y,dates):
    def rank1(a):
        return a.groupby(dates).rank()
    def centered(a):
        b=rank1(a);return b-b.groupby(dates).transform('mean')
    p,q=centered(x),centered(y)
    def ss(z):return z.groupby(dates).sum()
    return (ss(p*q)/np.sqrt(ss(p**2)*ss(q**2))).fillna(0.)
def all_checks():
    a=pd.read_parquet('private/previsioni.parquet').query('misura').copy()
    f=pd.read_csv('out/misure.csv')
    rows=[];aud=[];other=[]
    for area,h in product(areas,hs):
        b=a[(a.area==area)&(a.H==h)].copy()
        if h in [5,21]:
            old=pd.read_parquet('private/x6_verso.parquet').query('area==@area and H==@h')
            b=b.drop(columns=['valido']).merge(old[['data','j','verso','valido']],how='left',on=['data','j'],validate='one_to_one')
        for period in ['intero','pubblicati']:
            d=b[b.data>='2025-11-14'] if period=='pubblicati' else b
            dates=d.data
            for model in models:
                p=d[model];r=d[model+'_risk'];y=d.y;vol=d.vol21
                def mix(x,z):return x.groupby(dates).rank()+z.groupby(dates).rank()
                base=dict(area=area,H=h,periodo=period,modello=model)
                chk=f[(f.area==area)&(f.H==h)&(f.periodo==period)&(f.modello==model)].iloc[0]
                bal=sum(((np.sign(p[y*s>0])*s+1)/2).mean() for s in [-1,1])/2
                daily=byday(p,y,dates)
                risk=byday(r,y.abs(),dates);historical=byday(vol,y.abs(),dates)
                ic_delta=byday(mix(p,d.continuita),y,dates)-byday(d.continuita,y,dates)
                calc=[bal,daily.mean(),risk.mean()-historical.mean(),ic_delta.mean()]
                err=np.max(abs(np.array(calc)-chk[['balanced','IC','rischio','aggiunta']].to_numpy(float)))
                assert err<1e-10
                aud.append(dict(**base,errore=err))
                # Temporal ordering of dates using the common basket on each date.
                yz=y.abs().groupby(dates).mean();pred=r.groupby(dates).mean();past=vol.groupby(dates).mean()
                q=pred.corr(yz,method='spearman');c=past.corr(yz,method='spearman')
                rows.append(dict(**base,n_date=len(daily),IC_tempo_ampiezza=q,IC_tempo_vol21=c,delta_tempo=q-c,
                    delta_IC_annuo=daily.mean()-chk.IC_anno,delta_ba_cont=bal-chk.ba_cont,
                    delta_ba_annuo=bal-chk.ba_anno,IC_misto_vol=byday(mix(r,vol),y.abs(),dates).mean(),
                    delta_misto_vol=byday(mix(r,vol),y.abs(),dates).mean()-historical.mean()))
                if h in [5,21]:
                    mask=(d.valido.eq(True)&d.verso.notna()).groupby(dates).transform('all')
                    x=d[mask];t=x.data
                    score=x.verso.groupby(t).rank()+x[model].groupby(t).rank()
                    old_ic=byday(x.verso,x.y,t);mix_ic=byday(score,x.y,t)
                    other.append(dict(**base,n_date=len(old_ic),IC_X6=old_ic.mean(),IC_misto_X6=mix_ic.mean(),delta=(mix_ic-old_ic).mean()))
    for name,q in [('secondarie',rows),('X6',other),('replica_metriche',aud)]:
        pd.DataFrame(q).to_csv('out/'+name+'.csv',index=False)
    print('max check difference',max(x['errore'] for x in aud))
if __name__=='__main__':all_checks()
