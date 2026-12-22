"""ET197 TR. Eseguire dalla radice della replica. Una famiglia, un voto, nessun ripescaggio ex post."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

T=Path('tmp197')
O=Path('et197/out')
O.mkdir(parents=True,exist_ok=True)
U=np.load(T/'universi.npz')
mask=U['mask']
models=U['labels'].astype(str)
dates=pd.DatetimeIndex(U['dates'])
zf=np.load('tmp/prices_TR.npz')
days=pd.DatetimeIndex(zf['dates'])
opening=zf['O'][:,:-2]
seen=zf['observed'][:,:-2].astype(bool)
cat=pd.read_csv('tmp/families_TR.csv')
names=pd.Index(cat.ticker)
fam=cat.family.to_numpy()
assert names.is_unique and np.array_equal(names,zf['tickers'][:-2]) and fam.min()>=0
nF=int(fam.max())+1
assert mask.shape==(94,34,len(fam)) and mask.dtype==bool and mask[0].all()
assert len(set(models))==len(models) and all(z.startswith('E') for z in models[4:])
assert models[:4].tolist()==list('ABCD') and dates.equals(days[(days>='2024-01-02')&(days<'2026-11-02')&~days.to_period('M').duplicated()])
src=Path('inputs/Perseo_F29/frozen/project/u76/results/TR')
data=pd.concat([pd.read_csv(x) for x in sorted(src.glob('CANDIDATI_*.csv.gz'))],ignore_index=True)
assert not data.duplicated(['date','ticker']).any()
assert (data.known<data.date).all() and (data.score_date<data.date).all()
data=data[data.eligible&data['rank'].notna()&data.ticker.isin(names)].sort_values(['date','rank','ticker'])
groups={d:g for d,g in data.groupby('date')}
def ic(score,ret):
    assert np.isfinite(score).all() and np.isfinite(ret).all() and len(ret)>10
    return np.corrcoef(rankdata(score),rankdata(ret))[0,1]
rows=[]
for month,day in enumerate(dates):
    t=days.get_loc(day)
    assert t+20<len(days)
    g=groups[str(day.date())]
    rank=names.get_indexer(g.ticker)
    assert (rank>=0).all() and g['rank'].is_unique
    score=np.full(len(names),np.nan)
    score[rank]=-g['rank'].to_numpy()
    # I rappresentanti, la lista e i primi dieci si determinano prima di leggere gli esiti.
    picks=[]
    for keep in mask[:,month]:
        seq=rank[keep[rank]]
        first=np.unique(fam[seq],return_index=True)[1]
        picks.append(seq[np.sort(first)])
    valid=seen[t]&seen[t+20]
    assert (opening[[t,t+20]][:,valid]>0).all()
    ret=np.full(len(names),np.nan)
    ret[valid]=opening[t+20,valid]/opening[t,valid]-1
    base=picks[0][valid[picks[0]]]
    baseRanked=base[np.argsort(-ret[base],kind='stable')]
    decile=baseRanked[:int(np.ceil(len(base)*.10))]
    a=np.full(nF,-1,dtype=int)
    a[fam[base]]=base
    for j,(model,chosen) in enumerate(zip(models,picks)):
        complete=chosen[valid[chosen]]
        inBasket=np.zeros(nF,dtype=bool)
        inBasket[fam[chosen]]=True
        assert len(chosen)==inBasket.sum() and mask[j,month,chosen].all()
        if j in (2,3): assert len(chosen)==mask[j,month,rank].sum()
        if j==3: assert not (inBasket&~b_fams).any()
        if j==1: b_fams=inBasket.copy()
        outside=baseRanked[~inBasket[fam[baseRanked]]]
        available=baseRanked[inBasket[fam[baseRanked]]]
        top=chosen[:10][valid[chosen[:10]]]
        assert len(top)>0
        # A e filtro confrontati sulle sole famiglie con entrambe le aperture valide per entrambi.
        pair=a[fam[complete]]>=0
        both=complete[pair]
        ref=a[fam[both]]
        assert np.array_equal(fam[both],fam[ref])
        rows.append(dict(data=day.date(),esito=days[t+20].date(),filtro=model,ordinati=len(rank),ammessi=mask[j,month].sum(),
             famiglie=len(chosen),mature=len(complete),copertura=len(complete)/len(chosen),
             IC=ic(score[complete],ret[complete]),comuni=len(ref),IC_comuni=ic(score[both],ret[both]),IC_A_comuni=ic(score[ref],ret[ref]),
             primi10_validi=len(top),r10=np.mean(ret[top]),mediana=np.median(ret[complete]),extra10=np.mean(ret[top])-np.median(ret[complete]),
             extra10_su_A=np.mean(ret[top])-np.median(ret[base]),
             tot_decile=len(decile),perse_decile=(~inBasket[fam[decile]]).sum(),quota_persa=(~inBasket[fam[decile]]).mean(),
             quota_top10_A_persa=(~inBasket[fam[baseRanked[:10]]]).mean(),prima_persa=int(not inBasket[fam[baseRanked[0]]]),
             migliore_esclusa=ret[outside[0]] if len(outside) else np.nan,
             esclusa_meno_top10=ret[outside[0]]-ret[top].max() if len(outside) else np.nan,
             perdita_migliore=ret[baseRanked[0]]-ret[available[0]],sostituiti=(ref!=both).mean()))
df=pd.DataFrame(rows)
df['delta_IC_comuni']=df.IC_comuni-df.IC_A_comuni
df.to_csv(T/'signal_mesi.csv',index=False,float_format='%.13g')
assert (df.loc[df.filtro=='A',['delta_IC_comuni','quota_persa','perdita_migliore']]==0).all().all()
agg=df.groupby('filtro',sort=False)
av=agg.mean(numeric_only=True)
av['sd_IC']=agg.IC.std()
av['IR_IC']=av.IC/av.sd_IC
av['mesi_pos_IC']=agg.IC.apply(lambda z:(z>0).sum())
av['mesi_pos_extra10']=agg.extra10.apply(lambda z:(z>0).sum())
av['mesi_prima_persa']=agg.prima_persa.sum()
av['perse_totali']=agg.perse_decile.sum()
av['decile_totale']=agg.tot_decile.sum()
av['tot_top10_validi']=agg.primi10_validi.sum()
av['extra10_completi']=df[df.primi10_validi==10].groupby('filtro').extra10.mean()
av['mesi_completi']=agg.primi10_validi.apply(lambda z:(z==10).sum())
av.to_csv(T/'signal_repliche.csv',float_format='%.13g')
tab=pd.concat([av.iloc[:4],av.iloc[4:].quantile([.05,.5,.95]).set_axis(['E_p05','E_mediana','E_p95'])]).rename_axis('filtro')
tab.to_csv(O/'segnali.csv',float_format='%.13g')
cols=['IC','IR_IC','extra10','extra10_su_A','quota_persa','delta_IC_comuni']
piv={c:df.pivot(index='data',columns='filtro',values=c).loc[:,models].values for c in cols if c!='IR_IC'}
assert all(np.isfinite(v).all() for v in piv.values())
N=4000
rng=np.random.default_rng(20261230)
L=6
idx=((rng.integers(len(dates),size=(N,(len(dates)+L-1)//L,1))+np.arange(L))%len(dates)).reshape(N,-1)[:,:len(dates)]
weights=np.array([np.bincount(i,minlength=len(dates)) for i in idx],float)
boot={c:weights@v/len(dates) for c,v in piv.items()}
boot['IR_IC']=boot['IC']/np.sqrt((weights@(piv['IC']**2)-len(dates)*boot['IC']**2)/(len(dates)-1))
out=[]
for k in cols:
    for j in [1,2,3]:
        for ctrl in ['A','E_mediana']:
            diff=av.loc[models[j],k]-tab.loc[ctrl,k]
            delta=boot[k][:,j]-(boot[k][:,0] if ctrl=='A' else np.median(boot[k][:,4:],axis=1))
            lo,hi=np.quantile(delta,[.025,.975])
            out.append(dict(misura=k,filtro=models[j],controllo=ctrl,delta=diff,p025=lo,p975=hi,quota_delta_positiva=np.mean(delta>0),supera_E_su_90=(av.loc[models[j],k]>av.iloc[4:][k]).sum()))
pd.DataFrame(out).to_csv(O/'segnali_blocchi.csv',index=False,float_format='%.13g')
blocks=[]
for year,h in df.groupby(pd.to_datetime(df.data).dt.year):
    z=h.groupby('filtro',sort=False)
    m=z[['IC','extra10','quota_persa','delta_IC_comuni']].mean()
    m['IR_IC']=m.IC/z.IC.std()
    m['mesi']=z.size()
    m=pd.concat([m.iloc[:4],m.iloc[4:].median().to_frame('E_mediana').T]).rename_axis('filtro')
    blocks.append(m.assign(anno=year))
pd.concat(blocks).to_csv(O/'segnali_anni.csv',float_format='%.13g')
print(tab.loc[:,['famiglie','mature','IC','sd_IC','IR_IC','extra10','tot_top10_validi','quota_persa','delta_IC_comuni']].to_string())
