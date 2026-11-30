"""Verifica temporale del traguardo e copertura delle regole di astensione."""
import math
import numpy as np
import pandas as pd

from probabilita import OUT, PARENT, load_panel, percentiles

RULES=("SEMPRE","MERCATO_SU","MERCATO_GIU","VICINI","P40","P50","P60")
PERIODS={"SVILUPPO":("2021-10-01","2023-12-31"),"VERIFICA_30":("2024-01-01","2026-06-30"),
         "LUG_OTT":("2026-07-01","2026-10-31"),"VERIFICA_34":("2024-01-01","2026-10-31"),
         "TUTTO":("2021-10-01","2026-10-31")}


def condition(g,name):
    if name=="SEMPRE":
        return np.ones(len(g),dtype=bool)
    if name=="MERCATO_SU":
        return g.ampiezza.to_numpy()>=.5
    if name=="MERCATO_GIU":
        return g.ampiezza.to_numpy()<.5
    if name=="VICINI":
        return np.minimum(g.conferma_A,g.conferma_B).to_numpy()>=2/3
    return np.minimum(g.p_A,g.p_B).to_numpy()>int(name[1:])/100


def dev_criterion(success,months):
    z=1.6448536269514722
    p=success/(2*months)
    return (p+z*z/(2*months)-z*math.sqrt((p*(1-p)+z*z/(4*months))/months))/(1+z*z/months)


