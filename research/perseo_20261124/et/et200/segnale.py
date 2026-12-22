"""ET200 r1. Graduatorie mensili a famiglie invariate con punteggi congelati ET199."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

sys.path.insert(0,'et198')
from adattivo import data,outcome,corr,save

T=Path('tmp200')
O=Path('et200/out')
MODELS=['A','B','C']
def sequence(percentile):
    a=np.arange(len(percentile))
    b=a.copy()
    i=0
    while i+1<len(b):
        pair=percentile[i:i+2]
        if np.isfinite(pair).all() and pair[1]>pair[0]:
            b[i],b[i+1]=i+1,i
            i+=2
        else:
            i+=1
    penalty=np.where(np.isfinite(percentile),5*np.maximum(0,1-2*percentile),0.)
    c=np.argsort(a+penalty,kind='stable')
    result=np.stack([a,b,c])
    assert np.all(np.sort(result,axis=1)==a)
    assert np.max(abs(a-b))<=1 and np.all(b[~np.isfinite(percentile)]==a[~np.isfinite(percentile)])
    assert np.max(abs(a-c))<=5
    return result

def freeze(m,f,d,starts,groups):
    z=np.load(f'tmp198/adattivo_{m}.npz')
    dates=pd.DatetimeIndex(z['dates'])
    assert dates.equals(d[starts][(d[starts]>='2024-01-01')&(d[starts]<'2026-11-01')])
    count=z['count'];score=z['score'];mask=z['mask']
    assert count.shape==score.shape==(34,f.max()+1)
    assert np.isfinite(score).all() and (np.diff(count,axis=0)>=0).all()
    assert mask.shape==(92,34,len(f)) and mask[0].all()
    p=np.full(score.shape,np.nan)
    order=np.full((3,*p.shape),-1,dtype=np.int32)
    seq=[]
    for t,day in enumerate(dates):
        rep=groups[day];fm=f[rep]
        assert len(np.unique(fm))==len(fm)
        good=fm[count[t,fm]>=12]
        # H serve solo a verificare la coerenza dei dati storici ET199.
        excluded=good[np.lexsort((good,score[t,good]))[:len(good)//5]]
        assert np.array_equal(mask[1,t],~np.isin(f,excluded))
        if len(good):p[t,good]=(rankdata(score[t,good],method='average')-.5)/len(good)
        pos=sequence(p[t,fm])
        seq.append(pos)
        order[:,t,fm]=np.argsort(pos,axis=1)
        for j in range(len(MODELS)):
            assert np.array_equal(order[j,t,fm[pos[j]]],np.arange(len(rep)))
    assert np.all(np.isnan(p[count<12])) and np.all(np.isnan(p[order[0]<0]))
    assert np.all((order>=0)==(order[0]>=0))
    np.savez_compressed(T/f'ordine_{m}.npz',dates=dates.to_numpy(dtype='datetime64[ns]'),
                        p=p[:,f],order=order[:,:,f],labels=MODELS)
    return dates,seq

def evaluate(m,f,d,op,seen,dates,groups,seq):
    rows=[];prev=[None]*len(MODELS)
    for t,day in enumerate(dates):
        k=d.get_loc(day)
        rep=groups[day]
        ret=outcome(k,rep,op,seen)
        valid=np.isfinite(ret)
        assert valid.sum()>10
        med=np.median(ret[valid])
        for j,model in enumerate(MODELS):
            rank=seq[t][j]
            top=rank[:10];famtop=set(f[rep[top]])
            assert len(famtop)==10
            observed=top[valid[top]]
            assert len(observed)>0
            mean=ret[observed].mean()
            old=prev[j]
            prev[j]=famtop
            rows.append(dict(area=m,data=day.date(),esito=d[k+20].date(),filtro=model,
                 famiglie=len(rep),mature=int(valid.sum()),copertura=valid.mean(),
                 IC=corr(-np.argsort(rank)[valid],ret[valid]),primi10_validi=len(observed),r10=mean,
                 mediana=med,extra10=mean-med,turnover10=np.nan if old is None else len(famtop-old)/10,
                 top10_cambiati=(top>=10).sum(),prima_diversa=int(rank[0]!=0),
                 famiglie_spostate=int((rank!=np.arange(len(rank))).sum()),
                 spostamento_medio=np.mean(abs(rank-np.arange(len(rank))))))
    return pd.DataFrame(rows)

def summarize(df):
    g=df.groupby('filtro',sort=False)
    stat=g.mean(numeric_only=True)
    stat['sd_IC']=g.IC.std()
    stat['IR_IC']=stat.IC/stat.sd_IC
    stat['mesi_pos_IC']=g.IC.apply(lambda z:(z>0).sum())
    stat['mesi_top10_diversi']=g.top10_cambiati.apply(lambda z:(z>0).sum())
    stat['mesi_prima_diversa']=g.prima_diversa.sum()
    stat['tot_top10_validi']=g.primi10_validi.sum()
    stat['mesi']=g.size()
    return stat

def bootstrap(m,df,tab,weights):
    cols=['IC','IR_IC','extra10','turnover10']
    src={c:df.pivot(index='data',columns='filtro',values=c).loc[:,MODELS].values for c in cols if c!='IR_IC'}
    assert np.isnan(src['turnover10'][0]).all() and np.isfinite(src['turnover10'][1:]).all()
    boot={c:weights@np.nan_to_num(v)/(weights@np.isfinite(v)) for c,v in src.items()}
    boot['IR_IC']=boot['IC']/np.sqrt((weights@(src['IC']**2)-34*boot['IC']**2)/33)
    rows=[]
    for j in [1,2]:
        for c in cols:
            diff=boot[c][:,j]-boot[c][:,0]
            lo,hi=np.quantile(diff,[.025,.975])
            if c=='IR_IC':
                wins=np.nan
            else:
                wins=np.count_nonzero(src[c][:,j]>src[c][:,0])
            rows.append(dict(area=m,filtro=MODELS[j],controllo='A',misura=c,
                      delta=tab.loc[MODELS[j],c]-tab.loc['A',c],p025=lo,p975=hi,
                      quota_delta_positiva=np.mean(diff>0),mesi_delta_positivo=wins))
    return rows

def main():
    T.mkdir(exist_ok=True);O.mkdir(parents=True,exist_ok=True)
    ref=pd.read_csv('et198/out/segnale.csv').query("filtro=='A'").set_index('area')
    rng=np.random.default_rng(20261226)
    ix=((rng.integers(34,size=(4000,6,1))+np.arange(6))%34).reshape(4000,-1)[:,:34]
    weights=np.array([np.bincount(h,minlength=34) for h in ix],float)
    allrows=[];stat=[];boot=[];annual=[]
    for m in ['TR','EU','USA']:
        f,_,d,op,seen,starts,groups=data(m)
        dates,seq=freeze(m,f,d,starts,groups)
        df=evaluate(m,f,d,op,seen,dates,groups,seq)
        summary=summarize(df)
        for c in ['IC','IR_IC','copertura','extra10','r10','tot_top10_validi']:
            np.testing.assert_allclose(summary.loc['A',c],ref.loc[m,c],atol=1.e-12,rtol=0.)
        print(m,summary[['IC','IR_IC','extra10','turnover10','mesi_top10_diversi']].to_string(),flush=True)
        for year,g in df.groupby(pd.to_datetime(df.data).dt.year):
            annual.append(summarize(g).assign(area=m,anno=year).reset_index())
        allrows.append(df)
        stat.append(summary.assign(area=m).reset_index())
        boot.extend(bootstrap(m,df,summary,weights))
    save(pd.concat(allrows),T/'segnale_mesi.csv')
    save(pd.concat(stat),O/'segnale.csv')
    save(pd.DataFrame(boot),O/'segnale_blocchi.csv')
    save(pd.concat(annual),O/'segnale_anni.csv')

if __name__=='__main__':main()
