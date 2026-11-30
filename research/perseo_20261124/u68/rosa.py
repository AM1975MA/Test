"""Verifica esplorativa di un ordinamento appreso all'interno di dieci famiglie."""
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.linear_model import LogisticRegression

from probabilita import OUT, PARENT, load_panel, percentiles, design, scegli_coppia
from statistica import bootstrap, PERIODS
sys.path.insert(0,str(PARENT/"u65"))
from addestra_tr import monthly_moments, coefficients


def run():
    p=load_panel()
    x,_=design(p);pct=percentiles(p);y=p["y"][:,:,0]
    rep=p["representative"];fam=p["families"]
    dates,ends,known=[pd.DatetimeIndex(p[k]) for k in ("dates","end","known")]
    freeze=known[dates.get_loc("2026-07-01")]
    with np.load(PARENT/"u67/results/CLUSTER.npz") as s:
        groups=dict(zip(s["dates"],s["labels"],strict=True))
    grams,grads=monthly_moments(x[:,:,:5],y,(rep>=0).astype(int),"FAMIGLIE")
    past={};rows=[];oracle=[];shortlist=[]
    base=pd.read_csv(OUT/"PREVISIONI.csv").query("modello=='BASE'")
    for t,date in enumerate(dates):
        stamp=str(date.date())
        cutoff=min(known[t],freeze)
        used=np.flatnonzero(ends<cutoff)
        if len(used)<12:continue
        w=coefficients(grams,grads,used)
        score=x[t,:,:5]@w
        good=np.flatnonzero(np.isfinite(score))
        ix=good[np.lexsort((fam[good],-score[good]))][:10]
        relative=(rankdata(x[t,ix,:9],axis=0)-.5)/10-.5
        pred_rank=.5-(np.arange(10)+.5)/10
        a=np.column_stack([relative,pred_rank])
        breadth=x[t,ix,9]-.5
        inputs=np.column_stack([a,breadth,a*breadth[:,None]])
        # Generate the shortlist before accessing its labels; use only older matured shortlists for the fit.
        ready=[i for i in used if i in past]
        if len(used)>=24 and len(ready)>=9:
            cl=groups[stamp]
            data=[];target=[];mass=[]
            for i in ready:
                feat,v=past[i]
                valid=np.isfinite(v)
                data.append(feat[valid]);target.append(v[valid]>=.75)
                mass.append(np.full(valid.sum(),1/(len(ready)*valid.sum())))
            clf=LogisticRegression(C=100,solver="lbfgs",max_iter=300,tol=1e-9)
            clf.fit(np.vstack(data),np.concatenate(target),sample_weight=np.concatenate(mass))
            prob=clf.predict_proba(inputs)[:,1]
            rank=np.lexsort((fam[ix],-prob))
            pair,why=scegli_coppia(rank,prob-.25,cl[ix])
            chosen=ix[list(pair)]
            assert ends[ready[-1]]<cutoff<=known[t]<date
            if len(pair):
                assert cl[chosen[0]]!=cl[chosen[1]]
            for j,k in enumerate(ix):
                shortlist.append(dict(data=stamp,ordine_base=j+1,isin=p["isin"][rep[t,k]],cluster=cl[k],
                                      p=prob[j],pct=pct[t,k,0],scelto=j in pair))
            for lag in (0,1):
                vals=pct[t,chosen,lag]
                full=bool(pair) and np.isfinite(vals).all()
                rows.append(dict(data=stamp,modello="ROSA10",ritardo=lag,investito=bool(pair),completo=full,
                     A=p["isin"][rep[t,chosen[0]]] if len(chosen) else "",B=p["isin"][rep[t,chosen[1]]] if len(chosen) else "",
                     hit=int((vals>=.75).sum()) if full else np.nan,rank_A=pair[0]+1 if pair else np.nan,
                     rank_B=pair[1]+1 if pair else np.nan,causa=why,mesi_fit=len(ready),ultimo_esito=ends[ready[-1]],segnale=known[t]))
            for k in range(2,11):
                sub=ix[:k]
                labels=pct[t,sub,0]
                # Check all candidate pairs, including the optimistic bound in the event of missing outcomes.
                pair_scores=[(int(np.nansum(labels[[i,j]]>=.75)),int(np.isnan(labels[[i,j]]).sum()))
                             for i in range(k) for j in range(i) if cl[sub[i]]!=cl[sub[j]] and min(cl[sub[i]],cl[sub[j]])>=0]
                oracle.append(dict(data=stamp,k=k,con_coppia=bool(pair_scores),mancanti=int(np.isnan(labels).sum()),
                            certi=max([h for h,_ in pair_scores],default=0),
                            possibili=max([h+v for h,v in pair_scores],default=0)))
        if ends[t]<freeze:
            past[t]=(inputs,pct[t,ix,0])
    events=pd.DataFrame(rows)
    events.to_csv(OUT/"SCELTE_ROSA10.csv",index=False,float_format="%.12g")
    pd.DataFrame(shortlist).to_csv(OUT/"ROSE_ORDINATE.csv",index=False,float_format="%.12g")
    oh=pd.DataFrame(oracle);oh.to_csv(OUT/"ORACOLO_DETTAGLIO.csv",index=False)
    res=[]
    for period,(start,end) in PERIODS.items():
        for lag in (0,1):
            g=events[events.data.between(start,end)&events.ritardo.eq(lag)].reset_index(drop=True)
            b=base[base.data.between(start,end)&base.ritardo.eq(lag)].reset_index(drop=True)
            np.testing.assert_array_equal(g.data,b.data)
            valid=g.completo
            n=valid.sum();h=g.hit[valid].sum()
            rec=dict(periodo=period,ritardo=lag,mesi=len(g),attivi=g.investito.sum(),completi=n,hit=h,scelte=2*n,
                     tasso=h/(2*n),almeno_uno_n=(g.hit[valid]>0).sum(),entrambi_n=(g.hit[valid]==2).sum())
            rec.update(bootstrap(g,g.investito.to_numpy(),b));res.append(rec)
    pd.DataFrame(res).to_csv(OUT/"TASSI_ROSA10.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    run()