def bootstrap(g,active,base):
    n=len(g)
    rng=np.random.default_rng(6801)
    starts=rng.integers(n,size=(10000,(n+5)//6))
    idx=((starts[:,:,None]+np.arange(6))%n).reshape(10000,-1)[:,:n]
    valid=active & g.completo.to_numpy()
    common=valid & base.completo.to_numpy()
    hits=np.nan_to_num(g.hit.to_numpy());old=np.nan_to_num(base.hit.to_numpy())
    enough=valid.sum()>=8 and n>=8
    results={}
    for label,metric,scale,mask in [("tasso",hits,2,valid),("almeno_uno",hits>0,1,valid),
                    ("entrambi",hits==2,1,valid),("delta_vs_base",hits-old,2,common)]:
        numerator=np.where(mask,metric,0)
        denom=scale*mask[idx].sum(axis=1)
        subset=denom>0
        low,high=np.nan,np.nan
        if enough and mask.sum()>=8 and subset.any():
            sample=numerator[idx].sum(axis=1)[subset]/denom[subset]
            low,high=np.quantile(sample,[.025,.975])
        results[label+"_lo"]=low;results[label+"_hi"]=high
        if label=="tasso":
            results["repliche_vuote"]=1-subset.mean()
    return results


def selection(df):
    g=df[(df.modello=="PROB")&(df.ritardo==0)].sort_values("data")
    audit=pd.read_csv(OUT/"FIT.csv")
    start=audit.loc[audit.data.ge("2024-01-01"),"segnale"].iloc[0][:10]
    mature=g[g.data.lt("2024-01-01")&g.fine.lt(start)]
    records=[]
    for rule in RULES:
        selected=mature[condition(mature,rule) & mature.completo]
        n=len(selected);h=int(selected.hit.sum())
        records.append(dict(regola=rule,limite_scelta=start,ultimo_esito_visto=mature.fine.max(),
                            mesi_sviluppo_maturi=len(mature),mesi_selezionati=n,vincenti=h,
                            tasso=h/(2*n) if n else np.nan,criterio=dev_criterion(h,n) if n>=9 else np.nan))
    tab=pd.DataFrame(records)
    chosen=tab.loc[tab.criterio.idxmax(),"regola"]
    tab["scelta"]=tab.regola==chosen
    tab.to_csv(OUT/"SCELTA_CONDIZIONE.csv",index=False,float_format="%.12g")
    return chosen


def evaluate(df,chosen):
    rows=[]
    for period,(start,end) in PERIODS.items():
        subset=df[df.data.between(start,end)]
        for lag in (0,1):
            actual=subset[subset.ritardo.eq(lag)]
            base=actual[actual.modello.eq("BASE")].sort_values("data").reset_index(drop=True)
            for model,rule in (("BASE","SEMPRE"),("PROB","SEMPRE"),("CONDIZIONE",chosen),("SOGLIA_70","P70")):
                g=base if model=="BASE" else actual[actual.modello.eq("PROB")].sort_values("data").reset_index(drop=True)
                np.testing.assert_array_equal(g.data,base.data)
                active=condition(g,rule) & g.investito.to_numpy()
                valid=active & g.completo.to_numpy()
                n=int(valid.sum());h=int(g.hit[valid].sum())
                common=valid & base.completo.to_numpy()
                cs=int(common.sum())
                row=dict(periodo=period,ritardo=lag,modello=model,regola=rule,mesi=len(g),
                         mesi_attivi=int(active.sum()),mesi_misurati=n,copertura=active.mean(),scelte=2*n,hit=h,
                         richiesti70=math.floor(7*(2*n)/10)+1 if n else np.nan,
                         tasso=h/(2*n) if n else np.nan,almeno_uno_n=(g.hit[valid]>0).sum(),
                         entrambi_n=(g.hit[valid]==2).sum(),almeno_uno=(g.hit[valid]>0).mean(),
                         entrambi=(g.hit[valid]==2).mean(),mesi_appaiati=cs,
                         base_stesse_date=base.hit[common].sum()/(2*cs) if cs else np.nan,
                         delta_vs_base=(g.hit[common]-base.hit[common]).mean()/2,
                         hit_A=int((g.pct_A[valid]>=.75).sum()),hit_B=int((g.pct_B[valid]>=.75).sum()),
                         peggiori=int(g.peggiori[valid].sum()),p_scelte=g.loc[valid,["p_A","p_B"]].to_numpy().mean() if n else np.nan)
                row.update(bootstrap(g,active,base))
                rows.append(row)
    result=pd.DataFrame(rows)
    result.to_csv(OUT/"TASSI.csv",index=False,float_format="%.12g")
    return result


def opportunity(df):
    oracle=pd.read_csv(OUT/"ORACOLO.csv");records=[]
    for period,(start,end) in PERIODS.items():
        base=df[df.data.between(start,end)&df.modello.eq("BASE")&df.ritardo.eq(0)]
        budget=base.data.nunique()
        sub=oracle[oracle.data.isin(base.data)]
        for k,g in sub.groupby("k"):
            lower=int(g.max_certi.sum());upper=int(g.max_possibili.sum())
            records.append(dict(periodo=period,k=k,mesi=budget,mesi_con_due_cluster=int(g.max_certi.notna().sum()),
                         slot_calendario=2*budget,vincenti_sicuri_possibili=lower,vincenti_massimi_possibili=upper,
                         tetto_min=lower/(2*budget),tetto_max=upper/(2*budget),mancanti=g.ignoti.sum(),
                         necessari_per_70=(7*2*budget)//10+1))
    pd.DataFrame(records).to_csv(OUT/"DIAGNOSI_ROSA.csv",index=False,float_format="%.12g")


def chance():
    panel=load_panel();pcts=percentiles(panel)
    with np.load(PARENT/"u67/results/CLUSTER.npz") as s:
        groups=dict(zip(s["dates"],s["labels"],strict=True))
    out=[]
    def pairs(v):
        return v*(v-1)//2
    for i,stamp in enumerate(panel["dates"]):
        day=np.datetime_as_string(stamp,unit="D")
        if day not in groups:continue
        perc=pcts[i,:,0];cl=groups[day]
        valid=np.isfinite(perc)&(cl>=0)
        n=np.bincount(cl[valid])
        w=np.bincount(cl[valid],weights=(perc[valid]>=.75).astype(float),minlength=len(n))
        total=pairs(n.sum())-pairs(n).sum()
        count2=pairs(w.sum())-pairs(w).sum()
        non=n-w;none=pairs(non.sum())-pairs(non).sum()
        expected=(w*(n.sum()-n)).sum()/(2*total)
        out.append(dict(data=day,famiglie_valutabili=n.sum(),coppie_ammissibili=total,
                        p_singola=expected,p_almeno_uno=1-none/total,p_entrambi=count2/total))
    pd.DataFrame(out).to_csv(OUT/"CASO_CLUSTER.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    df=pd.read_csv(OUT/"PREVISIONI.csv")
    selected=selection(df)
    evaluate(df,selected)
    opportunity(df)
    chance()
    print("Condizione selezionata prima della verifica:",selected)
