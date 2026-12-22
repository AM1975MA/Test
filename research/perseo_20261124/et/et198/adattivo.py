"""ET199. Eseguire da lab. Sorgente dei segnali ORIG conforme a select182.ranks. Nessun aggiornamento dal futuro."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

T=Path('tmp198')
O=Path('et198/out')
LABELS=['A','H']+[f'P{i:03}' for i in range(1,91)]
def save(f,p):
    f.to_csv(p,float_format='%.13g',index=False)

def corr(a,b):
    if len(a)<2 or np.ptp(a)==0 or np.ptp(b)==0:
        return np.nan
    return np.corrcoef(rankdata(a),rankdata(b))[0,1]

def data(m):
    z=np.load(f'tmp/prices_{m}.npz')
    d=pd.DatetimeIndex(z['dates'])
    assert d.is_unique and d.is_monotonic_increasing
    F=pd.read_csv(f'tmp/families_{m}.csv')
    S=pd.read_csv(f'tmp195/mappa_{m}.csv')
    f=F.family.to_numpy(int)
    names=pd.Index(F.ticker)
    assert np.array_equal(np.unique(f),np.arange(f.max()+1))
    assert names.is_unique and np.array_equal(names,z['tickers'][:-2]) and np.array_equal(names,S.ticker)
    assert S.settore.notna().all()
    src=Path('inputs/Perseo_F29/frozen/project/u76/results')/m
    a=pd.concat([pd.read_csv(x) for x in sorted(src.glob('CANDIDATI_*.csv.gz'))],ignore_index=True)
    assert not a.duplicated(['date','ticker']).any()
    assert (a.known<a.date).all() and (a.score_date<a.date).all()
    if m=='EU':
        # Il calendario locale prevale sull'originale u76 per tutte le date coperte.
        local=pd.read_csv('inputs/Perseo_F29/results/calendar_eu.csv.gz')
        assert (local.last_local_session<local.date).all()
        assert not local.duplicated(['date','ticker']).any()
        a=pd.concat([local,a[~a.date.isin(local.date)]],ignore_index=True)
    a=a[a.eligible&a['rank'].notna()&a.ticker.isin(names)].sort_values(['date','rank','ticker'])
    if m!='EU':assert not a.duplicated(['date','rank']).any()
    # In EU si applica il medesimo spareggio per codice di ET182.
    import sys
    sys.path.insert(0,'et182')
    from select182 import ranks
    orig=ranks(m,f,names)
    assert len(orig)==a.date.nunique()
    for stamp,group in a.groupby('date'):
        np.testing.assert_array_equal(names.get_indexer(group.ticker),orig[stamp[:7]])
    a['code']=names.get_indexer(a.ticker)
    a['family']=f[a.code.to_numpy()]
    a=a.drop_duplicates(['date','family'],keep='first')
    groups={pd.Timestamp(t):g.code.to_numpy() for t,g in a.groupby('date')}
    starts=np.flatnonzero(~d.to_period('M').duplicated())
    assert list(groups)==list(d[starts])
    return f,S.settore.to_numpy(),d,z['O'][:,:-2],z['observed'][:,:-2].astype(bool),starts,groups

def outcome(k,reps,op,seen):
    ok=seen[k,reps]&seen[k+20,reps]
    ret=np.full(len(reps),np.nan)
    ix=reps[ok]
    assert (op[[k,k+20]][:,ix]>0).all()
    ret[ok]=op[k+20,ix]/op[k,ix]-1
    assert np.isfinite(ret[ok]).all()
    return ret

def product(r):
    # La migliore famiglia ha posizione zero. Il rango ORIG rimane quello deciso ex ante.
    sig=1.-2.*(np.arange(len(r))+.5)/len(r)
    ok=np.isfinite(r)
    x=np.full(len(r),np.nan)
    if ok.any():x[ok]=sig[ok]*(2.*(rankdata(r[ok])-.5)/ok.sum()-1.)
    return x

def exclusions(fm,sector,score,count,priority):
    # Le colonne sono famiglie. True indica permanenza.
    keep=np.ones((len(LABELS),len(count)),bool)
    eligible=count[fm]>=12
    pool=fm[eligible]
    bad=pool[np.lexsort((pool,score[pool]))[:len(pool)//5]]
    keep[1,bad]=False
    for s in np.unique(sector[eligible]):
        options=fm[eligible&(sector==s)]
        n=(~keep[1,options]).sum()
        pick=options[np.argsort(priority[:,options],axis=1,kind='stable')[:,:n]]
        keep[2+np.arange(90)[:,None],pick]=False
        assert ((~keep[2:,options]).sum(1)==n).all()
    assert keep[0].all() and keep[:,count<12].all() and ((~keep[1:]).sum(1)==len(pool)//5).all()
    assert ((~keep[1:,pool]).sum(1)==len(pool)//5).all()
    return keep

def masks(m,f,sector,d,op,seen,starts,groups):
    nf=f.max()+1
    priority=np.random.default_rng(199).random((90,nf))
    ix=np.flatnonzero((d[starts]>='2024-01-01')&(d[starts]<'2026-11-01'))
    assert len(ix)==34 and starts[ix[-1]]+20<len(d)
    table=np.full((len(starts),nf),np.nan)
    masks=[];scores=[];counts=[];dates=[];history=[];last=None
    acc=np.zeros(nf);den=np.zeros(nf);count=np.zeros(nf,int)
    j=0
    for i in range(ix[-1]+1):
        k=starts[i]
        # Le aperture dello stesso giorno di decisione non sono ammesse tra gli esiti.
        acc*=2**(-1/12);den*=2**(-1/12)
        while j<i and starts[j]+20<k:
            t=starts[j];reps=groups[d[t]]
            assert t+20<k
            r=outcome(t,reps,op[:k],seen[:k])
            x=product(r)
            table[j,f[reps]]=x
            ids=f[reps[np.isfinite(x)]]
            w=2**(-(i-j)/12)
            acc[ids]+=w*x[np.isfinite(x)];den[ids]+=w;count[ids]+=1
            j+=1
        if i not in ix:continue
        assert j>0 and starts[j-1]+20<k and starts[j]+20>=k
        # Verifica indipendente dell'aggiornamento ricorsivo su tutta la storia matura.
        w=2.**(-(i-np.arange(j))/12.)
        ok=np.isfinite(table[:j])
        score=(w@np.nan_to_num(table[:j]))/(12+w@ok)
        np.testing.assert_allclose(score,acc/(den+12),atol=2e-14,rtol=0.)
        np.testing.assert_array_equal(count,ok.sum(0))
        reps=groups[d[k]];fm=f[reps]
        keep=exclusions(fm,sector[reps],score,count,priority)
        masks.append(keep[:,f]);dates.append(d[k]);counts.append(count.copy());scores.append(score)
        history.append(dict(area=m,data=d[k].date(),ultimo_esito=d[starts[j-1]+20].date(),mesi_maturi=j,
          classificate=len(fm),con_storia=(count[fm]>=12).sum(),senza_storia=(count[fm]<12).sum(),
          escluse=(~keep[1]).sum(),ingressi=np.nan if last is None else (~last&keep[1]).sum(),
          uscite=np.nan if last is None else (last&~keep[1]).sum()))
        last=keep[1].copy()
    mask=np.stack(masks,axis=1);dates=pd.DatetimeIndex(dates)
    assert mask.shape==(92,34,len(f))
    np.savez_compressed(T/f'adattivo_{m}.npz',mask=mask,dates=dates.to_numpy(dtype='datetime64[ns]'),
                        score=np.array(scores),count=np.array(counts),labels=LABELS)
    return mask,dates,np.array(scores),np.array(counts),history

def evaluate(m,mask,dates,scores,counts,f,d,op,seen,groups):
    rows=[];diag=[]
    for t,day in enumerate(dates):
        k=d.get_loc(day)
        rep=groups[day];fm=f[rep]
        # La graduatoria e l'intero vettore di maschere sono già stati congelati.
        kept=mask[:,t,:][:,rep]
        ret=outcome(k,rep,op,seen)
        valid=np.isfinite(ret);idx=np.arange(len(rep))
        best=idx[valid][np.argsort(-ret[valid],kind='stable')]
        decile=best[:int(np.ceil(len(best)*.10))]
        x=product(ret);eligible=(counts[t,fm]>=12)&valid
        a=eligible&kept[1];b=eligible&~kept[1]
        diag.append(dict(area=m,data=day.date(),famiglie=len(rep),n_eligibili=eligible.sum(),n_escluse=b.sum(),
              IC_storia_futuro=corr(scores[t,fm][eligible],x[eligible]),
              prodotto_ammesse=x[a].mean() if a.any() else np.nan,prodotto_escluse=x[b].mean() if b.any() else np.nan))
        for lab,keep in zip(LABELS,kept):
            choices=idx[keep];top=choices[:10];top=top[valid[top]]
            mature=choices[valid[choices]]
            assert len(mature)>10 and len(top)>0
            extra=ret[top].mean()-np.median(ret[mature])
            rows.append(dict(area=m,data=day.date(),esito=d[k+20].date(),filtro=lab,
                       famiglie=len(choices),mature=len(mature),copertura=len(mature)/len(choices),
                       IC=corr(-mature,ret[mature]),primi10_validi=len(top),r10=ret[top].mean(),
                       mediana=np.median(ret[mature]),extra10=extra,extra10_su_A=ret[top].mean()-np.median(ret[valid]),
                       tot_decile=len(decile),perse_decile=(~keep[decile]).sum(),quota_persa=(~keep[decile]).mean(),
                       prima_persa=int(not keep[best[0]]),top10_cambiati=(~keep[:10]).sum()))
    return pd.DataFrame(rows),diag

def report(m,df,weights):
    g=df.groupby('filtro',sort=False)
    av=g.mean(numeric_only=True)
    assert list(av.index)==LABELS
    av['sd_IC']=g.IC.std()
    av['IR_IC']=av.IC/av.sd_IC
    av['mesi_pos_IC']=g.IC.apply(lambda z:(z>0).sum())
    av['mesi_prima_persa']=g.prima_persa.sum()
    av['tot_top10_validi']=g.primi10_validi.sum()
    tab=pd.concat([av.iloc[:2],av.iloc[2:].quantile([.05,.5,.95]).set_axis(['P_p05','P_mediana','P_p95'])]).rename_axis('filtro')
    cols=['IC','IR_IC','extra10','extra10_su_A','quota_persa']
    piv={c:df.pivot(index='data',columns='filtro',values=c).loc[:,LABELS].values for c in cols if c!='IR_IC'}
    assert all(np.isfinite(v).all() for v in piv.values())
    boot={c:weights@v/34 for c,v in piv.items()}
    boot['IR_IC']=boot['IC']/np.sqrt((weights@(piv['IC']**2)-34*boot['IC']**2)/33)
    out=[]
    for k in cols:
        for ctrl in ['A','P_mediana']:
            diff=av.loc['H',k]-tab.loc[ctrl,k]
            delta=boot[k][:,1]-(boot[k][:,0] if ctrl=='A' else np.median(boot[k][:,2:],axis=1))
            lo,hi=np.quantile(delta,[.025,.975])
            out.append(dict(area=m,misura=k,filtro='H',controllo=ctrl,delta=diff,p025=lo,p975=hi,quota_delta_positiva=np.mean(delta>0),
                            delta_positivo_su_90=(av.loc['H',k]>av.iloc[2:][k]).sum()))
    blocks=[]
    for year,h in df.groupby(pd.to_datetime(df.data).dt.year):
        z=h.groupby('filtro',sort=False)
        u=z[['IC','extra10','quota_persa']].mean()
        u['IR_IC']=u.IC/z.IC.std();u['mesi']=z.size()
        u=pd.concat([u.iloc[:2],u.iloc[2:].median().to_frame('P_mediana').T]).rename_axis('filtro')
        blocks.append(u.assign(anno=year,area=m))
    return av.assign(area=m).reset_index(),tab.assign(area=m).reset_index(),out,pd.concat(blocks).reset_index()

def main():
    T.mkdir(exist_ok=True);O.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(20261230)
    idx=((rng.integers(34,size=(4000,6,1))+np.arange(6))%34).reshape(4000,-1)[:,:34]
    weights=np.array([np.bincount(i,minlength=34) for i in idx],float)
    allrows=[];history=[];diag=[];av=[];tables=[];out=[];blocks=[]
    for m in ['TR','EU','USA']:
        f,sector,d,op,seen,starts,groups=data(m)
        mask,dates,scores,counts,h=masks(m,f,sector,d,op,seen,starts,groups)
        r,z=evaluate(m,mask,dates,scores,counts,f,d,op,seen,groups)
        a,t,v,b=report(m,r,weights)
        if m=='TR':
            ref=pd.read_csv('et197/out/segnali.csv').set_index('filtro')
            for c in ['IC','IR_IC','copertura','extra10','r10','quota_persa']:
                np.testing.assert_allclose(t.iloc[0][c],ref.loc['A',c],rtol=0,atol=1e-12)
        allrows.append(r);history.extend(h);diag.extend(z);av.append(a);tables.append(t);out.extend(v);blocks.append(b)
        print(t[['area','filtro','famiglie','IC','IR_IC','extra10','quota_persa']].to_string(index=False),flush=True)
    save(pd.concat(allrows),T/'segnale_mesi.csv')
    save(pd.concat(av),T/'segnale_repliche.csv')
    save(pd.concat(tables),O/'segnale.csv')
    save(pd.DataFrame(out),O/'segnale_blocchi.csv')
    save(pd.concat(blocks),O/'segnale_anni.csv')
    save(pd.DataFrame(history),O/'segnale_storia.csv')
    save(pd.DataFrame(diag),O/'segnale_diagnosi.csv')
if __name__=='__main__':main()
